#!/usr/bin/env python3
"""Tests of code_compare.py on real builds of src/.

  Unit      : the target / rename rules on their own (no build needed).
  Head      : the build of HEAD (tools/shared_cache mainline_build; built once if the cache has
              none): compared with itself, mutation tests (every walked byte that is not a fixup
              byte, every fixup pointed at another symbol, every non-fixup byte of every data
              segment, every compared LE header field), the CLI on mutated EXE files, the walk's
              coverage.
  CodeData  : two builds of HEAD whose ail/dllload.c is compiled for the small and for the flat
              memory model (the flat one has the initial values of two local arrays in the code
              segment): the values are data segments, not instructions of the function before
              them; every other way of referring to them makes them code again.
  VsOriginal: data symbols against the original (needs the running Ghidra with FD2.LE).
  History   : commit pairs from git history, each side built from the commit's src/ and libs/ with
              this checkout's tools/fd2_build/build_fd2.py (the commits are older than the build
              option shared_cache needs); the builds are kept in the shared cache, namespace
              code_compare_history. Each kind of commit has a known verdict (SAME and the
              constants after it).
  ModuleSegments: a commit that turned a global table into the initial value of a local array.
  TailPadding   : HEAD with one more byte in the middle of a module's data.
  StaticModules : the variant of HEAD with one static name in two modules.
  CodeTables    : the named jump tables of the code object, HEAD against the StaticModules variant
              (code moved): the same tables; a changed entry is a difference.

Needs DOSBox-X and Watcom for builds the cache does not have yet.
  python tools/code_compare/test_code_compare.py [-k CLASS]
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
sys.path.insert(0, str(REPO / "tools" / "compiler_id"))
import code_compare as C  # noqa: E402
import build_fd2  # noqa: E402
import omf  # noqa: E402  (reads the module's object, independently of the linked EXE)

shared_cache = C.shared_cache
HISTORY_NS = "code_compare_history"
WS = REPO / "workspace" / "code_compare" / "test"

# (commit, kind) -- each compared with its first parent.
SAME = [("41a01595", "function rename"), ("27a15c32", "function and parameter rename"),
        ("d2cdd6f8", "data rename"), ("d464fc0f", "data rename"),
        ("2442245c", "parameter rename"), ("1f846a54", "parameter rename"),
        ("e892f042", "struct field rename"), ("8b2c9074", "protos.h dedup"),
        ("e49bb904", "debug code removed")]
FOLDED_BASE_FIX = "68bddc10"      # only fd2_run_revive_menu_main differs
MATH_INTRINSICS = "15d32073"      # only the 3 functions that call sqrt / sin / cos differ
CONST_ADDED = "b6a9b9cb"          # code same; 2 data segments + the 5 functions using them
PAIRED_SWAP = "12b906f0"          # 5 functions and 2 data segments
# a global table of 8 bytes became the initial value of a local array of fd2_grant_spell_to_char:
# the same bytes at the same address, now the unnamed data of spell/spellsel.c
GLOBAL_TO_LOCAL = "c0d8f3c1"
GLOBAL_TO_LOCAL_FN = "fd2_grant_spell_to_char"
MODSEG_NS = "code_compare_modseg"


def git(*args) -> str:
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True,
                          check=True).stdout


# The History commits are from the time the build compiled every file with the C compiler for
# the small memory model; their src/ is C that the C++ compiler does not accept. They are built
# the way they were built then.
HISTORY_CC = "WCC386"
HISTORY_CF = "-ms"


class history_compiler:
    """While inside: build_fd2 compiles every file with HISTORY_CC and HISTORY_CF added."""

    def __enter__(self):
        self.saved = (build_fd2.DEFAULT_CC, build_fd2.FILE_CC, build_fd2.FILE_CF, build_fd2.CC_CF)
        build_fd2.DEFAULT_CC, build_fd2.FILE_CC, build_fd2.FILE_CF = HISTORY_CC, {}, {}
        build_fd2.CC_CF = {cc: cf + " " + HISTORY_CF for cc, cf in self.saved[3].items()}

    def __exit__(self, *exc):
        build_fd2.DEFAULT_CC, build_fd2.FILE_CC, build_fd2.FILE_CF, build_fd2.CC_CF = self.saved


def history_build(commit: str) -> Path:
    """Directory with FD2.EXE and fd2.map of commit, built with this checkout's build script and
    the compiler of the commit's time; the caller holds history_compiler()."""
    sha = shared_cache.resolve_commit(commit)
    script = REPO / "tools" / "fd2_build" / "build_fd2.py"
    inputs = {"commit": sha, "build script": script, "compiler": HISTORY_CC + " " + HISTORY_CF}
    found = shared_cache.lookup(HISTORY_NS, sha, inputs)
    if found:
        return found

    def fill(dest: Path):
        with tempfile.TemporaryDirectory(prefix="fd2-cchist-") as work:
            tree = Path(work) / "tree"
            tree.mkdir()
            shared_cache.export_commit(sha, REPO, tree)
            out = Path(work) / "build"
            build_fd2.build(out, with_map=True, gate=False, src=tree / "src",
                            libs=tree / "libs", timeout=600)
            txt = (out / "out" / "build.out").read_text(encoding="latin-1", errors="replace")
            undefined = build_fd2.parse_undefined(txt)
            if undefined or not (out / "out" / "FD2.EXE").is_file():
                raise RuntimeError("commit %s did not build: undefined %s" % (sha, undefined))
            for n in ("FD2.EXE", "fd2.map"):
                shutil.copyfile(out / "out" / n, dest / n)

    return shared_cache.store(HISTORY_NS, sha, inputs, fill)


def commit_build(commit: str) -> Path:
    """Directory with FD2.EXE and fd2.map of commit, built with this checkout's build script (so
    the map lists the module segments whatever the commit's own script did)."""
    sha = shared_cache.resolve_commit(commit)
    script = REPO / "tools" / "fd2_build" / "build_fd2.py"
    inputs = {"commit": sha, "build script": script}
    found = shared_cache.lookup(MODSEG_NS, sha, inputs)
    if found:
        return found

    def fill(dest: Path):
        with tempfile.TemporaryDirectory(prefix="fd2-ccmod-") as work:
            tree = Path(work) / "tree"
            tree.mkdir()
            shared_cache.export_commit(sha, REPO, tree)
            out = Path(work) / "build"
            build_fd2.build(out, with_map=True, gate=False, src=tree / "src",
                            libs=tree / "libs", timeout=600)
            txt = (out / "out" / "build.out").read_text(encoding="latin-1", errors="replace")
            undefined = build_fd2.parse_undefined(txt)
            if undefined or not (out / "out" / "FD2.EXE").is_file():
                raise RuntimeError("commit %s did not build: undefined %s" % (sha, undefined))
            for n in ("FD2.EXE", "fd2.map"):
                shutil.copyfile(out / "out" / n, dest / n)

    return shared_cache.store(MODSEG_NS, sha, inputs, fill)


def load(d: Path, label: str = "") -> C.Build:
    return C.Build(d / "FD2.EXE", d / "fd2.map", label or str(d))


def file_offset(b: C.Build, a: int):
    return b.file_offset(a)


def tokens_equal(ta, tb) -> bool:
    return len(ta) == len(tb) and all(C.same_token(x, y, {}) for x, y in zip(ta, tb))


