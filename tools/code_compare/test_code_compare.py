#!/usr/bin/env python3
"""Tests of code_compare.py on real builds of src/.

  Unit      : the target / rename rules on their own (no build needed).
  Head      : the build of HEAD (tools/shared_cache mainline_build; built once if the cache has
              none): compared with itself, mutation tests (every walked byte that is not a fixup
              byte, every fixup pointed at another symbol, every non-fixup byte of every data
              segment, every compared LE header field), the CLI on mutated EXE files, the walk's
              coverage; a build of HEAD with one static of the same name added to two modules.
  VsOriginal: data symbols against the original (needs the running Ghidra with FD2.LE).
  History   : commit pairs from git history, each side built from the commit's src/ and libs/ with
              this checkout's tools/fd2_build/build_fd2.py (the commits are older than the build
              option shared_cache needs); the builds are kept in the shared cache, namespace
              code_compare_history. The verdicts must be the ones phase3-test-efficiency ticket 02
              recorded for these kinds of commits.

Needs DOSBox-X and Watcom for builds the cache does not have yet.
  python tools/code_compare/test_code_compare.py [-k Unit|Head|VsOriginal|History]
"""
from __future__ import annotations

import hashlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
import code_compare as C  # noqa: E402
import build_fd2  # noqa: E402

shared_cache = C.shared_cache
HISTORY_NS = "code_compare_history"
WS = REPO / "workspace" / "code_compare" / "test"

# (commit, kind) -- each compared with its first parent. Kinds of ticket 02's Comments.
SAME = [("41a01595", "function rename"), ("27a15c32", "function and parameter rename"),
        ("d2cdd6f8", "data rename"), ("d464fc0f", "data rename"),
        ("2442245c", "parameter rename"), ("1f846a54", "parameter rename"),
        ("e892f042", "struct field rename"), ("8b2c9074", "protos.h dedup"),
        ("e49bb904", "debug code removed")]
FOLDED_BASE_FIX = "68bddc10"      # only fd2_run_revive_menu_main differs
MATH_INTRINSICS = "15d32073"      # only the 3 functions that call sqrt / sin / cos differ
CONST_ADDED = "b6a9b9cb"          # code same; 2 data segments + the 5 functions using them
PAIRED_SWAP = "12b906f0"          # 5 functions and 2 data segments


def git(*args) -> str:
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True,
                          check=True).stdout


def history_build(commit: str) -> Path:
    """Directory with FD2.EXE and fd2.map of commit, built with this checkout's build script."""
    sha = shared_cache.resolve_commit(commit)
    script = REPO / "tools" / "fd2_build" / "build_fd2.py"
    inputs = {"commit": sha, "build script": script}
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


def load(d: Path, label: str = "") -> C.Build:
    return C.Build(d / "FD2.EXE", d / "fd2.map", label or str(d))


def file_offset(b: C.Build, a: int):
    return b.file_offset(a)


def tokens_equal(ta, tb) -> bool:
    return len(ta) == len(tb) and all(C.same_token(x, y, {}) for x, y in zip(ta, tb))


# ---------------------------------------------------------------- unit -------------------
class Unit(unittest.TestCase):
    def test_same_form_either_writing(self):
        a = ("S", ("x", 8), ("y", 4))
        self.assertTrue(C.same_form(a, ("S", ("x", 8), ("z", 2)), {}))      # below same
        self.assertTrue(C.same_form(a, ("S", ("w", 3), ("y", 4)), {}))      # above same
        self.assertFalse(C.same_form(a, ("S", ("x", 9), ("y", 3)), {}))
        self.assertTrue(C.same_form(a, ("S", ("x2", 8), ("q", 1)), {"x": "x2"}))
        self.assertFalse(C.same_form(("@", 4), ("@", 5), {}))
        self.assertFalse(C.same_form(("@", 4), ("S", ("x", 4), ("y", 0)), {}))

    def test_module_key(self):
        self.assertEqual(C.module_key(r"E:\out\obj\lifemain.obj(life\main.c)"), "life/main.c")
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

    def test_coverage_game_functions_only_fill(self):
        """Every uncovered non-zero run inside a game function is alignment fill right after an
        instruction that ends a path (the fill encodings Watcom emits)."""
        B = self.B
        fill = {b"\x8b\xc0", b"\x90", b"\x8d\x40\x00", b"\x8d\x76\x00", b"\x8d\x80\x00\x00\x00\x00"}
        runs = C.coverage(B)
        game = [r for r in runs if C.AA.is_game_function(r[2].rsplit("+", 1)[0])]
        print("  uncovered runs: %d (%d bytes), in game functions: %s"
              % (len(runs), sum(hi - lo for lo, hi, _, _ in runs),
                 ["%s %s" % (w, b.hex()) for _, _, w, b in game]))
        # every other run lies in a library module (the CRT), or is the code object's head before
        # its first symbol (BEGTEXT of the CRT start-up, see the ticket's coverage record)
        for lo, hi, w, b in runs:
            if (lo, hi, w, b) in game:
                continue
            sym = w.rsplit("+", 1)[0]
            if sym == C.head_key(C.CODE_OBJ):
                self.assertEqual(lo, B.code_lo, w)
                continue
            if sym == MATHERR_THUNK:
                # src/crt/crt.c: the thunk is an inline `jmp`, and the compiler keeps the
                # `return 0` of its C body behind it (the comment at its definition)
                self.assertEqual((w, b), (MATHERR_THUNK + "+5", bytes.fromhex("31c0c3")))
                self.assertEqual(B.decode(B.functions[sym][0]).kind, "jmp")
                continue
            self.assertIn(".LIB(", B.module_of[sym], w)
        for lo, hi, w, b in game:
            self.assertIn(b, fill, w)
            prev = None
            for a in range(lo - 1, lo - C.MAX_INSN, -1):
                d = B.decode(a)
                if a + d.size == lo and d.kind in ("end", "jmp"):
                    prev = a
                    break
            self.assertIsNotNone(prev, "%s: not after a RET / JMP" % w)


MATHERR_THUNK = "crt_equivalent_matherr_default_thunk"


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


# ---------------------------------------------------------------- vs the original --------
# the data symbols ticket 73 changed and checked byte by byte against the original
TICKET73_DATA = ["data_fd2_battle_item_effect_table", "data_fd2_orphan_packed3_table",
                 "data_fd2_battle_teleport_dest_world_x", "data_fd2_battle_teleport_dest_world_y"]


class VsOriginal(unittest.TestCase):
    """Needs the running Ghidra with FD2.LE."""

    @classmethod
    def setUpClass(cls):
        cls.dir = shared_cache.mainline_build("HEAD")
        cls.B = load(cls.dir, "HEAD")
        cls.O = C.Original()

    def test_ticket73_symbols_same(self):
        res = C.vs_original(self.B, self.O, TICKET73_DATA)
        self.assertEqual([v for _, v, _ in res], ["same"] * len(TICKET73_DATA), res)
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
        k = TICKET73_DATA[0]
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
        self.assertEqual(C.main(["vs-original", str(self.dir)] + TICKET73_DATA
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
        with ThreadPoolExecutor(4) as ex:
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
