"""Tests for the per-call instruction counts: timing.py, CallCount.java, FrameLoops.java.

    python tools/timing/test_timing.py

Needs DOSBox-X, Watcom, LLVM (the key injector) and the live Ghidra with FD2.LE open. Every run
builds the rebuild from src/ (whose hand-assembly functions are their asm versions) and the
prototype hand-assembly build (tools/src_ghidra_refine/proto_asmalign_build.py asm: an asm version of
every function tests/timing/ tracks, given to the tool as side asm=EXE,MAP) and the same build with
the ANI RLE pair in one source file (asm --merge-rle, side asm_merge: the compiler's tail-merge JMP
that tools/asm_align/testdata/flow_exceptions_merge.tsv records), and snaps the battle-start saves of
CH02 and of the chapters of the specs without a CH02 snapshot on the original and on the three
builds into an emptied workspace/timing/test/; nothing is assumed to exist there. This also holds for
a run of one class, so only one run at a time may use the folder: a second one stops with an error.

What the tools produce is checked against data they do not use: the counting emulator against
hand-assembled code whose counts are known, the state facts against tools/wgd's state reader
(src/include/ / map, a separate route to the same bytes), ret_pop against Ghidra's disassembly of every
function, the ANI frame walk against the archive's own offsets, the tick readers against the
src/ functions that read the tick, and the compare against counts it must reject.
"""
from __future__ import annotations

import gzip
import json
import msvcrt
import re
import shutil
import struct
import subprocess
import sys
import unittest
import urllib.parse
import urllib.request
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import timing as T  # noqa: E402

E, L, Y, snapshot = T.E, T.L, T.Y, T.snapshot
TEST = REPO / "workspace" / "timing" / "test"
SNAP = TEST / "snap"
CH = 2
MERGE = "asm_merge"     # the prototype build whose ANI RLE pair shares one source file (a tail merge)
SIDES = ["orig", "asm", "rebuild", MERGE]
LIVE = {}
SPECS = sorted((REPO / "tests" / "timing").glob("*.md"))
SPECS = [p for p in SPECS if p.name != "_index.md"]
# the specs that start from the battle snapshots: the CH02 counts below run on them; a spec on a
# state snapshot taken to order is counted by no test here: run it with `timing.py count`
BATTLE_SPECS = [p for p in SPECS if all(
    st in T.STATES for st, _ in T.parse_spec(p.read_text(encoding="utf-8"), str(p)).snapshots)]


def spec_snaps(spec) -> list:
    """The snapshots of a spec the tests count on: those of CH02, or the first one of a spec that has
    none. Always the spec's own: the units and maps its calls name exist in no other chapter, and the
    memory a call would read there instead differs between the sides."""
    return [x for x in spec.snapshots if x[1] == CH] or spec.snapshots[:1]


CHAPTERS = sorted({CH} | {c for p in BATTLE_SPECS for _, c in spec_snaps(
    T.parse_spec(p.read_text(encoding="utf-8"), str(p)))})
PROTO = REPO / "tools" / "src_ghidra_refine" / "proto_asmalign_build.py"
sys.path.insert(0, str(PROTO.parent))
sys.path.insert(0, str(REPO / "tools" / "asm_align"))
import proto_asmalign_build as pb  # noqa: E402
import asm_align  # noqa: E402


MERGE_RECORDS = REPO / "tools" / "asm_align" / "testdata" / "flow_exceptions_merge.tsv"