# ---------------------------------------------------------------- unit -------------------
class Unit(unittest.TestCase):
    def test_failed_mainline_build_is_not_a_difference(self):
        """Exit 1 means the builds differ; a build of the commit that failed is exit 2."""
        with mock.patch.object(shared_cache, "mainline_build", side_effect=RuntimeError("no build")), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(C.main(["compare", "HEAD", "HEAD"]), 2)
        self.assertIn("no build", out.getvalue())

    def test_tail_padding_only(self):
        f = ("S", ("x", 0), ("y", 4))
        short = (8, b"\1\2\3\4\0\0\0\0", ((4, f),))

        def longer(extra, tail=None, refs=((4, f),)):
            return (8 + extra, short[1] + (tail if tail is not None else b"\0" * extra), refs)

        T = C.tail_padding_only
        # 1 to 3 more zero bytes that end at an aligned symbol of the module, either side longer
        self.assertTrue(T(longer(3), short, {}, 0x5010, None))
        self.assertTrue(T(short, longer(3), {}, None, 0x5010))
        self.assertTrue(T(longer(2), short, {}, 0x5010, 0x4321))
        self.assertTrue(T(longer(1), short, {}, 0x5012, None))      # 1 byte: an even address
        # the same length is not this rule's business
        self.assertFalse(T(short, short, {}, 0x5010, 0x5010))
        # the longer one does not end at a symbol of its module (only the shorter one does)
        self.assertFalse(T(longer(3), short, {}, None, 0x5010))
        # the symbol behind is not aligned enough for that much padding
        self.assertFalse(T(longer(1), short, {}, 0x5011, None))
        self.assertFalse(T(longer(2), short, {}, 0x5012, None))
        self.assertFalse(T(longer(3), short, {}, 0x5012, None))
        # more than the alignment can pad
        self.assertFalse(T(longer(4), short, {}, 0x5010, None))
        # a byte that is not zero, a fixup in the extra bytes, a fixup across the shorter end
        self.assertFalse(T(longer(3, b"\0\1\0"), short, {}, 0x5010, None))
        self.assertFalse(T(longer(4, refs=((4, f), (8, f))), short, {}, 0x5010, None))
        self.assertFalse(T((11, short[1] + b"\0\0\0", ((4, f), (5, f))), short, {}, 0x5010, None))
        # the common part differs: a byte, a fixup target
        other = (8, b"\1\2\3\5\0\0\0\0", ((4, f),))
        self.assertFalse(T(longer(3), other, {}, 0x5010, None))
        g = ("S", ("x", 1), ("y", 3))
        self.assertFalse(T(longer(3), (8, short[1], ((4, g),)), {}, 0x5010, None))

    def test_same_form_either_writing(self):
        a = ("S", ("x", 8), ("y", 4))
        self.assertTrue(C.same_form(a, ("S", ("x", 8), ("z", 2)), {}))      # below same
        self.assertTrue(C.same_form(a, ("S", ("w", 3), ("y", 4)), {}))      # above same
        self.assertFalse(C.same_form(a, ("S", ("x", 9), ("y", 3)), {}))
        self.assertTrue(C.same_form(a, ("S", ("x2", 8), ("q", 1)), {"x": "x2"}))
        self.assertFalse(C.same_form(("@", 4), ("@", 5), {}))
        self.assertFalse(C.same_form(("@", 4), ("S", ("x", 4), ("y", 0)), {}))

    def test_third_writing_by_the_start_of_unnamed_module_data(self):
        objs = [{"idx": 1, "base_addr": 0x1000, "virt_size": 0x100},
                {"idx": 2, "base_addr": 0x5000, "virt_size": 0x100}]
        names = {0x5010: ["a"], 0x5080: ["b"]}
        t = C.target_of(objs, sorted(names), names, 0x5044, [0x5000, 0x5040], {0x5000: "m:X", 0x5040: "n:X"})
        self.assertEqual(t, ("S", ("a", 0x34), ("b", 0x3c), ("n:X", 4)))
        # a symbol nearer than the unnamed start: the third writing is the first
        t = C.target_of(objs, sorted(names), names, 0x5014, [0x5000, 0x5040], {0x5000: "m:X", 0x5040: "n:X"})
        self.assertEqual(t[3], t[1])
        # no symbol below: the unnamed start at the object's base stands for the head
        t = C.target_of(objs, sorted(names), names, 0x5004, [0x5000, 0x5040], {0x5000: "m:X", 0x5040: "n:X"})
        self.assertEqual((t[1], t[3]), ((C.head_key(2), 4), ("m:X", 4)))
        self.assertEqual(C.target_of(objs, sorted(names), names, 0x5044)[3], ("a", 0x34))
        # same by the third writing alone; the names a function is listed under are the segment
        # the target lies in and the symbol above, not a symbol of another module below
        x = ("S", ("a", 0x34), ("b", 0x3c), ("n:X", 4))
        y = ("S", ("a", 0x38), ("c", 0x40), ("n:X", 4))
        self.assertTrue(C.same_form(x, y, {}))
        self.assertFalse(C.same_form(x, ("S", ("a", 0x38), ("c", 0x40), ("n:X", 8)), {}))
        self.assertTrue(C.same_form(x, ("S", ("a", 0x38), ("c", 0x40), ("k:X", 4)), {"n:X": "k:X"}))
        self.assertFalse(C.same_form(x, ("S", ("a", 0x38), ("c", 0x40)), {}))
        self.assertEqual(C.ref_names([(0, x)]), {"n:X", "b"})
        self.assertEqual(C.ref_names([(0, ("S", ("a", 1), ("b", 2)))]), {"a", "b"})

    def test_module_segments_section(self):
        text = "\n".join([
            "0002:00000010  some_symbol",
            "                        +---------------------+",
            "                        |   Module Segments   |",
            "                        +---------------------+",
            "",
            "! = 32-bit segment",
            "c = initialized communal data",
            "",
            "Module          Segment               Class           Address         Size",
            "======          =======               =====           =======         ====",
            "",
            r"C:\life\main.c  _TEXT                 CODE           0001:00000010  ! 00000b88",
            "                CONST                 DATA           0002:00000004  ! 0000002f",
            r"ail\dllload.c   _DATA                 DATA           0002:0000048c  ! 0000000c",
            "frexp           _BSS                  BSS            0002:00007fd8    00000000",
            "",
            "                        +--------------------+",
            "                        |   Libraries Used   |",
            "                        +--------------------+",
            r"D:\LIB386\DOS\CLIB3S.LIB  _DATA  DATA  0002:00000000  ! 00000004",
        ])
        self.assertEqual(C.module_segments(text),
                         [(r"C:\life\main.c", "_TEXT", 1, 0x10, 0xb88), (r"C:\life\main.c", "CONST", 2, 4, 0x2f),
                          (r"ail\dllload.c", "_DATA", 2, 0x48c, 0xc), ("frexp", "_BSS", 2, 0x7fd8, 0)])
        self.assertIsNone(C.module_segments("0002:00000010  some_symbol\nModule: x.obj(a.c)\n"))
        self.assertEqual([C.piece_module(m) for m in (r"C:\life\main.c", r"ail\dllload.c", "frexp")],
                         ["life/main.c", "ail/dllload.c", "frexp"])
        with self.assertRaises(C.CompareError):
            C.module_segments(text.replace(r"C:\life\main.c  _TEXT", "               _TEXT  "))

    def test_module_key(self):
        self.assertEqual(C.module_key(r"E:\out\obj\lifemain.obj(life\main.c)"), "life/main.c")
        self.assertEqual(C.module_key(r"E:\out\obj\lifemain.obj(C:\life\main.c)"), "life/main.c")
        self.assertEqual(C.module_key(r"D:\LIB386\DOS\CLIB3S.LIB(cstart)"), "CLIB3S.LIB(cstart)")

    def test_changed_addresses_kinds(self):
        x, y, z, w = [(bytes([i]), ()) for i in range(4)]
        # deletion: reported at the next instruction of the newer build, or at its last one
        self.assertEqual(C.changed_addresses([x, y, z], [x, z], [10, 12], {}), [(12, "delete")])
        self.assertEqual(C.changed_addresses([x, y], [x], [10], {}), [(10, "delete-at-end")])
        self.assertEqual(C.changed_addresses([x, z], [x, w, z], [10, 11, 12], {}), [(11, "insert")])
        self.assertEqual(C.changed_addresses([x, y, z], [x, w, z], [10, 11, 12], {}),
                         [(11, "replace")])
        # a replaced pair that is the same by the other writing of its target is not changed
        ta = [(b"\0", ((1, ("S", ("p", 4), ("q", 2))),))]
        tb = [(b"\0", ((1, ("S", ("r", 0), ("q", 2))),))]
        self.assertEqual(C.changed_addresses(ta, tb, [10], {}), [])

    def test_head_segment_is_named_as_target(self):
        objs = [{"idx": 2, "base_addr": 0x100, "virt_size": 0x20}]
        f = C.target_of(objs, [0x110], {0x110: ["a"]}, 0x104)
        self.assertEqual(f[1], (C.head_key(2), 4))

    def test_affected_functions(self):
        res = {"functions": {"different": ["a"], "only_new": ["b"], "affected_by_data": ["c"],
                             "only_old": ["d"], "renamed": [["e", "f"]]}}
        self.assertEqual(C.affected_functions(res), {"a", "b", "c"})

    def test_pair_renames_unique_only(self):
        r = C.pair_renames(["a", "b", "c"], ["A", "B", "C"],
                           {"a": 1, "b": 2, "c": 2}, {"A": 1, "B": 2, "C": 3})
        self.assertEqual(r, {"a": "A"})


