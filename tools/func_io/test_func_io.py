"""Tests for the input/output differential: func_io.py and FuncIo.java.

    python tools/func_io/test_func_io.py

Needs DOSBox-X, Watcom, LLVM (the key injector) and the live Ghidra with FD2.LE open. Every run
builds from src/ the rebuild (the hand-assembly functions' asm versions) and its -DFD2_PORTABLE_C
build (side c: their portable C versions), and the prototype hand-assembly build
(tools/src_ghidra_refine/proto_asmalign_build.py asm: an asm version of every function tests/func_io/
calls, given to the tool as side asm=EXE,MAP), and snaps CH02 and every chapter a battle spec
starts from on the original (from the shared cache when it has them) and on the three builds into
an emptied workspace/func_io/test/; nothing is assumed to exist there.

What the tools produce is checked against data they do not use: the emulator against
hand-assembled code whose effects are known (hashes computed here), the copied inputs against the
emulator's own hash of the bytes behind each logged pointer (CallCount.java), the static names
against tools/asm_align's map reader, the input checks against the snapshots' own bytes, and the
compare against records and inputs it must reject.
"""
from __future__ import annotations

import gzip
import hashlib
import re
import shutil
import struct
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import func_io as F  # noqa: E402

T, E = F.T, F.E
TEST = REPO / "workspace" / "func_io" / "test"
SNAP = TEST / "snap"
CH = 2
SIDES = ["orig", "c", "asm", "rebuild"]
LIVE = {}
SPECS = [p for p in sorted((REPO / "tests" / "func_io").glob("*.md")) if p.name != "_index.md"]
# the specs that start from a battle snapshot: the real runs below snap their chapters on every
# side and run on them; a spec on a state snapshot taken to order needs that snapshot of every side
# (tools/state_snap/test_state_snap.py tests opening one)
BATTLE_SPECS = [p for p in SPECS
                if F.parse_spec(p.read_text(encoding="utf-8"), str(p)).snapshot[0] in T.STATES]
PROTO = REPO / "tools" / "src_ghidra_refine" / "proto_asmalign_build.py"
sys.path.insert(0, str(PROTO.parent))
sys.path.insert(0, str(REPO / "tools" / "asm_align"))
import proto_asmalign_build as pb  # noqa: E402
import asm_align  # noqa: E402