def proto_side(side: str = "asm") -> str:
    """Build the prototype hand-assembly copy of src/ (MERGE: with the ANI RLE pair in one source
    file); its side text for the tool."""
    args = ["asm"] + (["--merge-rle"] if side == MERGE else [])
    r = subprocess.run([sys.executable, str(PROTO), *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("prototype build %s failed: %s" % (side, (r.stdout + r.stderr)[-1500:]))
    return pb.side_text(side)


def merge_rows() -> list:
    """The tail-merge rows of the merge build's record (the judge's asm_align record of that build)."""
    rows = T.read_tailmerges(MERGE_RECORDS)
    assert rows and all(r["side"] == "rebuild" for r in rows), rows
    return rows


def asm_side(spec) -> str:
    """The prototype build a spec is counted on: a spec that declares a tail merge describes the
    layout of src/, where the ANI RLE pair shares one source file (MERGE); the asm build keeps
    that pair apart and has no such JMP."""
    return MERGE if spec.tailmerges else "asm"


def lock_folder():
    """Hold workspace/timing/test.lock until this process ends; another run of these tests keeps it."""
    TEST.parent.mkdir(parents=True, exist_ok=True)
    f = open(TEST.with_suffix(".lock"), "a+b")
    f.seek(0)
    try:
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        f.close()
        raise RuntimeError("another test_timing.py is using %s" % TEST) from None
    LIVE["lock"] = f


def setUpModule():
    lock_folder()
    unittest.enterModuleContext(pb.hold())      # the prototype builds are read until the last test
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    texts = [proto_side(s) if s in ("asm", MERGE) else s for s in SIDES]
    failed = T.snap(CHAPTERS, texts, jobs=4, snap_dir=SNAP)
    if failed:
        raise RuntimeError("snap failed: %s" % failed)
    sides = {s: T.stored_side(s, SNAP, "timing.py snap") for s in SIDES}
    LIVE["sides"] = sides
    LIVE["syms"] = T.side_symbols(sides, TEST)


def snap(side: str, state: str) -> T.Snap:
    return T.Snap(side, state, CH, LIVE["sides"][side][0], LIVE["syms"][side], SNAP)


def ghidra_disasm(addr: int) -> str:
    q = urllib.parse.urlencode({"address": "0x%x" % addr, "program": E.PROGRAM})
    with urllib.request.urlopen("%s/disassemble_function?%s" % (E.GHIDRA, q), timeout=60) as r:
        return r.read().decode("utf-8")


# --- the counting emulator on hand-assembled code --------------------------------------------

CODE = 0x200000          # where the hand-assembled code goes in a zeroed RAM
ESP = 0x100000


def rel32(at: int, target: int) -> bytes:
    """E8/E9 operand of an instruction at `at` (5 bytes) jumping to target."""
    return struct.pack("<i", target - (at + 5))


def run_job(name: str, code: dict, calls: list, extra: list = (), maxsteps: int = 1000) -> list:
    """Run CallCount.java on a zeroed RAM holding `code` ({addr: bytes}); returns its lines."""
    d = TEST / "synthetic"
    d.mkdir(parents=True, exist_ok=True)
    ram = d / "zero.ram.gz"
    if not ram.exists():
        with gzip.open(ram, "wb") as f:
            f.write(bytes(T.RAM_SIZE))
    out, job = d / (name + ".tsv"), d / (name + ".job")
    lines = ["ram %s" % ram.as_posix(), "out %s" % out.as_posix(), "esp %x" % ESP,
             "maxsteps %d" % maxsteps, "code %x %x" % (CODE, CODE + 0x10000)]
    lines += list(extra)
    for a, b in sorted(code.items()):
        lines.append("write %x %s" % (a, b.hex()))
    lines += calls
    job.write_text("\n".join(lines) + "\n", encoding="utf-8")
    console = E.post_script(HERE / "CallCount.java", job.as_posix())
    assert "CallCount drivers=" in console, console[-500:]
    return [l.split("\t") for l in out.read_text(encoding="utf-8").splitlines()]


class CallCountTest(unittest.TestCase):
    def rep_movsb(self, ecx: int, prefix: bytes = b"\xF3", op: bytes = b"\xA4"):
        code = (b"\xB9" + struct.pack("<I", ecx) + b"\xBE" + struct.pack("<I", 0x301000)
                + b"\xBF" + struct.pack("<I", 0x302000) + prefix + op + b"\xC3")
        rows = run_job("rep%d_%s" % (ecx, (prefix + op).hex()), {CODE: code},
                       ["call %x -" % CODE], ["fn %x copy" % CODE])
        d = [r for r in rows if r[0] == "D"][0]
        return d[2], int(d[4]), int(d[5])

    def test_rep_iterations(self):
        # mov, mov, mov, the string instruction once, ret; rep = the iterations (Ghidra steps
        # ECX + 1 times at the instruction when ECX > 0, the last step only finds ECX = 0)
        for ecx, rep in ((0, 0), (1, 1), (2, 2), (5, 5), (300, 300)):
            self.assertEqual(self.rep_movsb(ecx), ("ok", 5, rep), ecx)
        # prefixes in front of REP, and REP MOVSD
        self.assertEqual(self.rep_movsb(5, b"\x66\xF3", b"\xA5"), ("ok", 5, 5))
        self.assertEqual(self.rep_movsb(5, b"\xF3", b"\xA5"), ("ok", 5, 5))
        # without REP the string instruction runs once; F3 90 (PAUSE) is not a string op
        self.assertEqual(self.rep_movsb(5, b"", b"\xA4"), ("ok", 5, 0))
        self.assertEqual(self.rep_movsb(5, b"\xF3", b"\x90"), ("ok", 5, 0))

    def test_tracking_and_stubs(self):
        a, c, d = CODE, CODE + 0x100, CODE + 0x200
        main = bytearray(b"\x6A\x07")                       # push 7
        main += b"\xE8" + rel32(a + len(main), c)           # call c   (callee pops 4)
        main += b"\xE8" + rel32(a + len(main), d)           # call d   (stubbed)
        main += b"\x6A\x09"                                 # push 9
        main += b"\xE8" + rel32(a + len(main), c)           # call c
        main += b"\xC3"
        callee = b"\x8B\x44\x24\x04\x90\xC2\x04\x00"         # mov eax,[esp+4]; nop; ret 4
        spin = b"\xEB\xFE"                                  # jmp $ (never returns if run)
        rows = run_job("track", {a: bytes(main), c: callee, d: spin},
                       ["call %x -" % a, "call %x -" % a],
                       ["fn %x main" % a, "fn %x callee" % c, "fn %x spin" % d,
                        "track %x callee a0,seq,drv" % c, "stub %x 0 marker spin" % d])
        calls = [r for r in rows if r[0] == "C"]
        self.assertEqual([r[1:] for r in calls], [
            ["0", "0", "callee", "3", "0", "7|0|0"], ["0", "1", "callee", "3", "0", "9|1|0"],
            ["1", "0", "callee", "3", "0", "7|0|1"], ["1", "1", "callee", "3", "0", "9|1|1"]])
        drv = [r for r in rows if r[0] == "D"]
        self.assertEqual([(r[2], r[4], r[8]) for r in drv], [("ok", "12", "2")] * 2)
        f = {(r[1], r[2], r[3]): int(r[4]) for r in rows if r[0] == "F"}
        self.assertEqual(f[("0", "0", "main")] + f[("0", "1", "main")], 6)
        self.assertEqual(f[("0", "0", "callee")] + f[("0", "1", "callee")], 6)
        self.assertNotIn(("0", "0", "spin"), f)
        self.assertEqual([r[1:] for r in rows if r[0] == "S"], [["0", "spin", "1"], ["1", "spin", "1"]])

    def test_stub_effects(self):
        """A stub's effects stand for what the skipped function would have done for its caller:
        the loop below leaves only when the stubbed call returned 5 and wrote 2A at 0x303000."""
        a, d, flag = CODE, CODE + 0x200, 0x303000
        main = bytearray()
        main += b"\xE8" + rel32(a + len(main), d)           # top: call d   (stubbed)
        main += b"\x83\xF8\x05"                             # cmp eax,5
        main += b"\x75" + bytes([(-(len(main) + 2)) & 0xFF])                 # jne top
        main += b"\x80\x3D" + struct.pack("<I", flag) + b"\x2A"             # cmp byte [flag],2Ah
        main += b"\x75" + bytes([(-(len(main) + 2)) & 0xFF])                 # jne top
        main += b"\xC3"
        spin = b"\xEB\xFE"
        fns = ["fn %x main" % a, "fn %x spin" % d]
        both = run_job("stubfx", {a: bytes(main), d: spin}, ["call %x -" % a, "call %x -" % a],
                       fns + ["stub %x 0 stub spin w:%x:2a eax=5" % (d, flag)], maxsteps=200)
        drv = [r for r in both if r[0] == "D"]
        self.assertEqual([(r[2], r[4]) for r in drv], [("ok", "6")] * 2)      # call, cmp, jne, cmp, jne, ret
        self.assertEqual([r[1:] for r in both if r[0] == "S"], [["0", "spin", "1"], ["1", "spin", "1"]])
        for name, effects in (("stubfx_none", ""), ("stubfx_eax", " eax=5"), ("stubfx_w", " w:%x:2a" % flag),
                              ("stubfx_other", " eax=4 w:%x:2a" % flag)):
            rows = run_job(name, {a: bytes(main), d: spin}, ["call %x -" % a],
                           fns + ["stub %x 0 stub spin%s" % (d, effects)], maxsteps=200)
            self.assertTrue([r for r in rows if r[0] == "D"][0][2].startswith("maxsteps@"), (name, rows))

    def test_marked_instruction_is_not_counted(self):
        """mark: the instruction runs (the flow goes on through it) but is in no count; its
        executions are reported per driver call."""
        a, c = CODE, CODE + 0x100
        main = bytearray(b"\xE8" + rel32(a, c))             # call c
        main += b"\xEB\x01\x90"                             # jmp +1 (marked); nop (skipped)
        main += b"\x90\xC3"                                 # nop; ret
        callee = b"\xEB\x00\xC3"                            # jmp +0 (marked); ret
        job = ["fn %x main" % a, "fn %x callee" % c, "track %x callee seq" % c]
        plain = run_job("mark_none", {a: bytes(main), c: callee}, ["call %x -" % a], job)
        marked = run_job("mark_two", {a: bytes(main), c: callee}, ["call %x -" % a, "call %x -" % a],
                         job + ["mark %x" % (a + 5), "mark %x" % c])
        d0 = [r for r in plain if r[0] == "D"][0]
        self.assertEqual((d0[2], d0[4]), ("ok", "6"))        # call, jmp, ret | jmp, nop, ret
        self.assertEqual([r for r in plain if r[0] == "M"], [])
        self.assertEqual([(r[2], r[4]) for r in marked if r[0] == "D"], [("ok", "4")] * 2)
        self.assertEqual([r[4] for r in marked if r[0] == "C"], ["1", "1"])      # the callee: its ret only
        self.assertEqual(sorted(r[1:] for r in marked if r[0] == "M"),
                         sorted([str(k), "%x" % x, "1"] for k in (0, 1) for x in (a + 5, c)))
        f = {(r[1], r[3]): r[4] for r in marked if r[0] == "F"}
        self.assertEqual((f[("0", "main")], f[("0", "callee")]), ("3", "1"))

    def test_hash_items(self):
        a, c, buf = CODE, CODE + 0x100, 0x300000
        main = b"\x68" + struct.pack("<I", buf) + b"\xE8" + rel32(a + 5, c) + b"\x83\xC4\x04\xC3"
        data = bytes(range(16))
        rows = run_job("hash", {a: main, c: b"\xC3", buf: data}, ["call %x -" % a],
                       ["track %x callee h0:10,m:%x:10,H:ESP:4" % (c, buf)])
        h = 0xcbf29ce484222325
        for b in data:
            h = ((h ^ b) * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
        ret = struct.pack("<I", a + 10)
        h2 = 0xcbf29ce484222325
        for b in ret:
            h2 = ((h2 ^ b) * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
        c_rows = [r for r in rows if r[0] == "C"]
        self.assertEqual(c_rows[0][6], "#%016x|#%016x|#%016x" % (h, h, h2))

    def test_not_ok_stops(self):
        rows = run_job("stop", {CODE: b"\xEB\xFE", CODE + 0x10: b"\xCD\x21\xC3",
                                CODE + 0x20: b"\xC3"},
                       ["call %x -" % CODE, "call %x -" % (CODE + 0x20)], maxsteps=50)
        self.assertEqual([r[2] for r in rows if r[0] == "D"], ["maxsteps@%x" % CODE])
        rows = run_job("swi", {CODE + 0x10: b"\xCD\x21\xC3"}, ["call %x -" % (CODE + 0x10)])
        self.assertEqual([r[2] for r in rows if r[0] == "D"], ["swi@%x" % (CODE + 0x10)])

    def test_open_call_reported(self):
        a, c = CODE, CODE + 0x100
        main = b"\xE8" + rel32(a, c) + b"\xC3"
        rows = run_job("open", {a: main, c: b"\xEB\xFE"}, ["call %x -" % a],
                       ["track %x callee -" % c], maxsteps=40)
        self.assertEqual([r[1:] for r in rows if r[0] == "O"], [["0", "callee"]])


# --- spec, expressions, ANI ------------------------------------------------------------------

class SpecTest(unittest.TestCase):
    def test_specs_parse(self):
        # every spec file is listed in the table of tests/timing/_index.md and the other way round
        idx = (REPO / "tests" / "timing" / "_index.md").read_text(encoding="utf-8")
        listed = set(re.findall(r"^\| `([^`]+\.md)` \|", idx, re.M))
        self.assertEqual({p.name for p in SPECS}, listed)
        for p in SPECS:
            s = T.parse_spec(p.read_text(encoding="utf-8"), str(p))
            self.assertTrue(s.tracks, p)

    def test_bad_specs(self):
        ok = "snapshots idle 2\ncall f 0\ntrack g arg0:v\n"
        T.parse_spec("```timing\n%s```\n" % ok, "ok")
        for bad in ("snapshots idle 2\ntrack g arg0:v\n",            # no driver
                    "snapshots busy 2\ncall f 0\ntrack g arg0:v\n",  # unknown state
                    "snapshots idle 31\ncall f 0\ntrack g arg0:v\n",
                    "snapshots idle 2\ncall f 0\n",                   # nothing tracked
                    "snapshots idle 2\ncall f 0\ntrack g arg0:q\n",
                    "snapshots idle 2\ncall f 0\ntrack g reg:XYZ:v\n",
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\ntrack g arg1:v\n",
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\nstub g\n",
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\nmarker h\nstub h\n",
                    "snapshots idle 2\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\n",
                    "snapshots idle 2\ncall f [1+2\ntrack g arg0:v\n",
                    "snapshots idle 2\ncall f 0x+1\ntrack g arg0:v\n",
                    "snapshots idle 2\nload buf 1.sav\ncall f 0\ntrack g arg0:v\n",
                    "snapshots idle 2\ndat a.dat 0 buf\ncall f 0\ntrack g arg0:v\n",
                    "snapshots idle 2\ndat a.dat buf0\ncall f 0\ntrack g arg0:v\n",
                    "snapshots idle 2\ndat a.dat x buf0\ncall f 0\ntrack g arg0:v\n",
                    "snapshots idle 2\ndat a.dat 0 buf0\ntrack g arg0:v\n",       # dat alone drives nothing
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\nstub h eax\n",
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\nstub h eax=1 eax=2\n",
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\nstub h &x=1\n",          # an odd number of hex digits
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\nstub h &x=zz\n",
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\nmarker h eax=1\n",       # a marker has no effects
                    "snapshots idle 2\ncall f 0\ntrack g arg0:v\nfoo 1\n"):
            with self.assertRaises(ValueError, msg=bad):
                T.parse_spec("```timing\n%s```\n" % bad, "bad")

    def test_expressions(self):
        lin = {"a": 0x1000, "b": 0x2000}.__getitem__
        mem = {0x1000: 0x5000, 0x5006: 0x66, 0x2000: 7}
        dword = mem.__getitem__
        ev = lambda x: T.eval_expr(x, lin, dword)
        self.assertEqual(ev("0x10+3"), 0x13)
        self.assertEqual(ev("&a+4"), 0x1004)
        self.assertEqual(ev("*a"), 0x5000)
        self.assertEqual(ev("*a+[*a+6]"), 0x5066)
        self.assertEqual(ev("buf2+1"), T.RAM_SIZE + 2 * T.BUF_STRIDE + 1)
        self.assertEqual(ev("[&b]"), 7)
        self.assertEqual(ev("0xFFFFFFFF+2"), 1)

    def test_bytes_a_spec_sets(self):
        s = T.parse_spec("```timing\nsnapshots idle 2\nbda 0x46C 0x65 6\nset data_fd2_x 0x8D 2\n"
                         "call f 0\nset data_fd2_y+3 0xFF\ncall f 0\ntrack g arg0:v\n```\n", "ok")
        self.assertEqual(s.steps, [("bda", 0x46C, b"\x65\x06"), ("set", "data_fd2_x", 0, b"\x8D\x02"),
                                   ("call", "f", ["0"]), ("set", "data_fd2_y", 3, b"\xFF"),
                                   ("call", "f", ["0"])])
        for bad in ("bda 0x46C\n", "bda 0x3FF 1\n", "bda 0x4FF 1 2\n", "bda 0x46C 0x100\n",
                    "bda tick 1\n", "set data_fd2_x\n", "set data_fd2_x 0x100\n",
                    "set data_fd2_x+y 1\n", "set _STACKLOW 1\n", "set 0x60000 1\n"):
            with self.assertRaises(ValueError, msg=bad):
                T.parse_spec("```timing\nsnapshots idle 2\n%scall f 0\ntrack g arg0:v\n```\n" % bad, "bad")
        # bytes alone drive nothing
        with self.assertRaises(ValueError):
            T.parse_spec("```timing\nsnapshots idle 2\nbda 0x46C 1\ntrack g arg0:v\n```\n", "bad")

        # the address of a set: the global's on this side, every byte inside it
        class Layout:
            @staticmethod
            def to_static(lin):
                return (2, lin - 0x100000) if lin >= 0x100000 else None

        class Syms:
            @staticmethod
            def name(a):
                return ("data_fd2_x", a - 0x60000) if 0x60000 <= a < 0x60002 else None

        class Snap:
            side, layout, syms = "orig", Layout, Syms

            @staticmethod
            def lin(name):
                return {"data_fd2_x": 0x160000}[name]
        self.assertEqual(T.set_address(Snap, "data_fd2_x", 0, 2), 0x160000)
        self.assertEqual(T.set_address(Snap, "data_fd2_x", 1, 1), 0x160001)
        for off, n, why in ((1, 2, "is not inside"), (2, 1, "is not inside")):
            with self.assertRaisesRegex(ValueError, why):
                T.set_address(Snap, "data_fd2_x", off, n)
        with self.assertRaisesRegex(ValueError, "no such global"):
            T.set_address(Snap, "data_fd2_z", 0, 1)

    def test_stub_effects_parse(self):
        s = T.parse_spec("```timing\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\nstub h\n"
                         "stub k &regs+1=1C00 eax=*count+1\n```\n", "ok")
        self.assertEqual(s.stubs, ["h", "k"])
        self.assertEqual(s.stub_effects, {"k": [("write", "&regs+1", "1c00"), ("eax", "*count+1")]})

    def test_epilogue_directive_and_record(self):
        s = T.parse_spec("```timing\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\nepilogue g\nepilogue h\n```\n", "ok")
        self.assertEqual(s.epilogues, ["g", "h"])
        for bad in ("epilogue g\nepilogue g\n", "epilogue\n", "epilogue g h\n"):
            with self.assertRaises(ValueError, msg=bad):
                T.parse_spec("```timing\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\n%s```\n" % bad, "bad")
        d = TEST / "epilogue"
        d.mkdir(parents=True, exist_ok=True)
        head = "\t".join(T.EPILOGUE_COLS) + "\n"
        good = head + "fd2_a\tjmp\t0001d518\t0001a80a\tagent\tx\nfd2_a\tfall\t0001f882\tfd2_b\tagent\ty\n"
        (d / "good.tsv").write_text(good, encoding="utf-8", newline="\n")
        rows = T.read_epilogues(d / "good.tsv")
        self.assertEqual([(r["func"], r["kind"], r["target"]) for r in rows],
                         [("fd2_a", "jmp", "0001a80a"), ("fd2_a", "fall", "fd2_b")])
        self.assertEqual(T.read_epilogues(d / "none.tsv"), [])
        for i, bad in enumerate((good.replace("func\tkind", "kind\tfunc"), good[:-1],
                                 head + "fd2_a\tjmp\t1D518\t0001a80a\tagent\tx\n",
                                 head + "fd2_a\tjmp\t0001d518\tfd2_b\tagent\tx\n",
                                 head + "fd2_a\tjump\t0001d518\t0001a80a\tagent\tx\n",
                                 head + "fd2_a\tjmp\t0001d518\t0001a80a\tscript\tx\n",
                                 head + "fd2_a\tjmp\t0001d518\t0001a80a\tagent\t \n",
                                 head + "fd2_a\tjmp\t0001d518\t0001a80a\tagent\n",
                                 good + "fd2_a\tjmp\t0001d518\t0001a80a\tagent\tx\n")):
            (d / "bad.tsv").write_text(bad, encoding="utf-8", newline="\n")
            with self.assertRaises(ValueError, msg=i):
                T.read_epilogues(d / "bad.tsv")
        # the real record reads, and every function it names is a game function of the original
        real = T.read_epilogues()
        self.assertTrue(real)

    def test_allocation_directive_and_record(self):
        s = T.parse_spec("```timing\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\nallocation g\n```\n", "ok")
        self.assertEqual(s.allocations, ["g"])
        for bad in ("allocation g\nallocation g\n", "allocation\n"):
            with self.assertRaises(ValueError, msg=bad):
                T.parse_spec("```timing\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\n%s```\n" % bad, "bad")
        d = TEST / "allocation"
        d.mkdir(parents=True, exist_ok=True)
        head = "\t".join(T.ALLOCATION_COLS) + "\n"
        good = head + "fd2_a\torig\t0001634a\tagent\tx\nfd2_a\tbuild\t2:mov eax, edx\tagent\ty\n"
        (d / "good.tsv").write_text(good, encoding="utf-8", newline="\n")
        self.assertEqual([(r["side"], r["at"]) for r in T.read_allocations(d / "good.tsv")],
                         [("orig", "0001634a"), ("build", "2:mov eax, edx")])
        self.assertEqual(T.read_allocations(d / "none.tsv"), [])
        for i, bad in enumerate((good[:-1], head + "fd2_a\torig\t1634A\tagent\tx\n",
                                 head + "fd2_a\tbuild\t0001634a\tagent\tx\n",
                                 head + "fd2_a\tbuild\t0:mov eax, edx\tagent\tx\n",
                                 head + "fd2_a\tbuild\t1:add eax, edx\tagent\tx\n",      # only a MOV may be left out
                                 head + "fd2_a\tboth\t0001634a\tagent\tx\n",
                                 head + "fd2_a\torig\t0001634a\tscript\tx\n",
                                 head + "fd2_a\torig\t0001634a\tagent\t\n",
                                 good + "fd2_a\torig\t0001634a\tagent\tz\n")):
            (d / "bad.tsv").write_text(bad, encoding="utf-8", newline="\n")
            with self.assertRaises(ValueError, msg=i):
                T.read_allocations(d / "bad.tsv")

    def test_tailmerge_directive_and_record(self):
        s = T.parse_spec("```timing\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\ntailmerge g\ntailmerge h\n```\n", "ok")
        self.assertEqual(s.tailmerges, ["g", "h"])
        for bad in ("tailmerge g\ntailmerge g\n", "tailmerge\n", "tailmerge g h\n"):
            with self.assertRaises(ValueError, msg=bad):
                T.parse_spec("```timing\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\n%s```\n" % bad, "bad")
        # the record is asm_align's exception record: its tailmerge rows, read by asm_align's reader
        d = TEST / "tailmerge"
        d.mkdir(parents=True, exist_ok=True)
        head = "# a comment\n" + "\t".join(asm_align.REC_HEAD) + "\n"
        good = (head + "fd2_a\ttailmerge\trebuild\t+12\t5\tfd2_b+f\tx\n"
                "fd2_b\tunreached\trebuild\t+42\t1\tc3\ty\nfd2_c\ttailmerge\torig\t-4\t2\tfd2_c\tz\n")
        (d / "good.tsv").write_text(good, encoding="utf-8", newline="\n")
        rows = T.read_tailmerges(d / "good.tsv")
        self.assertEqual([(r["func"], r["side"], r["offset"], r["length"], r["detail"]) for r in rows],
                         [("fd2_a", "rebuild", "+12", "5", "fd2_b+f"), ("fd2_c", "orig", "-4", "2", "fd2_c")])
        self.assertEqual(T.read_tailmerges(d / "none.tsv"), [])
        for i, bad in enumerate((good.replace("func\tkind", "kind\tfunc"),
                                 head + "fd2_a\ttailmerge\trebuild\t12\t5\tfd2_b+f\tx\n",       # offset without a sign
                                 head + "fd2_a\ttailmerge\trebuild\t+12\t0\tfd2_b+f\tx\n",
                                 head + "fd2_a\ttailmerge\tbuild\t+12\t5\tfd2_b+f\tx\n",
                                 head + "fd2_a\ttailmerge\trebuild\t+12\t5\tfd2_b+f\t \n",      # no reason
                                 head + "fd2_a\ttailmerge\trebuild\t+12\t5\tfd2_b+f\n",
                                 head + "fd2_a\ttailmerge\trebuild\t+12\t5\tfd2_b+0x0f\tx\n",   # not <symbol>+<hex>
                                 head + "fd2_a\ttailmerge\trebuild\t+12\t5\tfd2_b+f+1\tx\n",
                                 good + "fd2_a\ttailmerge\trebuild\t+12\t5\tfd2_b+f\tagain\n")):
            (d / "bad.tsv").write_text(bad, encoding="utf-8", newline="\n")
            with self.assertRaises(ValueError, msg=i):
                T.read_tailmerges(d / "bad.tsv")
        # the real record and the merge build's both read; the latter has a tail-merge row
        T.read_tailmerges()
        self.assertTrue(merge_rows())

    def test_flow(self):
        base = 0x1000
        code = (b"\x74\x03"            # 1000 je 1005
                b"\x90\xEB\x05"        # 1002 nop; 1003 jmp 100a (out of the range: not followed)
                b"\xE8\x00\x00\x00\x00"  # 1005 call (not entered), then runs on out of the range at 100a
                b"\xC3")               # 100a ret: outside [1000, 100a)
        ram = bytes(base) + code + bytes(16)
        got = [(i.address, i.mnemonic) for i in T.flow(ram, base, base, base + 10)]
        self.assertEqual(got, [(0x1000, "je"), (0x1002, "nop"), (0x1003, "jmp"), (0x1005, "call")])
        # with the range one byte longer the ret is the function's own
        self.assertEqual(T.flow(ram, base, base, base + 11)[-1].mnemonic, "ret")

    def test_dat_step_parses(self):
        s = T.parse_spec("```timing\nsnapshots idle 2\ndat fd2_game_files/FIGANI.DAT 0x3 buf1\n"
                         "call f buf1\ntrack g arg0:v\n```\n", "ok")
        self.assertEqual(s.steps, [("dat", "fd2_game_files/FIGANI.DAT", 3, 1), ("call", "f", ["buf1"])])

    def test_dat_resource(self):
        """The resources of an archive, taken one by one, are consecutive pieces of the file
        that end at its last byte (the LLLLLL offset table; its last offset is the end
        sentinel); a FIGANI.DAT resource starts with an anim_sheet header whose first frame
        offset follows the offset table of the sheet."""
        for name in ("FIGANI.DAT", "FDOTHER.DAT", "BG.DAT"):
            p = shared_cache.game_dir() / name
            d = p.read_bytes()
            pos = struct.unpack_from("<I", d, 6)[0]
            n = (pos - 6) // 4
            for i in range(n - 1):
                r = T.dat_resource(p, i)
                self.assertEqual(r, d[pos:pos + len(r)], (name, i))
                pos += len(r)
            self.assertEqual(pos, len(d), name)
            for bad in (-1, 1 << 30):
                with self.assertRaises(ValueError, msg=(name, bad)):
                    T.dat_resource(p, bad)
        sheet = T.dat_resource(shared_cache.game_dir() / "FIGANI.DAT", 0)
        self.assertGreater(sheet[0], 0)
        self.assertEqual(struct.unpack_from("<i", sheet, 8)[0], 8 + 4 * sheet[0])

    def test_ani_frames(self):
        """Walking every frame of an animation ends exactly where the archive's next entry
        starts (the LLLLLL offset table; its last offset is the end sentinel)."""
        p = shared_cache.game_dir() / "ANI.DAT"
        d = p.read_bytes()
        n = (struct.unpack_from("<I", d, 6)[0] - 6) // 4
        offs = [struct.unpack_from("<I", d, 6 + 4 * i)[0] for i in range(n)]
        self.assertEqual(offs[-1], len(d))
        for i in range(n - 1):
            frames = T.ani_frames(p, i)
            self.assertEqual(len(frames), struct.unpack_from("<h", d, offs[i] + 0xA5)[0])
            end = offs[i] + 0xAD + sum(8 + len(raw) for _, raw in frames)
            self.assertEqual(end, offs[i + 1], i)


# --- snapshots and their state ---------------------------------------------------------------

class StateTest(unittest.TestCase):
    def test_facts_against_wgd(self):
        """The facts match tools/wgd's state reader on the same RAM (src/include/ declarations for the original,
        the map for a build) and the decoded checkpoint state recorded at snap time."""
        for side in SIDES:
            exe, mp = LIVE["sides"][side]
            reader = snapshot.reader_for(exe, shared_cache.game_dir() / "FDFIELD.DAT", mp)
            for state in T.STATES:
                sn = snap(side, state)
                st = reader.read(sn.ram)
                self.assertEqual(sn.facts["chapter_id"], st[snapshot.CHAPTER])
                self.assertEqual(sn.facts["turn"], st[snapshot.TURN])
                self.assertEqual(sn.facts["play_active"], st[snapshot.ACTIVE])
                tm = st["TILEMAP"]
                cells = (len(tm) - 4) // 4
                self.assertEqual(sn.facts["map_cells"], cells)
                self.assertEqual(sn.facts["marked"], sum(tm[4 + 4 * i + 3] != 0xFF for i in range(cells)))
                self.assertEqual(sn.facts["bios_tick"], struct.unpack_from("<I", sn.ram, 0x46C)[0])
                self.assertEqual(T.check_state(sn.facts, state, CH), [])
            self.assertEqual(snap(side, "idle").facts["marked"], 0)
            self.assertGreater(snap(side, "range").facts["marked"], 0)

    def test_check_state_rejects(self):
        good = snap("orig", "range").facts
        for k, v in (("chapter_id", 0), ("turn", 2), ("play_active", 0), ("keys_read", 9),
                     ("tile_map_ptr", 0), ("tile_gfx_ptr", 0), ("marked", 0), ("marked", None)):
            self.assertTrue(T.check_state(dict(good, **{k: v}), "range", CH), (k, v))
        self.assertTrue(T.check_state(good, "idle", CH))       # range shown, keys read differ
        self.assertTrue(T.check_state(good, "range", CH + 1))

    def test_snap_refuses(self):
        """A snapshot filed under the wrong state or chapter, one changed after snap time and one
        of another EXE are refused before use."""
        d = TEST / "refuse"
        shutil.rmtree(d, ignore_errors=True)
        (d / "orig").mkdir(parents=True)
        src = SNAP / "orig"
        for a, b in (("range_ch02", "idle_ch02"), ("idle_ch02", "range_ch02"),
                     ("idle_ch02", "idle_ch03")):
            for ext in (".ram.gz", ".json"):
                shutil.copyfile(src / (a + ext), d / "orig" / (b + ext))
        exe = LIVE["sides"]["orig"][0]
        syms = LIVE["syms"]["orig"]
        for state, ch in (("idle", 2), ("range", 2), ("idle", 3)):
            with self.assertRaises(RuntimeError):
                T.Snap("orig", state, ch, exe, syms, d)
        # facts recorded at snap time no longer match the RAM
        info = json.loads((src / "idle_ch02.json").read_text(encoding="utf-8"))
        info["facts"]["bios_tick"] += 1
        shutil.copyfile(src / "idle_ch02.ram.gz", d / "orig" / "idle_ch02.ram.gz")
        (d / "orig" / "idle_ch02.json").write_text(json.dumps(info), encoding="utf-8")
        with self.assertRaises(RuntimeError):
            T.Snap("orig", "idle", 2, exe, syms, d)
        with self.assertRaises(RuntimeError):
            T.Snap("orig", "idle", 2, LIVE["sides"]["asm"][0], syms, SNAP)

    def test_schedule(self):
        sched = T.B.keyinj.parse(T.schedule_text())
        cps = sched.checkpoints()
        for k in T.STATE_KEYS.values():
            self.assertIn(k, cps)
        self.assertEqual(sched.keys[T.STATE_KEYS["idle"]][1], T.B.keyinj.KEYS["esc"])
        self.assertEqual(sched.keys[T.STATE_KEYS["idle"] + 1][1], T.B.keyinj.KEYS["enter"])


class RetPopTest(unittest.TestCase):
    def test_synthetic(self):
        ram = bytearray(0x100)
        ram[0:8] = bytes.fromhex("7503 C20800 C20800")          # jnz +3; ret 8; ret 8
        self.assertEqual(T.ret_pop(bytes(ram), 0, 0, 0x100, "two"), 8)
        ram[5:8] = bytes.fromhex("C3 90 90")                    # the other path pops 0
        with self.assertRaises(ValueError):
            T.ret_pop(bytes(ram), 0, 0, 0x100, "disagree")
        ram[0:4] = bytes.fromhex("EBFE 90 90")                  # no RET reachable
        with self.assertRaises(ValueError):
            T.ret_pop(bytes(ram), 0, 0, 0x100, "spin")
        ram[0:5] = bytes.fromhex("E9") + struct.pack("<i", 0x80 - 5)    # to a shared epilogue
        ram[0x80:0x83] = bytes.fromhex("C20400")
        self.assertEqual(T.ret_pop(bytes(ram), 0, 0, 0x100, "shared"), 4)
        ram[0:2] = bytes.fromhex("FFE0")                        # jmp eax
        with self.assertRaises(ValueError):
            T.ret_pop(bytes(ram), 0, 0, 0x100, "indirect")
        ram[0:5] = bytes.fromhex("E9") + struct.pack("<i", 0x200)       # leaves the code object
        with self.assertRaises(ValueError):
            T.ret_pop(bytes(ram), 0, 0, 0x100, "outside")

    def test_against_ghidra(self):
        """Every original function whose body (Ghidra's disassembly) holds RETs that agree:
        ret_pop gives that value or refuses; never a different one. Bodies with RETs that
        disagree are refused."""
        sn = snap("orig", "idle")
        code = sn.code()
        lo, hi = code.runtime_base, code.runtime_base + code.size
        checked = 0
        for n, a in sorted(sn.syms.functions.items()):
            if not code.static_base <= a < code.static_base + code.size:
                continue
            rets = set()
            for line in ghidra_disasm(a).splitlines():
                m = re.match(r"^[0-9a-f]+: RET(?: (0x[0-9a-f]+))?\s*$", line.strip())
                if m:
                    rets.add(int(m.group(1) or "0", 16))
            try:
                got = T.ret_pop(sn.ram, sn.layout.to_linear(a), lo, hi, n)
            except ValueError:
                got = None
            if len(rets) > 1:
                self.assertIsNone(got, n)
            elif len(rets) == 1 and got is not None:
                self.assertEqual(got, next(iter(rets)), n)
                checked += 1
        self.assertGreater(checked, 900)


# --- counting on real snapshots --------------------------------------------------------------

class CanonicalJobTest(unittest.TestCase):
    """The original's output kept by address (canonical_job), on a hand-written job and output."""
    JOB = "\n".join(["esp ff00", "maxsteps 10", "code 10000 20000", "fn 10000 zeta", "fn 10100 alpha",
                     "fn 10100 beta", "stub 10200 4 marker wait", "stub 10300 0 stub noop",
                     "track 10400 blit a0,seq", "call 10000 -"]) + "\n"

    def test_names_become_placeholders(self):
        run, fp, restore = T.canonical_job(self.JOB)
        self.assertEqual(run, fp)
        for name in ("zeta", "alpha", "beta", "wait", "noop", "blit"):
            self.assertNotIn(name, run)
        self.assertIn("fn 10100 @f10100", run)
        self.assertIn("stub 10200 4 marker @s10200", run)
        # a stub's effects carry no name and stay as written
        fx = self.JOB.replace("stub 10300 0 stub noop", "stub 10300 0 stub noop w:30000:1c eax=1")
        self.assertIn("stub 10300 0 stub @s10300 w:30000:1c eax=1", T.canonical_job(fx)[0])
        self.assertNotEqual(T.canonical_job(fx)[0], run)
        self.assertIn("track 10400 @t10400 a0,seq", run)
        renamed = self.JOB.replace("zeta", "omega").replace("blit", "draw")
        self.assertEqual(T.canonical_job(renamed)[0], run)
        # write_job lists functions in name order: a rename that reorders them changes nothing
        reordered = self.JOB.replace("fn 10000 zeta\nfn 10100 alpha\nfn 10100 beta",
                                     "fn 10100 alpha\nfn 10100 beta\nfn 10000 zeta")
        self.assertNotEqual(reordered, self.JOB)
        self.assertEqual(T.canonical_job(reordered)[0], run)
        self.assertEqual(run.count("fn 10100 "), 1)
        self.assertLess(run.index("fn 10000 "), run.index("fn 10100 "))
        self.assertNotEqual(T.canonical_job(self.JOB.replace("10400", "10500"))[0], run)

    def test_restore(self):
        _, _, restore = T.canonical_job(self.JOB)
        out = "\n".join(["C\t0\t0\t@t10400\t5\t0\t10|0", "D\t0\tok\t9\t9\t0\t0\t0\t2\t31",
                         "F\t0\t0\t@f10000\t4\t0", "F\t0\t0\t@f10100\t3\t0", "F\t0\t0\t?30000\t1\t0",
                         "F\t0\t1\t@f10000\t1\t0", "S\t0\t@s10300\t1", "S\t0\t@s10200\t2",
                         "O\t0\t@t10400"]) + "\n"
        # the last name of an address is the one CallCount.java keeps (beta); name order again
        self.assertEqual(restore(out), "\n".join([
            "C\t0\t0\tblit\t5\t0\t10|0", "D\t0\tok\t9\t9\t0\t0\t0\t2\t31",
            "F\t0\t0\t?30000\t1\t0", "F\t0\t0\tbeta\t3\t0", "F\t0\t0\tzeta\t4\t0",
            "F\t0\t1\tzeta\t1\t0", "S\t0\tnoop\t1", "S\t0\twait\t2", "O\t0\tblit"]) + "\n")


class CountTest(unittest.TestCase):
    def test_compare_rules(self):
        c = lambda fn, fp, i, r: {"fn": fn, "fp": fp, "ins": i, "rep": r}
        a = [c("f", "1", 10, 2), c("f", "1", 10, 2), c("f", "2", 5, 0), c("g", "9", 1, 0)]
        b = [c("f", "1", 10, 2), c("f", "2", 5, 1), c("f", "3", 1, 1), c("g", "8", 1, 0)]
        r = T.compare_calls(["f", "g"], a, b)
        self.assertEqual(r["f"]["common"], 2)
        self.assertEqual(r["f"]["equal"], 1)
        self.assertEqual([m["fp"] for m in r["f"]["mismatch"]], ["2"])
        self.assertEqual(r["f"]["only_count"], [0, 1])
        self.assertEqual(r["g"]["common"], 0)
        r = T.compare_calls(["f"], [c("f", "1", 10, 2), c("f", "1", 11, 2)], [c("f", "1", 10, 2)])
        self.assertEqual(len(r["f"]["mismatch"]), 1)            # not one value on side a

    def test_asm_equals_original(self):
        """The hand-assembly build counts the same per call as the original in every battle spec."""
        for p in BATTLE_SPECS:
            s = T.parse_spec(p.read_text(encoding="utf-8"), str(p))
            snaps = spec_snaps(s)
            with self.subTest(p.name):
                rep = T.count(s, ["orig", asm_side(s)], TEST / "out" / p.stem, SNAP, snaps)
                self.assertTrue(rep["ok"], p.name)
                for fn, g in rep["functions"][asm_side(s)].items():
                    self.assertGreater(g["common"], 0, fn)

    def test_rebuild_equals_original_where_src_has_asm(self):
        """The production build counts the same per call as the original in every spec
        whose tracked functions all have an asm version in src/ (the judge's asm rows)."""
        asm, done = set(asm_align.asm_functions()), []
        for p in BATTLE_SPECS:
            s = T.parse_spec(p.read_text(encoding="utf-8"), str(p))
            if not set(s.tracks) <= asm:
                continue
            snaps = spec_snaps(s)
            rep = T.count(s, ["orig", "rebuild"], TEST / "out_rebuild" / p.stem, SNAP, snaps)
            self.assertTrue(rep["ok"], p.name)
            for fn, g in rep["functions"]["rebuild"].items():
                self.assertGreater(g["common"], 0, fn)
            done.append(p.name)
        self.assertTrue(done)

    def test_shared_epilogue_rows_against_the_code(self):
        """The record's rows are checked against each side's code before anything is marked."""
        row = lambda fn, kind, addr, target: {"func": fn, "kind": kind, "addr": addr, "target": target,
                                              "judge": "agent", "note": "x"}
        jmp = row("fd2_stop_and_free_spell_sfx_bank", "jmp", "0001d518", "0001a80a")
        fall = row("fd2_load_and_fade_in_cinematic_image", "fall", "0001f882", "fd2_play_palette_fade_to_black")
        o, r = snap("orig", "idle"), snap("rebuild", "idle")
        m = T.epilogue_marks(o, [jmp["func"], fall["func"]], [jmp, fall])
        self.assertEqual(m, {o.layout.to_linear(0x1d518): "fd2_stop_and_free_spell_sfx_bank jmp 0001d518"})
        m = T.epilogue_marks(r, [jmp["func"], fall["func"]], [jmp, fall])
        self.assertEqual(list(m.values()), ["fd2_load_and_fade_in_cinematic_image fall 0001f882"])
        (a,) = m
        self.assertEqual(r.ram[a], 0xE9)                          # the build's JMP to the next function
        self.assertEqual(a + 5 + struct.unpack_from("<i", r.ram, a + 1)[0], r.lin("fd2_play_palette_fade_to_black"))
        for bad in (row(jmp["func"], "jmp", "0001d510", "0001a80a"),          # a CALL there, not a JMP
                    row(jmp["func"], "jmp", "0001d518", "0001a80b"),          # not where it jumps
                    row(jmp["func"], "jmp", "0001d4fb", "0001d500"),          # no jump out of the function
                    row(jmp["func"], "fall", "0001d51d", "fd2_spell_select_input_loop"),   # it ends in a JMP
                    row(fall["func"], "fall", "0001f882", "fd2_play_palette_fade_in")):   # not the next function
            with self.assertRaises(ValueError, msg=bad):
                T.epilogue_marks(o, [bad["func"]], [bad])
        with self.assertRaises(ValueError):
            T.epilogue_marks(o, ["fd2_blit_rectangle"], [jmp])              # no row for the function
        with self.assertRaises(ValueError):                                   # the build has no JMP to that function
            T.epilogue_marks(r, [jmp["func"]], [row(jmp["func"], "fall", "0001d51d", "fd2_blit_rectangle")])

    def test_shared_epilogue_is_the_only_difference(self):
        """fd2_stop_and_free_spell_sfx_bank: the original leaves by a JMP into another function's
        epilogue, the build by its own. Without the record row the counts differ by that one
        instruction; with it they are equal and the row is reported as run; a row that never runs
        fails the spec."""
        body = ("snapshots idle %d\ncall fd2_stop_and_free_spell_sfx_bank\nstub fd2_play_sfx_with_handle\n"
                "stub free\ntrack fd2_stop_and_free_spell_sfx_bank\n" % CH)
        fn = "fd2_stop_and_free_spell_sfx_bank"
        plain = T.count(T.parse_spec("```timing\n%s```\n" % body, "t"), ["orig", "rebuild"],
                        TEST / "out" / "epi_plain", SNAP)
        self.assertFalse(plain["ok"])
        (m,) = plain["snapshots"][T.snap_name("idle", CH)]["compare"]["rebuild"][fn]["mismatch"]
        (a,), (b,) = m["a"], m["b"]
        self.assertEqual((a[0] - b[0], a[1], b[1]), (1, 0, 0))
        with_row = T.count(T.parse_spec("```timing\n%sepilogue %s\n```\n" % (body, fn), "t"), ["orig", "rebuild"],
                           TEST / "out" / "epi_row", SNAP)
        self.assertTrue(with_row["ok"])
        self.assertEqual(with_row["uncounted"], {fn + " jmp 0001d518": 1})
        self.assertEqual(with_row["functions"]["rebuild"][fn]["equal"], 1)
        # a row of a function the drivers never reach explains nothing: the spec fails
        blit = REPO / "tests" / "timing" / "blit_rectangle.md"
        text = blit.read_text(encoding="utf-8").replace("```timing\n", "```timing\nepilogue %s\n" % fn, 1)
        s = T.parse_spec(text, "t")
        snaps = spec_snaps(s)
        rep = T.count(s, ["orig", "rebuild"], TEST / "out" / "epi_unused", SNAP, snaps)
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["uncounted_never_run"], [fn + " jmp 0001d518"])

    def test_tail_merge_rows_against_the_code(self):
        """A tail-merge row of asm_align's record names one JMP of one side's function by its offset
        from the entry, its length and its target; all of it is checked against the code."""
        o, mg, asm = snap("orig", "idle"), snap(MERGE, "idle"), snap("asm", "idle")
        for n, row in enumerate(merge_rows(), 1):
            fn = row["func"]
            m = T.tailmerge_marks(mg, [fn], [row])
            self.assertEqual(list(m.values()), ["%s tailmerge rebuild %s" % (fn, row["offset"])])
            (a,) = m
            sym, _, off = row["detail"].partition("+")
            self.assertEqual(a - mg.lin(fn), int(row["offset"], 16))
            self.assertEqual(mg.ram[a], 0xE9)                         # a near JMP rel32 ...
            self.assertEqual(a + 5 + struct.unpack_from("<i", mg.ram, a + 1)[0],
                             mg.lin(sym) + int(off or "0", 16))       # ... to the recorded place
            self.assertNotEqual(sym, fn)                              # inside another function's body
            self.assertEqual(T.tailmerge_marks(o, [fn], [row]), {})   # the other side's row
            near = [i for i in T.function_flow(mg, fn) if i.address != a]
            other = max((i for i in near if i.address < a), key=lambda i: i.address)    # the instruction before it
            alt = dict(row, offset="+%x" % (other.address - mg.lin(fn)), length=str(other.size))
            for bad in (dict(row, offset="+%x" % (int(row["offset"], 16) + 1)),       # inside the JMP
                        dict(row, offset="+%x" % (int(row["offset"], 16) - 1)),
                        dict(row, length=str(int(row["length"]) + 1)),
                        dict(row, detail="%s+%x" % (sym, int(off or "0", 16) + 1)),   # not where it jumps
                        dict(row, detail=sym),
                        dict(row, detail=fn + "+" + off),                              # another symbol
                        dict(row, detail="fd2_no_such_function+" + off),
                        alt):                                                          # not a JMP there
                with self.assertRaises(ValueError, msg=(n, bad)):
                    T.tailmerge_marks(mg, [fn], [bad])
            self.assertNotEqual(other.mnemonic, "jmp")
            with self.assertRaises(ValueError):                       # the build without the merge: a stale row
                T.tailmerge_marks(asm, [fn], [row])
            with self.assertRaises(ValueError):                       # no row for the function
                T.tailmerge_marks(mg, [sym], [row])
            # a conditional jump is not a tail merge, whatever the row says of its place and target
            jcc = next((i for i in T.function_flow(mg, sym) if i.mnemonic.startswith("j")
                        and i.mnemonic != "jmp" and i.op_str.startswith("0x")), None)
            self.assertIsNotNone(jcc)
            t = int(jcc.op_str, 16) - mg.lin(sym)
            with self.assertRaises(ValueError):
                T.tailmerge_marks(mg, [sym], [dict(row, func=sym, offset="+%x" % (jcc.address - mg.lin(sym)),
                                                   length=str(jcc.size), detail="%s+%x" % (sym, t))])

    def tailmerge_spec(self, rows: list, extra: list = ()) -> tuple:
        """(spec text without and with the rows' tailmerge lines, the spec's file name): the battle
        spec that tracks the rows' functions."""
        fns = sorted({r["func"] for r in rows})
        for p in BATTLE_SPECS:
            text = p.read_text(encoding="utf-8")
            if set(fns) <= set(T.parse_spec(text, str(p)).tracks):
                plain = re.sub(r"^tailmerge .*\n", "", text, flags=re.M)
                lines = "".join("tailmerge %s\n" % f for f in fns + list(extra))
                return plain, plain.replace("```timing\n", "```timing\n" + lines, 1), p.stem
        self.fail("no battle spec tracks %s" % fns)

    def count_merge(self, text: str, name: str, records: Path = MERGE_RECORDS) -> dict:
        s = T.parse_spec(text, name)
        snaps = spec_snaps(s)
        real = T.TAILMERGES
        T.TAILMERGES = records
        try:
            return T.count(s, ["orig", MERGE], TEST / "out" / name, SNAP, snaps)
        finally:
            T.TAILMERGES = real

    def test_tail_merge_is_the_only_difference(self):
        """The merge build runs one JMP more per call of the function whose tail the compiler merged
        into another function's body. Without the spec's tailmerge line every call of it differs
        from the original by that one instruction, and so does every call of a tracked caller in
        which it ran; with the line all are equal and the JMP is reported with the times it ran.
        A named row that never runs fails the spec."""
        rows = merge_rows()
        fns = sorted({r["func"] for r in rows})
        plain_text, with_text, stem = self.tailmerge_spec(rows)
        plain = self.count_merge(plain_text, "merge_plain")
        self.assertFalse(plain["ok"])
        differing = dict.fromkeys(fns, 0)
        (key, e), = plain["snapshots"].items()
        if True:
            for fn, c in e["compare"][MERGE].items():
                for m in c["mismatch"]:
                    (a,), (b,) = m["a"], m["b"]
                    self.assertEqual((b[0] - a[0], a[1], b[1]), (1, a[1], a[1]), (fn, m))   # one instruction more
                    if fn in fns:
                        differing[fn] += 1
                if fn in fns:
                    self.assertEqual(len(c["mismatch"]), c["common"], fn)     # every call of it
                    self.assertGreater(c["common"], 0, fn)
        callers = [fn for fn, g in plain["functions"][MERGE].items() if fn not in fns and g["mismatch"]]
        self.assertTrue(callers)                # a tracked caller whose counts include the merged function
        with_row = self.count_merge(with_text, "merge_row")
        self.assertTrue(with_row["ok"])
        self.assertEqual(with_row["uncounted"],
                         {"%s tailmerge rebuild %s" % (r["func"], r["offset"]): differing[r["func"]] for r in rows})
        for fn, g in with_row["functions"][MERGE].items():
            self.assertEqual((g["mismatch"], g["equal"]), (0, plain["functions"][MERGE][fn]["common"]), fn)
        self.assertEqual(set(with_row["snapshots"][key]["drivers"]["orig"]["uncounted"]), set())
        # the other functions' counts are what they were: only the recorded JMP left the counts
        for side in ("orig", MERGE):
            a = plain["snapshots"][key]["drivers"][side]
            b = with_row["snapshots"][key]["drivers"][side]
            self.assertEqual(a["ins"] - b["ins"], sum(differing.values()) if side == MERGE else 0)
            self.assertEqual(a["rep"], b["rep"])
        # the same spec on the build without the merge: the named row does not hold there
        s = T.parse_spec(with_text, "t")
        snaps = spec_snaps(s)
        real = T.TAILMERGES
        T.TAILMERGES = MERGE_RECORDS
        try:
            with self.assertRaises(ValueError):
                T.count(s, ["orig", "asm"], TEST / "out" / "merge_stale", SNAP, snaps)
        finally:
            T.TAILMERGES = real
        # with the real record (no row for these functions) the line is refused as well
        if not any(r["func"] in fns for r in T.read_tailmerges()):
            with self.assertRaises(ValueError):
                T.count(s, ["orig", MERGE], TEST / "out" / "merge_norow", SNAP, snaps)
        # a row of a function the drivers never reach explains nothing: the spec fails
        blit = (REPO / "tests" / "timing" / "blit_rectangle.md").read_text(encoding="utf-8")
        lines = "".join("tailmerge %s\n" % f for f in fns)
        rep = self.count_merge(blit.replace("```timing\n", "```timing\n" + lines, 1), "merge_unused")
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["uncounted_never_run"],
                         sorted("%s tailmerge rebuild %s" % (r["func"], r["offset"]) for r in rows))

    def test_tail_merge_record_cannot_hide_a_difference(self):
        """A row that names an unconditional JMP both sides run (a loop's back jump inside the body
        the merged function jumps into) passes the check against the code, and the spec then fails:
        the counts differ by the times that JMP ran. Only a JMP the other side does not have comes
        out equal."""
        rows = merge_rows()
        _, with_text, _ = self.tailmerge_spec(rows)
        mg = snap(MERGE, "idle")
        row = rows[0]
        host = row["detail"].partition("+")[0]
        e = mg.lin(host)
        back = [i for i in T.function_flow(mg, host) if i.mnemonic == "jmp" and i.op_str.startswith("0x")
                and e <= int(i.op_str, 16) < i.address and int(i.op_str, 16) >= e + int(row["detail"].partition("+")[2], 16)]
        self.assertTrue(back)
        j = back[0]
        t = int(j.op_str, 16) - e
        rec = TEST / "tailmerge_wrong.tsv"
        rec.write_text(MERGE_RECORDS.read_text(encoding="utf-8").rstrip("\n") + "\n%s\ttailmerge\trebuild\t+%x\t%d\t%s\ttest\n" % (
            host, j.address - e, j.size, host + ("+%x" % t if t else "")), encoding="utf-8", newline="\n")
        text = with_text.replace("```timing\n", "```timing\ntailmerge %s\n" % host, 1)
        rep = self.count_merge(text, "merge_wrong", rec)
        self.assertFalse(rep["ok"])
        tag = "%s tailmerge rebuild +%x" % (host, j.address - e)
        self.assertGreater(rep["uncounted"][tag], 0)
        self.assertGreater(rep["functions"][MERGE][row["func"]]["mismatch"], 0)

    def test_register_move_rows(self):
        """A row names one MOV of one side's function; it is checked against the code, left out of
        the counts where it runs, and cannot make unequal counts pass: leaving out a MOV both
        sides have makes the counts differ by the times it ran."""
        fn = "fd2_blit_rectangle"
        o, r = snap("orig", "idle"), snap("rebuild", "idle")
        row = lambda side, at: {"func": fn, "side": side, "at": at, "judge": "agent", "note": "x"}
        body = T.function_flow(o, fn)
        mov = next(i for i in body if i.mnemonic == "mov")
        other = next(i for i in body if i.mnemonic != "mov")
        static = lambda i: i.address - o.lin(fn) + o.syms.addr(fn)
        m = T.allocation_marks(o, [fn], [row("orig", "%08x" % static(mov))])
        self.assertEqual(m, {mov.address: "%s orig %08x" % (fn, static(mov))})
        self.assertEqual(T.allocation_marks(r, [fn], [row("orig", "%08x" % static(mov))]), {})    # the other side's row
        rb = T.function_flow(r, fn)
        text = lambda i: ("%s %s" % (i.mnemonic, i.op_str)).strip()
        movs = [i for i in rb if i.mnemonic == "mov"]
        same = [i for i in movs if text(i) == text(movs[-1])]
        m = T.allocation_marks(r, [fn], [row("build", "%d:%s" % (len(same), text(movs[-1])))])
        self.assertEqual(list(m), [movs[-1].address])
        for bad_snap, bad in ((o, row("orig", "%08x" % static(other))), (o, row("orig", "%08x" % (static(mov) + 1))),
                              (r, row("build", "%d:%s" % (len(same) + 1, text(movs[-1])))),
                              (r, row("build", "1:mov no, such"))):
            with self.assertRaises(ValueError, msg=bad):
                T.allocation_marks(bad_snap, [fn], [bad])
        with self.assertRaises(ValueError):
            T.allocation_marks(o, ["fd2_blit_money_digit_sprite"], [row("orig", "%08x" % static(mov))])
        # end to end, with a record of the test's own: the spec of fd2_blit_rectangle passes as it is, and
        # fails once a MOV that both sides run is left out on the original's side only
        blit = REPO / "tests" / "timing" / "blit_rectangle.md"
        s = T.parse_spec(blit.read_text(encoding="utf-8").replace("```timing\n", "```timing\nallocation %s\n" % fn, 1), "t")
        snaps = spec_snaps(s)
        rec = TEST / "allocation_live.tsv"
        rec.write_text("\t".join(T.ALLOCATION_COLS) + "\n%s\torig\t%08x\tagent\ttest\n" % (fn, static(mov)),
                       encoding="utf-8", newline="\n")
        real = T.ALLOCATIONS
        T.ALLOCATIONS = rec
        try:
            rep = T.count(s, ["orig", "rebuild"], TEST / "out" / "alloc_wrong", SNAP, snaps)
        finally:
            T.ALLOCATIONS = real
        self.assertFalse(rep["ok"])
        self.assertGreater(rep["uncounted"]["%s orig %08x" % (fn, static(mov))], 0)
        self.assertGreater(rep["functions"]["rebuild"][fn]["mismatch"], 0)

    def test_portable_c_differs(self):
        """The portable C versions (the c side: src/ built with -DFD2_PORTABLE_C) do not count
        like the original: the compare must report mismatches (it sees what it is meant to
        see). The production build of the same src/ runs the assembly versions and matches."""
        p = REPO / "tests" / "timing" / "composite_battle_frame.md"
        s = T.parse_spec(p.read_text(encoding="utf-8"), str(p))
        self.assertEqual(T.snap([CH], ["c"], jobs=1, snap_dir=SNAP), [])
        rep = T.count(s, ["orig", "c", "rebuild"], TEST / "out" / "c_differs", SNAP, [("range", CH)])
        self.assertFalse(rep["ok"])
        for fn in ("fd2_tile_blit_24x24_passthrough", "fd2_tile_blit_24x24_remap"):
            self.assertGreater(rep["functions"]["c"][fn]["mismatch"], 0, fn)
            self.assertEqual(rep["functions"]["rebuild"][fn]["mismatch"], 0, fn)
            self.assertGreater(rep["functions"]["rebuild"][fn]["equal"], 0, fn)

    def test_counts_add_up_and_repeat(self):
        """Per-function attribution adds up to the driver totals, a tracked call never counts
        more than its driver, and running the same job again gives the same output."""
        p = REPO / "tests" / "timing" / "composite_battle_frame.md"
        s = T.parse_spec(p.read_text(encoding="utf-8"), str(p))
        sn = snap("orig", "range")
        outs = []
        for i in range(2):
            out, job = TEST / ("repeat%d.tsv" % i), TEST / ("repeat%d.job" % i)
            n, renders = T.write_job(s, sn, out, job)
            E.post_script(HERE / "CallCount.java", job.as_posix())
            outs.append(out.read_text(encoding="utf-8"))
            log = T.read_output(out, sn, renders)
            d = log["drivers"][0]
            self.assertEqual(sum(v[0] for v in log["functions"].values()), d["ins"])
            self.assertEqual(sum(v[1] for v in log["functions"].values()), d["rep"])
            self.assertEqual(d["ins"] + d["rep"], d["steps"])
            for c in log["calls"]:
                self.assertLessEqual(c["ins"], d["ins"])
            self.assertTrue(any(c["fn"] == "fd2_tile_blit_24x24_remap" for c in log["calls"]))
        self.assertEqual(strip_ms(outs[0]), strip_ms(outs[1]))

    def test_cached_original_equals_both(self):
        """Every battle spec: with the original's output from the shared cache, the report and the
        original's output (but the wall-clock ms) are the same as with both sides run."""
        for p in BATTLE_SPECS:
            with self.subTest(p.name):
                s = T.parse_spec(p.read_text(encoding="utf-8"), str(p))
                snaps = spec_snaps(s)
                got = {}
                for mode, both in (("both", True), ("first", False), ("cached", False)):
                    out = TEST / "out_cache" / mode / p.stem
                    rep = T.count(s, ["orig", asm_side(s)], out, SNAP, snaps, both=both)
                    got[mode] = (rep.pop("original"), rep, {
                        k: strip_ms((out / ("%s.orig.tsv" % T.snap_name(*k))).read_text(
                            encoding="utf-8")) for k in snaps})
                self.assertEqual(set(got["both"][0].values()), {"run"})
                self.assertTrue(set(got["first"][0].values()) <= {"cached", "produced"})
                self.assertEqual(set(got["cached"][0].values()), {"cached"})
                for mode in ("first", "cached"):
                    self.assertEqual(got[mode][1], got["both"][1], mode)
                    self.assertEqual(got[mode][2], got["both"][2], mode)

    def test_cached_original_survives_renames(self):
        """The original's output is kept by address: with every function renamed in the naming
        source (Ghidra is not changed) it still comes from the cache, and shows the new names,
        in the order CallCount.java writes them."""
        p = REPO / "tests" / "timing" / "composite_battle_frame.md"
        text = p.read_text(encoding="utf-8")
        s = T.parse_spec(text, str(p))
        exe, syms = LIVE["sides"]["orig"][0], LIVE["syms"]["orig"]
        order = sorted(syms.functions)
        # half of the names sort first, half last: the renamed output is in another order
        new = {n: ("a_" if i % 2 else "z_") + n for i, n in enumerate(order)}
        renamed = Y.Symbols({new[n]: a for n, a in syms.functions.items()}, syms.items)
        for n in sorted(set(s.tracks) | set(s.markers) | set(s.stubs)
                        | {st[1] for st in s.steps if st[0] == "call"}, key=len, reverse=True):
            text = re.sub(r"\b%s\b" % re.escape(n), new[n], text)
        rs = T.parse_spec(text, "renamed")
        outs, hows = {}, {}
        for tag, spec, sy in (("named", s, syms), ("renamed", rs, renamed)):
            sn = T.Snap("orig", "range", CH, exe, sy, SNAP)
            d = TEST / "rename" / tag
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(parents=True)
            n, renders = T.write_job(spec, sn, d / "out.tsv", d / "out.job")
            hows[tag] = T.callcount(sn, d / "out.job")
            outs[tag] = (d / "out.tsv").read_text(encoding="utf-8"), T.read_output(
                d / "out.tsv", sn, renders)
        self.assertIn(hows["named"], ("cached", "produced"))
        self.assertEqual(hows["renamed"], "cached")
        (a_text, a), (b_text, b) = outs["named"], outs["renamed"]
        ren = lambda x: new.get(x, x)
        self.assertEqual(b["calls"], [dict(c, fn=ren(c["fn"])) for c in a["calls"]])
        self.assertEqual(dict(b["functions"]), {ren(k): v for k, v in a["functions"].items()})
        self.assertEqual(b["stubs"], {"%s@%s" % (ren(k.split("@")[0]), k.split("@")[1]): v
                                      for k, v in a["stubs"].items()})
        self.assertTrue(any(c["fn"].startswith("a_") for c in b["calls"]))
        # the lines are what a run with the new names would write: name order within a frame
        groups = {}
        for r in (l.split("\t") for l in b_text.splitlines()):
            if r[0] == "F":
                groups.setdefault(tuple(r[:3]), []).append(r[3])
        self.assertTrue(groups)
        for g in groups.values():
            self.assertEqual(g, sorted(g))
        self.assertEqual(sorted(strip_ms(b_text).splitlines()), sorted(
            "\t".join(ren(x) if i in (2, 3) else x for i, x in enumerate(l.split("\t")))
            for l in strip_ms(a_text).splitlines()))


def strip_ms(text: str) -> str:
    """CallCount.java output without the wall-clock ms that ends each D line."""
    return "\n".join("\t".join(l.split("\t")[:-1]) if l.startswith("D") else l
                     for l in text.splitlines())


# --- frame loops -----------------------------------------------------------------------------

class CommandTest(unittest.TestCase):
    """The command line (nothing is run: count and snap are replaced)."""

    def test_count_on_chapters_of_the_spec(self):
        d = TEST / "command"
        d.mkdir(parents=True, exist_ok=True)
        spec = d / "s.md"
        spec.write_text("```timing\nsnapshots idle 2-4\ncall f 0\ntrack g arg0:v\n```\n", encoding="utf-8")
        with mock.patch.object(T, "count", return_value={"ok": True}) as count, \
                mock.patch.object(T, "print_report"):
            self.assertEqual(T.main(["count", str(spec), "--chapters", "3,9"]), 0)
            self.assertEqual(count.call_args.kwargs["snapshots"], [("idle", 3)])
            count.reset_mock()
            # a chapter the spec has no snapshot of: refused, not the whole spec instead
            with self.assertRaisesRegex(SystemExit, "no snapshot of chapter.* 9"):
                T.main(["count", str(spec), "--chapters", "9"])
            count.assert_not_called()

    def test_snap_sides(self):
        for text, sides in (("old=C:/x/FD2.EXE,C:/x/fd2.map", ["old=C:/x/FD2.EXE,C:/x/fd2.map"]),
                            ("orig,rebuild,c", ["orig", "rebuild", "c"]),
                            ("orig;old=a.exe,a.map;c", ["orig", "old=a.exe,a.map", "c"])):
            with self.subTest(text), mock.patch.object(T, "snap", return_value=[]) as snap:
                self.assertEqual(T.main(["snap", "--sides", text]), 0)
                self.assertEqual(snap.call_args.args[1], sides)

    def test_missing_side_names_the_command_that_snaps_it(self):
        with self.assertRaisesRegex(RuntimeError, r"run `timing\.py snap --sides c` first"):
            T.count(T.parse_spec("```timing\nsnapshots idle 2\ncall f 0\ntrack g arg0:v\n```\n", "t"),
                    ["orig", "c"], TEST / "command" / "out", snap_dir=TEST / "command" / "none")


class FrameLoopsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = T.loops(["fd2_tile_blit_24x24_passthrough", "fd2_tick_cast_anim_blaze",
                           "fd2_ani_decoder_decode_frame_bytes",
                           "fd2_ani_decoder_chunk_palette_fill_byte"], TEST / "loops.tsv")

    def test_readers_match_src(self):
        """Every src/ function that reads the BIOS tick (BIOS_TICK_WORD) is a
        tick reader, and the CRT's delay() is a DOS-time reader."""
        readers = {r[0]: r for r in self.res["readers"]}
        src = set()
        for p in (REPO / "src").rglob("*.c"):
            text = p.read_text(encoding="latin-1")
            for m in re.finditer(r"^[A-Za-z_][\w \*]*?\b(fd2_\w+|main)\s*\([^;{]*\)\s*\{", text, re.M):
                body = text[m.end():text.find("\n}", m.end())]
                if "BIOS_TICK_WORD" in body:
                    src.add(m.group(1))
        self.assertTrue(src)
        for n in src:
            self.assertIn(n, readers, n)
            self.assertIn("tick", readers[n][1], n)
        self.assertIn("dostime", readers["__delay"][1])
        self.assertEqual(readers["__delay"][2], "wait")
        self.assertEqual(readers["fd2_wait_one_bios_tick"][2], "wait")

    def test_loops(self):
        t = self.res["targets"]
        rows = t["fd2_tile_blit_24x24_passthrough"]
        # src/input/input.c fd2_wait_for_input_v2: the keyboard wait loop redraws the battle
        # frame on every tick change
        mine = [r for r in rows if r["loop_function"] == "fd2_wait_for_input_v2"]
        self.assertEqual(len(mine), 1)
        self.assertEqual(mine[0]["reach"], "direct")
        self.assertEqual(mine[0]["via_tick"], "self")
        self.assertTrue(mine[0]["via_target"].startswith("fd2_composite_battle_frame@"))
        self.assertTrue(mine[0]["via_target"].endswith(">fd2_tile_blit_24x24_passthrough"))
        reach = [r["reach"] for r in rows]
        self.assertEqual(reach, sorted(reach))                # direct rows first
        # src/gfx/rndscene.c: no direct caller, reached through the spell-cast phase handler
        # table; the loops holding the table call reach it with a table hop marked "~"
        aura = t["fd2_tick_cast_anim_blaze"]
        self.assertTrue(aura)
        self.assertTrue(all("~" in r["via_target"] for r in aura))
        # the ANI chunk handlers are only entries of the decoder's call table (0x36CBC)
        fill = [r for r in t["fd2_ani_decoder_chunk_palette_fill_byte"]
                if r["loop_function"] == "fd2_play_ani_file_animation_sequence"]
        self.assertEqual(len(fill), 1)
        self.assertEqual(fill[0]["via_target"].split("@")[0], "fd2_ani_decoder_decode_frame_bytes")
        self.assertTrue(fill[0]["via_target"].endswith("~>fd2_ani_decoder_chunk_palette_fill_byte"))
        # src/anim/anispell.c: the frame loop decodes a frame, then calls the CRT's delay, whose
        # entry is a JMP to __delay (a tail call, followed as a call edge)
        ani = [r for r in t["fd2_ani_decoder_decode_frame_bytes"]
               if r["loop_function"] == "fd2_play_ani_file_animation_sequence"]
        self.assertEqual(len(ani), 1)
        self.assertEqual(ani[0]["reach"], "direct")
        self.assertEqual(ani[0]["via_tick"].split("@")[0], "delay")
        self.assertTrue(ani[0]["via_tick"].endswith(">__delay"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