# ---------------------------------------------------------------- HEAD -------------------
class Head(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = shared_cache.mainline_build("HEAD")
        cls.B = load(cls.dir, "HEAD")

    def test_self_compare_all_same(self):
        r = C.compare(self.B, load(self.dir))
        self.assertTrue(r.identical, r.summary())
        self.assertEqual(r.fingerprints["old"], r.fingerprints["new"])
        self.assertEqual(sorted(r.fingerprints["new"]), sorted(self.B.functions))
        # the report names each build's EXE by the sha256 of its bytes on disk
        j = r.as_json(self.B, self.B)
        want = hashlib.sha256((self.dir / "FD2.EXE").read_bytes()).hexdigest()
        self.assertEqual((j["old"]["sha256"], j["new"]["sha256"]), (want, want))

    def test_module_segments_cut_the_data(self):
        """The map lists the modules' parts of the data. Every part is inside data segments that
        end with it; what is cut off between a part and the next symbol is zero and without a
        fixup, and a byte changed there is a difference again. Against a build whose map has no
        such section both sides are cut the old way and are still the same."""
        B = load(self.dir)
        self.assertIsNotNone(B.modsegs)
        self.assertGreater(len(B.pieces), 50)
        anchors = {lo: k for (lo, _), k, _ in B._piece_anchors}
        self.assertGreater(len(anchors), 10)
        covered = set()
        for lo, hi in B.data.values():
            covered.update(range(lo, hi))
        for lo, hi in B.pieces:
            self.assertTrue(set(range(lo, hi)) <= covered, hex(lo))
            self.assertIn(hi, {h for _, h in B.data.values()}, hex(hi))   # a segment ends with the part
            if lo in anchors:
                self.assertEqual(B.data[anchors[lo]][0], lo)
        fixbytes = set()
        for s_ in B.fix_sorted:
            fixbytes.update(range(s_, s_ + 4))
        gaps = []
        for o in B.objs:
            if o["idx"] != C.CODE_OBJ:
                gaps += [a for a in range(o["base_addr"], o["base_addr"] + o["virt_size"]) if a not in covered]
        self.assertGreater(len(gaps), 0)
        self.assertEqual([a for a in gaps if B.image.img[a] or a in fixbytes], [])
        # a gap byte that is not zero is data again: the segment before it reaches it
        a = gaps[0]
        before = max((lo, k) for k, (lo, hi) in B.data.items() if hi <= a)[1]
        base = B.data_token(before)
        B.image.img[a] = 0x55
        B.index()
        self.assertTrue(B.data[before][0] <= a < B.data[before][1])
        self.assertFalse(C.same_data(base, B.data_token(before), {}))
        r = C.compare(self.B, B)
        self.assertFalse(r.identical)
        self.assertIn(before, r.data["different"])
        # the other build's map without the section: both cut at the symbols only
        with tempfile.TemporaryDirectory(prefix="fd2-ccmap-") as work:
            text = (self.dir / "fd2.map").read_text(encoding="latin-1")
            cut = text.index("Module Segments")
            cut = text.rindex("\n", 0, text.rindex("\n", 0, cut))
            nxt = text.index("Libraries Used")
            nxt = text.rindex("\n", 0, text.rindex("\n", 0, nxt))
            old_map = Path(work) / "fd2.map"
            old_map.write_text(text[:cut] + text[nxt:], encoding="latin-1")
            shutil.copyfile(self.dir / "FD2.EXE", Path(work) / "FD2.EXE")
            O = load(Path(work))
            self.assertIsNone(O.modsegs)
            N = load(self.dir)
            r = C.compare(O, N)
            self.assertTrue(r.identical, r.summary())
            self.assertFalse(r.module_segments)
            self.assertEqual(set(O.data), set(N.data))
            self.assertFalse(any(":" in k for k in N.data))
        self.assertTrue(C.compare(load(self.dir), load(self.dir)).module_segments)

    def test_mutate_every_walked_byte(self):
        B = self.B
        img = B.image.img
        fixbytes = set()
        for s in B.fix_sorted:
            fixbytes.update(range(s, s + 4))
        n, missed = 0, []
        names = sorted(B.functions)
        for i, fn in enumerate(names, 1):
            base, order = B.function_tokens(fn)
            todo = sorted({p for a in order for p in range(a, a + B.decode(a).size)} - fixbytes)
            for p in todo:
                old = img[p]
                img[p] = old ^ 0xFF
                B.invalidate(p, p + 1)
                t, _ = B.function_tokens(fn)
                img[p] = old
                B.invalidate(p, p + 1)
                n += 1
                if tokens_equal(base, t):
                    missed.append("%s %08x" % (fn, p))
            if i % 100 == 0 or i == len(names):
                print("  walked-byte mutations: %d/%d functions, %d mutations, %d missed"
                      % (i, len(names), n, len(missed)), flush=True)
        self.assertGreater(n, 100000)
        self.assertEqual(missed, [])

    def _units_of_fixup(self, walks):
        """{fixup position: [function]} for fixups inside a walked instruction or a jump table."""
        B = self.B
        out = {}
        for fn, order in walks.items():
            for a in order:
                d = B.decode(a)
                for s in B.fixups_in(a, a + d.size):
                    out.setdefault(s, set()).add(fn)
                    for ts in (B.table_at(B.fix[s]) if B.fix[s] != s else []):
                        out.setdefault(ts, set()).add(fn)
        return out

    def test_mutate_every_fixup(self):
        B = self.B
        walks = {fn: B.walk(fn) for fn in B.functions}
        owners = self._units_of_fixup(walks)
        data_of = {}
        for k, (lo, hi) in B.data.items():
            for s in B.fixups_in(lo, hi):
                data_of.setdefault(s, []).append(k)
        n, missed, unowned = 0, [], []
        for i, s in enumerate(B.fix_sorted, 1):
            fns, segs = sorted(owners.get(s, ())), data_of.get(s, [])
            if not fns and not segs:
                unowned.append(s)
                continue
            t = B.fix[s]
            o = B.obj_of(t)
            cand = [a for a in B.sorted_addrs
                    if o["base_addr"] <= a < o["base_addr"] + o["virt_size"] and a != t]
            self.assertTrue(cand, "object %d has no other symbol" % o["idx"])
            j = C.bisect.bisect_right(cand, t)
            new = cand[j] if j < len(cand) else cand[j - 1]
            before = ([B.function_tokens(fn)[0] for fn in fns], [B.data_token(k) for k in segs])
            self._retarget(s, new)
            after = ([B.function_tokens(fn)[0] for fn in fns], [B.data_token(k) for k in segs])
            self._retarget(s, t)
            n += 1
            same = (all(tokens_equal(x, y) for x, y in zip(before[0], after[0]))
                    and all(C.same_data(x, y, {}) for x, y in zip(before[1], after[1])))
            if same:
                missed.append("%08x" % s)
            if i % 1000 == 0 or i == len(B.fix_sorted):
                print("  fixup mutations: %d/%d, %d missed" % (i, len(B.fix_sorted), len(missed)),
                      flush=True)
        self.assertGreater(n, 5000)
        self.assertEqual(missed, [])
        # a fixup no walk and no data segment holds is in code no function reaches: CRT only
        game = [s for s in unowned if C.AA.is_game_function(B.target(s)[1][0])]
        print("  fixups outside every unit: %d (in game functions: %d)" % (len(unowned), len(game)))
        self.assertEqual(game, [])

    def _retarget(self, s, t):
        B = self.B
        B.fix[s] = t
        struct.pack_into("<I", B.image.img, s, t)
        B._index_fixups()
        B.invalidate(s, s + 4)

    def test_mutate_every_data_byte(self):
        B = self.B
        img = B.image.img
        fixbytes = set()
        for s in B.fix_sorted:
            fixbytes.update(range(s, s + 4))
        n, missed = 0, []
        for k, (lo, hi) in sorted(B.data.items()):
            if hi == lo:
                continue
            base = B.data_token(k)
            for p in range(lo, hi):
                if p in fixbytes:
                    continue
                old = img[p]
                img[p] = old ^ 0xFF
                t = B.data_token(k)
                img[p] = old
                n += 1
                if C.same_data(base, t, {}):
                    missed.append("%s %08x" % (k, p))
        print("  data-byte mutations: %d, %d missed" % (n, len(missed)))
        self.assertGreater(n, 10000)
        self.assertEqual(missed, [])

    def test_mutate_header_fields(self):
        B = self.B
        le = B.hdr["new_hdr_off"]
        spots = [("DOS stub", 0x02)]
        spots += [(name, le + off) for off, _, name in C.HEADER_FIELDS]
        spots += [("entry point", le + C.HEADER_EIP[1]), ("initial ESP", le + C.HEADER_ESP[1])]
        ot = le + B.hdr["object_table_off"]
        spots += [("object %d flags" % o["idx"],
                   ot + (o["idx"] - 1) * C.OBJ_ENTRY_SIZE + C.OBJ_FLAGS_OFF) for o in B.objs]
        WS.mkdir(parents=True, exist_ok=True)
        for name, off in spots:
            with self.subTest(field=name):
                blob = bytearray(B.blob)
                blob[off] ^= 0x01
                exe = WS / "hdr_mut.exe"
                exe.write_bytes(bytes(blob))
                try:
                    M = C.Build(exe, B.mapf)
                except C.CompareError:
                    continue                      # unreadable is never "the same"
                r = C.compare(B, M)
                self.assertFalse(r.identical)
                self.assertTrue(any(h.startswith(name + ":") for h in r.header), r.header)

    def _cli_mutated(self, addr: int, tag: str):
        B = self.B
        off = file_offset(B, addr)
        self.assertIsNotNone(off)
        d = WS / tag
        d.mkdir(parents=True, exist_ok=True)
        blob = bytearray(B.blob)
        blob[off] ^= 0xFF
        (d / "FD2.EXE").write_bytes(bytes(blob))
        shutil.copyfile(B.mapf, d / "fd2.map")
        return C.main(["compare", str(self.dir), str(d), "--tag", "test_" + tag])

    def test_cli(self):
        self.assertEqual(C.main(["compare", str(self.dir), str(self.dir), "--tag", "test_same"]), 0)
        fn = "fd2_composite_battle_frame" if "fd2_composite_battle_frame" in self.B.functions \
            else sorted(f for f in self.B.functions if f.startswith("fd2_"))[0]
        entry, _ = self.B.functions[fn]
        self.assertEqual(self._cli_mutated(entry, "code"), 1)
        k = next(k for k, (lo, hi) in sorted(self.B.data.items())
                 if hi > lo and file_offset(self.B, lo) is not None
                 and not self.B.fixups_in(lo, lo + 1))
        self.assertEqual(self._cli_mutated(self.B.data[k][0], "data"), 1)
        self.assertEqual(C.main(["compare", str(self.dir), str(WS / "nonexistent-build")]), 2)

    def test_coverage_lists_the_fixup_fields_nothing_compares(self):
        """A fixup position in the code object that no token of any function (an operand or an
        entry of a jump table) and no data segment holds is listed."""
        B = self.B
        held = set()
        for fn in B.functions:
            toks, order = B.function_tokens(fn)
            for a, (_, refs) in zip(order, toks):
                for pos, _ in refs:
                    if isinstance(pos, int):
                        held.add(a + pos)
                    elif pos[0] == "T":
                        held.add(B.fix[a + pos[1]] + 4 * pos[2])
        for t in B.code_data:
            lo, hi = B.data[B.names_at[t][0]]
            held.update(B.fixups_in(lo, hi))
        left = [s for s in B.fix_sorted if B.code_lo <= s < B.code_hi and s not in held]
        self.assertTrue(left)               # the CRT start-up has one
        runs = C.coverage(B)
        for s in left:
            self.assertTrue(any(lo <= s < hi for lo, hi, _, _ in runs), "%#x" % s)
        self.assertFalse([s for s in held if any(lo <= s < hi for lo, hi, _, _ in runs)])

    def test_coverage_game_functions_only_fill(self):
        """Every uncovered non-zero run inside a game function is alignment fill right after an
        instruction that ends a path (the fill encodings Watcom emits), or bytes the build's
        assembly gate has on record as reached by no path (tests/asm_align/flow_exceptions.tsv:
        the epilogue behind an inline body that returns by itself)."""
        B = self.B
        fill = {b"\x8b\xc0", b"\x90", b"\x8d\x40\x00", b"\x8d\x76\x00", b"\x8d\x80\x00\x00\x00\x00"}
        runs = C.coverage(B)
        game = [r for r in runs if C.AA.is_game_function(r[2].rsplit("+", 1)[0])]
        print("  uncovered runs: %d (%d bytes), in game functions: %s"
              % (len(runs), sum(hi - lo for lo, hi, _, _ in runs),
                 ["%s %s" % (w, b.hex()) for _, _, w, b in game]))
        # every other run lies in a library module (CRT or AIL), or is the code object's head before
        # its first symbol (BEGTEXT of the CRT start-up)
        for lo, hi, w, b in runs:
            if (lo, hi, w, b) in game:
                continue
            sym = w.rsplit("+", 1)[0]
            if sym == C.head_key(C.CODE_OBJ):
                self.assertEqual(lo, B.code_lo, w)
                continue
            self.assertIn(".LIB(", B.module_of[sym].upper(), w)
        recorded = {(f, offset): bytes.fromhex(detail)
                    for f, kind, side, offset, length, detail in C.AA.read_records(C.AA.RECORDS)
                    if (kind, side) == ("unreached", "rebuild")}
        for lo, hi, w, b in game:
            f, offset = w.rsplit("+", 1)
            if recorded.get((f, "+" + offset)) != b:
                self.assertIn(b, fill, w)
            prev = None
            for a in range(lo - 1, lo - C.MAX_INSN, -1):
                d = B.decode(a)
                if a + d.size == lo and d.kind in ("end", "jmp"):
                    prev = a
                    break
            self.assertIsNotNone(prev, "%s: not after a RET / JMP" % w)


# ---------------------------------------------------------------- statics of one name -----
STATIC_NAME = "code_compare_same_static"


def static_variant_build(sha: str):
    """(directory, [(module, reader function)]) of a build of commit sha whose first .c file in
    each of two different directories gets a static int STATIC_NAME and a public function that
    reads it: one name, two modules."""
    tree_files = git("ls-tree", "-r", "--name-only", sha, "--", "src").split()
    picked, dirs = [], set()
    for p in sorted(tree_files):
        d = p.rsplit("/", 1)[0]
        if p.endswith(".c") and d not in dirs:
            picked.append(p)
            dirs.add(d)
        if len(picked) == 2:
            break
    readers = [(p[len("src/"):], "code_compare_read_same_static_%d" % i)
               for i, p in enumerate(picked, 1)]

    def addition(i, reader):
        return ("\nstatic int %s = %d;\nint %s(void);\nint %s(void) { return %s; }\n"
                % (STATIC_NAME, i, reader, reader, STATIC_NAME))

    patch = "".join(m + addition(i, r) for i, (m, r) in enumerate(readers, 1))
    script = REPO / "tools" / "fd2_build" / "build_fd2.py"
    inputs = {"commit": sha, "addition": patch, "build script": script}
    found = shared_cache.lookup("code_compare_variant", sha, inputs)
    if found:
        return found, readers

    def fill(dest: Path):
        with tempfile.TemporaryDirectory(prefix="fd2-ccvar-") as work:
            tree = Path(work) / "tree"
            tree.mkdir()
            shared_cache.export_commit(sha, REPO, tree)
            for i, (m, r) in enumerate(readers, 1):
                f = tree / "src" / m
                f.write_bytes(f.read_bytes() + addition(i, r).encode("ascii"))
            out = Path(work) / "build"
            build_fd2.build(out, with_map=True, gate=False, src=tree / "src",
                            libs=tree / "libs", timeout=600)
            txt = (out / "out" / "build.out").read_text(encoding="latin-1", errors="replace")
            if build_fd2.parse_undefined(txt) or not (out / "out" / "FD2.EXE").is_file():
                raise RuntimeError("the static variant did not build:\n" + txt[-3000:])
            for n in ("FD2.EXE", "fd2.map"):
                shutil.copyfile(out / "out" / n, dest / n)

    return shared_cache.store("code_compare_variant", sha, inputs, fill), readers


def cxx_statics(map_text: str) -> str:
    """The map with every static line written the way wlink writes a static symbol the C++
    compiler named: a declaration (here the one of anim/anidec.c's g_ani_cursor) in place of the
    bare name."""
    return re.sub(r"(?m)^([0-9a-fA-F]{4}:[0-9a-fA-F]{8}s) +(\w+)[ \t]*$",
                  r"\1 char unsigned near * near \2", map_text)


class StaticModules(unittest.TestCase):
    def test_cxx_static_lines_give_the_same_keys(self):
        """A static the C++ compiler named stands in the map as a declaration; its key is still
        identifier@module, so the build reads as the one with the plain map."""
        sha = shared_cache.resolve_commit("HEAD")
        d, readers = static_variant_build(sha)
        B = load(d, "static variant")
        cd = WS / "cxxstatic"
        cd.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(d / "FD2.EXE", cd / "FD2.EXE")
        mt = (d / "fd2.map").read_text(encoding="latin-1")
        cx = cxx_statics(mt)
        self.assertGreaterEqual(cx.count(" char unsigned near * near "), 2)
        (cd / "fd2.map").write_text(cx, encoding="latin-1")
        X = load(cd, "the same with C++ static lines")
        for m, _ in readers:
            self.assertIn("%s@%s" % (STATIC_NAME, m), X.data)
        self.assertEqual((X.addr, X.module_of, X.functions, X.data), (B.addr, B.module_of, B.functions, B.data))
        self.assertTrue(C.compare(B, X).identical)
        (cd / "fd2.map").write_text(mt + "0002:00000000s two words[\n", encoding="latin-1")
        with self.assertRaisesRegex(C.CompareError, "unknown symbol line"):
            load(cd, "unreadable")

    def test_same_static_name_in_two_modules(self):
        sha = shared_cache.resolve_commit("HEAD")
        A = load(shared_cache.mainline_build(sha), "HEAD")
        d, readers = static_variant_build(sha)
        B = load(d, "static variant")
        keys = ["%s@%s" % (STATIC_NAME, m) for m, _ in readers]
        for k in keys:
            self.assertIn(k, B.data)
        self.assertNotEqual(B.addr[keys[0]], B.addr[keys[1]])
        for k, (m, _) in zip(keys, readers):
            self.assertEqual(B.module_of[k], m)
        r = C.compare(A, B)
        self.assertFalse(r.identical)
        self.assertTrue(set(keys) <= set(r.data["only_new"]), r.data)
        self.assertTrue({f for _, f in readers} <= set(r.functions["only_new"]), r.functions)
        # each reader refers to the static of its own module: the symbol its fixup points at
        # (the other half of a reference names the next symbol, which is the other static when
        # the two modules follow each other in the link)
        for k, (_, f) in zip(keys, readers):
            at = {r[1][0] for t in B.function_tokens(f)[0] for _, r in t[1]
                  if r is not None and r[0] == "S"}
            self.assertIn(k, at)
            self.assertNotIn(keys[1] if k == keys[0] else keys[0], at)


# ---------------------------------------------------------------- named tables of the code object
class CodeTables(unittest.TestCase):
    """Tables of code addresses that have a name of their own in the code object (the library
    links jump tables with public labels). A / B: HEAD and HEAD with a function added to two
    modules, so the code behind them, tables and their targets included, lies elsewhere."""

    @classmethod
    def setUpClass(cls):
        sha = shared_cache.resolve_commit("HEAD")
        cls.adir, (cls.bdir, _) = shared_cache.mainline_build(sha), static_variant_build(sha)
        cls.A, cls.B = load(cls.adir, "HEAD"), load(cls.bdir, "moved")
        # from the map and the fixup records alone: an instruction starts with its opcode, so a
        # symbol whose first bytes are an address the loader fills in is none
        cls.tables = sorted(n for n, seg in cls.A.seg_of.items()
                            if seg == C.CODE_OBJ and cls.A.addr[n] in cls.A.fix)

    def test_a_table_is_a_data_segment(self):
        A = self.A
        self.assertTrue(self.tables)
        fns = {a for a, _ in A.functions.values()}
        for n in self.tables:
            self.assertNotIn(n, A.functions)
            lo, hi = A.data[n]
            self.assertEqual(lo, A.addr[n])
            self.assertGreaterEqual(hi - lo, C.FIXUP_SIZE)
            self.assertTrue(A.in_code_data(lo), n)
            self.assertEqual([a for a in fns if lo <= a < hi], [], n)
        walked = A.walk_all()
        for n in self.tables:
            lo, hi = A.data[n]
            self.assertEqual([a for a in walked if lo - C.MAX_INSN < a < hi
                              and a + A.decode(a).size > lo], [], n)
        # every other code symbol is still a function
        self.assertEqual(set(A.functions) | set(self.tables),
                         {n for n, seg in A.seg_of.items() if seg == C.CODE_OBJ and ".pre-" not in n})

    def test_moved_code_leaves_the_tables_the_same(self):
        A, B = self.A, self.B
        moved = [n for n in self.tables if A.addr[n] != B.addr[n]]
        self.assertTrue(moved)
        for n in moved:             # the stored addresses did change
            lo, hi = A.data[n]
            blo, bhi = B.data[n]
            self.assertNotEqual(bytes(A.image.img[lo:hi]), bytes(B.image.img[blo:bhi]), n)
        r = C.compare(A, B)
        self.assertEqual(r.functions["different"], [], r.summary())
        self.assertEqual(r.data["different"], [], r.summary())
        self.assertFalse(set(self.tables) & C.affected_functions(r.as_json(A, B)))

    def test_changed_target_is_reported(self):
        """Every entry of every table, pointed at the code symbol after its target: the table
        differs and each function that refers to it is affected."""
        B = load(self.bdir, "moved")
        readers = {}
        for fn in B.functions:
            for a in B.walk(fn):
                for s in B.fixups_in(a, a + B.decode(a).size):
                    readers.setdefault(B.fix[s], set()).add(fn)
        starts = sorted(a for a, _ in B.functions.values())
        A = self.A
        ta = {n: A.data_token(n) for n in self.tables}
        missed, first = [], {}
        for n in self.tables:
            for s in B.fixups_in(*B.data[n]):
                t = B.fix[s]
                B.fix[s] = next(a for a in starts if a > t)
                if C.same_data(ta[n], B.data_token(n), {}):
                    missed.append("%s %08x" % (n, s))
                B.fix[s] = t
                first.setdefault(n, s)
        self.assertEqual(missed, [])
        # the first entry of every table at once: the readers of each are affected
        for s in set(first.values()):
            t = B.fix[s]
            B.fix[s] = next(a for a in starts if a > t)
            struct.pack_into("<I", B.image.img, s, B.fix[s])
        B.index()
        r = C.compare(A, B)
        self.assertEqual(r.data["different"], sorted(self.tables))
        hit = C.affected_functions(r.as_json(A, B))
        read = [n for n in self.tables if readers.get(B.addr[n])]
        self.assertTrue(read)
        for n in read:
            self.assertLessEqual(readers[B.addr[n]], hit, n)

    def test_table_moved_to_another_object_differs(self):
        B = load(self.bdir, "moved")
        n = self.tables[0]
        B.seg_of[n] = C.CODE_OBJ + 1
        self.assertIn(n, C.compare(self.A, B).data["different"])


# ---------------------------------------------------------------- data in the code object
DLLLOAD = "ail/dllload.c"
DLLLOAD_OBJ = "dllload.obj"


def model_variant_build(sha: str, model: str) -> Path:
    """Directory with FD2.EXE, fd2.map and dllload.obj of a build of commit sha whose
    ail/dllload.c gets the memory-model option `model` (-ms or -mf) after its own options. With
    -mf the C compiler puts the initial values of the module's local arrays in the code segment,
    in front of its first function."""
    script = REPO / "tools" / "fd2_build" / "build_fd2.py"
    own = (build_fd2.file_cf(DLLLOAD) + " " + model).strip()
    inputs = {"commit": sha, "addition": "%s: %s" % (DLLLOAD, own), "build script": script}
    found = shared_cache.lookup("code_compare_variant", sha, inputs)
    if found:
        return found

    def fill(dest: Path):
        with tempfile.TemporaryDirectory(prefix="fd2-ccmodel-") as work:
            tree = Path(work) / "tree"
            tree.mkdir()
            shared_cache.export_commit(sha, REPO, tree)
            out = Path(work) / "build"
            with mock.patch.dict(build_fd2.FILE_CF, {DLLLOAD: own}):
                rc = build_fd2.build(out, with_map=True, gate=False, src=tree / "src",
                                     libs=tree / "libs", timeout=600)
            if rc:
                raise RuntimeError("the %s variant did not build:\n" % model + (out / "out" / "build.out")
                                   .read_text(encoding="latin-1", errors="replace")[-3000:])
            for n, src in (("FD2.EXE", "FD2.EXE"), ("fd2.map", "fd2.map"),
                           (DLLLOAD_OBJ, "obj/" + DLLLOAD_OBJ)):
                shutil.copyfile(out / "out" / src, dest / n)

    return shared_cache.store("code_compare_variant", sha, inputs, fill)


class CodeData(unittest.TestCase):
    """S / F: HEAD with ail/dllload.c compiled for the small / the flat memory model."""

    @classmethod
    def setUpClass(cls):
        sha = shared_cache.resolve_commit("HEAD")
        cls.sdir, cls.fdir = model_variant_build(sha, "-ms"), model_variant_build(sha, "-mf")
        cls.S, cls.F = load(cls.sdir, "small"), load(cls.fdir, "flat")
        # read from the object, not from the EXE: the bytes in front of the module's first symbol
        o = omf.parse(cls.fdir / DLLLOAD_OBJ)
        si = o.seg_index("_TEXT")
        cls.lead = min(off for k, off, _ in o.publics if k == si)
        cls.values = bytes(o.segs[si].data[:cls.lead])
        F = cls.F
        own = [n for n in F.functions if F.module_of[n] == DLLLOAD]
        cls.first_fn = min(own, key=lambda n: F.functions[n][0])
        cls.first = F.functions[cls.first_fn][0]
        # the values: the fixup targets in the bytes in front of the module's first function
        cls.t1, cls.t2 = [t for t in F.code_targets if cls.first - cls.lead <= t < cls.first]
        cls.keys = ["%s.pre-%x" % (cls.first_fn, cls.first - t) for t in (cls.t1, cls.t2)]
        cls.before = next(n for n, (lo, hi) in F.functions.items() if lo < cls.first == hi)
        # the functions that refer to the values, from the fixup records alone
        cls.readers = {}
        for t in (cls.t1, cls.t2):
            for s in F.sites[t]:
                fn = next(n for n, (lo, hi) in F.functions.items() if lo <= s < hi)
                cls.readers.setdefault(t, set()).add(fn)

    def changed(self, change) -> C.Build:
        """F read again after change(build) edited its fixups or bytes."""
        B = load(self.fdir, "flat, changed")
        change(B)
        B.index()
        return B

    def test_values_in_front_of_the_module_are_data_segments(self):
        F, S = self.F, self.S
        self.assertEqual(self.lead, 8)
        self.assertEqual(bytes(F.image.img[self.t1:self.first]), self.values)
        self.assertEqual(self.values, bytes.fromhex("2020000020200000"))
        self.assertTrue(C.AA.is_game_function(self.before), self.before)
        self.assertTrue(set(F.code_data) >= {self.t1, self.t2})
        self.assertFalse({self.t1, self.t2} & set(F.extra_starts))
        self.assertEqual([F.data[k] for k in self.keys],
                         [(self.t1, self.t2), (self.t2, self.first)])
        self.assertEqual([F.names_at[t] for t in (self.t1, self.t2)], [[k] for k in self.keys])
        self.assertEqual([F.module_of[k] for k in self.keys], [DLLLOAD, DLLLOAD])
        for k, v in zip(self.keys, (self.values[:4], self.values[4:])):
            self.assertEqual(F.data_token(k), (4, v, ()))
        # the function before the module: its window still ends at the module's first function,
        # no instruction of it lies in the values, and it is what it is in the small build
        self.assertEqual(F.functions[self.before][1], self.first)
        order = F.walk(self.before)
        self.assertTrue(all(a + F.decode(a).size <= self.t1 or a >= self.first for a in order))
        self.assertTrue(tokens_equal(S.function_tokens(self.before)[0],
                                     F.function_tokens(self.before)[0]))
        self.assertEqual(C.fingerprint(S.function_tokens(self.before)[0]),
                         C.fingerprint(F.function_tokens(self.before)[0]))
        self.assertFalse([r for r in C.coverage(F) if r[0] < self.first and r[1] > self.t1])
        # the small build has them in the data object
        self.assertFalse([k for k in S.data if k in self.keys])
        self.assertEqual([t for t in S.code_data if S.module_of[S.names_at[t][0]] == DLLLOAD], [])

    def test_code_data_of_both_builds_but_the_values_is_library_data(self):
        for B in (self.S, self.F):
            for t in B.code_data:
                k = B.names_at[t][0]
                if k in self.keys:
                    continue
                self.assertIn(".LIB(", B.module_of[k].upper(), k)
                for s in B.sites[t]:        # and only library code refers to it
                    fn = next(n for n, (lo, hi) in B.functions.items() if lo <= s < hi)
                    self.assertIn(".LIB(", B.module_of[fn].upper(), (k, fn))
        self.assertEqual([self.S.names_at[t] for t in self.S.code_data],
                         [self.F.names_at[t] for t in self.F.code_data
                          if self.F.names_at[t][0] not in self.keys])

    def test_small_against_flat(self):
        r = C.compare(self.S, self.F)
        self.assertFalse(r.identical)
        both = sorted(self.readers[self.t1] | self.readers[self.t2])
        self.assertEqual(len(both), 2)
        self.assertEqual(r.functions["different"], both, r.summary())
        self.assertEqual(r.functions["only_old"] + r.functions["only_new"], [])
        self.assertEqual(r.data["only_new"], sorted(self.keys))
        self.assertEqual(r.data["only_old"], [])
        self.assertNotIn(self.before, r.changed)
        # each reader differs in the one instruction that reads its value
        for t in (self.t1, self.t2):
            (fn,) = self.readers[t]
            (site,) = self.F.sites[t]
            self.assertEqual([(a, k) for a, k in r.changed[fn]
                              if not a <= site < a + self.F.decode(a).size], [])
            self.assertEqual(len(r.changed[fn]), 1)

    def test_changed_value_is_a_data_difference(self):
        def flip(at):
            def change(B):
                B.image.img[at] ^= 0xFF
            return change
        (r1,), (r2,) = self.readers[self.t1], self.readers[self.t2]
        r = C.compare(self.F, self.changed(flip(self.t1)))
        self.assertEqual(r.functions["different"], [])
        self.assertEqual(r.data["different"], [self.keys[0]])
        self._affected(r, {r1}, {r2})
        # the second value is also the symbol above the first one
        r = C.compare(self.F, self.changed(flip(self.t2 + 3)))
        self.assertEqual(r.functions["different"], [])
        self.assertEqual(r.data["different"], [self.keys[1]])
        self._affected(r, {r1, r2}, set())
        self.assertTrue(C.compare(self.F, self.changed(lambda B: None)).identical)

    def _affected(self, r, readers: set, others: set):
        """The functions affected by data are the readers, plus those that refer to the function
        in front of the values: the first value is the symbol above every address in it."""
        got = set(r.functions["affected_by_data"])
        self.assertTrue(readers <= got and not others & got, got)
        for fn in got - readers:
            below = {f[1][0] for t in self.F.function_tokens(fn)[0] for _, f in t[1]
                     if f is not None and f[0] == "S"}
            self.assertIn(self.before, below, fn)
            self.assertEqual(r.data["different"], [self.keys[0]])

    def _walked(self, pick):
        """(address, capstone instruction) of the first walked instruction of F, in address
        order, that pick(instruction, Dec) accepts and that holds no fixup."""
        F = self.F
        for a in sorted(F.walk_all()):
            d = F.decode(a)
            if F.fixups_in(a, a + d.size):
                continue
            ins = next(C.MD.disasm(d.bytes, a, 1))
            if pick(ins, d):
                return a, ins
        self.fail("no such instruction")

    def test_address_taken_makes_it_code(self):
        """Each way of holding the address of the first value, added as one more fixup to it,
        leaves it an extra start, walked as before: instructions of the function in front of
        it, which run on over the second value, so that is no data either."""
        F, t1, t2 = self.F, self.t1, self.t2
        ia, ins = self._walked(lambda i, d: i.imm_size == 4 and d.rel is None
                               and i.mnemonic in ("mov", "push"))
        imm = ia + ins.imm_offset
        la, lins = self._walked(lambda i, d: i.id == C.cx.X86_INS_LEA and i.disp_size == 4)
        lea = la + lins.disp_offset
        self.assertIsNone(F.decode(la).mem)
        lo, hi = next(v for k, v in sorted(F.data.items())
                      if F.seg_of.get(k, 0) != C.CODE_OBJ and v[1] - v[0] >= 4
                      and not F.fixups_in(v[0], v[0] + 4) and not k.startswith("obj"))
        table = next(ts for s in F.fix_sorted for ts in F.table_at(F.fix[s])[:1]
                     if F.fix[s] != s and F.code_lo <= s < F.code_hi)
        for why, site in (("immediate", imm), ("lea", lea), ("pointer in a data object", lo),
                          ("jump table entry", table)):
            def change(B, site=site):
                B.image.fix[site] = t1
            M = self.changed(change)
            self.assertNotIn(t1, M.code_data, why)
            self.assertIn(t1, M.extra_starts, why)
            self.assertNotIn(t2, M.code_data, why)
            self.assertFalse(set(self.keys) & set(M.data), why)
            order = M.walk(self.before)
            self.assertTrue(t1 in order and t2 in order, why)
            self.assertEqual([t for t in M.code_data if t not in F.code_data], [], why)

    def test_another_reader_keeps_it_data(self):
        F, t1 = self.F, self.t1
        a = next(a for a in sorted(F.walk_all())
                 if F.decode(a).mem is not None and a + F.decode(a).mem in F.fix
                 and F.fix[a + F.decode(a).mem] not in (t1, self.t2)
                 and not F.code_lo <= F.fix[a + F.decode(a).mem] < F.code_hi)

        def change(B):
            B.image.fix[a + B.decode(a).mem] = t1
        M = self.changed(change)
        self.assertEqual(M.code_data, F.code_data)
        self.assertEqual(len(M.sites[t1]), 2)

    def test_target_inside_an_instruction_is_not_data(self):
        """A reader of bytes inside a walked instruction: no data segment, an extra start as
        before."""
        F = self.F
        (site,) = F.sites[self.t1]
        a, _ = self._walked(lambda i, d: i.size >= 3)
        self.assertNotIn(a + 1, F.sites)

        def change(B):
            B.image.fix[site] = a + 1
        M = self.changed(change)
        self.assertNotIn(a + 1, M.code_data)
        self.assertIn(a + 1, M.extra_starts)
        self.assertNotIn(self.t1, M.code_targets)

    def test_reader_reached_only_by_decoding_data_does_not_count(self):
        """The first value's bytes made MOV EAX,[x] with a fixup to an unwalked place x: when
        every target is walked as code that instruction is one, but x is not data, because the
        walk that decides starts at no target that is data."""
        F, t1 = self.F, self.t1
        # a place inside library data of the code object (a digit table of the CRT)
        lo, hi = next(F.data[F.names_at[t][0]] for t in F.code_data
                      if F.names_at[t][0] not in self.keys
                      and F.data[F.names_at[t][0]][1] - t >= 16)
        x = lo + 5
        self.assertTrue(F.code_lo <= x < F.code_hi and x not in F.sites)

        def change(B):
            B.image.img[t1:t1 + 8] = bytes.fromhex("8b05000000009090")
            B.image.fix[t1 + 2] = x
        M = self.changed(change)
        self.assertIn(t1, M.code_data)              # still only read by its own reader
        self.assertNotIn(x, M.code_data)
        self.assertIn(x, M.extra_starts)
        # the instruction does count once its place is walked as code
        with_all = self.changed(change)
        with_all.extra_starts = list(with_all.code_targets)
        self.assertTrue(with_all.accessed_only(x, with_all.walk_all()))
        self.assertFalse(M.accessed_only(x, M.walk_all()))


# ---------------------------------------------------------------- vs the original --------
# data symbols known to be the same as the original's, byte by byte
SAME_DATA = ["data_fd2_battle_item_effect_table", "data_fd2_ui_password_answer_table",
             "data_fd2_battle_teleport_dest_world_x", "data_fd2_battle_teleport_dest_world_y"]


class VsOriginal(unittest.TestCase):
    """Needs the running Ghidra with FD2.LE."""

    @classmethod
    def setUpClass(cls):
        cls.dir = shared_cache.mainline_build("HEAD")
        cls.B = load(cls.dir, "HEAD")
        cls.O = C.Original()

    def test_symbols_known_to_be_the_same(self):
        res = C.vs_original(self.B, self.O, SAME_DATA)
        self.assertEqual([v for _, v, _ in res], ["same"] * len(SAME_DATA), res)
        # the compared length is Ghidra's item; a symbol without pointers is checked again as the
        # plain bytes of the two images
        for k, _, d in res:
            a, ln = self.O.length[k]
            self.assertEqual(d, "%d bytes" % ln)
            lo, _ = self.B.data[k]
            if not self.B.fixups_in(lo, lo + ln):
                self.assertEqual(bytes(self.B.image.img[lo:lo + ln]),
                                 bytes(self.O.image.img[a:a + ln]), k)

    def test_byte_and_pointer_mutations(self):
        B, O = self.B, self.O
        k = SAME_DATA[0]
        lo, _ = B.data[k]
        _, ln = O.length[k]
        fixbytes = {p for s in B.fixups_in(lo, lo + ln) for p in range(s, s + 4)}
        img = B.image.img
        missed = []
        for p in range(lo, lo + ln):
            if p in fixbytes:
                continue
            old = img[p]
            img[p] = old ^ 0xFF
            if C.vs_original(B, O, [k])[0][1] != "different":
                missed.append(p)
            img[p] = old
        self.assertEqual(missed, [])
        # a pointer: the first data symbol with a fixup that compares the same, retargeted
        ptr = None
        for name in sorted(B.data):
            plo, phi = B.data[name]
            if (C.plain(name) in O.length and O.length[C.plain(name)][1] > 0
                    and B.fixups_in(plo, plo + 4)
                    and C.vs_original(B, O, [name])[0][1] == "same"):
                ptr = name
                break
        self.assertIsNotNone(ptr)
        plo, _ = B.data[ptr]
        s = B.fixups_in(plo, plo + 4)[0]
        t = B.fix[s]
        j = C.bisect.bisect_right(B.sorted_addrs, t)
        new = B.sorted_addrs[j]
        B.fix[s] = new
        struct.pack_into("<I", img, s, new)
        try:
            self.assertEqual(C.vs_original(B, O, [ptr])[0][1], "different")
        finally:
            B.fix[s] = t
            struct.pack_into("<I", img, s, t)

    def test_cli(self):
        self.assertEqual(C.main(["vs-original", str(self.dir)] + SAME_DATA
                                + ["--tag", "test_vs_original"]), 0)
        self.assertEqual(C.main(["vs-original", str(self.dir), "no_such_symbol_anywhere"]), 2)


# ---------------------------------------------------------------- history ----------------
class History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        commits = [c for c, _ in SAME] + [FOLDED_BASE_FIX, MATH_INTRINSICS, CONST_ADDED,
                                          PAIRED_SWAP]
        need = []
        for c in commits:
            need += [c + "^", c]
        with history_compiler(), ThreadPoolExecutor(4) as ex:
            dirs = list(ex.map(history_build, need))
        cls.dirs = dict(zip(need, dirs))

    def pair(self, c):
        A = load(self.dirs[c + "^"], c + "^")
        B = load(self.dirs[c], c)
        r = C.compare(A, B)
        print("  %s: %s" % (c, r.summary()[-2]))
        return A, B, r

    def test_same_kinds(self):
        for c, kind in SAME:
            with self.subTest(commit=c, kind=kind):
                A, B, r = self.pair(c)
                self.assertTrue(r.identical, r.summary())
                gone = set(A.functions) - set(B.functions) | (set(A.data) - set(B.data))
                came = set(B.functions) - set(A.functions) | (set(B.data) - set(A.data))
                ren = dict(r.functions["renamed"] + r.data["renamed"])
                self.assertEqual(set(ren), gone)
                self.assertEqual(set(ren.values()), came)

    def test_folded_base_fix(self):
        A, B, r = self.pair(FOLDED_BASE_FIX)
        fn = "fd2_run_revive_menu_main"
        self.assertEqual(r.functions["different"], [fn])
        for k in ("only_old", "only_new", "affected_by_data"):
            self.assertEqual(r.functions[k], [], k)
        self.assertEqual(r.data["different"] + r.data["only_old"] + r.data["only_new"], [])
        self.assertEqual(r.header, [])
        # cross-check of the changed addresses by another method: the function keeps its place
        # and size here, so a linear disassembly of both windows, instruction by instruction with
        # each fixup written as the symbol at or below its target, must differ exactly there
        self.assertEqual(A.functions[fn], B.functions[fn])
        lo, hi = B.functions[fn]

        def lines(X):
            out = []
            for i in C.MD.disasm(bytes(X.image.img[lo:hi]), lo):
                sites = X.fixups_in(i.address, i.address + i.size)
                b = bytearray(i.bytes)
                for s in sites:
                    for p in range(max(s - i.address, 0), min(s - i.address + 4, i.size)):
                        b[p] = 0
                fx = ["%s+%x" % X.target(X.fix[s])[1] for s in sites]
                out.append((i.address, bytes(b), i.op_str if not sites else "", tuple(fx)))
            return out

        la, lb = lines(A), lines(B)
        self.assertEqual([x[0] for x in la], [x[0] for x in lb])
        linear = [(b[0], "replace") for a, b in zip(la, lb) if a != b]
        self.assertEqual(r.changed[fn], linear)
        self.assertEqual(len(linear), 1)

    def test_math_intrinsics(self):
        A, B, r = self.pair(MATH_INTRINSICS)
        self.assertEqual(len(r.functions["different"]), 3, r.summary())
        # the .c files the commit gave `#define __NO_MATH_OPS` (its other .c changes are comments
        # and FD2_REPLAY-only code, outside the production build)
        changed, cur = set(), None
        for line in git("diff", MATH_INTRINSICS + "^", MATH_INTRINSICS, "--", "src").splitlines():
            if line.startswith("+++ b/"):
                cur = line[len("+++ b/src/"):]
            elif line.startswith("+") and line[1:].strip() == "#define __NO_MATH_OPS":
                changed.add(cur)
        self.assertEqual(len(changed), 3)
        self.assertEqual(sorted(B.module_of[f] for f in r.functions["different"]), sorted(changed))

    def refers(self, X, fn, segs) -> bool:
        return bool(set().union(*(C.ref_names(t[1]) for t in X.function_tokens(fn)[0])) & segs)

    def test_const_added(self):
        A, B, r = self.pair(CONST_ADDED)
        # the two tables went from _DATA to CONST2 with their bytes; cut at the modules' parts
        # nothing differs
        self.assertTrue(r.module_segments)
        self.assertTrue(r.identical, r.summary())
        # cut at the symbols only: unnamed data that followed one table now follows the other,
        # so both tables' segments differ and the functions that refer to them are listed
        r = C.compare(A, B, modules=False)
        self.assertEqual(r.functions["different"], [], r.summary())
        self.assertEqual(len(r.data["different"]), 2, r.summary())
        self.assertEqual(len(r.functions["affected_by_data"]), 5, r.summary())
        # the affected functions are exactly those referring to a differing segment on a side
        segs = set(r.data["different"])
        expect = sorted(f for f in B.functions
                        if self.refers(B, f, segs) or (f in A.functions and self.refers(A, f, segs)))
        self.assertEqual(r.functions["affected_by_data"], expect)

    def test_paired_swap(self):
        A, B, r = self.pair(PAIRED_SWAP)
        self.assertEqual(len(r.functions["different"]), 5, r.summary())
        self.assertEqual(len(r.data["different"]), 2, r.summary())
        # the two differing segments swapped their contents under their names
        x, y = r.data["different"]
        self.assertTrue(C.same_data(A.data_token(x), B.data_token(y), {}))
        self.assertTrue(C.same_data(A.data_token(y), B.data_token(x), {}))
        # every differing function refers to one of the two tables at or below its target; an
        # affected one refers to them only as the symbol above a target
        segs = {x, y}

        def below_names(X, fn):
            return {f[1][0] for t in X.function_tokens(fn)[0] for _, f in t[1]
                    if f is not None and f[0] == "S"}

        for f in r.functions["different"]:
            self.assertTrue(below_names(A, f) & segs, f)
        for f in r.functions["affected_by_data"]:
            self.assertFalse(below_names(B, f) & segs, f)
            self.assertTrue(self.refers(B, f, segs), f)


class ModuleSegments(unittest.TestCase):
    """A real change that turned a global table into the initial value of a local array."""

    @classmethod
    def setUpClass(cls):
        need = [GLOBAL_TO_LOCAL + "^", GLOBAL_TO_LOCAL]
        with ThreadPoolExecutor(2) as ex:
            cls.dirs = dict(zip(need, ex.map(commit_build, need)))

    def builds(self):
        return [load(self.dirs[c], c) for c in (GLOBAL_TO_LOCAL + "^", GLOBAL_TO_LOCAL)]

    def test_only_the_function_that_reads_the_bytes(self):
        A, B = self.builds()
        r = C.compare(A, B)
        self.assertTrue(r.module_segments)
        self.assertEqual(r.functions["different"], [GLOBAL_TO_LOCAL_FN])
        # the table's bytes did not move and did not change: the unnamed data of its module now
        gone = [k for k in A.data if k not in B.data]
        self.assertEqual(len(gone), 1, gone)
        lo, hi = A.data[gone[0]]
        self.assertEqual(bytes(A.image.img[lo:hi]), bytes(B.image.img[lo:hi]))
        came = [k for k in B.data if k not in A.data]
        self.assertEqual(len(came), 1, came)
        self.assertIn(":", came[0])
        self.assertEqual(B.data[came[0]], (lo, hi))
        self.assertEqual(B.module_of[came[0]], A.module_of[gone[0]])
        self.assertEqual(r.data["different"], [])
        # nothing else refers to them
        self.assertEqual(r.functions["affected_by_data"], [])
        self.assertEqual(r.functions["only_old"] + r.functions["only_new"], [])

    def test_without_module_segments_the_symbol_before_absorbs_them(self):
        # what the comparison said before: the symbol of another module in front of the table
        # grows by the table, and the functions that refer to that symbol are listed
        A, B = self.builds()
        r = C.compare(A, B, modules=False)
        self.assertFalse(r.module_segments)
        self.assertEqual(r.functions["different"], [GLOBAL_TO_LOCAL_FN])
        self.assertEqual(len(r.data["different"]), 1)
        front = r.data["different"][0]
        self.assertNotEqual(B.module_of[front], B.module_of[GLOBAL_TO_LOCAL_FN])
        self.assertGreater(len(r.functions["affected_by_data"]), 0)
        for fn in r.functions["affected_by_data"]:
            names = set().union(*(C.ref_names(t[1]) for t in B.function_tokens(fn)[0]))
            self.assertIn(front, names, fn)


# ---------------------------------------------------------------- tail padding -------------
PAD_PROBE = "code_compare_pad_probe"
PAD_PROBE_FILE = "table/btltab.c"
PAD_PROBE_BEFORE = "const uint8 data_fd2_battle_job_crit_rate_table["


def pad_variant_build(sha: str) -> Path:
    """A build of commit sha with one more initialized byte (PAD_PROBE) defined right before a
    table in the middle of PAD_PROBE_FILE: everything behind it in the module moves by one byte
    until the compiler's alignment padding in front of some later symbol takes it up."""
    addition = ("extern const unsigned char %s[1];\nconst unsigned char %s[1] = { 0x5a };\n\n"
                % (PAD_PROBE, PAD_PROBE))
    script = REPO / "tools" / "fd2_build" / "build_fd2.py"
    inputs = {"commit": sha, "addition": addition, "file": PAD_PROBE_FILE,
              "before": PAD_PROBE_BEFORE, "build script": script}
    found = shared_cache.lookup("code_compare_variant", sha, inputs)
    if found:
        return found

    def fill(dest: Path):
        with tempfile.TemporaryDirectory(prefix="fd2-ccpad-") as work:
            tree = Path(work) / "tree"
            tree.mkdir()
            shared_cache.export_commit(sha, REPO, tree)
            f = tree / "src" / PAD_PROBE_FILE
            text = f.read_bytes()
            at = text.find(PAD_PROBE_BEFORE.encode("ascii"))
            if at < 0 or text.count(PAD_PROBE_BEFORE.encode("ascii")) != 1:
                raise RuntimeError("%s: no single %r" % (PAD_PROBE_FILE, PAD_PROBE_BEFORE))
            f.write_bytes(text[:at] + addition.encode("ascii") + text[at:])
            out = Path(work) / "build"
            build_fd2.build(out, with_map=True, gate=False, src=tree / "src",
                            libs=tree / "libs", timeout=600)
            txt = (out / "out" / "build.out").read_text(encoding="latin-1", errors="replace")
            if build_fd2.parse_undefined(txt) or not (out / "out" / "FD2.EXE").is_file():
                raise RuntimeError("the padding variant did not build:\n" + txt[-3000:])
            for n in ("FD2.EXE", "fd2.map"):
                shutil.copyfile(out / "out" / n, dest / n)

    return shared_cache.store("code_compare_variant", sha, inputs, fill)


class TailPadding(unittest.TestCase):
    """One more byte in the middle of a module's data: the symbols behind it move, the bytes of
    every symbol stay, and only the alignment padding behind one of them changes."""

    @classmethod
    def setUpClass(cls):
        sha = git("rev-parse", "HEAD").strip()
        cls.A = load(shared_cache.mainline_build(sha), "HEAD")
        cls.B = load(pad_variant_build(sha), "HEAD + 1 byte")

    def test_the_padding_behind_a_symbol_is_no_difference(self):
        A, B = self.A, self.B
        r = C.compare(A, B)
        self.assertTrue(r.module_segments)
        self.assertEqual(r.data["only_new"], [PAD_PROBE])
        self.assertEqual(r.data["only_old"], [])
        self.assertEqual(r.data["different"], [])
        self.assertEqual(r.functions["different"] + r.functions["only_old"]
                         + r.functions["only_new"], [])
        self.assertFalse(r.identical)
        # the symbols whose padding changed: of the probe's module, behind the probe, 1 to 3
        # zero bytes more on one side that end at an aligned symbol of that module
        pads = r.data["padding_only"]
        self.assertGreaterEqual(len(pads), 1)
        for k in pads:
            self.assertEqual(B.module_of[k], PAD_PROBE_FILE, k)
            self.assertGreater(B.addr[k], B.addr[PAD_PROBE], k)
            (alo, ahi), (blo, bhi) = A.data[k], B.data[k]
            la, lb = ahi - alo, bhi - blo
            self.assertIn(abs(la - lb), (1, 2, 3), k)
            n = min(la, lb)
            self.assertEqual(bytes(A.image.img[alo:alo + n]), bytes(B.image.img[blo:blo + n]), k)
            X, lo, hi = (A, alo, ahi) if la > lb else (B, blo, bhi)
            self.assertFalse(any(X.image.img[lo + n:hi]), k)
            self.assertEqual(X.fixups_in(lo + n, hi), [], k)
            self.assertEqual(X.data_next[k], hi, k)
            self.assertIn(hi, X.names_at, k)
            self.assertEqual(X.module_of[X.names_at[hi][0]], PAD_PROBE_FILE, k)
            self.assertEqual(hi % 4 if abs(la - lb) > 1 else hi % 2, 0, k)
        # no function is listed for them: only what refers to the new byte's neighbours could be
        for fn in r.functions["affected_by_data"]:
            refs = set().union(*(C.ref_names(t[1]) for t in B.function_tokens(fn)[0]))
            self.assertIn(PAD_PROBE, refs, fn)

    def test_counted_as_a_difference_the_readers_of_the_symbol_are_listed(self):
        # what the comparison said before: the symbols in front of the padding differ, and every
        # function that refers to one of them is listed
        A, B = self.A, self.B
        r = C.compare(A, B)
        q = C.compare(A, B, padding=False)
        self.assertEqual(q.data["padding_only"], [])
        self.assertEqual(q.data["different"], r.data["padding_only"])
        more = set(q.functions["affected_by_data"]) - set(r.functions["affected_by_data"])
        self.assertGreater(len(more), 0)
        for fn in more:
            refs = set().union(*(C.ref_names(t[1]) for t in B.function_tokens(fn)[0]))
            self.assertTrue(refs & set(q.data["different"]), fn)
        self.assertLessEqual(set(r.functions["affected_by_data"]), set(q.functions["affected_by_data"]))

    def test_a_changed_byte_in_front_of_the_padding_still_differs(self):
        # the last byte of the symbol itself (the one before the shorter side's end)
        A, B = self.A, self.B
        k = C.compare(A, B).data["padding_only"][0]
        (alo, ahi), (blo, bhi) = A.data[k], B.data[k]
        n = min(ahi - alo, bhi - blo)
        at = blo + n - 1
        self.assertEqual(B.fixups_in(at - 3, at + 1), [])
        old = B.image.img[at]
        B.image.img[at] = old ^ 0xFF
        try:
            B.index()
            r = C.compare(A, B)
            self.assertIn(k, r.data["different"])
            self.assertNotIn(k, r.data["padding_only"])
        finally:
            B.image.img[at] = old
            B.index()

    def test_without_module_segments_nothing_is_taken_for_padding(self):
        r = C.compare(self.A, self.B, modules=False)
        self.assertEqual(r.data["padding_only"], [])
        for X in (self.A, self.B):
            self.assertEqual(X.data_next, {})
        C.compare(self.A, self.B)          # back to the module cut for the other tests


if __name__ == "__main__":
    unittest.main(verbosity=2)