def proto_side() -> str:
    """Build the prototype hand-assembly copy of src/; its side text for the tool."""
    r = subprocess.run([sys.executable, str(PROTO), "asm"], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("prototype build failed: %s" % (r.stdout + r.stderr)[-1500:])
    return pb.side_text("asm")


def called(spec: F.Spec) -> set:
    """The functions a spec's cases call."""
    return {s[1] if s[0] == "call" else s[4] for c in spec.cases for s in c.steps if s[0] in ("call", "ani")}


def setUpModule():
    unittest.enterModuleContext(pb.hold())      # the prototype build is read until the last test
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    texts = [proto_side() if s == "asm" else s for s in SIDES]
    # CH for the tests on one snapshot, and every chapter a battle spec starts from
    chapters = sorted({CH} | {F.parse_spec(p.read_text(encoding="utf-8"), str(p)).snapshot[1]
                              for p in BATTLE_SPECS})
    failed = T.snap(chapters, texts, jobs=3, snap_dir=SNAP)
    if failed:
        raise RuntimeError("snap failed: %s" % failed)
    stored = {s: T.stored_side(s, SNAP, "func_io.py snap") for s in SIDES}
    syms = T.side_symbols(stored, TEST)
    LIVE["stored"] = stored
    LIVE["snaps"] = {s: T.Snap(s, "range", CH, stored[s][0], syms[s], SNAP) for s in SIDES}


def side(name: str, spec: F.Spec) -> F.Side:
    st = LIVE["stored"][name]
    return F.Side(name, LIVE["snaps"][name], F.map_statics(st[1], st[0]), spec)


def fnv(data: bytes) -> str:
    h = 0xcbf29ce484222325
    for b in data:
        h = ((h ^ b) * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    return "%016x" % h


def content_hash(data: bytes) -> str:
    """FuncIo.java's buffer hash, computed here from the whole buffer: FNV-1a over (offset LE32,
    value) of every nonzero byte."""
    h = 0xcbf29ce484222325
    for off, b in enumerate(data):
        if b:
            for x in struct.pack("<I", off) + bytes([b]):
                h = ((h ^ x) * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    return "%016x" % h


# --- the emulator on hand-assembled code -----------------------------------------------------

CODE = 0x200000
ESP = 0x100000
DATA = 0x300000
BUF0 = F.buf_addr(0)
BUF1 = F.buf_addr(1)

# copy(src, dst, n): rep movsb, EBX clobbered, returns 0x1234
COPY = (b"\x8B\x74\x24\x04\x8B\x7C\x24\x08\x8B\x4C\x24\x0C\xF3\xA4"
        b"\xBB\x55\x00\x00\x00\xB8\x34\x12\x00\x00\xC3")
# touch(): al = [DATA]; [DATA+0x10] = al; ret 8
TOUCH = b"\xA0" + struct.pack("<I", DATA) + b"\xA2" + struct.pack("<I", DATA + 0x10) + b"\xC2\x08\x00"
# readback(): eax = [DATA+0x10]; ret
READBACK = b"\xA1" + struct.pack("<I", DATA + 0x10) + b"\xC3"
PUSHER = b"\x6A\x77\x58\xC3"                  # push 0x77; pop eax; ret
STALE = b"\x8B\x44\x24\xFC\xC3"               # mov eax,[esp-4]; ret
SWI = b"\xCD\x21\xC3"                         # int 21h
SPIN = b"\xEB\xFE"                            # jmp $
# tick(): push esi; xor eax,eax; mov esi,0x46c; lodsw; pop esi; ret -- reads the BIOS data area
TICK = b"\x56\x31\xC0\xBE\x6C\x04\x00\x00\x66\xAD\x5E\xC3"
# kbd(): ax = [0x41a]; [0x41c] = ax; ret -- reads and writes the BIOS data area
KBD = b"\x66\xA1\x1A\x04\x00\x00\x66\xA3\x1C\x04\x00\x00\xC3"
# outs(): mov dx,0x3c8; mov al,5; out dx,al; inc dx; mov al,0x3f; out dx,al; out 0x80,al;
#         mov ax,0x1234; out dx,ax; mov eax,0x89abcdef; out dx,eax; ret
OUTS = (b"\x66\xBA\xC8\x03\xB0\x05\xEE\x66\x42\xB0\x3F\xEE\xE6\x80"
        b"\x66\xB8\x34\x12\x66\xEF\xB8\xEF\xCD\xAB\x89\xEF\xC3")
INB = b"\x66\xBA\xC9\x03\xEC\xC3"            # mov dx,0x3c9; in al,dx; ret
FUNCS = {"copy": COPY, "touch": TOUCH, "readback": READBACK, "pusher": PUSHER, "stale": STALE,
         "swi": SWI, "spin": SPIN, "tick": TICK, "kbd": KBD, "outs": OUTS, "inb": INB}


def synth_ram() -> Path:
    d = TEST / "synthetic"
    d.mkdir(parents=True, exist_ok=True)
    p = d / "synth.ram.gz"
    if not p.exists():
        ram = bytearray(T.RAM_SIZE)
        for i, code in enumerate(FUNCS.values()):
            ram[CODE + 0x100 * i:CODE + 0x100 * i + len(code)] = code
        ram[DATA] = 0x5A
        with gzip.open(p, "wb") as f:
            f.write(bytes(ram))
    return p


def entry(name: str) -> int:
    return CODE + 0x100 * list(FUNCS).index(name)


def run_synth(name: str, cases: list, maxsteps: int = 100000) -> dict:
    """cases: [(case name, [directive lines])]; returns func_io.read_output of FuncIo.java."""
    d = TEST / "synthetic"
    out, job = d / (name + ".tsv"), d / (name + ".job")
    lines = ["ram %s" % synth_ram().as_posix(), "out %s" % out.as_posix(), "esp %x" % ESP,
             "maxsteps %d" % maxsteps, "norecord %x %x" % (ESP - 0x1000, ESP + 0x100),
             "norecord %x %x" % (CODE, CODE + 0x10000)]
    for cname, body in cases:
        lines.append("case %s" % cname)
        lines += body
    job.write_text("\n".join(lines) + "\n", encoding="utf-8")
    console = E.post_script(HERE / "FuncIo.java", job.as_posix())
    assert "FuncIo cases=" in console, console[-500:]
    return F.read_output(out)


class EmulatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src = bytes(range(256)) * 2
        p = TEST / "synthetic" / "src.bin"
        synth_ram()
        p.write_bytes(src)
        cls.src = src
        cls.rec = run_synth("main", [
            ("copy", ["hash %x %x" % (BUF1, F.BUF_STRIDE), "load %x %s" % (BUF0, p.as_posix()),
                      "call %x %x,%x,%x" % (entry("copy"), BUF0, BUF1, 0x100)]),
            ("past", ["hash %x %x" % (BUF1, F.BUF_STRIDE), "load %x %s" % (BUF0, p.as_posix()),
                      "call %x %x,%x,%x" % (entry("copy"), BUF0, BUF1, 0x210)]),
            ("zeroin", ["input %x %x" % (BUF0, 0x1000),
                        "call %x %x,%x,%x" % (entry("copy"), BUF0, BUF1, 0x300)]),
            ("overrun", ["hash %x f0" % BUF1, "load %x %s" % (BUF0, p.as_posix()),
                         "call %x %x,%x,%x" % (entry("copy"), BUF0, BUF1, 0x100)]),
            ("twice", ["load %x %s" % (BUF0, p.as_posix())]
             + ["call %x %x,%x,%x" % (entry("copy"), BUF0, BUF1, 0x100)] * 2),
            ("touch", ["call %x 1,2" % entry("touch"), "peek %x 1 out" % (DATA + 0x10),
                       "call %x -" % entry("readback")]),
            ("independent", ["call %x -" % entry("readback")]),
            ("push", ["call %x -" % entry("pusher")]),
            ("stale", ["call %x -" % entry("stale")]),
            ("swi", ["call %x -" % entry("swi"), "call %x -" % entry("readback")]),
            ("spin", ["call %x -" % entry("spin")]),
            ("outs", ["call %x -" % entry("outs"), "call %x -" % entry("readback"),
                      "call %x -" % entry("outs")]),
            ("no_outs", ["call %x -" % entry("readback")]),
            ("inb", ["call %x -" % entry("inb"), "call %x -" % entry("readback")]),
        ] + cls.bda_cases(), maxsteps=1000)

    @classmethod
    def bda_cases(cls) -> list:
        """The job lines func_io itself writes for a spec's `bda` steps (write_job is not given a
        snapshot here: the lines of its cases are taken from a spec built without one)."""
        spec = F.parse_spec(spec_text(
            "snapshot range 2\n"
            "case bda_unset\ncall tick\n"
            "case bda_set\nbda 0x46C 0x65 0x06\ncall tick\nbda 0x46C 0x78 0x06\ncall tick\n"
            "case bda_after\ncall tick\n"
            "case bda_kbd\nbda 0x41A 0x2E 0x00\ncall kbd\n"), "bda")
        d = TEST / "synthetic"
        out = []
        for c in F.build_cases(spec, None, d):
            lines = []
            for s in c.steps:
                if s[0] == "load":
                    p = d / ("bda_%s_%d.bin" % (c.name, len(lines)))
                    p.write_bytes(s[2])
                    lines.append("load %x %s" % (s[1], p.as_posix()))
                else:
                    lines.append("call %x -" % entry(s[1]))
            out.append((c.name, lines))
        return out

    def test_bios_data_area_bytes_a_case_sets(self):
        # not set: the two bytes are live-in (unnamed RAM, which compare_case refuses)
        r = self.rec["bda_unset"]
        self.assertEqual((r["calls"][0]["eax"], r["R"], r["W"]), (0, {0x46C: 0, 0x46D: 0}, {}))
        # set: the function reads what the case put there, no live-in, nothing written; the
        # second `bda` of the case replaces the first before the second call
        r = self.rec["bda_set"]
        self.assertEqual([c["eax"] for c in r["calls"]], [0x665, 0x678])
        self.assertEqual([c["saved"] for c in r["calls"]], [list(F.SAVED_IN)] * 2)
        self.assertEqual((r["R"], r["W"], r["P"]), ({}, {}, (0, None)))
        # the bytes are put back after the case
        r = self.rec["bda_after"]
        self.assertEqual((r["calls"][0]["eax"], r["R"]), (0, {0x46C: 0, 0x46D: 0}))
        # the write of the tail word is recorded; the head the case set is no live-in
        r = self.rec["bda_kbd"]
        self.assertEqual((r["R"], r["W"]), ({}, {0x41C: 0x2E, 0x41D: 0}))

    def test_copy(self):
        c = self.rec["copy"]["calls"]
        self.assertEqual(len(c), 1)
        c = c[0]
        self.assertEqual((c["status"], c["eax"], c["esp"], c["steps"]), ("ok", 0x1234, 4, 7 + 0x100))
        # EBX clobbered, ESI / EDI left past the copy, EBP kept
        self.assertEqual(c["saved"], [0x55, BUF0 + 0x100, BUF1 + 0x100, F.SAVED_IN[3]])
        self.assertEqual(c["hashes"], [content_hash(self.src[:0x100] + bytes(F.BUF_STRIDE - 0x100))])
        # the zero bytes of the source (offset 0, 0x100) count only as absent: one byte moved
        # gives another hash
        self.assertNotEqual(content_hash(bytes([0, 1])), content_hash(bytes([1, 0])))
        self.assertEqual(self.rec["copy"]["P"], (0, None))
        self.assertEqual((self.rec["copy"]["W"], self.rec["copy"]["R"]), ({}, {}))

    def test_reads_past_the_input(self):
        # 0x200 bytes loaded, 0x210 read: 0x10 not provided, from BUF0 + 0x200
        self.assertEqual(self.rec["past"]["P"], (0x10, BUF0 + 0x200))
        # an input range counts as provided
        self.assertEqual(self.rec["zeroin"]["P"], (0, None))

    def test_writes_outside_the_buffers(self):
        # the destination is no declared (hashed) buffer: every byte written there is counted
        self.assertEqual(self.rec["zeroin"]["X"], (0x300, BUF1))
        # a buffer declared shorter than what is written: the bytes past its end
        self.assertEqual(self.rec["overrun"]["X"], (0x10, BUF1 + 0xF0))
        # a byte written twice counts once, and in the next case the count starts again
        self.assertEqual(self.rec["twice"]["X"], (0x100, BUF1))
        for name in ("copy", "past", "touch", "push"):
            self.assertEqual(self.rec[name]["X"], (0, None), name)

    def test_ram_reads_writes_and_peek(self):
        r = self.rec["touch"]
        self.assertEqual([(c["status"], c["esp"]) for c in r["calls"]], [("ok", 12), ("ok", 4)])
        # the later call reads 4 bytes: the one the case wrote is no live-in, the other 3 are
        self.assertEqual(r["R"], {DATA: 0x5A, DATA + 0x11: 0, DATA + 0x12: 0, DATA + 0x13: 0})
        self.assertEqual(r["W"], {DATA + 0x10: 0x5A})
        self.assertEqual(r["G"], {"out": "5a"})
        self.assertEqual(r["calls"][1]["eax"], 0x5A)

    def test_cases_are_independent(self):
        # the previous case's RAM write and stack write are undone
        self.assertEqual(self.rec["independent"]["calls"][0]["eax"], 0)
        self.assertEqual(self.rec["independent"]["R"], {DATA + 0x10 + k: 0 for k in range(4)})
        self.assertEqual(self.rec["push"]["calls"][0]["eax"], 0x77)
        self.assertEqual(self.rec["stale"]["calls"][0]["eax"], 0)

    def test_out_is_recorded_and_in_stops(self):
        # an OUT is the function's output: port, operand size and value in the order executed,
        # the run goes on (the calls after it run too); the list is the case's, not the call's
        once = [(0x3C8, 1, 0x05), (0x3C9, 1, 0x3F), (0x80, 1, 0x3F), (0x3C9, 2, 0x1234),
                (0x3C9, 4, 0x89ABCDEF)]
        r = self.rec["outs"]
        self.assertEqual([c["status"] for c in r["calls"]], ["ok"] * 3)
        self.assertEqual(r["calls"][0]["steps"], 12)
        self.assertEqual(r["O"], once * 2)
        # the next case starts with none
        self.assertEqual(self.rec["no_outs"]["O"], [])
        self.assertEqual(self.rec["copy"]["O"], [])
        # nothing can answer an IN: the case stops there
        s = self.rec["inb"]["calls"]
        self.assertEqual(len(s), 1)
        self.assertTrue(s[0]["status"].startswith("io@%x" % (entry("inb") + 4)), s[0]["status"])
        self.assertEqual(self.rec["inb"]["O"], [])

    def test_stops(self):
        s = self.rec["swi"]["calls"]
        self.assertEqual(len(s), 1)          # the case stops at the first call that is not ok
        self.assertTrue(s[0]["status"].startswith("swi@"), s[0]["status"])
        self.assertTrue(self.rec["spin"]["calls"][0]["status"].startswith("maxsteps@"))


# --- spec ------------------------------------------------------------------------------------

def spec_text(body: str) -> str:
    return "```funcio\n%s\n```\n" % body


class SpecTest(unittest.TestCase):
    def test_specs_parse(self):
        self.assertTrue(SPECS)
        for p in SPECS:
            F.parse_spec(p.read_text(encoding="utf-8"), str(p))

    def test_index_lists_every_spec_once(self):
        d = REPO / "tests" / "func_io"
        rows = re.findall(r"^\| `([^`]+\.md)` \|", (d / "_index.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual(sorted(rows), sorted(p.name for p in d.glob("*.md") if p.name != "_index.md"))

    def test_bad_specs(self):
        ok = "snapshot range 2\ncase a\nbuf 0 zero\ncall f buf0 4"
        F.parse_spec(spec_text(ok), "ok")
        bad = [
            "case a\nbuf 0 zero\ncall f buf0",                      # no snapshot
            "snapshot busy 2\ncase a\ncall f 1",                    # unknown state
            "snapshot range 2-3\ncase a\ncall f 1",                 # two chapters
            "snapshot range 2\nsnapshot idle 2\ncase a\ncall f 1",  # two snapshots
            "snapshot range 2",                                     # no cases
            "snapshot range 2\ncase a\nbuf 0 zero",                 # a case that calls nothing
            "snapshot range 2\ncase a\ncall f buf1",                # undeclared buffer
            "snapshot range 2\ncase a\ncall f &data_fd2_x",         # a side-specific argument
            "snapshot range 2\ncase a\ncase a\ncall f 1",           # duplicate case
            "snapshot range 2\ncase a\nbuf 0 zero\nbuf 0 zero\ncall f buf0",
            "snapshot range 2\ncase a\nbuf 0 snap 0 &x\ncall f buf0",
            "snapshot range 2\ncall f 1",                           # call outside a case
            "snapshot range 2\nlog g 0",                            # log without from
            "snapshot range 2\nfrom f value",                       # from without log
            "snapshot range 2\nlog g 0\nfrom f valu",               # bad argument spec
            "snapshot range 2\nlog g 0\nfrom f copy:0",
            "snapshot range 2\nlog g 0\nfrom f value\nfrom f value",
            "snapshot range 2\nlog g 0\nfrom f zero\nvary f 0 1",   # vary a buffer argument
            "snapshot range 2\nlog g 0\nfrom f value\nvary f 1 1",  # vary past the arguments
            "snapshot range 2\nlog g 0\nfrom f value\nvary h 0 1",  # vary without from
            "snapshot range 2\ncase a\ncall f 1\nreturns f 12",
            "snapshot range 2\ncase a\ncall f 1\nreturns f ptr",
            "snapshot range 2\ncase a\ncall f 1\nreturns f pointer 32",
            "snapshot range 2\ncase a\ncall f 1\nreturns f pointer\nreturns f value",
            "snapshot range 2\ncase a\ncall f 1\nreturns f void\nreturns f value",
            "snapshot range 2\ncase a\ncall f 1\npointer x",
            "snapshot range 2\ncase a\ncall f 1\nglobal x 0",
            "snapshot range 2\ncase a\ncall f 1\nfrobnicate",
            "snapshot range 2\nsame s 4 a\ncase a\ncall f 1",      # same: one name only
            "snapshot range 2\nsame s 0 a b\ncase a\ncall f 1",    # no length
            "snapshot range 2\nsame s 4 a b\nsame s 4 c d\ncase a\ncall f 1",  # the token twice
            "snapshot range 2\nsame s 4 a+x b\ncase a\ncall f 1",  # a bad offset
            "snapshot range 2\nbda 0x46C 1\ncase a\ncall f 1",     # bda outside a case
            "snapshot range 2\ncase a\nbda 0x46C\ncall f 1",       # no bytes
            "snapshot range 2\ncase a\nbda 0x3FF 1\ncall f 1",     # below the BIOS data area
            "snapshot range 2\ncase a\nbda 0x4FF 1 2\ncall f 1",   # runs past its end
            "snapshot range 2\ncase a\nbda 0x46C 0x100\ncall f 1", # not a byte
            "snapshot range 2\ncase a\nbda 0x46C 1",               # a case that calls nothing
            "snapshot range 2\ndat a.dat 0 buf0\ncase a\nbuf 0 empty\ncall f buf0",  # dat outside a case
            "snapshot range 2\ncase a\nbuf 0 empty\ndat a.dat buf0\ncall f buf0",    # no index
            "snapshot range 2\ncase a\nbuf 0 empty\ndat a.dat x buf0\ncall f buf0",  # not a number
            "snapshot range 2\ncase a\nbuf 0 empty\ndat a.dat 0 0\ncall f buf0",     # no buffer
            "snapshot range 2\ncase a\ndat a.dat 0 buf0\ncall f 1",          # undeclared buffer
            "snapshot range 2\ncase a\nbuf 0 empty\ndat a.dat 0 buf0",       # a case that calls nothing
            "snapshot range 2\nset data_fd2_x 1\ncase a\ncall f 1",          # set outside a case
            "snapshot range 2\ncase a\nset data_fd2_x\ncall f 1",            # no bytes
            "snapshot range 2\ncase a\nset data_fd2_x 0x100\ncall f 1",      # not a byte
            "snapshot range 2\ncase a\nset data_fd2_x+y 1\ncall f 1",        # a bad offset
            "snapshot range 2\ncase a\nset _STACKLOW 1\ncall f 1",           # no game global
            "snapshot range 2\ncase a\nset 0x60000 1\ncall f 1",             # an address, no name
            "snapshot range 2\ncase a\nset data_fd2_x 1",                    # a case that calls nothing
        ]
        for b in bad:
            with self.assertRaises(ValueError, msg=b):
                F.parse_spec(spec_text(b), "bad")

    def test_bda(self):
        s = F.parse_spec(spec_text("snapshot range 2\ncase a\nbda 0x46C 0x65 6\ncall f\n"
                                   "bda 0x4FF 0xFF\ncall f 1"), "b")
        self.assertEqual(s.cases[0].steps, [("bda", 0x46C, b"\x65\x06"), ("call", "f", []),
                                            ("bda", 0x4FF, b"\xFF"), ("call", "f", ["1"])])
        # in the case, the bytes are loaded at the address itself, in the order written
        c = F.build_cases(s, None, TEST)[0]
        self.assertEqual(c.steps, [("load", 0x46C, b"\x65\x06"), ("call", "f", []),
                                   ("load", 0x4FF, b"\xFF"), ("call", "f", [1])])
        self.assertEqual((F.BDA_LO, F.BDA_HI), (0x400, 0x500))

    def test_set(self):
        s = F.parse_spec(spec_text("snapshot range 2\ncase a\nset data_fd2_x 0x8D 2\ncall f\n"
                                   "set data_fd2_y+3 0xFF\ncall f 1"), "s")
        steps = [("set", "data_fd2_x", 0, b"\x8D\x02"), ("call", "f", []),
                 ("set", "data_fd2_y", 3, b"\xFF"), ("call", "f", ["1"])]
        self.assertEqual(s.cases[0].steps, steps)
        # the case keeps the name: every side loads the bytes at its own address of the global
        c = F.build_cases(s, None, TEST)[0]
        self.assertEqual(c.steps, [steps[0], ("call", "f", []), steps[2], ("call", "f", [1])])

    def test_dat(self):
        s = F.parse_spec(spec_text("snapshot range 2\ncase a\nbuf 1 empty\ndat fd2_game_files/FIGANI.DAT 0x3 buf1\n"
                                   "call f buf1+8\ndat fd2_game_files/FIGANI.DAT 4 buf1\ncall f buf1"), "d")
        self.assertEqual(s.cases[0].steps, [
            ("dat", "fd2_game_files/FIGANI.DAT", 3, 1), ("call", "f", ["buf1+8"]),
            ("dat", "fd2_game_files/FIGANI.DAT", 4, 1), ("call", "f", ["buf1"])])
        # each resource is the piece of the archive between two entries of its offset table,
        # loaded where the spec has it
        d = (T.shared_cache.game_dir() / "FIGANI.DAT").read_bytes()
        at = struct.unpack_from("<3I", d, 6 + 4 * 3)
        self.assertLess(at[0], at[1])
        steps = F.build_cases(s, None, TEST)[0].steps
        self.assertEqual(steps, [("load", BUF1, d[at[0]:at[1]]), ("call", "f", [BUF1 + 8]),
                                 ("load", BUF1, d[at[1]:at[2]]), ("call", "f", [BUF1])])

    def test_a_from_function_the_drivers_never_call_is_refused(self):
        s = F.parse_spec(spec_text("snapshot range 2\nlog drive\nfrom f value\nfrom g\nfrom h value\n"
                                   "case own\ncall h 1"), "n")
        # the log is the emulator's; here it says what the driver called
        with mock.patch.object(F, "logged_calls", return_value={"f": [[7], [7]], "g": [[]], "h": [[2]]}):
            self.assertEqual([c.name for c in F.build_cases(s, None, TEST)], ["f#0", "g#0", "h#0", "own"])
        # one or more without a call: refused by name, although every other function has cases
        with mock.patch.object(F, "logged_calls", return_value={"f": [[7]], "g": [], "h": []}):
            with self.assertRaisesRegex(ValueError, r"never call.*\bg, h$"):
                F.build_cases(s, None, TEST)

    def test_code_span_runs_to_the_end_of_the_last_page(self):
        class Code:
            runtime_base, size = 0x1C6000, 0x3EBD9
        self.assertEqual(F.code_span(Code), (0x1C6000, 0x205000))
        Code.size = 0x3F000
        self.assertEqual(F.code_span(Code), (0x1C6000, 0x205000))
        Code.size = 0x3F001
        self.assertEqual(F.code_span(Code), (0x1C6000, 0x206000))

    def test_same(self):
        s = F.parse_spec(spec_text("snapshot range 2\nsame script 0xB52 o_name r_name+4\n"
                                   "same t 8 o+0x10 r\ncase a\ncall f 1"), "s")
        self.assertEqual(s.sames, [("script", 0xB52, ("o_name", 0), ("r_name", 4)),
                                   ("t", 8, ("o", 0x10), ("r", 0))])

    def test_call_args(self):
        self.assertEqual(F.call_arg("buf2+0x10"), T.RAM_SIZE + 2 * T.BUF_STRIDE + 0x10)
        self.assertEqual(F.call_arg("64000"), 64000)
        s = F.parse_spec(spec_text("snapshot range 2\npointer t+8 3\ncase a\ncall f 1"), "p")
        self.assertEqual(s.pointers, {("t", 8), ("t", 12), ("t", 16)})

    def test_returns(self):
        s = F.parse_spec(spec_text("snapshot range 2\nreturns p pointer\nreturns v void\nreturns b 8\n"
                                   "returns w value\ncase a\ncall p 1"), "r")
        self.assertEqual(s.returns, {"p": F.POINTER, "v": 0, "b": 8, "w": 32})
        # the pointer mark is no bit count
        self.assertNotIn(F.POINTER, E.RETURN_BITS.values())


# --- cases from the original's frame -----------------------------------------------------------

class CaseTest(unittest.TestCase):
    def test_copied_inputs_are_the_bytes_behind_the_pointers(self):
        spec = F.parse_spec((REPO / "tests" / "func_io" / "battle_frame_blits.md").read_text(encoding="utf-8"), "blits")
        snap = LIVE["snaps"]["orig"]
        out = TEST / "cases"
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        cases = F.build_cases(spec, snap, out)
        # the emulator's own hash of the 0x400 bytes behind every logged source pointer
        tspec = T.Spec(snapshots=[spec.snapshot], steps=[("call", fn, a) for fn, a in spec.logs],
                       tracks={x.fn: ["arg0:h0x400", "arg0:v"] for x in spec.froms})
        n, renders = T.write_job(tspec, snap, out / "h.tsv", out / "h.job")
        E.post_script(T.HERE / "CallCount.java", (out / "h.job").as_posix())
        log = T.read_output(out / "h.tsv", snap, renders)
        hashes = {}
        for c in log["calls"]:
            h, v = c["fp"].split(",")
            hashes[(c["fn"], int(v, 16))] = h.lstrip("#")
        logged = F.logged_calls(spec, snap, out)
        checked = 0
        for x in spec.froms:
            self.assertTrue(logged[x.fn], x.fn)
            for vals in logged[x.fn]:
                data = F.snap_bytes(snap, vals[0], 0x400, x.fn)
                self.assertEqual(fnv(data), hashes[(x.fn, vals[0])], x.fn)
                checked += 1
        self.assertEqual(checked, len(log["calls"]))
        # every case's source buffer is the copy behind one logged pointer, and no two cases are alike
        copies = {fn: {F.snap_bytes(snap, v[0], 0x10000, fn) for v in vs} for fn, vs in logged.items()}
        by_fn = {}
        for c in cases:
            by_fn.setdefault(c.fn, []).append(c)
            call = c.steps[-1]
            self.assertEqual(call[0], "call")
            self.assertEqual(call[2][0], F.buf_addr(0))
            kind, data = c.bufs[0]
            self.assertEqual(kind, "data")
            self.assertIn(data, copies[c.fn])
        self.assertEqual(len({c.name for c in cases}), len(cases))
        # each RLE sprite runs in its logged mode and in the two varied ones
        rle = by_fn["fd2_rle_blit_sprite"]
        base = [c for c in rle if ":" not in c.name]
        self.assertEqual(len(rle), 3 * len(base))
        self.assertEqual({c.steps[-1][2][5] for c in rle} - {v[5] for v in logged["fd2_rle_blit_sprite"]},
                         {v for _, v in spec.varies["fd2_rle_blit_sprite"]})

    def test_statics_against_asm_align(self):
        # the portable C build: the ANI decoder's cursor is a static of the C versions only
        exe, mp = LIVE["stored"]["c"]
        mine = F.map_statics(mp, exe)
        names = {n for _, _, n in mine}
        self.assertIn("g_ani_cursor", names)
        # tools/asm_align reads every map symbol, statics included; every static found here is
        # one of its names at the same address
        syms = asm_align.rebuild_side(exe, mp).syms
        for a, _, n in mine:
            self.assertIn(n, syms.by_addr.get(a, set()), n)
        self.assertGreater(len(mine), 1)
        s = side("c", F.Spec())
        a = next(a for a, _, n in mine if n == "g_ani_cursor")
        lin = s.snap.layout.to_linear(a)
        self.assertEqual(s.classify(lin), ("other", "static:g_ani_cursor", 0))
        self.assertEqual(s.classify(lin + 3), ("other", "static:g_ani_cursor", 3))
        # a static the C++ compiler named stands in the map as a declaration: with every static
        # the map gives by its bare name rewritten that way, the same statics
        mt = Path(mp).read_text(encoding="latin-1")
        static_line = r"(?m)^[0-9a-fA-F]{4}:[0-9a-fA-F]{8}s "
        bare = r"(?m)^([0-9a-fA-F]{4}:[0-9a-fA-F]{8}s) +(\w+)[ \t]*$"
        cx, rewritten = re.subn(bare, r"\1 char unsigned near * near \2", mt)
        self.assertGreater(rewritten, 0)
        self.assertIsNone(re.search(bare, cx))
        self.assertEqual(len(re.findall(static_line, cx)), len(mine))
        F.WORK.mkdir(parents=True, exist_ok=True)
        cmap = F.WORK / "test_cxx_static.map"
        cmap.write_text(cx, encoding="latin-1")
        self.assertEqual(F.map_statics(cmap, exe), mine)


# --- compare rules ---------------------------------------------------------------------------

def rec(**kw) -> dict:
    call = {"status": "ok", "eax": 0, "saved": list(F.SAVED_IN), "esp": 4, "steps": 10,
            "hashes": ["aa"]}
    call.update(kw.pop("call", {}))
    r = {"calls": [call], "W": {}, "R": {}, "P": (0, None), "X": (0, None), "G": {}, "O": []}
    r.update(kw)
    return r


class CompareTest(unittest.TestCase):
    def setUp(self):
        self.spec = F.Spec(returns={"f": 32, "v": 0})
        self.a, self.b = side("orig", self.spec), side("rebuild", self.spec)
        self.case = F.Case("x", "f", {0: ("zero", b"")}, [("call", "f", [F.buf_addr(0)])])

    def cmp(self, ra, rb, case=None):
        return F.compare_case(case or self.case, self.spec, self.a, self.b, ra, rb)

    def glin(self, s, name, off=0):
        return s.snap.lin(name) + off

    def test_same_and_fields(self):
        r = self.cmp(rec(), rec(call={"steps": 99}))
        self.assertTrue(r["same"], r)                   # the instruction count is not compared
        self.assertEqual(r["steps"], [[10], [99]])
        r = self.cmp(rec(call={"eax": 1}), rec(call={"eax": 2}))
        self.assertEqual(r["diffs"], [("call0.eax", "1", "2")])
        void = F.Case("x", "v", {0: ("zero", b"")}, [("call", "v", [0])])
        self.assertTrue(self.cmp(rec(call={"eax": 1}), rec(call={"eax": 2}), void)["same"])
        r = self.cmp(rec(call={"saved": [1] + list(F.SAVED_IN[1:])}), rec())
        self.assertEqual(r["diffs"], [("call0.EBX", "1", "kept")])
        r = self.cmp(rec(call={"hashes": ["bb"], "esp": 12}), rec())
        self.assertEqual([d[0] for d in r["diffs"]], ["call0.buf0", "call0.esp"])
        r = self.cmp(rec(G={"g": "01"}), rec(G={"g": "02"}))
        self.assertEqual(r["diffs"], [("global:g", "01", "02")])

    def test_outs(self):
        o = [(0x3C8, 1, 0x20), (0x3C9, 1, 0x3F), (0x3C9, 2, 0x12)]
        self.assertTrue(self.cmp(rec(O=list(o)), rec(O=list(o)))["same"])
        # another value, another port, another operand size, one more, in another order
        r = self.cmp(rec(O=list(o)), rec(O=[o[0], (0x3C9, 1, 0x3E), o[2]]))
        self.assertEqual(r["diffs"], [("out0001", "3c9<-3f", "3c9<-3e")])
        r = self.cmp(rec(O=list(o)), rec(O=[(0x3C7, 1, 0x20)] + o[1:]))
        self.assertEqual(r["diffs"], [("out0000", "3c8<-20", "3c7<-20")])
        r = self.cmp(rec(O=list(o)), rec(O=o[:2] + [(0x3C9, 1, 0x12)]))
        self.assertEqual(r["diffs"], [("out0002", "3c9<-0012", "3c9<-12")])
        r = self.cmp(rec(O=list(o)), rec(O=o[:2]))
        self.assertEqual(r["diffs"], [("out0002", "3c9<-0012", None), ("outs", "3", "2")])
        r = self.cmp(rec(O=list(o)), rec(O=[o[1], o[0], o[2]]))
        self.assertEqual([d[0] for d in r["diffs"]], ["out0000", "out0001"])
        self.assertFalse(self.cmp(rec(O=list(o)), rec())["same"])

    def test_set_address(self):
        # a game global both sides have, taken from the symbols: the first one of two bytes or
        # more whose end is where another name (or none) begins on the original
        a = self.a
        name, size = next(
            (n, it.length) for n, it in sorted(a.snap.syms.by_name.items())
            if n.startswith(F.GAME_PREFIX) and it.length >= 2 and n in self.b.snap.syms.by_name
            and a.classify(a.snap.lin(n) + it.length)[1] != n)
        for s in (a, self.b):
            self.assertEqual(T.set_address(s.snap, name, 0, 2), s.snap.lin(name))
            self.assertEqual(T.set_address(s.snap, name, 1, 1), s.snap.lin(name) + 1)
        self.assertEqual(T.set_address(a.snap, name, size - 1, 1), a.snap.lin(name) + size - 1)
        # past the global's end, and a name the side does not have
        with self.assertRaisesRegex(ValueError, "is not inside"):
            T.set_address(a.snap, name, size - 1, 2)
        with self.assertRaisesRegex(ValueError, "no such global"):
            T.set_address(a.snap, "data_fd2_no_such_global_at_all", 0, 1)

    def test_returned_pointer(self):
        """`returns FN pointer`: EAX is compared as the token a judged pointer field in memory
        gets; any other function's EAX is still compared as a number."""
        n = "data_fd2_animation_ani_decoder_frame_dispatch_table"    # 40 bytes on every side
        la, lb = self.glin(self.a, n), self.glin(self.b, n)
        self.assertNotEqual(la, lb)                     # the layouts differ: the test means something
        ptr = F.Case("x", "p", {0: ("zero", b"")}, [("call", "p", [F.buf_addr(0)])])
        ra, rb = rec(call={"eax": la + 2}), rec(call={"eax": lb + 2})
        # as a value the two addresses differ
        self.assertEqual(self.cmp(ra, rb)["diffs"], [("call0.eax", "%x" % (la + 2), "%x" % (lb + 2))])
        self.spec.returns["p"] = F.POINTER
        self.assertTrue(self.cmp(ra, rb, ptr)["same"])
        # the function not declared so is compared as before, in the same spec
        self.assertEqual(self.cmp(ra, rb)["diffs"], [("call0.eax", "%x" % (la + 2), "%x" % (lb + 2))])
        # another offset of the same global, another global, the same number on both sides
        r = self.cmp(ra, rec(call={"eax": lb + 3}), ptr)
        self.assertEqual(r["diffs"], [("call0.eax", "&%s+2" % n, "&%s+3" % n)])
        m = "data_fd2_shared_rng_seed"
        r = self.cmp(ra, rec(call={"eax": self.glin(self.b, m)}), ptr)
        self.assertEqual(r["diffs"], [("call0.eax", "&%s+2" % n, "&%s+0" % m)])
        r = self.cmp(ra, rec(call={"eax": la + 2}), ptr)
        self.assertEqual([d[0] for d in r["diffs"]], ["call0.eax"])
        self.assertEqual(r["diffs"][0][1], "&%s+2" % n)
        self.assertNotEqual(r["diffs"][0][2], "&%s+2" % n)
        # a function: by name; a buffer: by its number; null and small numbers: as they are
        fa, fb = self.glin(self.a, "fd2_save_compute_checksum"), self.glin(self.b, "fd2_save_compute_checksum")
        self.assertNotEqual(fa, fb)
        self.assertTrue(self.cmp(rec(call={"eax": fa}), rec(call={"eax": fb}), ptr)["same"])
        self.assertEqual(F.call_fields(ptr, rec(call={"eax": fa}), self.spec, self.a)["call0.eax"],
                         "&fd2_save_compute_checksum+0")
        buf = rec(call={"eax": F.buf_addr(1) + 0x20})
        self.assertTrue(self.cmp(buf, buf, ptr)["same"])
        self.assertEqual(F.call_fields(ptr, buf, self.spec, self.b)["call0.eax"], "&buf1+20")
        self.assertTrue(self.cmp(rec(), rec(), ptr)["same"])
        self.assertEqual(self.cmp(rec(), rb, ptr)["diffs"], [("call0.eax", "0", "&%s+2" % n)])
        self.assertEqual(self.cmp(rec(call={"eax": 1}), rec(call={"eax": 2}), ptr)["diffs"],
                         [("call0.eax", "1", "2")])
        # an address no name covers stays a number: equal only when the numbers are
        r = self.cmp(rec(call={"eax": 0x500}), rec(call={"eax": 0x504}), ptr)
        self.assertEqual(r["diffs"], [("call0.eax", "500", "504")])
        # the token is the one a judged pointer field in memory holding the same value gets
        t = n
        base = la
        v = self.a.snap.dword(base)
        spec = F.Spec(returns={"p": F.POINTER}, pointers={(t, 0)})
        a = side("orig", spec)
        mem = a.normalise({base + k: a.snap.ram[base + k] for k in range(4)})[0][(t, 0)]
        self.assertEqual(F.call_fields(ptr, rec(call={"eax": v}), spec, a)["call0.eax"], mem)
        self.assertTrue(mem.startswith("&fd2_"), mem)

    def test_same_data_under_other_names(self):
        """Data the original names piece by piece and src/ keeps in one file-scope static: a
        pointer into it has no common token until the judge declares the two the same data."""
        table = "data_fd2_chapter_cutscene_event_script_ptr_table_106"
        src = (REPO / "src" / "table" / "chtab3.c").read_text(encoding="latin-1")
        m = re.search(r"^static const uint8 (\w+)\[(\d+)\] = \{", src, re.M)
        static, length = m.group(1), int(m.group(2))
        plain = F.Spec(returns={"p": F.POINTER})
        a, c = side("orig", plain), side("c", plain)
        pa, pc = (x.snap.dword(x.snap.lin(table) + 4 * 10) for x in (a, c))     # event 10
        first = a.snap.token(a.snap.dword(a.snap.lin(table)))
        self.assertTrue(first.startswith("&data_fd2_") and first.endswith("+0"), first)
        oname = first[1:-2]
        off = pa - a.snap.lin(oname)
        self.assertGreater(off, 0)
        # undeclared: the original's piece against an address no global names
        case = F.Case("x", "p", {}, [("call", "p", [10])])
        r = F.compare_case(case, plain, a, c, rec(call={"eax": pa}), rec(call={"eax": pc}))
        self.assertEqual([d[0] for d in r["diffs"]], ["call0.eax"])
        self.assertTrue(r["diffs"][0][2].startswith("lin:"), r["diffs"])
        # declared: both are the same offset of the same data
        spec = F.Spec(returns={"p": F.POINTER}, sames=[("script", length, (oname, 0), (static, 0))],
                      pointers={(table, 4 * 10)})
        a, c = side("orig", spec), side("c", spec)
        F.check_sames(spec, {"orig": a, "c": c})
        self.assertEqual((a.token(pa), c.token(pc)), ("&same:script+%x" % off,) * 2)
        self.assertEqual(a.token(pa + 1), "&same:script+%x" % (off + 1))
        self.assertTrue(F.compare_case(case, spec, a, c, rec(call={"eax": pa}), rec(call={"eax": pc}))["same"])
        # another offset on one side is another token; so is the same shift in the declaration
        self.assertFalse(F.compare_case(case, spec, a, c, rec(call={"eax": pa}), rec(call={"eax": pc + 1}))["same"])
        # the pointer field in memory gets the same token on both sides
        for x in (a, c):
            base = x.snap.lin(table) + 4 * 10
            mem = x.normalise({base + k: x.snap.ram[base + k] for k in range(4)})[0]
            self.assertEqual(mem[(table, 40)], "&same:script+%x" % off)
        # outside the declared bytes nothing changes
        self.assertEqual(a.token(a.snap.lin(oname) + length), a.snap.token(a.snap.lin(oname) + length))
        # the declaration is checked: the bytes must be the same on every side
        shifted = F.Spec(sames=[("script", length - 1, (oname, 1), (static, 0))])
        with self.assertRaises(ValueError):
            F.check_sames(shifted, {"orig": side("orig", shifted), "c": side("c", shifted)})
        missing = F.Spec(sames=[("script", 4, (oname, 0), ("no_such_name_anywhere", 0))])
        with self.assertRaises(ValueError):
            F.check_sames(missing, {"orig": side("orig", missing), "c": side("c", missing)})

    def test_registers_the_prototype_lets_the_function_change(self):
        """A register in the prototype's `modify` list is not compared on the C side; it still is
        on the assembly side, and a register outside the list always is."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            h = Path(d) / "x.h"
            h.write_text("void fd2_a(void);\n#pragma aux fd2_a modify [eax ebx ecx edx];\n"
                         "void fd2_b(void);\n#pragma aux fd2_b modify [eax ecx edx esi];\nvoid fd2_c(void);\n",
                         encoding="latin-1")
            self.assertEqual(F.declared_modify(Path(d)),
                             {"fd2_a": {"EAX", "EBX", "ECX", "EDX"}, "fd2_b": {"EAX", "ECX", "EDX", "ESI"}})
        real = F.declared_modify()
        self.assertIn("EBX", real["fd2_save_compute_checksum"])
        self.assertEqual(real["fd2_decode_dialog_pixel_byte"], {"EAX", "ECX", "EDX", "ESI"})
        fn = "fd2_save_compute_checksum"
        spec = F.Spec(returns={fn: 32})
        case = F.Case("x", fn, {0: ("zero", b"")}, [("call", fn, [F.buf_addr(0)])])
        self.assertEqual(F.unpromised(case, real), {"call0.EBX"})
        a, c, r = side("orig", spec), side("c", spec), side("rebuild", spec)
        ebx = rec(call={"saved": [1] + list(F.SAVED_IN[1:])})
        esi = rec(call={"saved": [F.SAVED_IN[0], 1] + list(F.SAVED_IN[2:])})
        self.assertTrue(F.compare_case(case, spec, a, c, rec(), ebx)["same"])
        self.assertEqual(F.compare_case(case, spec, a, r, rec(), ebx)["diffs"], [("call0.EBX", "kept", "1")])
        self.assertEqual(F.compare_case(case, spec, a, c, rec(), esi)["diffs"], [("call0.ESI", "kept", "1")])
        # the production build compiles a function without an assembly version in src/ from C:
        # on the rebuild side its `modify` registers are not compared either
        # (taken from the headers as they stand: every hand-assembly function gets an assembly
        # version in time, the compiled cdecl functions of ail/dllload.c never do)
        cfn = next(f for f in sorted(real) if "EBX" in real[f] and f not in asm_align.asm_functions())
        self.assertIn(fn, asm_align.asm_functions())
        self.assertIn("EBX", real[cfn])
        cspec = F.Spec(returns={cfn: 0})
        ccase = F.Case("y", cfn, {0: ("zero", b"")}, [("call", cfn, [F.buf_addr(0), F.buf_addr(0), 320])])
        self.assertEqual(F.unpromised(ccase, real, {cfn}), set())
        self.assertEqual(F.c_compiled_skip(ccase, ("orig", "rebuild")), {"call0.EBX"})
        self.assertEqual(F.c_compiled_skip(case, ("orig", "rebuild")), set())
        self.assertEqual(F.c_compiled_skip(case, ("orig", "asm")), set())
        self.assertTrue(F.compare_case(ccase, cspec, a, r, rec(), ebx)["same"])
        self.assertEqual(F.compare_case(ccase, cspec, a, r, rec(), esi)["diffs"], [("call0.ESI", "kept", "1")])

    def test_writes_by_name(self):
        n = "data_fd2_shared_rng_seed"
        ra = rec(W={self.glin(self.a, n): 7})
        self.assertTrue(self.cmp(ra, rec(W={self.glin(self.b, n): 7}))["same"])
        r = self.cmp(ra, rec(W={self.glin(self.b, n): 8}))
        self.assertEqual(r["diffs"], [("write:%s+0" % n, "07", "08")])
        r = self.cmp(ra, rec())
        self.assertEqual(r["diffs"], [("write:%s+0" % n, "07", None)])

    def test_problems(self):
        r = self.cmp(rec(P=(3, F.buf_addr(0) + 9)), rec())
        self.assertFalse(r["same"])
        self.assertIn("did not provide", r["problems"][0])
        # both sides wrote the same bytes past the case's buffers: still a failure of each
        stray = rec(X=(2, F.buf_addr(1)))
        r = self.cmp(stray, stray)
        self.assertFalse(r["same"])
        self.assertEqual(r["diffs"], [])
        self.assertEqual(r["problems"], ["%s: wrote 2 bytes past the RAM outside the case's buffers "
                                         "(first 0x%X)" % (s, F.buf_addr(1)) for s in ("orig", "rebuild")])
        r = self.cmp(rec(call={"status": "fault@1:x"}), rec())
        self.assertTrue(any("status" in p for p in r["problems"]), r)
        two = F.Case("x", "f", {}, [("call", "f", []), ("call", "f", [])])
        self.assertTrue(any("ran 1/2" in p for p in self.cmp(rec(), rec(), two)["problems"]))
        # RAM no name covers (the real-mode interrupt vectors) is an uncontrolled input
        r = self.cmp(rec(R={0x500: 0}), rec())
        self.assertTrue(any("no name covers" in p for p in r["problems"]), r)

    def test_inputs(self):
        n = "data_fd2_shared_rng_seed"
        vb = self.b.snap.ram[self.glin(self.b, n)]
        # both read: the values must agree
        r = self.cmp(rec(R={self.glin(self.a, n): 1}), rec(R={self.glin(self.b, n): 2}))
        self.assertEqual(r["problems"], ["input %s+0: 01 | 02" % n])
        # only one side read: the other side's snapshot value counts
        self.assertTrue(self.cmp(rec(R={self.glin(self.a, n): vb}), rec())["same"])
        r = self.cmp(rec(R={self.glin(self.a, n): vb ^ 1}), rec())
        self.assertEqual(r["problems"], ["input %s+0: %02X | %02X" % (n, vb ^ 1, vb)])
        # a CRT global is no game input
        r = self.cmp(rec(R={self.glin(self.a, "stack_low"): 1}), rec())
        self.assertTrue(r["same"], r)

    def test_dispatch_table_needs_its_pointers(self):
        # both sides read their own dispatch table: function addresses differ by layout
        t = "data_fd2_animation_ani_decoder_frame_dispatch_table"
        reads = []
        for s in (self.a, self.b):
            base = self.glin(s, t)
            reads.append({base + k: s.snap.ram[base + k] for k in range(40)})
        r = self.cmp(rec(R=reads[0]), rec(R=reads[1]))
        self.assertFalse(r["same"])
        self.spec.pointers |= {(t, 4 * i) for i in range(10)}
        a, b = side("orig", self.spec), side("rebuild", self.spec)
        r = F.compare_case(self.case, self.spec, a, b, rec(R=reads[0]), rec(R=reads[1]))
        self.assertTrue(r["same"], r)
        toks = a.normalise(reads[0])[0]
        self.assertTrue(all(v.startswith("&fd2_ani_decoder_chunk_") for v in toks.values()), toks)


# --- real runs -------------------------------------------------------------------------------

class RunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports, cls.called = {}, {}
        for p in BATTLE_SPECS:
            spec = F.parse_spec(p.read_text(encoding="utf-8"), str(p))
            cls.reports[p.stem] = F.run(spec, SIDES, TEST / "out" / p.stem, SNAP)
            cls.called[p.stem] = called(spec)

    def test_acceptance(self):
        # src/'s portable C versions (with ADR 0001's declarations) and the hand-assembly build
        # match the original on every case
        for name, rep in self.reports.items():
            for o in ("c", "asm"):
                bad = {k: (r["diffs"], r["problems"]) for k, r in rep["compare"][o].items() if not r["same"]}
                self.assertEqual(bad, {}, "%s %s" % (name, o))
                self.assertTrue(rep["compare"][o])

    def test_rebuild_matches_where_src_has_asm(self):
        # every spec that calls only functions with an asm version in src/ (the judge's asm rows):
        # the production build matches the original on every case, EBX of the checksum included
        asm = set(asm_align.asm_functions())
        done = [n for n in self.reports if self.called[n] <= asm]
        self.assertIn("save_compute_checksum", done)
        for name in done:
            rows = self.reports[name]["compare"]["rebuild"]
            bad = {k: (r["diffs"], r["problems"]) for k, r in rows.items() if not r["same"]}
            self.assertEqual(bad, {}, name)
            self.assertTrue(rows, name)

    def test_asm_steps_equal_and_c_steps_differ(self):
        # printed only, but the hand-assembly build executes the original's instructions
        for name, rep in self.reports.items():
            for k, r in rep["compare"]["asm"].items():
                self.assertEqual(r["steps"][0], r["steps"][1], "%s %s" % (name, k))
        # the production build runs src/'s assembly versions: the same counts; the portable C
        # versions run more instructions on every case
        for k, r in self.reports["battle_frame_blits"]["compare"]["rebuild"].items():
            self.assertEqual(r["steps"][0], r["steps"][1], k)
        r = self.reports["battle_frame_blits"]["compare"]["c"]
        self.assertTrue(all(sum(x["steps"][0]) < sum(x["steps"][1]) for x in r.values()))

    def test_void_eax_is_left_out(self):
        # the C version leaves another EAX behind in a void function: comparing it would fail
        out = TEST / "out" / "battle_frame_blits"
        a, b = F.read_output(out / "orig.tsv"), F.read_output(out / "c.tsv")
        self.assertTrue(any(a[k]["calls"][0]["eax"] != b[k]["calls"][0]["eax"] for k in a))

    def test_returned_pointer_on_the_builds(self):
        """A table lookup returns a pointer into a table each build places elsewhere: declared
        `returns ... pointer` every side matches the original, declared `value` none does."""
        fn = "fd2_get_attack_anim_pattern_for_weapon"
        body = ("snapshot range %d\nreturns %s %%s\n"
                "pointer data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21+0 21\n" % (CH, fn)
                + "".join("case t%d\ncall %s %d\n" % (w, fn, w) for w in (1, 3, 8)))
        spec = F.parse_spec(spec_text(body % "pointer"), "returned pointer")
        others = ["c", "rebuild"]
        out = TEST / "out" / "returned_pointer"
        rep = F.run(spec, ["orig"] + others, out, SNAP)
        recs = {n: F.read_output(out / (n + ".tsv")) for n in ["orig"] + others}
        value = F.parse_spec(spec_text(body % "value"), "returned value")
        a = side("orig", spec)
        seen = set()
        for o in others:
            rows = rep["compare"][o]
            self.assertEqual(list(rows), ["t1", "t3", "t8"])
            b = side(o, spec)
            for k, r in rows.items():
                self.assertTrue(r["same"], (o, k, r["diffs"], r["problems"]))
                ea, eb = recs["orig"][k]["calls"][0]["eax"], recs[o][k]["calls"][0]["eax"]
                self.assertNotEqual(ea, eb, (o, k))         # the table is elsewhere on this side
                # checked without the token: the same distance from the same global on both sides
                tok = a.snap.token(ea)
                m = re.match(r"^&(data_fd2_\w+)\+([0-9a-f]+)$", tok)
                self.assertTrue(m, tok)
                off = int(m.group(2), 16)
                self.assertEqual(ea - a.snap.lin(m.group(1)), off)
                self.assertEqual(eb - b.snap.lin(m.group(1)), off)
                seen.add(tok)
                case = F.Case(k, fn, {}, [("call", fn, [int(k[1:])])])
                d = F.compare_case(case, value, side("orig", value), side(o, value),
                                   recs["orig"][k], recs[o][k])["diffs"]
                self.assertEqual(d, [("call0.eax", "%x" % ea, "%x" % eb)])
        self.assertEqual(len(seen), 3)                      # three weapons, three places

    def test_injected_input_is_caught_and_case_alone_is_the_same(self):
        spec = F.parse_spec((REPO / "tests" / "func_io" / "battle_frame_blits.md").read_text(encoding="utf-8"), "blits")
        out = TEST / "inject"
        shutil.rmtree(out, ignore_errors=True)
        (out / "inputs").mkdir(parents=True)
        cases = F.build_cases(spec, LIVE["snaps"]["orig"], out)
        one = [c for c in cases if c.fn == "fd2_tile_blit_24x24_passthrough"][:1]
        bad = []
        for c in one:
            kind, data = c.bufs[0]
            flip = bytes([data[8] ^ 0xFF]) + data[9:]
            bad.append(F.Case(c.name, c.fn, c.bufs, [("load", F.buf_addr(0), data[:8] + flip)] + c.steps[1:]))
        recs = {}
        for n, cs in (("orig", one), ("rebuild", one), ("bad", bad)):
            s = side("rebuild" if n == "bad" else n, spec)
            F.write_job(s, cs, spec, out / "inputs", out / (n + ".tsv"), out / (n + ".job"))
            E.post_script(HERE / "FuncIo.java", (out / (n + ".job")).as_posix())
            recs[n] = F.read_output(out / (n + ".tsv"))
        a, b = side("orig", spec), side("rebuild", spec)
        k = one[0].name
        self.assertTrue(F.compare_case(one[0], spec, a, b, recs["orig"][k], recs["rebuild"][k])["same"])
        r = F.compare_case(one[0], spec, a, b, recs["orig"][k], recs["bad"][k])
        self.assertIn("call0.buf1", [d[0] for d in r["diffs"]])
        # run alone, the case gives the record it gave among all the others
        whole = F.read_output(TEST / "out" / "battle_frame_blits" / "rebuild.tsv")
        self.assertEqual(recs["rebuild"][k], whole[k])

    def test_cached_original_equals_both(self):
        """Every spec: with the original's log and output from the shared cache, the report and
        the original's output are the same as with both sides run."""
        for p in BATTLE_SPECS:
            with self.subTest(p.name):
                spec = F.parse_spec(p.read_text(encoding="utf-8"), str(p))
                got = {}
                for mode, both in (("both", True), ("first", False), ("cached", False)):
                    out = TEST / "out_cache" / mode / p.stem
                    rep = F.run(spec, ["orig", "rebuild"], out, SNAP, both=both)
                    got[mode] = (rep.pop("original"), rep, (out / "orig.tsv").read_bytes())
                self.assertEqual(got["both"][0], "run")
                self.assertIn(got["first"][0], ("cached", "produced"))
                self.assertEqual(got["cached"][0], "cached")
                for mode in ("first", "cached"):
                    self.assertEqual(got[mode][1], got["both"][1], mode)
                    self.assertEqual(got[mode][2], got["both"][2], mode)


class SnapSidesTest(unittest.TestCase):
    """`snap --sides`: the sides the snapshots are taken on."""

    def sides(self, text: str) -> list:
        with mock.patch.object(T, "snap", return_value=[]) as snap:
            self.assertEqual(F.main(["snap", "--sides", text]), 0)
        return snap.call_args.args[1]

    def test_a_given_build_alone(self):
        self.assertEqual(self.sides("old=C:/x/FD2.EXE,C:/x/fd2.map"), ["old=C:/x/FD2.EXE,C:/x/fd2.map"])

    def test_several_sides(self):
        self.assertEqual(self.sides("orig,rebuild,c"), ["orig", "rebuild", "c"])
        self.assertEqual(self.sides("orig"), ["orig"])
        self.assertEqual(self.sides("orig;old=a.exe,a.map;c"), ["orig", "old=a.exe,a.map", "c"])


class MissingSideTest(unittest.TestCase):
    def test_the_command_that_snaps_it_is_named(self):
        spec = F.parse_spec("```funcio\nsnapshot idle 2\ncase a\ncall f 1\n```\n", "t")
        with self.assertRaisesRegex(RuntimeError, r"run `func_io\.py snap --sides c` first"):
            F.run(spec, ["orig", "c"], TEST / "missing" / "out", snap_dir=TEST / "missing" / "none")


class CanonicalJobTest(unittest.TestCase):
    """The original's FuncIo.java output kept without names (canonical_job)."""

    def test_names_and_paths(self):
        d = TEST / "canonical"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        (d / "a.bin").write_bytes(b"abc")
        job = "\n".join(["esp ff00", "maxsteps 9", "case fd2_f#0", "load 1000000 %s" % (d / "a.bin").as_posix(),
                         "call 4000 1000000", "peek 5000 4 data_fd2_x", "case fd2_f#0:arg1=3",
                         "call 4000 3", "peek 5000 4 data_fd2_x"]) + "\n"
        run, fp, restore = F.canonical_job(job)
        self.assertIn("case c0", run)
        self.assertIn("case c1", run)
        self.assertIn("peek 5000 4 @g0", run)
        self.assertIn("load 1000000 %s" % (d / "a.bin").as_posix(), run)
        self.assertNotIn("fd2_f", run + fp)
        self.assertNotIn("data_fd2_x", run + fp)
        self.assertNotIn(d.as_posix(), fp)
        self.assertIn(hashlib.sha256(b"abc").hexdigest(), fp)
        # another place for the same input file, other case and global names: the same fingerprint
        (d / "b.bin").write_bytes(b"abc")
        other = job.replace("a.bin", "b.bin").replace("fd2_f", "fd2_g").replace("data_fd2_x", "data_fd2_y")
        self.assertEqual(F.canonical_job(other)[1], fp)
        (d / "b.bin").write_bytes(b"abd")
        self.assertNotEqual(F.canonical_job(other)[1], fp)
        out = "K\tc0\nC\tc0\t0\tok\t0\t1\t2\t3\t4\t0\t7\t-\nG\tc0\t@g0\t#1\nK\tc1\nP\tc1\t0\t-\n"
        self.assertEqual(restore(out), "K\tfd2_f#0\nC\tfd2_f#0\t0\tok\t0\t1\t2\t3\t4\t0\t7\t-\n"
                                       "G\tfd2_f#0\tdata_fd2_x\t#1\nK\tfd2_f#0:arg1=3\nP\tfd2_f#0:arg1=3\t0\t-\n")
        # two globals at one address keep their own names
        two = "case a\ncall 4000 -\npeek 5000 4 data_fd2_x\npeek 5000 2 data_fd2_x_lo\n"
        run, _, restore = F.canonical_job(two)
        self.assertIn("peek 5000 4 @g0", run)
        self.assertIn("peek 5000 2 @g1", run)
        self.assertEqual(restore("K\tc0\nG\tc0\t@g0\t#1\nG\tc0\t@g1\t#2\n"),
                         "K\ta\nG\ta\tdata_fd2_x\t#1\nG\ta\tdata_fd2_x_lo\t#2\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
