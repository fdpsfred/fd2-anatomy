"""Tests for the original's side kept in the shared cache: battlesnap.py (the original's battle-start
snapshots, shared by tools/emu, tools/timing and tools/func_io) and origout.py (the original's
output of EmuRun.java, CallCount.java and FuncIo.java).

    python tools/emu/test_original_cache.py -k Unit     # no DOSBox-X run, no Ghidra
    python tools/emu/test_original_cache.py             # also a real take, DOSBox-X, LLVM and Ghidra

DOSBox-X and LLVM must be installed for the unit tests too: the fingerprint of the original's
snapshots reads the DOSBox-X executable and the versions of clang and ld.lld.

The unit tests keep their results in a temporary cache (FD2_CACHE); origout.run is driven by a fake
Ghidra whose "emulator" writes an output derived from everything it was given, and battlesnap's
take is replaced by one that writes files, so what is kept and when is checked without running
anything. The fingerprint inputs are checked on altered copies of the code.

The live test takes the original's CH02 snapshots into a namespace of its own (emptied at start and
end): taken once, then from the cache into another directory, byte for byte the same, and the
snapshots tools/emu and tools/timing open from there pass their checks.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "timing"))
import battlesnap as B  # noqa: E402
import origout as O  # noqa: E402

shared_cache = O.shared_cache
TEST = REPO / "workspace" / "emu" / "test_original_cache"
CH = 2


class TempCache:
    """A fresh FD2_CACHE for one test."""

    def setUp(self):
        self._old = os.environ.get("FD2_CACHE")
        self._dir = tempfile.mkdtemp(prefix="fd2-cache-test-")
        os.environ["FD2_CACHE"] = self._dir
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)

    def tearDown(self):
        if self._old is None:
            os.environ.pop("FD2_CACHE", None)
        else:
            os.environ["FD2_CACHE"] = self._old
        shutil.rmtree(self._dir, ignore_errors=True)


# --- origout ---------------------------------------------------------------------------------

class FakeGhidra:
    """post_script of a Ghidra whose emulator writes, to the job's out path, a digest of the RAM
    file, the job's other lines and the script; and whose GhidraState.java reports the next of
    `states` (unsaved changes, modification number), or no change."""

    def __init__(self):
        self.runs, self.states = 0, []

    def __call__(self, script: Path, args: str) -> str:
        if script == O.STATE_SCRIPT:
            changed, mod = self.states.pop(0) if self.states else ("false", 7)
            return "Program: FD2.LE\nstate changed=%s mod=%d saved=1 ident=x\n" % (changed, mod)
        self.runs += 1
        ram = out = None
        body = []
        for line in Path(args).read_text(encoding="utf-8").splitlines():
            f = line.split(" ", 1)
            if f[0] == "ram":
                ram = Path(f[1]).read_bytes()
            elif f[0] == "out":
                out = Path(f[1])
            else:
                body.append(line)
        h = hashlib.sha256(ram + "\n".join(body).encode() + script.read_bytes()).hexdigest()
        # the output echoes the names of the job, as CallCount.java and FuncIo.java do
        out.write_text("".join("N\t%s\n" % l.split(" ")[-1] for l in body if l.startswith("name "))
                       + "H\t%s\n" % h, encoding="utf-8")
        return "Fake done\n"


def placeholders(body: str) -> tuple:
    """A canonical form like the tools': a `name ADDR NAME` line keeps only its address."""
    names, run = {}, []
    for line in body.splitlines():
        f = line.split(" ")
        if f[0] == "name":
            names["@" + f[1]] = f[2]
            f[2] = "@" + f[1]
        run.append(" ".join(f))
    text = "\n".join(run) + "\n"

    def restore(out: str) -> str:
        return "".join(("N\t%s\n" % names[l[2:]]) if l.startswith("N\t") else l + "\n"
                       for l in out.splitlines())
    return text, text, restore


