"""Tests for tools/state_snap: the call chain read off a snapshot's stack (frames.py), the state
snapshot specs, their checks and the original's cache (state_snap.py), the timing additions they
need (the frame: argument term, snapshot SPEC lines in timing, func_io and emu), and
the step-1 measurement's bookkeeping (reach.py).

    python tools/state_snap/test_state_snap.py -k Unit    # runs no DOSBox-X, no Ghidra
    python tools/state_snap/test_state_snap.py            # also real takes and counts

The unit tests build their snapshots by hand: a code object with CALL instructions whose return
addresses sit on a stack together with stale ones, globals the checks read, and a BIOS data area.
The original's cache is kept in a temporary FD2_CACHE and the take replaced by one that writes
files; its fingerprint reads the DOSBox-X executable and the versions of clang and ld.lld, so both
must be installed. The live test takes tests/timing/snap/battle_field_menu.md on the original (into a cache
namespace of its own, emptied at start and end) and on the rebuild built from src/, counts
fd2_close_cross_menu_with_slide from it on both sides, and opens it from tools/emu and
tools/func_io; it needs DOSBox-X, Watcom, LLVM and Ghidra with FD2.LE open.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "timing"))
sys.path.insert(0, str(REPO / "tools" / "emu"))
sys.path.insert(0, str(REPO / "tools" / "func_io"))
import frames as FR  # noqa: E402
import reach as R  # noqa: E402
import state_snap as SS  # noqa: E402
import timing as T  # noqa: E402

L, Y = SS.L, T.Y
shared_cache = SS.shared_cache
TEST = REPO / "workspace" / "state_snap" / "test"
FIELD_MENU = "tests/timing/snap/battle_field_menu.md"
FIELD_MENU_NAME = "ss_tests.timing.snap.battle_field_menu"
SAVE = "tests/saves/battle/ch02.sav"

# --- a hand-made snapshot ----------------------------------------------------------------------
# code object: static 0x10000..0x11000 at runtime 0x200000; data object: static 0x50000..0x51000
# at runtime 0x300000; stack [0x100000, 0x101000)
CODE_S, CODE_R, DATA_S, DATA_R = 0x10000, 0x200000, 0x50000, 0x300000
STACK_LO, STACK_HI = 0x100000, 0x101000
FUNCS = {"main": 0x10000, "f": 0x10100, "g": 0x10200, "h": 0x10300, "k": 0x10400}
GLOBAL = "data_fd2_test_flag"
ORIG_STACK = SS.STACK["orig"]


def lin(static: int) -> int:
    return static - CODE_S + CODE_R if static < DATA_S else static - DATA_S + DATA_R


def call_rel(at: int, target: int) -> bytes:
    """E8 rel32 at static address `at` calling static `target` (runtime addresses alike)."""
    return b"\xE8" + struct.pack("<i", target - (at + 5))


def make_snapshot(flag: int = 7, keys_read: int = 9) -> tuple:
    """(RAM, Layout, Symbols) of a made-up snapshot. Stack, from the top down:
         ret into main after CALL f          (live)
         an argument of that call: 0x1234
         ret into f after CALL g             (live)
         an argument of that call: 0x55
         ret into f after CALL h             (stale: g is the callee, not h)
         a value in code not after a CALL    (ignored)
         ret into g after CALL h             (live)
         ret into h after CALL EAX           (live; indirect: the chain ends with no callee)
         ret into k after CALL main          (below the end of the chain: never reached)"""
    ram = bytearray(0x400000)
    code = {0x10010: call_rel(0x10010, FUNCS["f"]), 0x10110: call_rel(0x10110, FUNCS["g"]),
            0x10120: call_rel(0x10120, FUNCS["h"]), 0x10210: call_rel(0x10210, FUNCS["h"]),
            0x10310: b"\xFF\xD0", 0x10410: call_rel(0x10410, FUNCS["main"])}
    for a, b in code.items():
        ram[lin(a):lin(a) + len(b)] = b
    slots = [(0x100FF0, lin(0x10015)), (0x100FF4, 0x1234), (0x100FE0, lin(0x10115)),
             (0x100FE4, 0x55), (0x100FD0, lin(0x10125)), (0x100FC8, lin(0x10201)),
             (0x100FC0, lin(0x10215)), (0x100FB0, lin(0x10312)), (0x100FA0, lin(0x10415))]
    for a, v in slots:
        struct.pack_into("<I", ram, a, v)
    # the globals: the stack bounds the original names, and a flag
    data = {ORIG_STACK[0]: (0x50000, STACK_LO), ORIG_STACK[1]: (0x50004, STACK_HI),
            GLOBAL: (0x50010, flag)}
    for _, (a, v) in data.items():
        struct.pack_into("<I", ram, lin(a), v)
    struct.pack_into("<H", ram, SS.snapshot.BDA_KEYS_READ, keys_read)
    struct.pack_into("<I", ram, SS.snapshot.BDA_TICK, 1234)
    lay = L.Layout([L.Obj(1, CODE_S, 0x1000, CODE_R), L.Obj(2, DATA_S, 0x1000, DATA_R)])
    syms = Y.Symbols(dict(FUNCS), [Y.Item(a, n, 4) for n, (a, _) in data.items()])
    return bytes(ram), lay, syms


SPEC = """# a test spec

