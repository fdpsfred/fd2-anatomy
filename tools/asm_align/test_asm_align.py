"""Tests for the hand-assembly instruction gate: asm_align.py and its wiring into the builds.

    python tools/asm_align/test_asm_align.py

Needs DOSBox-X, Watcom and the live Ghidra with FD2.LE open. Every run builds from the current
src/, into an emptied workspace/asm_align/test/:
  prod      tools/fd2_build/build_fd2.py build() with the gate (the judge's files)
  prod_bad  the same with a function list missing the judge's rows (the build must fail)
  replay    tools/fd2_play/build_replay.py build() with the gate (the judge's files)
  replay_asm  build_replay.py on the hand-assembly src copy, gated with the asm build's records
  static    build_fd2.py on a copy of the hand-assembly src in which two globals that
            fd2_rle_blit_sprite's asm version reads become statics of gfx/blitspr.c
and with tools/src_ghidra_refine/proto_asmalign_build.py (whose outputs are under
workspace/src_ghidra_refine/asmalign/, rebuilt every run) the hand-assembly build (asm), the same
with the ANI RLE pair in one source file (asm --merge-rle) and the portable-C build (c).

The function list of those builds is the judge's list (which already has src/'s own asm versions)
plus one asm row per function the prototype build wraps (none when every function it can wrap is
already an asm version in src/); their exception records are
testdata/flow_exceptions_asm.tsv and _merge.tsv.
Cases: the exception-file cases (no records, the judge's records, one offset off by 1, a stale
record, the merge build without its merge record, every C function a sequence difference) and
injected errors in patched copies of the asm build (tail merge, rel8 displacement, truncation,
wrong symbol, moved fixup, an extra tail instruction, reg,reg encoding swap and its broken
variant, prefix order, a changed byte inside the real merged tail, a recorded JMP to code that
differs), each with the exact failing functions and where. The original's bodies are checked on
every game function Ghidra has: OrigBodies.java against the HTTP interface, and each body of
several ranges or whose entry is not its lowest address walked against itself (also with a
changed byte below the entry, and with the old single range from lowest to highest address).
Control flow: path ends (INT3 / HLT / UD2 / far JMP, a CALL of a no-return function) and branches
to entries (back into the walked range, tail calls) on hand-made sides, the no-return CALL also on
the original's own bytes; tail merges on side orig with the merge build as the original side and
with a rebuild made from the original that holds fd2_play_palette_fade_to_black's loop in place.
"""
from __future__ import annotations

import contextlib
import copy
import io
import re
import shutil
import struct
import subprocess
import sys
import threading
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
sys.path.insert(0, str(REPO / "tools" / "src_ghidra_refine"))
sys.path.insert(0, str(REPO / "tools" / "wgd"))
import asm_align as A  # noqa: E402
import build_fd2  # noqa: E402
import build_replay  # noqa: E402
import parse_le_fixup as P  # noqa: E402
import snapshot  # noqa: E402

TEST = A.WS / "test"
PROTO = REPO / "tools" / "src_ghidra_refine" / "proto_asmalign_build.py"
PWS = REPO / "workspace" / "src_ghidra_refine" / "asmalign"
BUILD = {"asm": PWS / "build_asm" / "out", "merge": PWS / "build_asm_merge" / "out",
         "c": PWS / "build_c" / "out"}
REC_ASM = HERE / "testdata" / "flow_exceptions_asm.tsv"
REC_MERGE = HERE / "testdata" / "flow_exceptions_merge.tsv"
NR_CRT = HERE / "testdata" / "noreturn_crt.tsv"
RD = "fd2_ani_decoder_chunk_pixels_decode_rle"
PL = "fd2_ani_decoder_chunk_palette_load_rle"
# The static build: globals of fd2_rle_blit_sprite (defined in gfx/blitspr.c, declared in
# include/gfx.h, used in no other file of src/) made statics of gfx/blitspr.c. Other asm versions
# of that file may read them too: the tests take those functions from the build's fixups.
STATIC_FN = "fd2_rle_blit_sprite"
STATIC_FILE = "gfx/blitspr.c"
STATIC_NAMES = ("data_fd2_graphics_blit_width", "data_fd2_graphics_blit_row_count")
STATIC_LINE = re.compile(r"^[0-9a-fA-F]{4}:[0-9a-fA-F]{8}s.*(?:\r?\n)?", re.M)
LIVE = {}


def proto_funcs() -> tuple:
    """(the functions the prototype build wraps, every function with an asm version in it)."""
    import proto_asmalign_build as pb
    return [fn for items in pb.wrapped_edits().values() for fn, _, _ in items], pb.asm_funcs()