class UnitOrigoutTest(TempCache, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.ghidra = FakeGhidra()
        self.version = ["12.1.2"]
        self._gv = O.ghidra_version
        O.ghidra_version = lambda: self.version[0]
        self.script = TEST / "Script.java"
        self.script.write_text("class Script {}\n", encoding="utf-8")
        self.ram = b"\x01" * 64

    def tearDown(self):
        O.ghidra_version = self._gv
        super().tearDown()

    def job(self, d: str, body: str = "entry 1000\nname 2000 fd2_a\n", ram: bytes | None = None) -> Path:
        dd = TEST / d
        dd.mkdir(parents=True, exist_ok=True)
        (dd / "ram.bin").write_bytes(self.ram if ram is None else ram)
        p = dd / "x.job"
        p.write_text("ram %s\nout %s\n%s" % ((dd / "ram.bin").as_posix(), (dd / "x.tsv").as_posix(),
                                              body), encoding="utf-8")
        return p

    def run_(self, d: str, body: str = "entry 1000\nname 2000 fd2_a\n", ram: bytes | None = None,
             both: bool = False) -> tuple:
        job = self.job(d, body, ram)
        how = O.run(self.script, "Fake done", "test_ns", "idle_ch02",
                    self.ram if ram is None else ram, job, self.ghidra, placeholders, both)
        return how, (job.parent / "x.tsv").read_text(encoding="utf-8")

    def test_kept_and_reused(self):
        how, out = self.run_("a")
        self.assertEqual((how, self.ghidra.runs), ("produced", 1))
        self.assertIn("N\tfd2_a\n", out)
        # another working directory (other ram and out paths): the kept output
        how, out2 = self.run_("b")
        self.assertEqual((how, self.ghidra.runs, out2), ("cached", 1, out))

    def test_each_input_invalidates(self):
        self.run_("a")
        runs = self.ghidra.runs
        changes = {
            "ram": lambda: self.run_("c", ram=b"\x02" * 64),
            "job": lambda: self.run_("c", body="entry 1004\nname 2000 fd2_a\n"),
            "script": lambda: (self.script.write_text("class Script { }\n", encoding="utf-8"),
                               self.run_("c"))[1],
            "ghidra": lambda: (self.version.__setitem__(0, "12.1.3"), self.run_("c"))[1],
        }
        for name, change in changes.items():
            with self.subTest(name):
                how, _ = change()
                runs += 1
                self.assertEqual((how, self.ghidra.runs), ("produced", runs))

    def test_script_line_ends_do_not_invalidate(self):
        self.script.write_bytes(b"class Script {\n}\n")
        self.run_("a")
        self.script.write_bytes(b"class Script {\r\n}\r\n")     # a CRLF checkout
        self.assertEqual((self.run_("b")[0], self.ghidra.runs), ("cached", 1))

    def test_names_do_not_invalidate(self):
        _, out = self.run_("a")
        how, out2 = self.run_("b", body="entry 1000\nname 2000 fd2_renamed\n")
        self.assertEqual((how, self.ghidra.runs), ("cached", 1))
        self.assertEqual(out2, out.replace("fd2_a", "fd2_renamed"))
        kept = next(Path(self._dir, "test_ns", "idle_ch02").glob("*/" + O.PAYLOAD))
        self.assertNotIn("fd2_", kept.read_text(encoding="utf-8"))

    def test_both_neither_reads_nor_keeps(self):
        self.run_("a")
        how, out = self.run_("b", both=True)
        self.assertEqual((how, self.ghidra.runs), ("run", 2))
        self.assertIn("N\tfd2_a\n", out)        # the job as written, names and all
        how, _ = self.run_("c", body="entry 1008\nname 2000 fd2_a\n", both=True)
        how, _ = self.run_("c", body="entry 1008\nname 2000 fd2_a\n")
        self.assertEqual(how, "produced")

    def test_unsaved_ghidra_is_not_kept(self):
        self.ghidra.states = [("true", 7), ("true", 7)]
        how, out = self.run_("a")
        self.assertEqual(how, "produced unsaved")
        self.assertIn("H\t", out)
        self.ghidra.states = [("false", 7), ("true", 8)]        # a change came in during the run
        self.assertEqual(self.run_("a")[0], "produced unsaved")
        self.ghidra.states = [("false", 7), ("false", 8)]       # saved again during the run
        self.assertEqual(self.run_("a")[0], "produced unsaved")
        self.assertEqual(self.run_("a")[0], "produced")
        self.assertEqual(self.run_("a")[0], "cached")
        self.assertEqual(self.ghidra.runs, 4)

    def test_split_job(self):
        self.assertEqual(O.split_job("ram r.gz\nesp 10\nout o.tsv\n\ncall 1 -\n"),
                         ("r.gz", "o.tsv", "esp 10\ncall 1 -\n"))
        with self.assertRaises(ValueError):
            O.split_job("ram r.gz\nesp 10\n")


# --- battlesnap ------------------------------------------------------------------------------

def fake_syms(shift: int = 0, getds_shift: int = 0):
    """Symbols naming the globals read_state reads (and __GETDS) at made-up addresses."""
    items = [B.Y.Item(0x50000 + 0x10 * i + shift, n, 4) for i, n in enumerate(B.READ)]
    return B.Y.Symbols({B.L.GETDS: 0x10000 + getds_shift}, items)


class UnitBattlesnapTest(TempCache, unittest.TestCase):
    def inputs(self, syms=None, code=None):
        syms = syms or fake_syms()
        return shared_cache.fingerprint(B.original_inputs(CH, syms, syms.addr(B.L.GETDS), code=code))

    def code_copies(self) -> dict:
        d = TEST / "code"
        d.mkdir()
        out = {}
        for name, src in (("battlesnap.py", Path(B.__file__)), ("layout.py", Path(B.L.__file__)),
                          ("parse_le_fixup.py", Path(B.parse_le_fixup.__file__))):
            shutil.copyfile(src, d / name)
            out[name] = d / name
        return out

    def test_fingerprint_inputs(self):
        code = self.code_copies()
        base = self.inputs(code=code)
        self.assertEqual(base, self.inputs(code=code))
        names = set(B.original_inputs(CH, fake_syms(), 0x10000, code=code))
        self.assertTrue({"exe", "save", "schedule", "game_files", "layout", "snap:battlesnap.py",
                         "snap:layout.py", "snap:parse_le_fixup.py", "snap:readers"} <= names)
        snap = code["battlesnap.py"]
        text = snap.read_text(encoding="utf-8")
        cases = [  # (what, new text of battlesnap.py, the kept snapshots still hold)
            ("a comment", text + "\n# a comment\n", True),
            ("take runs another statement", text.replace(
                "    sched = keyinj.parse(schedule_text())",
                "    sched = keyinj.parse(schedule_text())\n    sched = sched"), False),
            ("check_state changes", text.replace('want %s" % (k, st[k], want)',
                                                 'want %s!" % (k, st[k], want)'), False),
            ("original() changes (NOT_RUN)", text.replace(
                "    key, d = cache_key(ch), snap_dir / ORIG",
                "    key, d = cache_key(ch), snap_dir / ORIG\n    key = key"), True),
        ]
        for what, new, same in cases:
            with self.subTest(what):
                self.assertNotEqual(new, text)
                snap.write_text(new, encoding="utf-8")
                self.assertEqual(self.inputs(code=code) == base, same)
                snap.write_text(text, encoding="utf-8")
        lay = code["layout.py"]
        t = lay.read_text(encoding="utf-8")
        lay.write_text(t.replace("GETDS = \"__GETDS\"", "GETDS = \"__GETDS\"\nX = 1"), encoding="utf-8")
        self.assertNotEqual(self.inputs(code=code), base)
        lay.write_text(t, encoding="utf-8")
        self.assertNotEqual(self.inputs(fake_syms(shift=4), code=code), base)
        self.assertNotEqual(self.inputs(fake_syms(getds_shift=4), code=code), base)
        self.assertNotEqual(shared_cache.fingerprint(B.original_inputs(CH + 1, fake_syms(), 0x10000, code=code)),
                            base)

    def fake_take(self, fail: bool = False):
        calls = []

        def take(side, ch, exe, map_path, syms, getds, snap_dir):
            calls.append((side, ch))
            if fail:
                raise RuntimeError("ch%02d idle: no cell marked" % ch)
            d = snap_dir / side
            d.mkdir(parents=True, exist_ok=True)
            for name in B.payload(ch):
                (d / name).write_bytes(("%s %d\n" % (name, len(calls))).encode())
        return take, calls

    def test_original_taken_once(self):
        take, calls = self.fake_take()
        old = B.take
        B.take = take
        try:
            syms = fake_syms()
            self.assertEqual(B.original(CH, TEST / "a", syms, 0x10000, "test_snap"), "produced")
            self.assertEqual(B.original(CH, TEST / "b", syms, 0x10000, "test_snap"), "cached")
            self.assertEqual(calls, [("orig", CH)])
            for name in B.payload(CH):
                self.assertEqual((TEST / "a" / "orig" / name).read_bytes(),
                                 (TEST / "b" / "orig" / name).read_bytes())
            marker = json.loads((TEST / "b" / "orig" / (B.CACHED_MARKER % CH)).read_text(encoding="utf-8"))
            self.assertEqual((marker["namespace"], marker["key"]), ("test_snap", "ch%02d" % CH))
            self.assertFalse((TEST / "a" / "orig" / (B.CACHED_MARKER % CH)).exists())
            # another reader layout: taken again
            self.assertEqual(B.original(CH, TEST / "c", fake_syms(shift=4), 0x10000, "test_snap"),
                             "produced")
        finally:
            B.take = old

    def test_failed_take_is_not_kept(self):
        take, calls = self.fake_take(fail=True)
        old = B.take
        B.take = take
        try:
            with self.assertRaises(RuntimeError):
                B.original(CH, TEST / "a", fake_syms(), 0x10000, "test_snap")
            self.assertIsNone(shared_cache.lookup("test_snap", "ch%02d" % CH,
                                                  B.original_inputs(CH, fake_syms(), 0x10000)))
        finally:
            B.take = old

    def test_cap(self):
        take, calls = self.fake_take()
        old = (B.take, B.origcache.dosbox_slots.limit)
        B.take, B.origcache.dosbox_slots.limit = take, lambda: B.origcache.MAX_SLOTS + 1
        try:
            with self.assertRaises(RuntimeError):
                B.original(CH, TEST / "a", fake_syms(), 0x10000, "test_snap")
            self.assertEqual(calls, [])
        finally:
            B.take, B.origcache.dosbox_slots.limit = old


# --- live ------------------------------------------------------------------------------------

class LiveTest(unittest.TestCase):
    """A real take of the original's CH02 into a namespace of its own, and Ghidra's reports."""
    NS = "battle_snap_original_test"

    def setUp(self):
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)
        self.assertTrue(shared_cache.discard(self.NS, B.cache_key(CH)))

    def tearDown(self):
        shared_cache.discard(self.NS, B.cache_key(CH))

    def test_taken_once_and_shared(self):
        import emu as E
        import timing as T
        osyms = E.original_symbols(TEST / "orig_symbols.tsv",
                                   B.snapshot.le_objects(B.dosrun.ORIGINAL_EXE))
        getds = osyms.addr(B.L.GETDS)
        self.assertEqual(B.original(CH, TEST / "a", osyms, getds, self.NS), "produced")
        self.assertEqual(B.original(CH, TEST / "b", osyms, getds, self.NS), "cached")
        for name in B.payload(CH):
            self.assertEqual((TEST / "a" / "orig" / name).read_bytes(),
                             (TEST / "b" / "orig" / name).read_bytes(), name)
        for state in B.STATES:
            sn = T.Snap("orig", state, CH, B.dosrun.ORIGINAL_EXE, osyms, TEST / "b")
            self.assertEqual(B.check_state(sn.facts, state, CH), [])
        side = E.Side("orig", CH, osyms, E.Spec("fd2_calc_magic_damage", snapshots=[CH]), TEST / "b")
        info = json.loads(E.snap_path(TEST / "b", "orig", CH, ".json").read_text(encoding="utf-8"))
        self.assertEqual(info["game_state"][B.snapshot.CHAPTER], CH - 1)
        self.assertEqual(side.exe_sha1, E.sha1(B.dosrun.ORIGINAL_EXE))

    def test_ghidra_reports(self):
        import emu as E
        v = json.loads(O.ghidra_version())
        self.assertRegex(v["ghidra"], r"^\d+\.\d+")
        self.assertTrue(v["java"])
        self.assertRegex(O.ghidra_state(E.post_script), r"^state changed=(true|false) mod=")


if __name__ == "__main__":
    unittest.main(verbosity=2)