```statesnap
save %s
keys gap=1 rest=500
keys +60 esc*6 +36 up +18 enter
keys +500 enter
at 9
stack g
expect %s:4 == 7
```
"""


def strip_ms(text: str) -> str:
    """CallCount.java output without the wall-clock ms of each D line (its last field)."""
    return "".join(line.rsplit("\t", 1)[0] + "\n" if line.startswith("D\t") else line + "\n"
                   for line in text.splitlines())


def write_spec(path: Path, text: str = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text or SPEC % (SAVE, GLOBAL), encoding="utf-8")
    return path


class TempDir:
    def setUp(self):
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)


class TempCache(TempDir):
    def setUp(self):
        super().setUp()
        self._old = os.environ.get("FD2_CACHE")
        self._dir = tempfile.mkdtemp(prefix="fd2-cache-test-")
        os.environ["FD2_CACHE"] = self._dir

    def tearDown(self):
        if self._old is None:
            os.environ.pop("FD2_CACHE", None)
        else:
            os.environ["FD2_CACHE"] = self._old
        shutil.rmtree(self._dir, ignore_errors=True)


# --- frames ----------------------------------------------------------------------------------

class UnitFramesTest(unittest.TestCase):
    def test_chain(self):
        ram, lay, syms = make_snapshot()
        fr = FR.chain(ram, lay, syms, STACK_LO, STACK_HI)
        self.assertEqual([(f.slot, f.caller, f.callee) for f in fr],
                         [(0x100FF0, "main", "f"), (0x100FE0, "f", "g"), (0x100FC0, "g", "h"),
                          (0x100FB0, "h", None)])
        self.assertEqual(FR.on_stack(fr), ["main", "f", "g", "h"])
        self.assertEqual(fr[1].target, lin(FUNCS["g"]))
        self.assertIsNone(fr[3].target)                     # CALL EAX: not checked, the end
        self.assertEqual(FR.arg(ram, FR.innermost(fr, "f"), 0), 0x1234)
        self.assertEqual(FR.arg(ram, FR.innermost(fr, "g"), 0), 0x55)
        self.assertIsNone(FR.innermost(fr, "k"))
        self.assertIsNone(FR.innermost(fr, "main"))         # nothing on the chain calls main

    def test_call_before(self):
        ram, _, _ = make_snapshot()
        self.assertEqual(FR.call_before(ram, lin(0x10015)), (True, lin(FUNCS["f"])))
        self.assertEqual(FR.call_before(ram, lin(0x10312)), (True, None))
        self.assertEqual(FR.call_before(ram, lin(0x10201)), (False, None))
        # every length of the indirect CALL FF /2: [EAX] 2, [EAX+8] 3, [ESP+8] 4, [disp32] 6,
        # [EAX*4+disp32] 7
        ram2 = bytearray(ram)
        for code in (b"\xFF\x10", b"\xFF\x50\x08", b"\xFF\x54\x24\x08", b"\xFF\x15\x00\x00\x30\x00",
                     b"\xFF\x14\x85\x00\x00\x30\x00"):
            with self.subTest(code.hex()):
                at = lin(0x10500)
                ram2[at:at + len(code)] = code
                self.assertEqual(FR.call_before(bytes(ram2), at + len(code)), (True, None))

    def test_empty_and_unlinked(self):
        ram, lay, syms = make_snapshot()
        self.assertEqual(FR.chain(ram, lay, syms, STACK_LO, STACK_LO + 0x100), [])
        self.assertEqual(FR.on_stack([]), [])
        # without f's CALL g, the stale return address of f's CALL h is the highest one in f:
        # a frame that returned links when its slot was not overwritten (frames.py)
        ram2 = bytearray(ram)
        struct.pack_into("<I", ram2, 0x100FE0, 0)
        fr = FR.chain(bytes(ram2), lay, syms, STACK_LO, STACK_HI)
        self.assertEqual(FR.on_stack(fr), ["main", "f", "h"])
        # and with that one gone too, nothing in f is left below main's frame
        struct.pack_into("<I", ram2, 0x100FD0, 0)
        fr = FR.chain(bytes(ram2), lay, syms, STACK_LO, STACK_HI)
        self.assertEqual(FR.on_stack(fr), ["main", "f"])


# --- specs and checks ------------------------------------------------------------------------

class UnitSpecTest(TempDir, unittest.TestCase):
    def test_repo_specs(self):
        d = REPO / "tests" / "timing" / "snap"
        specs = sorted(p for p in d.glob("*.md") if p.name != "_index.md")
        self.assertTrue(specs)
        # every spec is listed in the table of the folder's _index.md and the other way round
        listed = set(re.findall(r"^\| `([^`]+\.md)` \|", (d / "_index.md").read_text(
            encoding="utf-8"), re.M))
        self.assertEqual({p.name for p in specs}, listed)
        for p in specs:
            with self.subTest(p.name):
                s = SS.load(p)
                self.assertEqual(s.name, "ss_tests.timing.snap." + p.stem)
                self.assertIn(s.at, s.schedule.checkpoints())

    def test_parse(self):
        s = SS.load(write_spec(TEST / "x.md"))
        self.assertEqual((s.name, s.at, s.unsettled, s.stack),
                         ("ss_workspace.state_snap.test.x", 9, False, ["g"]))
        # the same file name in another folder: another snapshot
        self.assertNotEqual(SS.load(write_spec(TEST / "sub" / "x.md")).name, s.name)
        with self.assertRaises(ValueError):
            SS.snap_name(Path(tempfile.gettempdir()) / "x.md")     # outside the repository
        self.assertEqual(s.expects, [(GLOBAL, 0, 4, "==", 7)])
        self.assertEqual(len(s.schedule.keys), 9)
        u = SS.load(write_spec(TEST / "u.md", (SPEC % (SAVE, GLOBAL)).replace("at 9", "at 9 unsettled")))
        self.assertTrue(u.unsettled)

    def test_rejected(self):
        good = SPEC % (SAVE, GLOBAL)
        bad = {
            "no block": "nothing here\n",
            "no save": good.replace("save %s\n" % SAVE, ""),
            "missing save file": good.replace(SAVE, "tests/saves/battle/none.sav"),
            "two saves": good.replace("keys gap", "save %s\nkeys gap" % SAVE),
            "no keys": "".join(l + "\n" for l in good.splitlines() if not l.startswith("keys")),
            "no at": good.replace("at 9\n", ""),
            "at not a checkpoint": good.replace("at 9", "at 5"),
            "at bad word": good.replace("at 9", "at 9 settled"),
            "no check": good.replace("stack g\n", "").replace("expect %s:4 == 7\n" % GLOBAL, ""),
            "bad width": good.replace(":4 ==", ":3 =="),
            "bad op": good.replace(" == 7", " =~ 7"),
            "unknown key": good.replace("stack g", "frobnicate g"),
            "bad schedule": good.replace("+500 enter", "+500 nokey"),
        }
        for what, text in bad.items():
            with self.subTest(what):
                with self.assertRaises(Exception):
                    SS.load(write_spec(TEST / "bad.md", text))

    def test_checks(self):
        spec = SS.load(write_spec(TEST / "x.md"))
        ram, lay, syms = make_snapshot()
        facts = SS.read_facts(spec, ram, lay, syms, "orig")
        # the chain by static entry, not by name
        self.assertEqual(facts, {"keys_read": 9, "bios_tick": 1234,
                                 "chain": ["%x" % FUNCS[n] for n in ("main", "f", "g", "h")],
                                 "values": {"%s+0:4" % GLOBAL: 7}})
        self.assertEqual(SS.chain_names(facts, syms), ["main", "f", "g", "h"])
        self.assertEqual(SS.check_facts(spec, facts, syms), [])
        for what, change, want in [
                ("keys read", {"keys_read": 8}, "keys_read 8, want 9"),
                ("not on the chain", {"chain": ["%x" % FUNCS["main"], "%x" % FUNCS["f"]]},
                 "g not on the call chain (main > f)"),
                ("value", {"values": {"%s+0:4" % GLOBAL: 6}}, "is 0x6, want == 0x7")]:
            with self.subTest(what):
                bad = SS.check_facts(spec, dict(facts, **change), syms)
                self.assertEqual(len(bad), 1)
                self.assertIn(want, bad[0])
        spec.stack = ["nosuch"]
        self.assertIn("no function", SS.check_facts(spec, facts, syms)[0])
        spec.stack = ["g"]
        for op, val, ok in [("!=", 7, False), ("!=", 6, True), ("<", 8, True), ("<", 7, False),
                            ("<=", 7, True), (">", 6, True), (">", 7, False), (">=", 7, True)]:
            with self.subTest(op=op, val=val):
                spec.expects = [(GLOBAL, 0, 4, op, val)]
                self.assertEqual(SS.check_facts(spec, facts, syms) == [], ok)

    def test_renamed_functions(self):
        """A function renamed after the take: the facts read again are the same (entries, not
        names), so the snapshot still passes; the chain shows the new names."""
        spec = SS.load(write_spec(TEST / "x.md"))
        ram, lay, syms = make_snapshot()
        facts = SS.read_facts(spec, ram, lay, syms, "orig")
        renamed = Y.Symbols({("z_" + n if n != "g" else n): a for n, a in syms.functions.items()},
                            syms.items)
        self.assertEqual(SS.read_facts(spec, ram, lay, renamed, "orig"), facts)
        self.assertEqual(SS.check_facts(spec, facts, renamed), [])
        self.assertEqual(SS.chain_names(facts, renamed), ["z_main", "z_f", "g", "z_h"])

    def write_taken(self, spec_path: Path, ram: bytes, lay, syms, exe: Path) -> Path:
        """Write a snapshot of spec_path as take does, from a made-up RAM."""
        spec = SS.load(spec_path)
        d = TEST / "snap" / "orig"
        d.mkdir(parents=True, exist_ok=True)
        with gzip.open(d / (spec.name + ".ram.gz"), "wb") as f:
            f.write(ram)
        info = {"side": "orig", "name": spec.name, "spec": spec.block,
                "exe_sha1": hashlib.sha1(exe.read_bytes()).hexdigest(), "objects": lay.to_json(),
                "facts": SS.read_facts(spec, ram, lay, syms, "orig")}
        (d / (spec.name + ".json")).write_text(json.dumps(info), encoding="utf-8")
        return d / spec.name

    def test_verify(self):
        sp = write_spec(TEST / "x.md")
        exe = TEST / "a.exe"
        exe.write_bytes(b"one")
        ram, lay, syms = make_snapshot()
        base = self.write_taken(sp, ram, lay, syms, exe)
        got, glay, info = SS.verify(sp, "orig", base, exe, syms)
        self.assertEqual(got, ram)
        self.assertEqual(glay.to_json(), lay.to_json())
        # another EXE
        other = TEST / "b.exe"
        other.write_bytes(b"two")
        with self.assertRaisesRegex(RuntimeError, "another EXE"):
            SS.verify(sp, "orig", base, other, syms)
        # the spec changed after the take
        write_spec(sp, (SPEC % (SAVE, GLOBAL)).replace("== 7", "!= 0"))
        with self.assertRaisesRegex(RuntimeError, "another spec"):
            SS.verify(sp, "orig", base, exe, syms)
        write_spec(sp)
        # the RAM no longer holds what was recorded and checked
        ram2 = bytearray(ram)
        struct.pack_into("<I", ram2, lin(0x50010), 6)
        with gzip.open(Path(str(base) + ".ram.gz"), "wb") as f:
            f.write(bytes(ram2))
        with self.assertRaisesRegex(RuntimeError, "facts differ.*|want == 0x7"):
            SS.verify(sp, "orig", base, exe, syms)
        # taken while failing its checks (a forged record): refused on use
        base = self.write_taken(sp, bytes(ram2), lay, syms, exe)
        with self.assertRaisesRegex(RuntimeError, "want == 0x7"):
            SS.verify(sp, "orig", base, exe, syms)


# --- the original's cache --------------------------------------------------------------------

class UnitCacheTest(TempCache, unittest.TestCase):
    def syms(self, shift: int = 0):
        _, _, syms = make_snapshot()
        items = [Y.Item(i.start + shift, i.name, i.length) for i in syms.items]
        return Y.Symbols(dict(syms.functions, __GETDS=0x10F00), items)

    def test_renames_keep_the_kept_snapshot(self):
        spec = SS.load(write_spec(TEST / "x.md"))
        syms = self.syms()
        base = self.fp(spec, syms)
        # renaming a function the spec does not name: the same fingerprint
        renamed = Y.Symbols({("z_" + n if n != "g" else n): a for n, a in syms.functions.items()},
                            syms.items)
        self.assertEqual(self.fp(spec, renamed), base)
        # a function entry moving, or the function the spec names being another: a new one
        moved = Y.Symbols(dict(syms.functions, h=syms.functions["h"] + 0x10), syms.items)
        self.assertNotEqual(self.fp(spec, moved), base)
        swapped = Y.Symbols(dict(syms.functions, g=syms.functions["h"], h=syms.functions["g"]),
                            syms.items)
        self.assertNotEqual(self.fp(spec, swapped), base)

    def fp(self, spec, syms=None, code=None):
        return shared_cache.fingerprint(SS.original_inputs(spec, syms or self.syms(), 0x10F00,
                                                           code=code))

    def code_copies(self) -> dict:
        d = TEST / "code"
        d.mkdir()
        out = {}
        for name, src in (("state_snap.py", Path(SS.__file__)), ("frames.py", Path(FR.__file__)),
                          ("layout.py", Path(L.__file__)),
                          ("parse_le_fixup.py", Path(SS.parse_le_fixup.__file__))):
            shutil.copyfile(src, d / name)
            out[name] = d / name
        return out

    def test_fingerprint(self):
        """The spec, the save and the schedule each invalidate the kept snapshot; so do the code
        that takes and checks it and the symbols the facts read; comments do not."""
        save = TEST / "ch.sav"
        shutil.copyfile(REPO / SAVE, save)
        rel = save.relative_to(REPO).as_posix()
        sp = write_spec(TEST / "x.md", SPEC % (rel, GLOBAL))
        code = self.code_copies()
        base = self.fp(SS.load(sp), code=code)
        self.assertEqual(base, self.fp(SS.load(sp), code=code))
        text = sp.read_text(encoding="utf-8")
        cases = [
            ("prose outside the block", text.replace("# a test spec", "# another title"), True),
            ("a check", text.replace("== 7", "== 8"), False),
            ("the checkpoint", text.replace("at 9", "at 9 unsettled"), False),
            ("the schedule", text.replace("+500 enter", "+400 enter"), False),
            ("the keys", text.replace("+500 enter", "+500 enter +500 g"), False),
        ]
        for what, new, same in cases:
            with self.subTest(what):
                sp.write_text(new, encoding="utf-8")
                self.assertEqual(self.fp(SS.load(sp), code=code) == base, same)
        sp.write_text(text, encoding="utf-8")
        # the save's content
        b = bytearray(save.read_bytes())
        b[100] ^= 1
        save.write_bytes(bytes(b))
        self.assertNotEqual(self.fp(SS.load(sp), code=code), base)
        shutil.copyfile(REPO / SAVE, save)
        self.assertEqual(self.fp(SS.load(sp), code=code), base)
        # the code: what runs counts, a comment or a cache-only definition does not
        ss = code["state_snap.py"]
        t = ss.read_text(encoding="utf-8")
        for what, new, same in [
                ("a comment", t + "\n# a comment\n", True),
                ("check_facts changes", t.replace('"keys_read %d, want %d"', '"keys_read %d want %d"'),
                 False),
                ("original() changes (NOT_RUN)", t.replace(
                    "    key, d = cache_key(spec), snap_dir / ORIG",
                    "    key, d = cache_key(spec), snap_dir / ORIG\n    key = key"), True)]:
            with self.subTest(what):
                self.assertNotEqual(new, t)
                ss.write_text(new, encoding="utf-8")
                self.assertEqual(self.fp(SS.load(sp), code=code) == base, same)
                ss.write_text(t, encoding="utf-8")
        fr = code["frames.py"]
        t = fr.read_text(encoding="utf-8")
        fr.write_text(t.replace("CALL_SIZES = (5, 2, 3, 4, 6, 7)", "CALL_SIZES = (5, 2, 3, 6, 7)"),
                      encoding="utf-8")
        self.assertNotEqual(self.fp(SS.load(sp), code=code), base)
        fr.write_text(t, encoding="utf-8")
        # where the checked global is
        self.assertNotEqual(self.fp(SS.load(sp), self.syms(shift=4), code=code), base)

    def fake_take(self, fail: bool = False):
        calls = []

        def take(spec, side, exe, map_path, syms, getds, snap_dir):
            calls.append(side)
            if fail:
                raise RuntimeError("%s: keys_read 8, want 9" % spec.name)
            d = snap_dir / side
            d.mkdir(parents=True, exist_ok=True)
            for name in SS.payload(spec):
                (d / name).write_bytes(("%s %d\n" % (name, len(calls))).encode())
        return take, calls

    def test_taken_once(self):
        spec = SS.load(write_spec(TEST / "x.md"))
        take, calls = self.fake_take()
        self.assertEqual(SS.original(spec, TEST / "a", self.syms(), 0x10F00, "t", take), "produced")
        self.assertEqual(SS.original(spec, TEST / "b", self.syms(), 0x10F00, "t", take), "cached")
        self.assertEqual(calls, ["orig"])
        for name in SS.payload(spec):
            self.assertEqual((TEST / "a" / "orig" / name).read_bytes(),
                             (TEST / "b" / "orig" / name).read_bytes())
        marker = json.loads((TEST / "b" / "orig" / (SS.CACHED_MARKER % spec.name)).read_text(
            encoding="utf-8"))
        self.assertEqual((marker["namespace"], marker["key"]), ("t", spec.name))
        # the spec changed: taken again
        spec2 = SS.load(write_spec(TEST / "x.md", (SPEC % (SAVE, GLOBAL)).replace("== 7", "== 8")))
        self.assertEqual(SS.original(spec2, TEST / "c", self.syms(), 0x10F00, "t", take), "produced")
        self.assertEqual(calls, ["orig", "orig"])

    def test_failed_take_is_not_kept(self):
        spec = SS.load(write_spec(TEST / "x.md"))
        take, _ = self.fake_take(fail=True)
        with self.assertRaises(RuntimeError):
            SS.original(spec, TEST / "a", self.syms(), 0x10F00, "t", take)
        self.assertIsNone(shared_cache.lookup("t", spec.name,
                                              SS.original_inputs(spec, self.syms(), 0x10F00)))

    def test_cap(self):
        spec = SS.load(write_spec(TEST / "x.md"))
        take, calls = self.fake_take()
        old = SS.origcache.dosbox_slots.limit
        SS.origcache.dosbox_slots.limit = lambda: SS.origcache.MAX_SLOTS + 1
        try:
            with self.assertRaises(RuntimeError):
                SS.original(spec, TEST / "a", self.syms(), 0x10F00, "t", take)
            self.assertEqual(calls, [])
        finally:
            SS.origcache.dosbox_slots.limit = old


# --- what the tools gained -------------------------------------------------------------------

class UnitToolsTest(TempDir, unittest.TestCase):
    def test_frame_term(self):
        ram, lay, syms = make_snapshot()
        fr = FR.chain(ram, lay, syms, STACK_LO, STACK_HI)
        frame = lambda fn, i: FR.arg(ram, FR.innermost(fr, fn), i)
        lin_ = lambda n: lay.to_linear(syms.addr(n))
        dword = lambda a: struct.unpack_from("<I", ram, a)[0]
        self.assertEqual(T.eval_expr("frame:f:0", lin_, dword, frame), 0x1234)
        self.assertEqual(T.eval_expr("frame:g:0+2", lin_, dword, frame), 0x57)
        self.assertEqual(T.eval_expr("[&%s]+frame:g:0" % GLOBAL, lin_, dword, frame), 7 + 0x55)
        with self.assertRaises(ValueError):
            T.eval_expr("frame:f:0", lin_, dword)         # no call chain given
        for bad in ("frame:f", "frame::0", "frame:f:x"):
            with self.subTest(bad):
                with self.assertRaises(ValueError):
                    T.check_expr(bad)

    def test_timing_spec(self):
        spec = T.parse_spec("```timing\nsnapshot %s\nsnapshots idle 2\ncall f frame:f:1\n"
                            "track f seq\n```\n" % FIELD_MENU, "t")
        self.assertEqual(spec.snapshots, [(FIELD_MENU, 0), ("idle", 2)])
        self.assertEqual(spec.steps, [("call", "f", ["frame:f:1"])])
        self.assertEqual(T.snap_name(FIELD_MENU, 0), FIELD_MENU_NAME)
        self.assertEqual(T.snap_name("idle", 2), "idle_ch02")
        for bad in ("snapshot tests/timing/snap/none.md", "snapshot idle 2", "snapshot x.txt"):
            with self.subTest(bad):
                with self.assertRaises(Exception):
                    T.parse_spec("```timing\nsnapshots idle 2\n%s\ncall f\ntrack f seq\n```\n" % bad,
                                 "t")

    def test_sides(self):
        old = "old=C:/x/FD2.EXE,C:/x/fd2.map"
        for text, sides in ((old, [old]), ("orig,rebuild", ["orig", "rebuild"]),
                            ("orig;" + old, ["orig", old])):
            with self.subTest(text), mock.patch.object(SS, "take_spec", return_value=[]) as take, \
                    mock.patch.object(SS, "check_spec", return_value=[]) as check:
                self.assertEqual(SS.main(["take", "s.md", "--sides", text]), 0)
                self.assertEqual(take.call_args.args[1], sides)
                self.assertEqual(SS.main(["check", "s.md", "--sides", text]), 0)
                self.assertEqual(check.call_args.args[1], [T.side_name(s) for s in sides])

    def test_missing_side_names_the_command_that_takes_it(self):
        with self.assertRaisesRegex(RuntimeError, r"run `state_snap\.py take %s --sides c` first"
                                    % re.escape(FIELD_MENU)):
            SS.check_spec(FIELD_MENU, ["orig", "c"], TEST / "none")

    def test_func_io_and_emu_specs(self):
        import emu as E
        import func_io as F
        body = "case a\ncall f 1\n```\n"
        s = F.parse_spec("```funcio\nsnapshot %s\n%s" % (FIELD_MENU, body), "t")
        self.assertEqual(s.snapshot, (FIELD_MENU, 0))
        self.assertEqual(F.parse_spec("```funcio\nsnapshot idle 2\n" + body, "t").snapshot,
                         ("idle", 2))
        for bad in ("snapshot %s\nsnapshot idle 2\n" % FIELD_MENU, "snapshot tests/x.md\n",
                    "snapshot idle\n"):
            with self.subTest(bad):
                with self.assertRaises(Exception):
                    F.parse_spec("```funcio\n" + bad + body, "t")
        e = E.parse_spec("```emu\nfunction f\nsnapshots 2\nsnapshot %s\n```\n" % FIELD_MENU, "t")
        self.assertEqual(e.snapshots, [2, FIELD_MENU])
        # a later snapshots line replaces the chapters of an earlier one, as it always did
        e = E.parse_spec("```emu\nfunction f\nsnapshots 2\nsnapshot %s\nsnapshots 3-4\n```\n"
                         % FIELD_MENU, "t")
        self.assertEqual(e.snapshots, [FIELD_MENU, 3, 4])
        self.assertEqual((E.out_label(2), E.out_label(FIELD_MENU)), ("ch02", FIELD_MENU_NAME))
        self.assertEqual(E.snap_label(2), "idle_ch02")
        # a chapter's snapshot in the tool's directory, a state snapshot in state_snap's
        self.assertEqual(E.snap_path(TEST, "orig", 2, ".json"), TEST / "orig" / "idle_ch02.json")
        self.assertEqual(E.snap_path(TEST, "orig", FIELD_MENU, ".json"),
                         SS.SNAP / "orig" / (FIELD_MENU_NAME + ".json"))
        with self.assertRaises(ValueError):
            E.parse_spec("```emu\nfunction f\nsnapshot tests/timing/snap/none.md\n```\n", "t")


# --- reach -----------------------------------------------------------------------------------

class UnitReachTest(TempDir, unittest.TestCase):
    def test_with_tracks(self):
        text = "x\n```timing\nsnapshots idle 1\ncall a\nmarker b\ntrack c seq\n```\n"
        out = R.with_tracks(text, ["a", "b", "c", "d"])
        spec = T.parse_spec(out, "t")
        self.assertEqual(spec.tracks, {"c": ["seq"], "a": ["seq"], "d": ["seq"]})
        self.assertEqual(spec.markers, ["b"])
        # with no track line, a marker and a stub are still left out
        out = R.with_tracks("```timing\nsnapshots idle 1\ncall a\nmarker b\nstub e  # x\n```\n",
                            ["a", "b", "e"])
        spec = T.parse_spec(out, "t")
        self.assertEqual((spec.tracks, spec.markers, spec.stubs), ({"a": ["seq"]}, ["b"], ["e"]))
        spec = R.reach_spec("range", [1, 2], ["x"])
        self.assertEqual(spec.snapshots, [("range", 1), ("range", 2)])
        self.assertEqual(spec.steps[0][2], ["frame:fd2_wait_input_with_status_panel_repaint:0"])
        self.assertEqual(spec.tracks, {"x": ["seq"]})

    def test_entered(self):
        d = TEST / "out"
        d.mkdir()
        (d / "idle_ch01.orig.tsv").write_text(
            "D\t0\tok\t1\t1\t0\t0\t0\t1\t5\nF\t0\t0\tz\t1\t0\nC\t0\t0\ta\t3\t0\t0\nC\t0\t1\ta\t3\t0\t1\n"
            "O\t0\tb\n", encoding="utf-8")
        (d / "idle_ch02.orig.tsv").write_text("C\t0\t0\ta\t3\t0\t0\n", encoding="utf-8")
        (d / "idle_ch02.rebuild.tsv").write_text("C\t0\t0\tc\t3\t0\t0\n", encoding="utf-8")
        self.assertEqual(R.entered(d), {"a": ["idle_ch01", "idle_ch02"], "b": ["idle_ch01"]})

    def test_table(self):
        found = {"frame:idle": {"a": ["idle_ch01", "idle_ch02"]}, "spec:s": {"a": ["x"], "b": ["x"]}}
        kinds = {"a": {"timing"}, "b": {"calc"}, "c": {"timing", "asm"}, "d": {"calc"}, "e": set()}
        graph = {n: {"reachable": n != "d", "raw": [], "callers": ["m"] if n != "d" else []}
                 for n in "abcd"}
        graph["c"] = {"reachable": False, "raw": ["00051000"], "callers": []}
        rows = {r["function"]: r for r in R.reach_table(found, kinds, graph)}
        self.assertEqual(sorted(rows), ["a", "b", "c", "d"])
        self.assertEqual(rows["a"]["entered"], ["frame:idle(2)", "spec:s(1)"])
        self.assertEqual(rows["c"]["entered"], [])
        self.assertFalse(rows["c"]["unreachable"])            # a raw pointer to it exists
        self.assertTrue(rows["d"]["unreachable"])

    def test_judged(self):
        k = R.judged()
        self.assertEqual(len(k), len(list((REPO / "rebuild_info" / "records" / "functions").glob(
            "*.md"))) - 1)
        # read back the way the records write it, for one function of each kind
        for fn, kind in (("fd2_calc_magic_damage", "calc"), ("fd2_blit_rectangle", "timing"),
                         ("fd2_tile_blit_24x24_passthrough", "asm")):
            text = (REPO / "rebuild_info" / "records" / "functions" / (fn + ".md")).read_text(
                encoding="utf-8")
            self.assertIn(kind, k[fn], text[:200])


# --- live ------------------------------------------------------------------------------------

class LiveTest(TempDir, unittest.TestCase):
    """battle_field_menu.md taken on both sides, counted, and opened by emu and func_io."""
    NS = "state_snap_original_test"

    def setUp(self):
        super().setUp()
        self.assertTrue(shared_cache.discard(self.NS, FIELD_MENU_NAME))
        self._snap = SS.SNAP
        SS.SNAP = TEST / "snap"             # where the tools read state snapshots from

    def tearDown(self):
        SS.SNAP = self._snap
        shared_cache.discard(self.NS, FIELD_MENU_NAME)

    def test_take_check_count(self):
        import emu as E
        import func_io as F
        spec = SS.load(FIELD_MENU)
        snap = TEST / "snap"
        sides, syms = SS.tool_sides(["orig", "rebuild"], snap)
        getds = {s: syms[s].addr(L.GETDS) for s in sides}
        self.assertEqual(SS.original(spec, snap, syms["orig"], getds["orig"], self.NS), "produced")
        self.assertEqual(SS.original(spec, TEST / "again", syms["orig"], getds["orig"], self.NS),
                         "cached")
        for name in SS.payload(spec):
            self.assertEqual((snap / "orig" / name).read_bytes(),
                             (TEST / "again" / "orig" / name).read_bytes())
        SS.take(spec, "rebuild", sides["rebuild"][0], sides["rebuild"][1], syms["rebuild"],
                getds["rebuild"], snap)
        for s in sides:
            ram, lay, info = SS.verify(FIELD_MENU, s, snap / s / spec.name, sides[s][0], syms[s])
            self.assertEqual(info["facts"]["keys_read"], 9)
            self.assertIn("fd2_settings_menu_input_step", SS.chain_names(info["facts"], syms[s]))
            self.assertEqual(info["checkpoint"], "settled")
        # the arguments frame: reads are the menu's own arrays: the four option ids the original's
        # template holds (the rebuild has no such global: the 16 bytes are the initial value of
        # fd2_field_command_menu_loop's local array sprite_groups), so both sides are compared
        # with the original's template, whose address comes from the Ghidra label
        sn = {s: T.Snap(s, FIELD_MENU, 0, sides[s][0], syms[s], snap) for s in sides}
        tpl = sn["orig"].lin("data_fd2_ui_field_command_menu_options_template")
        want = sn["orig"].ram[tpl:tpl + 16]
        for s in sides:
            a = sn[s].frame_arg("fd2_settings_menu_input_step", 0)
            self.assertEqual(sn[s].ram[a:a + 16], want, s)
        # a count from it: the call runs to its end on both sides and is compared
        spec_t = T.parse_spec(
            "```timing\nsnapshot %s\ncall fd2_close_cross_menu_with_slide "
            "frame:fd2_settings_menu_input_step:0 frame:fd2_settings_menu_input_step:1\n"
            "track fd2_close_cross_menu_with_slide arg0:h0x10 arg1:h0x10\n```\n" % FIELD_MENU,
            "live")
        rep = T.count(spec_t, ["orig", "rebuild"], TEST / "count", snap)
        e = rep["snapshots"][FIELD_MENU_NAME]
        for s in sides:
            self.assertEqual((e["drivers"][s]["n"], e["drivers"][s]["not_ok"], e["drivers"][s]["open"]),
                             (1, [], []), s)
        g = rep["functions"]["rebuild"]["fd2_close_cross_menu_with_slide"]
        self.assertEqual((g["common"], g["calls"]), (1, [1, 1]))
        # the original's CallCount output from the shared cache equals running it (tools/timing:
        # the report but its 'original' field, the output but the wall-clock ms of each D line)
        got = {}
        for mode, both in (("both", True), ("cached", False)):
            out = TEST / ("count_" + mode)
            r = T.count(spec_t, ["orig", "rebuild"], out, snap, both=both)
            got[mode] = (r.pop("original"), r, strip_ms(
                (out / ("%s.orig.tsv" % FIELD_MENU_NAME)).read_text(encoding="utf-8")))
        self.assertEqual(set(got["both"][0].values()), {"run"})
        self.assertEqual(set(got["cached"][0].values()), {"cached"})
        self.assertEqual(got["cached"][1:], got["both"][1:])
        # emu and func_io open it, checked against its spec
        side = E.Side("orig", FIELD_MENU, syms["orig"], E.Spec("f", snapshots=[FIELD_MENU]), snap)
        self.assertEqual(side.exe_sha1, E.sha1(sides["orig"][0]))
        fspec = F.parse_spec("```funcio\nsnapshot %s\ncase a\ncall f 1\n```\n" % FIELD_MENU, "t")
        self.assertEqual(T.Snap("orig", *fspec.snapshot, sides["orig"][0], syms["orig"], snap).facts,
                         sn["orig"].facts)
        # a snapshot whose spec no longer matches is refused on use
        changed = TEST / "changed.md"
        changed.write_text(Path(REPO / FIELD_MENU).read_text(encoding="utf-8").replace(
            "expect data_fd2_chapter_current_chapter_id:4 == 1",
            "expect data_fd2_chapter_current_chapter_id:4 == 2"), encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "another spec"):
            SS.verify(changed, "orig", snap / "orig" / spec.name, sides["orig"][0], syms["orig"])
        # a take whose state check fails writes nothing and keeps nothing
        bad = SS.load(changed)
        with self.assertRaisesRegex(RuntimeError, "want == 0x2"):
            SS.take(bad, "orig", SS.dosrun.ORIGINAL_EXE, None, syms["orig"], getds["orig"], snap)
        self.assertFalse((snap / "orig" / (bad.name + ".json")).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