def write_functions(path: Path, extra_rows=(), drop=()) -> Path:
    """The judge's list minus `drop`, plus rows (function, kind, reason)."""
    lines = [l for l in A.FUNCTIONS.read_text(encoding="utf-8").splitlines()
             if not any(l.startswith(d + "\t") for d in drop)]
    lines += ["\t".join(r) for r in extra_rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def static_src(dst: Path) -> Path:
    """A copy of the hand-assembly src with STATIC_NAMES made statics of STATIC_FILE: the
    definitions get `static`, their extern declarations leave gfx.h. Every other use of the
    names in the copy would break the build, so there must be none."""
    shutil.copytree(PWS / "src_asm", dst)
    for n in STATIC_NAMES:
        users = sorted(p.relative_to(dst).as_posix() for p in dst.rglob("*.[ch]")
                       if re.search(r"\b%s\b" % n, p.read_text(encoding="latin-1")))
        assert users == ["gfx/blitspr.c", "include/gfx.h"], (n, users)
    for rel, pat, new in ((STATIC_FILE, r"^(uint16 %s;)", r"static \1"),
                          ("include/gfx.h", r"^extern uint16 %s;.*\n", "")):
        p = dst / rel
        t = p.read_text(encoding="latin-1")
        for n in STATIC_NAMES:
            t, k = re.subn(pat % n, new, t, flags=re.M)
            assert k == 1, (rel, n, k)
        p.write_text(t, encoding="latin-1", newline="\n")
    return dst


def setUpModule():
    import proto_asmalign_build as pb
    unittest.enterModuleContext(pb.hold())      # the prototype builds are read until the last test
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    LIVE["wrapped"], LIVE["funcs"] = proto_funcs()
    LIVE["fnlist"] = write_functions(TEST / "functions_proto.tsv",
                                     [(f, "asm", "test: wrapped by proto_asmalign_build.py")
                                      for f in LIVE["wrapped"]])
    # every row of the judge's list is a rebuild function without a stack probe: without its
    # row the roll call reports it UNLISTED
    bad = write_functions(TEST / "functions_no_rows.tsv", drop=list(A.read_functions(A.FUNCTIONS)))
    rc, logs = {}, {}

    def proto(name, *args):
        r = subprocess.run([sys.executable, str(PROTO), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        rc[name], logs[name] = r.returncode, r.stdout[-3000:] + r.stderr[-3000:]

    def prod(name, gate):
        rc[name] = build_fd2.build(TEST / name, gate=gate)

    jobs = [threading.Thread(target=proto, args=("asm", "asm")),
            threading.Thread(target=proto, args=("merge", "asm", "--merge-rle")),
            threading.Thread(target=proto, args=("c", "c")),
            threading.Thread(target=prod, args=("prod", True)),
            threading.Thread(target=prod, args=("prod_bad", (bad, A.RECORDS)))]
    for j in jobs:
        j.start()
    for j in jobs:
        j.join()
    for name in ("asm", "merge", "c"):
        if rc[name] != 0:
            raise RuntimeError("proto build %s failed:\n%s" % (name, logs[name]))
    # replay builds: build_replay works on module globals, one at a time
    saved = (build_replay.SRC, build_replay.EXE_DIR, build_replay.OUT, build_replay.OBJ)
    try:
        for name, src, gate in (("replay", saved[0], True),
                                ("replay_asm", PWS / "src_asm", (LIVE["fnlist"], REC_ASM))):
            build_replay.SRC, build_replay.EXE_DIR = src, TEST / name
            build_replay.OUT = build_replay.EXE_DIR / "out"
            build_replay.OBJ = build_replay.OUT / "obj"
            build_replay.EXE_DIR.mkdir(parents=True, exist_ok=True)
            rc[name] = build_replay.build(gate=gate)
    finally:
        build_replay.SRC, build_replay.EXE_DIR, build_replay.OUT, build_replay.OBJ = saved
    # the static build: build_fd2 reads its module SRC, so after the threads, one at a time
    saved = build_fd2.SRC
    try:
        build_fd2.SRC = static_src(TEST / "static_src")
        rc["static"] = build_fd2.build(TEST / "static", with_map=True, gate=False)
    finally:
        build_fd2.SRC = saved
    if rc["static"] != 0:
        raise RuntimeError("static build failed")
    LIVE["rc"] = rc


def gate(build_dir: Path, records=REC_ASM, functions=None, tag="x", **kw) -> A.Result:
    return A.run_gate(build_dir / "FD2.EXE", build_dir / "fd2.map",
                      functions or LIVE["fnlist"], records, tag="test/" + tag, quiet=True, **kw)


def failing(r: A.Result) -> set:
    return {f for f, d in r.funcs.items() if d["hard"] or d["unrec"]}


def failing_one(r: A.Result, f: str) -> bool:
    d = r.funcs[f]
    return bool(d["hard"] or d["unrec"])


# ---------------------------------------------------------------- record files -------------
class RecordFiles(unittest.TestCase):
    HEAD = "func\tkind\tside\toffset\tlength\tdetail\treason\n"
    ROW = "f\tunreached\trebuild\t+42\t1\tc3\t%s\n"

    def rec(self, text: str):
        p = TEST / "rec.tsv"
        p.write_text(text, encoding="utf-8", newline="\n")
        return A.read_records(p)

    def fns(self, text: str):
        p = TEST / "fns.tsv"
        p.write_text(text, encoding="utf-8", newline="\n")
        return A.read_functions(p)

    def test_judge_files_read(self):
        fl = A.read_functions(A.FUNCTIONS)
        self.assertTrue(fl and all(k in A.FN_KINDS for k, _ in fl.values()))
        # every record of the judge is about a function the gate walks
        self.assertLessEqual({k[0] for k in A.read_records(A.RECORDS)}, set(A.asm_functions()))
        self.assertEqual(len(A.read_records(REC_ASM)), 2)
        self.assertEqual(len(A.read_records(REC_MERGE)), 2)
        self.assertEqual(A.read_noreturn(A.NORETURN), {})
        self.assertEqual(len(A.read_noreturn(NR_CRT)), 1)

    def test_record_rejections(self):
        cases = {"empty reason": self.HEAD + self.ROW % " ",
                 "header must be": "func\tkind\n" + self.ROW % "r",
                 "not in": self.HEAD + "f\tmerged\trebuild\t+42\t1\tc3\tr\n",
                 "signed lower-case hex": self.HEAD + "f\tunreached\trebuild\t42\t1\tc3\tr\n",
                 "length": self.HEAD + "f\tunreached\trebuild\t+42\t0\tc3\tr\n",
                 "duplicate record": self.HEAD + self.ROW % "a" + self.ROW % "b",
                 "columns": self.HEAD + "f\tunreached\trebuild\n",
                 "empty detail": self.HEAD + "f\tunreached\trebuild\t+42\t1\t \tr\n",
                 "no header line": "# only a comment\n"}
        for why, text in cases.items():
            with self.subTest(why), self.assertRaisesRegex(A.GateError, why):
                self.rec(text)
        self.assertEqual(len(self.rec("# c\n\n" + self.HEAD + self.ROW % "r")), 1)

    def test_noreturn_list_rejections(self):
        h = "func\treason\n"
        p = TEST / "nr.tsv"
        for why, text in {"empty reason": h + "f\t \n", "listed twice": h + "f\ta\nf\tb\n",
                          "empty function": h + "\ta\n", "header must be": "func\n",
                          "columns": h + "f\n"}.items():
            p.write_text(text, encoding="utf-8", newline="\n")
            with self.subTest(why), self.assertRaisesRegex(A.GateError, why):
                A.read_noreturn(p)

    def test_function_list_rejections(self):
        h = "func\tkind\treason\n"
        for why, text in {"empty reason": h + "f\tasm\t\n", "not in": h + "f\tc\tr\n",
                          "listed twice": h + "f\tasm\tr\nf\tnot_asm\tr\n",
                          "header must be": "func\tkind\n"}.items():
            with self.subTest(why), self.assertRaisesRegex(A.GateError, why):
                self.fns(text)


# ---------------------------------------------------------------- byte rule ---------------
class CommandLine(unittest.TestCase):
    def test_missing_input_is_not_a_failed_gate(self):
        """A missing or unreadable input cannot be judged: exit code 2, not the 1 of a failed
        gate. The cases: no EXE, an EXE that is not an LE file, no map."""
        for exe, mp in (("no_such.exe", "no_such.map"), (str(A.FUNCTIONS), "no_such.map"),
                        (str(P.LE_FILE), "no_such.map")):
            with self.subTest(exe=exe):
                p = subprocess.run([sys.executable, str(HERE / "asm_align.py"), "--exe", exe,
                                    "--map", mp, "--tag", "missing"],
                                   capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
                self.assertIn("cannot judge", p.stdout)

    def test_only_the_not_an_le_file_exception_means_cannot_judge(self):
        """An EXE that is not an LE file raises P.NotLEFile, which ends the gate with 2; another
        SystemExit (of a tool the gate uses) is not taken for one."""
        argv = ["asm_align.py", "--exe", str(A.FUNCTIONS), "--map", "no_such.map"]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
            self.assertRaises(P.NotLEFile, A.Image, A.FUNCTIONS)
            self.assertEqual(A.main(), 2)
            with mock.patch.object(A, "run_gate", side_effect=SystemExit("another end")):
                self.assertRaisesRegex(SystemExit, "another end", A.main)


class ByteRule(unittest.TestCase):
    def test_direction_swap(self):
        yes = [("89c3", "8bd8"), ("01c3", "03d8"), ("31c0", "33c0"), ("6689c3", "668bd8"),
               ("88c3", "8ad8"), ("39d1", "3bca")]
        no = [("89c3", "8bc3"),            # direction flipped, operands not swapped
              ("8903", "8b03"),            # memory operand (mod 0)
              ("6689c3", "8bd8"),          # different prefixes
              ("89c3", "89c3ff"),          # different length
              ("05c3", "07d8"),            # not the direction family (opcode & 7 > 3)
              ("8bc3", "8bd8")]            # same direction bit
        for a, b in yes:
            self.assertTrue(A.direction_swap(bytes.fromhex(a), bytes.fromhex(b)), (a, b))
        for a, b in no:
            self.assertFalse(A.direction_swap(bytes.fromhex(a), bytes.fromhex(b)), (a, b))


# ---------------------------------------------------------------- image and map -----------
class ImageAndMap(unittest.TestCase):
    def test_image_against_wgd_object_reader(self):
        """Image's page walk against tools/wgd/snapshot.le_objects (its own header reader): equal
        bytes everywhere outside the applied fixup fields."""
        for exe in (A.ORIG_LE, TEST / "prod" / "out" / "FD2.EXE"):
            img = A.Image(exe)
            covered = {s + k for s in img.fix for k in range(4)}
            for o in snapshot.le_objects(Path(exe)):
                diff = [o.base + i for i, v in enumerate(o.initial)
                        if img.img[o.base + i] != v and o.base + i not in covered]
                self.assertEqual(diff, [], "%s object %d" % (exe, o.number))
                self.assertTrue(all(b == 0 for b in img.img[o.base + len(o.initial):
                                                            o.base + o.size]))

    def test_map_absolute_symbols_skipped(self):
        mp = TEST / "prod" / "out" / "fd2.map"
        absolute = [l.split()[1] for l in mp.read_text(encoding="latin-1").splitlines()
                    if re.match(r"^0000:[0-9a-fA-F]{8}", l)]
        self.assertTrue(absolute)
        R = A.rebuild_side(TEST / "prod" / "out" / "FD2.EXE", mp)
        self.assertFalse(set(absolute) & R.syms.all_names())

    def test_window_ends_with_the_module(self):
        """The last function of a module does not own what follows the module's code segment
        (padding, the next module's code in front of its first symbol): its window ends where
        the object file's segment ends. Without the object files the window runs on to the
        next code symbol, so the gate can only report more, never less."""
        out = TEST / "prod" / "out"
        mods = {}
        for s, module in A.wlink_map.symbols((out / "fd2.map").read_text(encoding="latin-1")):
            if s.seg == 1:
                mods.setdefault(module, []).append(s.name)
        R = A.rebuild_side(out / "FD2.EXE", out / "fd2.map")
        U = A.rebuild_side(out / "FD2.EXE", out / "fd2.map", objs=TEST / "no_objs")
        self.assertEqual(R.fns, U.fns)
        cut = []
        for m, names in mods.items():
            last = max(names, key=R.fns.get)
            for n in names:
                if n != last or not A.OBJ_MODULE.match(m):
                    self.assertEqual(R.win[n], U.win[n], n)     # only a module's last function
            if not A.OBJ_MODULE.match(m):                       # a library member: not cut
                continue
            o = A.omf.parse(out / "obj" / A.OBJ_MODULE.match(m).group(1))
            si, off, name = next(p for p in o.publics if p[2] in names)
            end = R.fns[name] - off + o.segs[si].length
            self.assertEqual(o.segs[si].cls, "CODE", m)
            self.assertEqual(R.win[last], (U.win[last][0], min(U.win[last][1], end)), m)
            self.assertGreater(end, R.fns[last], m)
            if end < U.win[last][1]:
                cut.append(last)
        self.assertTrue(cut)        # the build has such functions

    def test_unknown_map_line_rejected(self):
        """A segment:offset line of a flag the gate does not know is an unreadable map, not a
        line to skip."""
        out = TEST / "prod" / "out"
        bad = TEST / "unknown_flag.map"
        bad.write_text(out.joinpath("fd2.map").read_text(encoding="latin-1")
                       + "0002:00000000x not_a_flag\n", encoding="latin-1")
        with self.assertRaisesRegex(A.GateError, "unknown symbol line"):
            A.rebuild_side(out / "FD2.EXE", bad)
        # a line of several words that is not a declaration the reader knows
        bad.write_text(out.joinpath("fd2.map").read_text(encoding="latin-1")
                       + "0002:00000000s two words[\n", encoding="latin-1")
        with self.assertRaisesRegex(A.GateError, "unknown symbol line"):
            A.rebuild_side(out / "FD2.EXE", bad)

    def test_name_at_two_addresses_rejected(self):
        """A name at two addresses (statics of one name in different modules, code or data)
        cannot be told apart, neither by the function list nor by a fixup's name: the map is
        rejected, the gate cannot judge."""
        out = TEST / "prod" / "out"
        mt = out.joinpath("fd2.map").read_text(encoding="latin-1")
        # a data static is taken from the map itself: which globals are static changes with src/
        data_static = next(m.group(1) for m in re.finditer(r"^0002:[0-9a-fA-F]{8}s +(\w+)\s*$", mt, re.M))
        for seg, name in (("0001", "main"), ("0002", data_static)):
            line = next(l for l in mt.splitlines()
                        if re.match(r"^%s:[0-9a-fA-F]{8}[ s] +%s\s*$" % (seg, name), l))
            bad = TEST / ("duplicate_%s.map" % seg)
            bad.write_text(mt + "%s:%08xs %s\n" % (seg, int(line[5:13], 16) + 1, name),
                           encoding="latin-1")
            with self.subTest(name), self.assertRaisesRegex(A.GateError,
                                                            "two addresses.*" + name):
                A.rebuild_side(out / "FD2.EXE", bad)


# ---------------------------------------------------------------- static symbols ----------
def map_symbols(mp: Path, statics: bool) -> list:
    """(segment, offset, name) of every map line flagged s (statics) or of every other symbol
    line, read with a pattern of its own. A data static the C++ compiler named is a declaration
    (`short unsigned near name`, `char unsigned const near name[]`): the name is its last word."""
    out = []
    for line in mp.read_text(encoding="latin-1").splitlines():
        m = re.match(r"^([0-9a-fA-F]{4}):([0-9a-fA-F]{8})(.)\s*(?:[^()]*\s)?(\w+)(?:\[\d*\])*\s*$", line)
        if m and (m.group(3) == "s") == statics:
            out.append((int(m.group(1), 16), int(m.group(2), 16), m.group(4)))
    return out


def cxx_statics(map_text: str) -> str:
    """The map with every static line written the way wlink writes a static symbol the C++
    compiler named: a declaration (here the one of anim/anidec.c's g_ani_cursor) in place of the
    bare name."""
    return re.sub(r"(?m)^([0-9a-fA-F]{4}:[0-9a-fA-F]{8}s) +(\w+)[ \t]*$",
                  r"\1 char unsigned near * near \2", map_text)


class StaticSymbols(unittest.TestCase):
    """Statics are named by the map (both builds link with `option statics`)."""

    def test_cxx_static_lines_name_the_same_symbols(self):
        """A static the C++ compiler named stands in the map as a declaration; the gate takes
        its identifier, so the symbol table and the verdict are those of the plain map."""
        out = TEST / "static" / "out"
        cd = TEST / "cxxstatic"
        cd.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out / "FD2.EXE", cd / "FD2.EXE")
        mt = (out / "fd2.map").read_text(encoding="latin-1")
        cx = cxx_statics(mt)
        bare = re.compile(r"(?m)^[0-9a-fA-F]{4}:[0-9a-fA-F]{8}s +\w+[ \t]*\r?$")
        self.assertTrue(bare.findall(mt))               # the build has statics named the C way
        self.assertEqual(bare.findall(cx), [])          # none is left written that way
        (cd / "fd2.map").write_text(cx, encoding="latin-1", newline="")
        st = map_symbols(out / "fd2.map", True)
        self.assertGreaterEqual(len(st), len(STATIC_NAMES))
        self.assertEqual(map_symbols(cd / "fd2.map", True), st)
        plain, cxx = A.rebuild_side(out / "FD2.EXE", out / "fd2.map"), A.rebuild_side(cd / "FD2.EXE", cd / "fd2.map")
        self.assertEqual(cxx.syms.by_addr, plain.syms.by_addr)
        self.assertEqual(cxx.fns, plain.fns)
        r = gate(cd, tag="cxxstatic", objs=out / "obj")
        self.assertTrue(r.passed, r.report[-12:])
        self.assertEqual(set(r.funcs), set(LIVE["funcs"]))

    def test_builds_list_statics(self):
        """The production and replay maps list the statics of src/ (flag s); the gate's symbol
        table names each static's address with its name."""
        for mp, exe in ((TEST / "prod" / "out" / "fd2.map", TEST / "prod" / "out" / "FD2.EXE"),
                        (TEST / "replay" / "out" / "FD2RP.MAP",
                         TEST / "replay" / "out" / build_replay.EXE_NAME)):
            st = map_symbols(mp, True)
            self.assertTrue(st, mp)
            R = A.rebuild_side(exe, mp)
            for seg, off, n in st:
                a = R.img.objs[seg - 1]["base_addr"] + off
                self.assertIn(n, R.syms.by_addr[a], (mp, n))

    def test_option_statics_adds_only_statics(self):
        """The static build's map differs from the asm build's only in STATIC_NAMES, which
        moved from the public lines to the static lines."""
        new = {n for _, _, n in map_symbols(TEST / "static" / "out" / "fd2.map", True)}
        old = {n for _, _, n in map_symbols(BUILD["asm"] / "fd2.map", True)}
        self.assertEqual(new - old, set(STATIC_NAMES))
        pub_new = {n for _, _, n in map_symbols(TEST / "static" / "out" / "fd2.map", False)}
        pub_old = {n for _, _, n in map_symbols(BUILD["asm"] / "fd2.map", False)}
        self.assertEqual(pub_old - pub_new, set(STATIC_NAMES))
        self.assertEqual(pub_new - pub_old, set())

    def test_static_fixups_walk_equal(self):
        """fd2_rle_blit_sprite's asm version reads the statics: its fixup fields name them, and
        the gate passes with the asm build's records, as on the asm build."""
        out = TEST / "static" / "out"
        ins = Insns(out)
        named = {s for x in ins(STATIC_FN) for s, _ in x.fix.values()}
        self.assertEqual(named & set(STATIC_NAMES), set(STATIC_NAMES))
        r = gate(out, tag="static")
        self.assertTrue(r.passed, r.report[-12:])
        self.assertEqual(set(r.funcs), set(LIVE["funcs"]))

    def test_without_statics_fails(self):
        """The same build with the map's static lines removed (what a map without `option
        statics` gives): those fixups become `<neighbour>+<offset>`, so fd2_rle_blit_sprite, and
        only it and the other asm versions that read the same statics, differs in its sequence,
        each time at an instruction that reads a static (the walk does not go on past a
        difference, so not every such instruction is reported)."""
        out = TEST / "static" / "out"
        cd = TEST / "nostatic"
        cd.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out / "FD2.EXE", cd / "FD2.EXE")
        mt = (out / "fd2.map").read_text(encoding="latin-1")
        (cd / "fd2.map").write_text(STATIC_LINE.sub("", mt), encoding="latin-1", newline="")
        self.assertEqual(map_symbols(cd / "fd2.map", True), [])
        r = gate(cd, tag="nostatic", objs=out / "obj")
        ins = Insns(out)
        at = {fn: {A.soff(x.addr - ins.R.fns[fn]) for x in ins(fn)
                   if {s for s, _ in x.fix.values()} & set(STATIC_NAMES)} for fn in r.funcs}
        readers = {fn for fn, v in at.items() if v}
        self.assertIn(STATIC_FN, readers)
        self.assertEqual(failing(r), readers)
        for fn in readers:
            hard = r.funcs[fn]["hard"]
            self.assertTrue(hard and all("fixup fields" in h[3] for h in hard), (fn, hard[:3]))
            self.assertLessEqual({h[1] for h in hard}, at[fn], fn)


# ---------------------------------------------------------------- original bodies ---------
def linear(side: A.Side, lo: int, hi: int) -> list:
    """The instructions decoded one after another from lo while below hi."""
    xs, a = [], lo
    while a < hi:
        xs.append(A.decode(side, a))
        a += xs[-1].len
    return xs


def with_image(side: A.Side, img: bytearray, fix=None) -> A.Side:
    """A copy of side whose image bytes are img (and fixups fix, if given)."""
    im = copy.copy(side.img)
    im.img = img
    if fix is not None:
        im.fix = fix
    s = copy.copy(side)
    s.img = im
    return s


def hull_gaps(ranges) -> list:
    """The address ranges between a body's ranges (what a single lowest..highest range adds)."""
    return [(ranges[i][1], ranges[i + 1][0]) for i in range(len(ranges) - 1)
            if ranges[i][1] < ranges[i + 1][0]]


class OriginalBodies(unittest.TestCase):
    """Every game function of the original, its body as OrigBodies.java gives it."""

    @classmethod
    def setUpClass(cls):
        cls.O = A.orig_side(A.GHIDRA)
        cls.names = sorted(n for n in cls.O.fns if A.is_game_function(n))
        cls.bodies = A.orig_bodies(A.GHIDRA, cls.O, cls.names)
        cls.odd = sorted(n for n, b in cls.bodies.items()
                         if len(b) > 1 or b[0][0] != cls.O.fns[n])

    def test_against_http_interface(self):
        """Each body's lowest / highest address and entry are what get_function_by_address says
        (the HTTP interface gives only those), for every game function."""
        self.assertTrue(self.names)
        self.assertEqual(sorted(self.bodies), self.names)
        for i, n in enumerate(self.names, 1):
            txt = A.http(A.GHIDRA, "get_function_by_address", address="0x%x" % self.O.fns[n])
            m = re.search(r"^Entry: ([0-9a-f]+)\s*$.*^Body: ([0-9a-f]+) - ([0-9a-f]+)", txt,
                          re.M | re.S | re.I)
            self.assertTrue(m, (n, txt[:200]))
            b = self.bodies[n]
            self.assertEqual((int(m.group(1), 16), int(m.group(2), 16), int(m.group(3), 16) + 1),
                             (self.O.fns[n], b[0][0], b[-1][1]), n)
            self.assertTrue(all(lo < hi for lo, hi in b) and
                            all(b[k][1] <= b[k + 1][0] for k in range(len(b) - 1)), n)
        print("\n  bodies checked %d/%d" % (i, len(self.names)))

    def test_call_to_noreturn_at_body_end(self):
        """With the test no-return list (testdata/noreturn_crt.tsv), each original function whose
        single-range body ends with a CALL of a listed function, the byte after the CALL (outside
        the body) changed on the other side: walked against itself, nothing differs; without the
        list, the walk goes on past the CALL and differs at that byte."""
        nr = A.read_noreturn(NR_CRT)
        self.assertTrue(nr)
        names = sorted(n for n in self.O.fns if not A.AUTO_NAME.match(n))
        bodies = A.orig_bodies(A.GHIDRA, self.O, names)
        cases = []
        for n in names:
            b = bodies[n]
            if not isinstance(b, list) or len(b) != 1:
                continue
            xs = linear(self.O, *b[0])
            x = xs[-1]
            if (x.addr + x.len == b[0][1] and x.ins is not None
                    and x.ins.id == A.cx.X86_INS_CALL and self.O.syms.name(x.target) in nr):
                cases.append((n, b, b[0][1]))
        self.assertTrue(cases)
        for i, (n, b, hi) in enumerate(cases, 1):
            e = self.O.fns[n]
            # LE fixups here are all 32-bit offsets (fixup_record_fields asserts the type)
            self.assertFalse(any(s <= hi < s + 4 for s in self.O.img.fix), n)
            img = bytearray(self.O.img.img)
            img[hi] ^= 0xFF
            R = with_image(self.O, img)
            O, Rd = dict(side=self.O, entry=e, ranges=b), dict(side=R, entry=e, ranges=b)
            hard, found, st = A.walk(n, O, Rd, nr)
            self.assertEqual((hard, found, st["noreturn"]), ([], {}, 1), n)
            hard, _, _ = A.walk(n, O, Rd)
            self.assertIn(A.soff(hi - e), [h[0] for h in hard], n)
            print("\n  no-return call at body end %d/%d %s" % (i, len(cases), n), end="")

    def test_unknown_name(self):
        r = A.orig_bodies(A.GHIDRA, self.O, ["fd2_no_such_function", self.names[0]])
        self.assertIsInstance(r["fd2_no_such_function"], str)
        self.assertEqual(r[self.names[0]], self.bodies[self.names[0]])

    def test_odd_bodies_exist(self):
        """The original has bodies of several ranges and bodies whose entry is not their lowest
        address (the cases this class is about)."""
        self.assertTrue(any(len(self.bodies[n]) > 1 for n in self.odd))
        self.assertTrue(any(self.bodies[n][0][0] < self.O.fns[n] for n in self.odd))

    def walk_self(self, n, ranges, image=None):
        R = self.O
        if image is not None:
            R = copy.copy(self.O)
            R.img = image
        return A.walk(n, dict(side=self.O, entry=self.O.fns[n], ranges=self.bodies[n]),
                      dict(side=R, entry=self.O.fns[n], ranges=ranges))

    def test_self_walk(self):
        """Each odd body walked against itself: every byte of every range is reached, nothing
        differs. With one range from the lowest to the highest address instead (on the rebuild
        side), exactly the gap bytes are reported unreached, offset from the entry."""
        for i, n in enumerate(self.odd, 1):
            b, e = self.bodies[n], self.O.fns[n]
            hard, found, st = self.walk_self(n, b)
            self.assertEqual((hard, found), ([], {}), n)
            self.assertGreater(st["pairs"], 0, n)
            hard, found, _ = self.walk_self(n, [(b[0][0], b[-1][1])])
            self.assertEqual(hard, [], n)
            self.assertEqual(sorted(found), sorted(
                (n, "unreached", "rebuild", A.soff(lo - e), str(hi - lo),
                 bytes(self.O.img.img[lo:hi]).hex()) for lo, hi in hull_gaps(b)), n)
            print("\n  self walk %d/%d %s ranges=%s" % (i, len(self.odd), n,
                                                       ["%x-%x" % r for r in b]), end="")

    def test_gate_on_odd_bodies(self):
        """The whole gate on the production build with each odd body's function listed as asm
        (their C versions: roll call COMPILED-C, sequences differ) next to the judge's asm rows:
        each is walked, and every unreached byte reported on the original side lies in that
        function's body ranges."""
        fl = write_functions(TEST / "functions_odd.tsv",
                             [(n, "asm", "test: original body of several ranges / entry not "
                                         "lowest") for n in self.odd])
        judge = set(A.asm_functions())
        r = gate(TEST / "prod" / "out", A.RECORDS, fl, tag="odd_bodies")
        self.assertEqual(set(r.funcs), set(self.odd) | judge)
        self.assertEqual({f for f in judge if failing_one(r, f)}, set())
        for n in self.odd:
            d, e = r.funcs[n], self.O.fns[n]
            self.assertTrue(d["stats"] is not None, (n, d["hard"][:1]))
            for k in d["unrec"]:
                if k[1] == "unreached" and k[2] == "orig":
                    lo = e + int(k[3], 16)
                    self.assertTrue(any(a <= lo and lo + int(k[4]) <= b
                                        for a, b in self.bodies[n]), (n, k))

    def test_changed_byte_below_entry(self):
        """A body whose entry is not its lowest address, its lowest byte changed on the rebuild
        side: a sequence difference at that byte's (negative) offset from the entry."""
        cases = [n for n in self.odd if self.bodies[n][0][0] < self.O.fns[n]]
        for n in cases:
            lo, e = self.bodies[n][0][0], self.O.fns[n]
            self.assertFalse(any(s <= lo < s + 4 for s in self.O.img.fix), n)  # an opcode byte
            img = copy.copy(self.O.img)
            img.img = bytearray(self.O.img.img)
            img.img[lo] ^= 0x01
            hard, _, _ = self.walk_self(n, self.bodies[n], img)
            self.assertIn(A.soff(lo - e), [h[0] for h in hard], n)
            self.assertTrue(A.soff(lo - e).startswith("-"))


# ---------------------------------------------------------------- control flow ------------
FAKE_BASE, FAKE_END = 0x1000, 0x9000


def fake_side(code: dict, fns: dict) -> A.Side:
    """A side made by hand: one LE object FAKE_BASE..FAKE_END, zero bytes except code
    {address: hex}, no fixups, symbols = the function names fns {name: entry}."""
    img = A.Image.__new__(A.Image)
    img.objs = [dict(idx=1, base_addr=FAKE_BASE, virt_size=FAKE_END - FAKE_BASE)]
    img.img = bytearray(FAKE_END)
    img.fix = {}
    for a, h in code.items():
        b = bytes.fromhex(h)
        img.img[a:a + len(b)] = b
    return A.Side(img, A.Symbols(img, [(a, n) for n, a in fns.items()]), fns)


def walk_fake(fn, O, oranges, R, rranges, noreturn=()):
    return A.walk(fn, dict(side=O, entry=O.fns[fn], ranges=oranges),
                  dict(side=R, entry=R.fns[fn], ranges=rranges), noreturn)


class PathEnds(unittest.TestCase):
    """Instructions after which execution does not go on to the next byte end the path: the
    bytes after them are not compared (on hand-made sides whose following bytes differ)."""

    def test_end_instructions(self):
        for h in ("cc", "f4", "0f0b", "ea785634120800"):          # INT3, HLT, UD2, far JMP
            n = len(h) // 2
            O = fake_side({0x1000: h + "90"}, {"f": 0x1000})
            R = fake_side({0x5000: h + "c3"}, {"f": 0x5000})
            hard, found, _ = walk_fake("f", O, [(0x1000, 0x1000 + n)], R, [(0x5000, 0x5000 + n)])
            self.assertEqual((hard, found), ([], {}), h)

    def test_int_n_goes_on(self):
        """INT n (CD) returns to the next instruction (here CD 03, the two-byte INT 3): the next
        bytes are compared."""
        O = fake_side({0x1000: "cd0390"}, {"f": 0x1000})
        R = fake_side({0x5000: "cd03c3"}, {"f": 0x5000})
        hard, _, _ = walk_fake("f", O, [(0x1000, 0x1002)], R, [(0x5000, 0x5002)])
        self.assertEqual([h[:2] for h in hard], [("+2", "+2")])

    def test_call_to_noreturn_function(self):
        """A CALL of a function in the no-return list ends the path on both sides (the targets
        are the same named function); a CALL of any other function goes on."""
        O = fake_side({0x1000: "e8fb0f000090", 0x2000: "c3"}, {"f": 0x1000, "x": 0x2000})
        R = fake_side({0x5000: "e8fb0f0000c3", 0x6000: "c3"}, {"f": 0x5000, "x": 0x6000})
        for noreturn, ehard in (({"x": "r"}, []), ({"y": "r"}, [("+5", "+5")])):
            hard, found, st = walk_fake("f", O, [(0x1000, 0x1005)], R, [(0x5000, 0x5005)],
                                        noreturn)
            self.assertEqual(([h[:2] for h in hard], found), (ehard, {}), noreturn)
            self.assertEqual(st["calls"], 1)


class BranchesToEntries(unittest.TestCase):
    """A branch back into the walked function's own range is decided by the pairing even when
    its target is a function entry on one side; a branch leaving the function on both sides to a
    function entry (a tail call) must reach the same named function."""

    def test_back_to_own_entry_paired_elsewhere(self):
        """The original loops back to its entry; the rebuild's entry is a tail-merge JMP to the
        loop, so the loop branch there goes to an address that is not an entry."""
        O = fake_side({0x1000: "4975fdc3"}, {"f": 0x1000})                  # DEC ECX; JNZ f; RET
        R = fake_side({0x5000: "e9000000004975fdc3"}, {"f": 0x5000})        # JMP f+5; the loop
        hard, found, _ = walk_fake("f", O, [(0x1000, 0x1004)], R, [(0x5000, 0x5009)])
        self.assertEqual(hard, [])
        self.assertEqual(sorted(found), [("f", "tailmerge", "rebuild", "+0", "5", "f+5")])

    def test_back_to_entry_reached_by_fall_through(self):
        """The original's a falls through into b's entry and b loops back to it; the rebuild's a
        holds that loop itself."""
        O = fake_side({0x1000: "90", 0x1001: "4975fdc3"}, {"a": 0x1000, "b": 0x1001})
        R = fake_side({0x5000: "904975fdc3", 0x6000: "4975fdc3"}, {"a": 0x5000, "b": 0x6000})
        hard, found, _ = walk_fake("a", O, [(0x1000, 0x1001)], R, [(0x5000, 0x5005)])
        self.assertEqual((hard, found), ([], {}))

    def test_tail_call(self):
        """Both sides JMP out of the function to an entry: the same name passes, another name
        fails at the JMP even though the code there is the same. A tail call on one side to code
        the other side holds in its own range is decided by the pairing."""
        O = fake_side({0x1000: "e9fb0f0000", 0x2000: "c3"}, {"f": 0x1000, "x": 0x2000})
        for name, ehard in (("x", []), ("y", [("+0", "+0")])):
            R = fake_side({0x5000: "e9fb0f0000", 0x6000: "c3", 0x7000: "c3"},
                          {"f": 0x5000, name: 0x6000, ("y" if name == "x" else "x"): 0x7000})
            hard, found, _ = walk_fake("f", O, [(0x1000, 0x1005)], R, [(0x5000, 0x5005)])
            self.assertEqual(([h[:2] for h in hard], found), (ehard, {}), name)
            if hard:
                self.assertEqual(hard[0][3], "jmp target x vs y")
        R = fake_side({0x5000: "e900000000c3", 0x7000: "c3"}, {"f": 0x5000, "x": 0x7000})
        hard, found, _ = walk_fake("f", O, [(0x1000, 0x1005)], R, [(0x5000, 0x5006)])
        self.assertEqual((hard, found), ([], {}))


FADE = "fd2_play_palette_fade_to_black"


def inline_loop_tail(O: A.Side, fn: str, body):
    """A rebuild side made from the original for fn, whose single-range body ends with a JMP out
    of the body to a loop test (CMP; Jcc back to the loop body that falls into the test; the rest
    up to a RET): the rebuild holds that code in its own range instead, the test and the rest in
    place of the JMP, then the loop body, then a JMP back to the test. Returns (rebuild side,
    its range, the original's JMP, the rebuild's JMP back)."""
    (lo, hi), = body
    j = linear(O, lo, hi)[-1]
    assert A.is_ujmp(j) and not lo <= j.target < hi, (fn, j.text)
    t, test = j.target, []
    while True:
        test.append(A.decode(O, t + sum(x.len for x in test)))
        if test[-1].bytes[0] in A.RET_OPS:
            break
    cmp_, jcc = test[0], test[1]
    assert cmp_.ins.mnemonic == "cmp" and jcc.rel is not None and jcc.len == 2, fn
    loop = jcc.target
    assert loop < t
    body_xs = linear(O, loop, t)
    assert body_xs[-1].addr + body_xs[-1].len == t, fn
    new = j.addr + sum(x.len for x in test)              # where the loop body goes
    end = new + (t - loop) + 5
    # no fixup field (all 32-bit offsets here) in the moved code or where it is written
    assert not any(loop - 3 <= s < t or j.addr - 3 <= s < end for s in O.img.fix), fn
    out = bytearray()
    for x in test:
        b = bytearray(x.bytes)
        if x is jcc:
            b[1] = (new - (j.addr + len(out) + 2)) & 0xFF
        out += b
    for x in body_xs:
        b = bytearray(x.bytes)
        if x.rel is not None and not loop <= x.target < t:
            k, z = x.rel[1]
            assert z == 4, (fn, x.text)
            b[k:k + 4] = struct.pack("<i", x.target - (j.addr + len(out) + x.len))
        out += b
    back = j.addr + len(out)
    out += b"\xe9" + struct.pack("<i", j.addr - (back + 5))
    assert j.addr + len(out) == end
    img = bytearray(O.img.img)
    img[j.addr:end] = out
    return with_image(O, img), (lo, end), j, back


class OriginalSideTailMerge(unittest.TestCase):
    """A JMP on the original's side where the rebuild has the code in place: recorded as a tail
    merge on side orig, the walk goes on at the JMP target."""

    def test_merge_build_as_original(self):
        """The --merge-rle build as the original side and the asm build as the rebuild side: the
        compiler's real tail merge is now on side orig. Each function's layout differences are
        exactly the merge build's records moved to side orig plus the asm build's records."""
        rm, ra = A.read_records(REC_MERGE), A.read_records(REC_ASM)
        M = A.rebuild_side(BUILD["merge"] / "FD2.EXE", BUILD["merge"] / "fd2.map")
        R = A.rebuild_side(BUILD["asm"] / "FD2.EXE", BUILD["asm"] / "fd2.map")
        self.assertTrue(any(k[1] == "tailmerge" for k in rm))
        for i, fn in enumerate(sorted(LIVE["funcs"]), 1):
            hard, found, _ = A.walk(fn, dict(side=M, entry=M.fns[fn], ranges=[M.win[fn]]),
                                    dict(side=R, entry=R.fns[fn], ranges=[R.win[fn]]))
            self.assertEqual(hard, [], fn)
            self.assertEqual(sorted(found), sorted(
                {k[:2] + ("orig",) + k[3:] for k in rm if k[0] == fn}
                | {k for k in ra if k[0] == fn}), fn)
            print("\n  merge build as original %d/%d %s" % (i, len(LIVE["funcs"]), fn), end="")

    def test_original_jmp_to_loop_test(self):
        """The original's fd2_play_palette_fade_to_black ends with a JMP out of its body to its
        loop's test; a rebuild made from the original holds the loop in its own range (test in
        place of the JMP, loop body after it, a JMP back to the test). One tail merge on each
        side, nothing else; a changed byte in the moved loop body is a sequence difference."""
        O = A.orig_side(A.GHIDRA)
        body = A.orig_bodies(A.GHIDRA, O, [FADE])[FADE]
        R, rng, j, back = inline_loop_tail(O, FADE, body)
        e = O.fns[FADE]
        hard, found, st = A.walk(FADE, dict(side=O, entry=e, ranges=body),
                                 dict(side=R, entry=e, ranges=[rng]))
        self.assertEqual(hard, [])
        self.assertEqual(sorted(found), sorted([
            (FADE, "tailmerge", "orig", A.soff(j.addr - e), str(j.len), O.syms.name(j.target)),
            (FADE, "tailmerge", "rebuild", A.soff(back - e), "5", R.syms.name(j.addr))]))
        self.assertEqual(st["merges"], 2)
        R.img.img[back - 1] ^= 0x01                      # the moved loop body's last byte
        hard, _, _ = A.walk(FADE, dict(side=O, entry=e, ranges=body),
                            dict(side=R, entry=e, ranges=[rng]))
        self.assertTrue(hard)


# ---------------------------------------------------------------- roll call ---------------
class RollCall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = A.rebuild_side(TEST / "prod" / "out" / "FD2.EXE", TEST / "prod" / "out" / "fd2.map")

    def problems(self, **kw) -> dict:
        return {f: w.split(":")[0] for f, w in
                A.rollcall(self.R, A.read_functions(write_functions(TEST / "rc.tsv", **kw)))}

    def test_judge_list_clean(self):
        self.assertEqual(self.problems(), {})

    def test_merged_prologues_are_probes(self):
        """A C function whose prologue the compiler merged (PUSH imm; JMP <other>+5) is probed:
        the JMP lands on the CALL __CHK."""
        chk = self.R.fns[A.CHK]
        merged = []
        for fn, a in self.R.fns.items():
            x = A.decode(self.R, a)
            y = A.decode(self.R, a + x.len)
            if A.is_game_function(fn) and x.bytes[0] in (0x6A, 0x68) and A.is_ujmp(y):
                merged.append(fn)
                z = A.decode(self.R, y.target)
                self.assertEqual((z.ins.mnemonic, z.target), ("call", chk), fn)
                self.assertTrue(A.stack_probed(self.R, a, chk), fn)
        self.assertTrue(merged)

    def test_unlisted_missing_compiled_stale(self):
        rows = list(A.read_functions(A.FUNCTIONS))
        self.assertTrue(rows)
        self.assertEqual(self.problems(drop=rows), {f: "UNLISTED" for f in rows})
        self.assertEqual(self.problems(extra_rows=[("main", "asm", "t")]), {"main": "COMPILED-C"})
        self.assertEqual(self.problems(extra_rows=[("main", "not_asm", "t")]), {"main": "STALE"})
        self.assertEqual(self.problems(extra_rows=[("fd2_no_such", "asm", "t")]),
                         {"fd2_no_such": "MISSING"})

    def test_noreturn_missing(self):
        """A no-return list naming a function the map does not have is a roll-call problem."""
        p = TEST / "nr_missing.tsv"
        p.write_text("func\treason\nfd2_no_such\tt\n", encoding="utf-8", newline="\n")
        r = gate(TEST / "prod" / "out", A.RECORDS, A.FUNCTIONS, "nr_missing", noreturn=p)
        self.assertFalse(r.passed)
        self.assertEqual({f: w.split(":")[0] for f, w in r.rollcall},
                         {"fd2_no_such": "NORETURN-MISSING"})

    def test_noreturn_list_reaches_the_walk(self):
        """The gate passes the no-return list to the walk: a C game function (so COMPILED-C,
        walked anyway) whose PUSH imm is the same on both sides, then CALL __CHK on both. With
        __CHK in the list the walk ends there (2 pairs, 1 no-return call); without it, it goes
        on."""
        O, R = A.orig_side(A.GHIDRA), self.R
        chk = R.fns[A.CHK]
        f = next(f for f, a in sorted(R.fns.items())
                 if A.is_game_function(f) and f in O.fns and A.stack_probed(R, a, chk)
                 and R.img.img[a:a + 5] == O.img.img[O.fns[f]:O.fns[f] + 5]
                 and O.syms.name(A.decode(O, O.fns[f] + 5).target or 0) == A.CHK
                 and A.decode(R, a + 5).target == chk)
        fl = write_functions(TEST / "functions_one.tsv", [(f, "asm", "test: walk a C function")])
        p = TEST / "nr_chk.tsv"
        p.write_text("func\treason\n%s\ttest\n" % A.CHK, encoding="utf-8", newline="\n")
        out = TEST / "prod" / "out"
        st = gate(out, A.RECORDS, fl, "nr_none").funcs[f]["stats"]
        self.assertEqual(st["noreturn"], 0)
        self.assertGreater(st["pairs"], 2)
        r = gate(out, A.RECORDS, fl, "nr_chk", noreturn=p)
        self.assertEqual([g for g, _ in r.rollcall], [f])                 # COMPILED-C only
        self.assertEqual((r.funcs[f]["stats"]["pairs"], r.funcs[f]["stats"]["noreturn"]),
                         (2, 1))

    def test_no_walk_needs_no_ghidra(self):
        """The production build with its asm versions listed as not_asm: nothing to walk, so the
        gate passes without Ghidra; with them walked it needs Ghidra."""
        asm = A.asm_functions()
        fl = write_functions(TEST / "functions_no_walk.tsv", [(f, "not_asm", "test") for f in asm],
                             drop=asm)
        # no function is walked, so no layout difference is found: a record would be stale
        none = TEST / "records_none.tsv"
        none.write_text("\t".join(A.REC_HEAD) + "\n", encoding="utf-8", newline="\n")
        r = gate(TEST / "prod" / "out", none, fl, "noghidra",
                 ghidra="http://127.0.0.1:9")
        self.assertTrue(r.passed)
        self.assertEqual(r.funcs, {})
        with self.assertRaisesRegex(A.GateError, "Ghidra"):
            gate(BUILD["asm"], tag="noghidra2", ghidra="http://127.0.0.1:9")


# ---------------------------------------------------------------- exception-file cases -----
def shift(k: tuple, by: int) -> tuple:
    return k[:3] + (A.soff(int(k[3], 16) + by),) + k[4:]


class ExceptionFileCases(unittest.TestCase):
    def write(self, name: str, rows) -> Path:
        p = TEST / ("records_%s.tsv" % name)
        p.write_text("\t".join(A.REC_HEAD) + "\n" + "".join("\t".join(list(k) + [w]) + "\n"
                                                             for k, w in rows),
                     encoding="utf-8", newline="\n")
        return p

    def check(self, name, build, records, efail, eunrec, estale):
        r = gate(BUILD[build], records, tag=name)
        unrec = {k for d in r.funcs.values() for k in d["unrec"]}
        self.assertEqual(r.rollcall, [], name)
        self.assertEqual(failing(r), efail, name)
        self.assertEqual(unrec, eunrec, name)
        self.assertEqual(set(r.stale), estale, name)
        self.assertEqual(sum(len(d["hard"]) for d in r.funcs.values()), 0, name)
        self.assertEqual(r.passed, not efail and not estale, name)
        self.assertEqual(set(r.funcs), set(LIVE["funcs"]), name)

    def test_asm_build(self):
        ra = A.read_records(REC_ASM)
        ka = sorted(ra)
        empty = self.write("empty", [])
        self.check("asm_norec", "asm", empty, {k[0] for k in ka}, set(ka), set())
        self.check("asm_rec", "asm", REC_ASM, set(), set(), set())
        for i, k in enumerate(ka):
            p = self.write("asm_off%d" % i, [(shift(kk, 1) if kk == k else kk, ra[kk])
                                             for kk in ka])
            self.check("asm_off+1_%d" % i, "asm", p, {k[0]}, {k}, {shift(k, 1)})
        bogus = ("fd2_tile_blit_24x24_passthrough", "unreached", "rebuild", "+3c", "1", "c3")
        p = self.write("asm_stale", [(kk, ra[kk]) for kk in ka] + [(bogus, "no such byte")])
        self.check("asm_stale", "asm", p, set(), set(), {bogus})

    def test_merge_build(self):
        ra, rm = A.read_records(REC_ASM), A.read_records(REC_MERGE)
        km = sorted(rm)
        mk = [k for k in km if k[1] == "tailmerge"]
        self.assertEqual(len(mk), 1)
        self.check("merge_norec", "merge", self.write("empty", []), {k[0] for k in km}, set(km),
                   set())
        self.check("merge_rec", "merge", REC_MERGE, set(), set(), set())
        self.check("merge_asmrec", "merge", REC_ASM, {k[0] for k in mk}, set(mk),
                   set(ra) - set(rm))
        p = self.write("merge_off", [(shift(kk, 1) if kk == mk[0] else kk, rm[kk]) for kk in km])
        self.check("merge_off+1", "merge", p, {mk[0][0]}, {mk[0]}, {shift(mk[0], 1)})

    def test_c_build(self):
        """The portable-C build: every listed function compiles with a stack probe (roll call)
        and differs in its sequence."""
        r = gate(BUILD["c"], REC_ASM, tag="c_build")
        self.assertFalse(r.passed)
        self.assertEqual({f: w.split(":")[0] for f, w in r.rollcall},
                         {f: "COMPILED-C" for f in LIVE["funcs"]})
        self.assertEqual({f for f, d in r.funcs.items() if d["hard"]}, set(LIVE["funcs"]))


# ---------------------------------------------------------------- injected errors ---------
def file_offset(blob: bytes, va: int) -> int:
    """File offset of image address va (inverse of the LE page map)."""
    hdr = P.parse_le_header(blob)
    pm = hdr["new_hdr_off"] + hdr["object_pagemap_off"]
    ps = hdr["page_size"]
    for o in P.parse_object_table(blob, hdr):
        if o["base_addr"] <= va < o["base_addr"] + o["virt_size"]:
            k = (va - o["base_addr"]) // ps
            if k >= o["pg_count"]:
                raise ValueError("va %x in zero-fill tail" % va)
            e = blob[pm + (o["pg_first"] - 1 + k) * 4:pm + (o["pg_first"] - 1 + k) * 4 + 4]
            pno = (e[0] << 16) | (e[1] << 8) | e[2]
            return hdr["data_pages_off"] + (pno - 1) * ps + (va - o["base_addr"] - k * ps)
    raise ValueError("va %x outside objects" % va)


def fixup_record_fields(blob: bytes) -> dict:
    """Own walk of the fixup record table: source -> [(file offset of the target offset field,
    its size, target object, file offset of the source offset)]."""
    hdr = P.parse_le_header(blob)
    objs = P.parse_object_table(blob, hdr)
    le = hdr["new_hdr_off"]
    fpt, frt = le + hdr["fixup_page_table_off"], le + hdr["fixup_record_table_off"]
    out = {}
    for pg in range(1, hdr["num_pages"] + 1):
        s, e = struct.unpack_from("<II", blob, fpt + (pg - 1) * 4)
        o = P.find_owning_object(objs, pg) if s != e else None
        p = frt + s
        while p < frt + e:
            st, fl = blob[p], blob[p + 1]
            q = p + 2
            srcpos = q
            srcoff = struct.unpack_from("<h", blob, q)[0]
            q += 2
            if fl & 0x40:
                obj = struct.unpack_from("<H", blob, q)[0]
                q += 2
            else:
                obj = blob[q]
                q += 1
            z = 4 if fl & 0x10 else 2
            src = o["base_addr"] + (pg - o["pg_first"]) * hdr["page_size"] + srcoff
            out.setdefault(src, []).append((q, z, obj, srcpos))
            q += z
            if fl & 0x04:
                q += 4 if fl & 0x20 else 2
            assert (st & 0x0F) == 7 and (fl & 3) == 0
            p = q
    return out


class Insns:
    """Linear decode of rebuild functions of one build (instruction .off = from the entry)."""

    def __init__(self, out: Path):
        self.R = A.rebuild_side(out / "FD2.EXE", out / "fd2.map")

    def __call__(self, fn: str) -> list:
        lo, hi = self.R.win[fn]
        xs, a = [], lo
        while a < hi:
            x = A.decode(self.R, a)
            x.off = a - lo
            xs.append(x)
            a += x.len
        return xs


class InjectedErrors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blob = (BUILD["asm"] / "FD2.EXE").read_bytes()
        cls.ins = Insns(BUILD["asm"])
        R = cls.ins.R
        recs = fixup_record_fields(cls.blob)
        own = {s: R.img.objs[r[0][2] - 1]["base_addr"]
               + int.from_bytes(cls.blob[r[0][0]:r[0][0] + r[0][1]], "little")
               for s, r in recs.items()}
        assert own == R.img.fix, "own fixup walk disagrees with parse_le_fixup"
        cls.recs = recs

    def run_case(self, name, patches=(), fixpatch=None, mapshift=None, records=REC_ASM,
                 base=None, records_text=None, objs=None):
        base = base or BUILD["asm"]
        blob0 = (base / "FD2.EXE").read_bytes()
        cd = TEST / "inject" / name
        cd.mkdir(parents=True, exist_ok=True)
        blob = bytearray(blob0)
        for va, by in patches:
            for i, v in enumerate(by):                 # byte-wise: a patch may cross pages
                blob[file_offset(blob0, va + i)] = v
        if fixpatch:
            pos, by = fixpatch
            blob[pos:pos + len(by)] = by
        (cd / "FD2.EXE").write_bytes(blob)
        mt = (base / "fd2.map").read_text(encoding="latin-1")
        if mapshift:
            old, new = mapshift
            o1 = self.ins.R.img.objs[0]["base_addr"]
            pat = re.compile(r"^0001:%08x" % (old - o1), re.M | re.I)
            self.assertEqual(len(pat.findall(mt)), 1)
            mt = pat.sub("0001:%08x" % (new - o1), mt)
        (cd / "fd2.map").write_text(mt, encoding="latin-1", newline="")
        if records_text is not None:
            records = cd / "records.tsv"
            records.write_text(records_text, encoding="utf-8", newline="\n")
        return gate(cd, records, tag="inject/" + name, objs=objs or base / "obj")

    def expect(self, r: A.Result, fx: dict, rollcall=()):
        """Failing functions exactly fx's keys, each with every check of fx[fn]; stale records
        only of those functions; roll-call problems exactly `rollcall`."""
        self.assertEqual(failing(r), set(fx))
        self.assertEqual(sorted(f for f, _ in r.rollcall), sorted(rollcall))
        self.assertTrue(all(k[0] in fx for k in r.stale), r.stale)
        self.assertEqual(r.passed, not fx and not rollcall)
        for f, checks in fx.items():
            d = r.funcs[f]
            for ck in checks:
                if ck[0] == "hard":
                    hit = [h for h in d["hard"] if ck[1] in (h[1], h[2])]
                elif ck[0] == "unrec":
                    hit = [k for k in d["unrec"] if k[3] == ck[1]]
                else:
                    hit = [k for k in d["rec"] if k[1] == ck[1] and k[3] == ck[2]]
                self.assertTrue(hit, (f, ck, d["hard"][:2], d["unrec"]))

    def first(self, fn, pred):
        return next(x for x in self.ins(fn) if pred(x))

    def test_control(self):
        self.expect(self.run_case("control"), {})

    def test_tailmerge(self):
        xr, xp = self.ins(RD), self.ins(PL)
        k = next(x for x in xr if x.bytes == b"\xac")          # first LODSB
        kp = next(x for x in xp if x.bytes == b"\xac")
        rel = kp.addr - (k.addr + 5)
        r = self.run_case("tailmerge", [(k.addr, b"\xe9" + struct.pack("<i", rel))])
        self.expect(r, {RD: [("unrec", "+%x" % k.off)]})

    def test_rel8(self):
        tp = "fd2_tile_blit_24x24_passthrough"
        x = self.first(tp, lambda x: x.rel is not None and x.len == 2 and 0x70 <= x.bytes[0] <= 0x7F)
        r = self.run_case("rel8", [(x.addr + 1, bytes([(x.bytes[1] + 1) & 0xFF]))])
        self.expect(r, {tp: [("hard", "+%x" % x.off)]})

    def test_truncate(self):
        """A silently dropped aux burst: 6 instructions disappear, the rest moves up, the freed
        end of the window becomes INT3 so the next symbol stays."""
        tp = "fd2_tile_blit_24x24_passthrough"
        xs = self.ins(tp)
        t, n = xs[20], sum(y.len for y in xs[20:26])
        lo, hi = self.ins.R.win[tp]
        body = bytes(self.ins.R.img.img[lo:hi])
        moved = body[:t.off] + body[t.off + n:] + b"\xcc" * n
        self.expect(self.run_case("truncate", [(lo, moved)]), {tp: [("hard", "+%x" % t.off)]})

    def test_wrong_symbol_and_moved_fixup(self):
        rf = "fd2_ani_decoder_chunk_pixels_fill_byte"
        R = self.ins.R
        fx = [y for y in self.ins(rf) if y.fix]
        x = fx[0]
        k4 = next(iter(x.fix.values()))[1]
        tgt = R.img.fix[x.addr + k4]
        nxt = next(a for a in R.syms.sorted if a > tgt and R.img.obj_of(a) is R.img.obj_of(tgt))
        self.assertEqual(len(self.recs[x.addr + k4]), 1)
        pos, z, obj, _ = self.recs[x.addr + k4][0]
        newoff = nxt - R.img.objs[obj - 1]["base_addr"]
        r = self.run_case("wrongsym", fixpatch=(pos, newoff.to_bytes(z, "little")))
        self.expect(r, {rf: [("hard", "+%x" % x.off)]})
        self.assertIn("fixup fields", r.funcs[rf]["hard"][0][3])
        # the second fixup record moved one byte later: the fixup lands inside the field
        x2 = fx[1]
        k2 = next(iter(x2.fix.values()))[1]
        srcpos = self.recs[x2.addr + k2][0][3]
        so = struct.unpack_from("<h", self.blob, srcpos)[0]
        r = self.run_case("fixup_moved", fixpatch=(srcpos, struct.pack("<h", so + 1)))
        self.expect(r, {rf: [("hard", "+%x" % x2.off)]})
        self.assertIn("FIXUP-MISALIGNED", r.funcs[rf]["hard"][0][3])

    def test_extra_tail(self):
        """The map moves the next symbol by the length of its first instruction, so the window of
        fd2_save_compute_checksum takes it in. The moved function's entry now starts one
        instruction late: an asm version that is walked fails from its entry; any other game
        function starts after its PUSH imm, so the roll call sees one without a stack probe.
        That is the gate without the build's object files. With them the moved symbol no longer
        agrees with its module's object file on where the code segment is: the map cannot be
        judged."""
        sc = "fd2_save_compute_checksum"
        R = self.ins.R
        lo, hi = R.win[sc]
        nx = A.decode(R, hi)
        nxt = next(f for f, a in R.fns.items() if a == hi)
        with self.assertRaisesRegex(A.GateError, "end of the code segment"):
            self.run_case("extra_tail", mapshift=(hi, hi + nx.len))
        r = self.run_case("extra_tail", mapshift=(hi, hi + nx.len), objs=TEST / "no_objs")
        walked = nxt in LIVE["funcs"]
        fx = {sc: [("unrec", "+%x" % (hi - lo))]}
        if walked:
            fx[nxt] = []
        # without the object files the last function of a module also owns what follows the module
        U = A.rebuild_side(BUILD["asm"] / "FD2.EXE", BUILD["asm"] / "fd2.map", objs=TEST / "no_objs")
        for f in LIVE["funcs"]:
            if U.win[f][1] > R.win[f][1]:
                fx.setdefault(f, []).append(("unrec", "+%x" % (R.win[f][1] - R.win[f][0])))
        self.expect(r, fx, rollcall=[nxt] if A.is_game_function(nxt) and not walked else [])

    def test_regreg_swap(self):
        """Every reg,reg instruction of the direction family re-encoded the other way: still the
        same; flipping only the direction bit (operands not swapped) is a different operation."""
        pts, wrong = [], None
        for f in LIVE["funcs"]:
            for x in self.ins(f):
                b = x.bytes
                i = A.strip_prefix(b)
                if len(b) == i + 2 and b[i] in A.DIR_FAMILY and (b[i] & 7) <= 3 and b[i + 1] >> 6 == 3:
                    m = b[i + 1]
                    pts.append((x.addr, b[:i] + bytes([b[i] ^ 2, 0xC0 | ((m & 7) << 3) | ((m >> 3) & 7)])))
                    if wrong is None and f == "fd2_tile_blit_24x24_remap" and (m & 7) != ((m >> 3) & 7):
                        wrong = (f, x, b[:i] + bytes([b[i] ^ 2, m]))
        self.assertGreater(len(pts), 100)
        self.expect(self.run_case("regreg_swap", pts), {})
        f, x, by = wrong
        self.expect(self.run_case("regreg_wrong", [(x.addr, by)]), {f: [("hard", "+%x" % x.off)]})

    def test_prefix_order(self):
        """F3 66 -> 66 F3 on a REP word-string instruction: capstone prints the same text, the
        bytes differ."""
        f, x = next((f, x) for f in LIVE["funcs"] for x in self.ins(f)
                    if x.bytes[:2] in (b"\xf3\x66", b"\x66\xf3"))
        self.assertEqual(A.render(A.MD.disasm(bytes([x.bytes[1], x.bytes[0]]) + x.bytes[2:], 0)
                                  .__next__(), x), x.text)
        r = self.run_case("prefix_order", [(x.addr, bytes([x.bytes[1], x.bytes[0]]) + x.bytes[2:])])
        self.expect(r, {f: [("hard", "+%x" % x.off)]})

    def test_tail_byte_in_real_merge(self):
        """The --merge-rle build: one byte of the shared tail changed (the imm of palette_load_rle's
        AND AH,C0). Both functions run it and fail; the merge record still matches."""
        mi = Insns(BUILD["merge"])
        xa = next(x for x in mi(PL) if x.bytes == b"\x80\xe4\xc0")
        lo, hi = mi.R.win[RD]
        mj = [x for x in mi(RD) if A.is_ujmp(x) and not lo <= x.target < hi]
        self.assertEqual(len(mj), 1)
        r = self.run_case("tail_byte", [(xa.addr + 2, b"\xc1")], records=REC_MERGE,
                          base=BUILD["merge"])
        self.expect(r, {PL: [("hard", "+%x" % xa.off)],
                        RD: [("rec", "tailmerge", "+%x" % mj[0].off),
                             ("hard", A.soff(xa.addr - lo))]})

    def test_recorded_jmp_to_other_code(self):
        """pixels_decode_rle's loop head R0 (CMP BX,DX + JZ = 5 bytes, the target of its last JMP)
        replaced by a JMP to palette_load_rle's entry, whose code is not R0's; recorded as a tail
        merge, so only the sequence can fail it."""
        R = self.ins.R
        r0 = [x for x in self.ins(RD) if A.is_ujmp(x)][-1].target
        rel = R.fns[PL] - (r0 + 5)
        text = REC_ASM.read_text(encoding="utf-8").rstrip("\n") + "\n" + "\t".join(
            [RD, "tailmerge", "rebuild", A.soff(r0 - R.fns[RD]), "5", R.syms.name(R.fns[PL]),
             "injected test case: JMP in place of R0"]) + "\n"
        r = self.run_case("jmp_other", [(r0, b"\xe9" + struct.pack("<i", rel))], records_text=text)
        self.expect(r, {RD: [("rec", "tailmerge", A.soff(r0 - R.fns[RD])),
                             ("hard", A.soff(R.fns[PL] - R.fns[RD]))]})


# ---------------------------------------------------------------- build wiring -------------
def report(tag: str) -> str:
    return (A.WS / tag / "gate.txt").read_text(encoding="utf-8")


class BuildWiring(unittest.TestCase):
    def test_production_build_gated(self):
        self.assertEqual(LIVE["rc"]["prod"], 0)
        self.assertTrue(report("asm_align_test_prod").rstrip().splitlines()[-2].endswith("PASS"))

    def test_gate_failure_fails_the_build(self):
        self.assertEqual(LIVE["rc"]["prod_bad"], 1)
        txt = report("asm_align_test_prod_bad")
        rows = list(A.read_functions(A.FUNCTIONS))
        self.assertTrue(rows)
        self.assertEqual(sorted(re.findall(r"^ROLLCALL (\S+)\s+UNLISTED", txt, re.M)), sorted(rows))
        self.assertTrue(txt.rstrip().splitlines()[-2].endswith("FAIL"))

    def test_replay_build_gated(self):
        self.assertEqual(LIVE["rc"]["replay"], 0)
        self.assertTrue(report("asm_align_test_replay").rstrip().splitlines()[-2].endswith("PASS"))

    def test_replay_build_of_asm_versions(self):
        """build_replay.py (-DFD2_REPLAY, harness linked) on the hand-assembly copy: every asm
        version walks equal to the original with the asm build's two records."""
        self.assertEqual(LIVE["rc"]["replay_asm"], 0)
        txt = report("asm_align_test_replay_asm")
        self.assertEqual(len(re.findall(r"^\S+\s+PASS pairs=", txt, re.M)), len(LIVE["funcs"]))

    def test_variants_without_gate(self):
        """Why the prototype builds run with gate=False: on the asm build, whose
        fd2_ani_decoder_chunk_pixels_decode_rle is in its own source file, the judge's records
        leave that function's extra RET unrecorded and its tail merge stale."""
        r = gate(BUILD["asm"], A.RECORDS, A.FUNCTIONS, tag="variant")
        judge, own = set(A.read_records(A.RECORDS)), set(A.read_records(REC_ASM))
        fn = "fd2_ani_decoder_chunk_pixels_decode_rle"
        self.assertEqual([(k[0], k[1]) for k in own - judge], [(fn, "unreached")])
        self.assertEqual([(k[0], k[1]) for k in judge - own], [(fn, "tailmerge")])
        self.assertFalse(r.passed)
        self.assertEqual({f for f, _ in r.rollcall}, set(LIVE["wrapped"]))
        self.assertEqual({k for d in r.funcs.values() for k in d["unrec"]}, own - judge)
        self.assertEqual(set(r.stale), judge - own)

    def test_production_build_walks_src_asm(self):
        """The production build walks exactly the judge's asm rows, each equal to the original."""
        asm = set(A.asm_functions())
        txt = report("asm_align_test_prod")
        self.assertEqual(set(re.findall(r"^(\S+)\s+PASS pairs=", txt, re.M)), asm)


if __name__ == "__main__":
    unittest.main(verbosity=2)
