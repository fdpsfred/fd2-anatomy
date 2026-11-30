"""Tests for the original-result cache of the whole-game differential: origcache.py, decode.py,
and cases.py taking the original's side from it.

    python tools/wgd/test_origcache.py -k Unit      # no DOSBox-X
    python tools/wgd/test_origcache.py              # also the real runs (DOSBox-X, Watcom, LLVM)

Unit: the fingerprint is computed over copies of every input in an emptied
workspace/wgd/test_origcache/ and the results are kept in a temporary cache (FD2_CACHE); each
input is changed in turn on its copy and the saved result must no longer be found, then found
again once the copy is put back.

Real runs: two cases of the case table, a battle case (ch01_end_turn) and a town case
(ch02_town), are run three times against one rebuild, with the original's results kept in the real
cache under a namespace of their own that the test empties first (the DOSBox-X slots live in the
real cache too, so it is not swapped): taking the original from the cache when it has none (the
original runs and is saved), taking it from the cache, and running both sides. The three
comparisons must be the same.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "shared_cache"))
sys.path.insert(0, str(HERE.parent / "dosbox_slots"))
import cases  # noqa: E402
import deadsave  # noqa: E402
import dosbox_slots  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import origcache  # noqa: E402
import shared_cache  # noqa: E402
import snapshot as S  # noqa: E402
import wgd  # noqa: E402

TEST = REPO / "workspace" / "wgd" / "test_origcache"
BATTLE_SAV = REPO / "tests" / "saves" / "battle" / "ch01.sav"
OTHER_SAV = REPO / "tests" / "saves" / "battle" / "ch02.sav"
SCHED = REPO / "tests" / "wgd" / "end_turn" / "ch01.sched"
CYCLES = wgd.DEFAULT_CYCLES
LIVE_CASES = ("ch01_end_turn", "ch02_town")
LIVE_NS = "wgd_original_test"
# files of the tools that must not be inputs: the comparison, the exception records, the block
# coverage, the case table and this cache
NOT_INPUTS = ("wgd.py", "blockcov.py", "cases.py", "origcache.py")


def flip_last_byte(p: Path) -> None:
    d = bytearray(p.read_bytes())
    d[-1] ^= 0xFF
    p.write_bytes(bytes(d))


class TempCache:
    """FD2_CACHE pointed at a fresh temporary directory for the duration of a test."""

    def setUp(self):
        self._old = os.environ.get("FD2_CACHE")
        self._tmp = tempfile.TemporaryDirectory(prefix="fd2-origcache-")
        os.environ["FD2_CACHE"] = self._tmp.name

    def tearDown(self):
        if self._old is None:
            del os.environ["FD2_CACHE"]
        else:
            os.environ["FD2_CACHE"] = self._old
        self._tmp.cleanup()


class FingerprintUnit(TempCache, unittest.TestCase):
    """Every input of an original run's result, changed alone, makes the saved result go away."""

    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)
        root = TEST / "copies"
        shutil.copytree(dosrun.GAME_DIR, root / "game")
        shutil.copyfile(dosrun.ORIGINAL_EXE, root / "FD2.EXE")
        shutil.copytree(S.SRC, root / "src")
        (root / "code").mkdir()
        code = {}
        for name, p in origcache.Sources().code.items():
            shutil.copyfile(p, root / "code" / name)
            code[name] = root / "code" / name
        shutil.copyfile(BATTLE_SAV, root / "FD2.SAV")
        shutil.copyfile(SCHED, root / "case.sched")
        cls.root = root
        cls.toolchain = keyinj.toolchain()
        cls.dosbox = dosbox_slots.executable_digest()
        cls.sources = origcache.Sources(
            exe=root / "FD2.EXE", game_dir=root / "game", code=code,
            include=root / "src" / "include", src=root / "src", toolchain=cls.toolchain,
            dosbox=cls.dosbox)

    def inputs(self, sources=None, sav=None, sched=None, cycles=CYCLES, turbo=True):
        return origcache.inputs(sav or self.root / "FD2.SAV", sched or self.root / "case.sched",
                                cycles, turbo, sources or self.sources)

    def setUp(self):
        super().setUp()
        self.base = self.inputs()
        shared_cache.store(origcache.NAMESPACE, "case", self.base,
                           lambda d: [(d / n).write_text("{}", encoding="utf-8")
                                      for n in origcache.PAYLOAD])
        self.assertIsNotNone(self.found(self.base))

    def found(self, ins):
        return shared_cache.lookup(origcache.NAMESPACE, "case", ins)

    def check(self, what, change, undo, valid=False):
        """After change() the saved result is gone (or with valid, still there); after undo() it
        is there again."""
        change()
        try:
            got = self.found(self.inputs())
            if valid:
                self.assertIsNotNone(got, "%s should keep the saved result" % what)
            else:
                self.assertIsNone(got, "%s should make the saved result go" % what)
        finally:
            undo()
        self.assertIsNotNone(self.found(self.inputs()), "%s put back" % what)

    def edit(self, path: Path, new_text: str):
        old = path.read_bytes()
        return (lambda: path.write_text(new_text, encoding="utf-8", newline="")), \
            (lambda: path.write_bytes(old))

    def test_copies_equal_the_real_tree(self):
        # the copies hold none of NOT_INPUTS, so the fingerprint
        # being the same over the real tree shows they are not read
        real = origcache.inputs(BATTLE_SAV, SCHED, CYCLES, True)
        self.assertEqual(shared_cache.fingerprint(real), shared_cache.fingerprint(self.base))
        names = set(self.base)
        self.assertEqual(names, {"exe", "game_files", "save", "schedule", "toolchain", "dosbox",
                                 "settings", "layout", "keyinj.S", "keyinj.py", "dosrun.py",
                                 "decode.py", "snapshot.py"})
        for name in NOT_INPUTS:
            self.assertNotIn(name, names)
            self.assertFalse(any(isinstance(v, Path) and v.name == name for v in real.values()))

    def test_exe(self):
        p = self.root / "FD2.EXE"
        self.check("the original FD2.EXE", lambda: flip_last_byte(p), lambda: flip_last_byte(p))

    def test_game_files(self):
        p = self.root / "game" / "FDFIELD.DAT"
        self.check("a game file", lambda: flip_last_byte(p), lambda: flip_last_byte(p))
        extra = self.root / "game" / "EXTRA.DAT"
        self.check("a new game file", lambda: extra.write_bytes(b"x"), extra.unlink)
        # FD2.EXE and FD2.SAV of the game directory are replaced in every run
        for name in ("FD2.SAV", "FD2.EXE"):
            p = self.root / "game" / name
            had = p.read_bytes() if p.exists() else None
            self.check("the game directory's %s" % name, lambda: p.write_bytes(b"other"),
                       (lambda: p.write_bytes(had)) if had is not None else p.unlink, valid=True)

    def test_save(self):
        self.assertIsNone(self.found(self.inputs(sav=OTHER_SAV)))
        p = self.root / "FD2.SAV"
        self.check("the save", lambda: flip_last_byte(p), lambda: flip_last_byte(p))

    def test_derived_save_by_content(self):
        # the town-menu case table's derived save, written twice to two places, and a different
        # derivation of the same save
        table = cases.read_cases()
        derived = [c for c in table.values() if c.dead]
        self.assertTrue(derived)
        dead = derived[0].dead
        a = deadsave.write(dead, TEST / "derived" / "a.sav")
        b = deadsave.write(dead, TEST / "derived" / "b.sav")
        self.assertEqual(shared_cache.fingerprint(self.inputs(sav=a)),
                         shared_cache.fingerprint(self.inputs(sav=b)))
        self.assertNotEqual(shared_cache.fingerprint(self.inputs(sav=a)),
                            shared_cache.fingerprint(self.inputs(sav=dead.path)))

    def test_schedule(self):
        p = self.root / "case.sched"
        text = p.read_text(encoding="utf-8")
        sched = keyinj.parse(text)
        self.check("a comment in the schedule", *self.edit(p, text + "\n# only a comment\n"),
                   valid=True)
        self.check("one more key", *self.edit(p, text + "\nesc\n"))
        m = re.search(r"\brest=(\d+)", text)
        self.assertEqual(int(m.group(1)), sched.rest)
        # a rest= that still opens the same checkpoints changes no key either
        other = text[:m.start(1)] + str(sched.rest - 1) + text[m.end(1):]
        self.check("rest=", *self.edit(p, other))

    def test_code(self):
        p = self.sources.code["keyinj.S"]
        self.check("keyinj.S", *self.edit(p, p.read_text(encoding="utf-8") + "\n# x\n"))
        # a checkout's line endings (core.autocrlf in a worktree) are no change of the source
        raw = p.read_bytes()
        crlf = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        self.assertNotEqual(crlf, raw.replace(b"\r\n", b"\n"))
        for what, data in (("keyinj.S with CRLF line ends", crlf),
                           ("keyinj.S with LF line ends", raw.replace(b"\r\n", b"\n"))):
            self.check(what, lambda d=data: p.write_bytes(d), lambda: p.write_bytes(raw),
                       valid=True)
        for name in ("keyinj.py", "dosrun.py", "decode.py", "snapshot.py"):
            p = self.sources.code[name]
            text = p.read_text(encoding="utf-8")
            self.check("a statement in %s" % name, *self.edit(p, text + "\nX_TEST = 1\n"))
            self.check("a comment in %s" % name, *self.edit(p, text + "\n# only a comment\n"),
                       valid=True)
            # the module docstring
            self.assertTrue(text.startswith('"""'), name)
            self.check("the docstring of %s" % name, *self.edit(p, '"""x' + text[3:]),
                       valid=True)

    def test_definitions_an_original_run_does_not_use(self):
        # a changed body of each left-out definition keeps the result; the same change to a
        # definition that runs does not
        for name, defs in origcache.NOT_RUN.items():
            p = self.sources.code[name]
            text = p.read_text(encoding="utf-8")
            for d in defs:
                m = re.search(r"^def %s\(.*?:\n(\s+)" % d, text, re.M | re.S)
                if m:
                    changed = text[:m.end()] + "_unused = 0\n" + m.group(1) + text[m.end():]
                else:
                    m = re.search(r"^%s = " % d, text, re.M)
                    self.assertIsNotNone(m, (name, d))
                    changed = text[:m.end()] + "0 or " + text[m.end():]
                self.check("%s in %s" % (d, name), *self.edit(p, changed), valid=True)
        p = self.sources.code["snapshot.py"]
        text = p.read_text(encoding="utf-8")
        m = re.search(r"^def layout_original\(.*?:\n(\s+)", text, re.M | re.S)
        changed = text[:m.end()] + "_unused = 0\n" + m.group(1) + text[m.end():]
        self.check("layout_original in snapshot.py", *self.edit(p, changed))

    def test_left_out_definition_must_exist(self):
        with self.assertRaisesRegex(ValueError, "no top-level"):
            origcache.code_part(self.sources.code["snapshot.py"], ("no_such_function",))

    def test_tools_and_settings(self):
        for what, sources in (
                ("the LLVM toolchain", origcache.Sources(**{**self.sources.__dict__,
                                                            "toolchain": self.toolchain + " x"})),
                ("the DOSBox-X executable", origcache.Sources(**{**self.sources.__dict__,
                                                                 "dosbox": "0" * 64}))):
            self.assertIsNone(self.found(self.inputs(sources=sources)), what)
        self.assertIsNone(self.found(self.inputs(cycles="fixed 30000")), "cycles")
        self.assertIsNone(self.found(self.inputs(turbo=False)), "turbo")

    def test_src_symbol_place(self):
        # move one decoded scalar's address comment; the header is the original's layout
        include = self.root / "src" / "include"
        name = S.SCALARS[0]
        for h in sorted(include.glob("*.h")):
            text = h.read_text(encoding="utf-8")
            m = re.search(r"\b%s\s*;.*?/\*\s*0x([0-9A-Fa-f]+)" % re.escape(name), text)
            if m:
                moved = "%X" % (int(m.group(1), 16) + 4)
                self.check("the place of %s" % name,
                           *self.edit(h, text[:m.start(1)] + moved + text[m.end(1):]))
                return
        self.fail("%s has no address comment in src/include/" % name)

    def test_src_malloc_length(self):
        ptr = S.POINTERS["ROSTER"]
        pat = re.compile(r"\b%s\s*=\s*\([^)]*\)\s*malloc\(\s*(0x[0-9A-Fa-f]+|\d+)" % ptr)
        hits = [(p, m) for p in sorted((self.root / "src").rglob("*.c"))
                for m in [pat.search(p.read_text(encoding="latin-1"))] if m]
        self.assertEqual(len(hits), 1)
        p, m = hits[0]
        text = p.read_text(encoding="latin-1")
        new = text[:m.start(1)] + hex(int(m.group(1), 0) + 4) + text[m.end(1):]
        old = p.read_bytes()
        self.check("the roster's malloc length", lambda: p.write_text(new, encoding="latin-1",
                                                                     newline=""),
                   lambda: p.write_bytes(old))

    def test_src_comments_and_bodies_keep_the_result(self):
        src = self.root / "src"
        h = sorted((src / "include").glob("*.h"))[0]
        self.check("a comment in a header", *self.edit(
            h, h.read_text(encoding="utf-8") + "\n/* only a comment */\n"), valid=True)
        c = next(p for p in sorted(src.rglob("*.c"))
                 if re.search(r"^\{\n", p.read_text(encoding="latin-1"), re.M))
        text = c.read_text(encoding="latin-1")
        i = re.search(r"^\{\n", text, re.M).end()
        body = text[:i] + "    (void)0;   /* a changed function body */\n" + text[i:]
        old = c.read_bytes()
        self.check("a function body in %s" % c.name,
                   lambda: c.write_text(body, encoding="latin-1", newline=""),
                   lambda: c.write_bytes(old), valid=True)


class FetchUnit(TempCache, unittest.TestCase):

    def test_fetch_puts_the_result_into_a_fresh_directory(self):
        ins = origcache.inputs(BATTLE_SAV, SCHED, CYCLES, True)
        self.assertIsNone(origcache.fetch("case", TEST / "fetch" / "orig", ins))
        payload = {"checkpoints.json": json.dumps({"schedule": "s", "checkpoints": {}}),
                   "run.json": json.dumps({"ended": "done", "keys": 3})}

        def fill(d):
            for n, t in payload.items():
                (d / n).write_text(t, encoding="utf-8")
        shared_cache.store(origcache.NAMESPACE, "case", ins, fill)
        run_dir = TEST / "fetch" / "orig"
        (run_dir / "snap").mkdir(parents=True, exist_ok=True)
        (run_dir / "snap" / "k00001.sav").write_bytes(b"old")
        meta = origcache.fetch("case", run_dir, ins)
        self.assertEqual(meta, {"ended": "done", "keys": 3})
        self.assertEqual(sorted(p.name for p in run_dir.iterdir()),
                         sorted(list(payload) + [wgd.CACHED_MARKER]))
        for n, t in payload.items():
            self.assertEqual((run_dir / n).read_text(encoding="utf-8"), t)


class ProduceUnit(TempCache, unittest.TestCase):
    """produce() with the run itself replaced: the cap is checked first, a timed-out run is not
    saved."""

    def fake_run(self, ended):
        calls = []

        def run(run_dir, exe, map_path, sav, sched_path, cycles, turbo, timeout=None, **kw):
            calls.append(run_dir)
            run_dir.mkdir(parents=True, exist_ok=True)
            meta = {"ended": ended}
            (run_dir / "run.json").write_text(json.dumps(meta), encoding="utf-8")
            (run_dir / "checkpoints.json").write_text("{}", encoding="utf-8")
            return meta
        return run, calls

    def produce(self, ended, after=None):
        """-> (the runs made, the saved entry or None); `after`: the inputs as they are after
        the run, if not the same."""
        run, calls = self.fake_run(ended)
        real, origcache.D.run = origcache.D.run, run
        try:
            ins = {"x": b"inputs of the test"}
            with contextlib.redirect_stdout(io.StringIO()):
                origcache.produce("case", BATTLE_SAV, SCHED, CYCLES, True,
                                  TEST / "produce" / "orig", ins,
                                  recheck=lambda: after or ins)
            return calls, shared_cache.lookup(origcache.NAMESPACE, "case", ins)
        finally:
            origcache.D.run = real

    def test_cap_above_four_is_refused(self):
        shutil.rmtree(TEST / "produce", ignore_errors=True)
        dosbox_slots.set_limit(origcache.MAX_SLOTS + 1)
        run, calls = self.fake_run("done")
        real, origcache.D.run = origcache.D.run, run
        try:
            with self.assertRaisesRegex(RuntimeError, "cap is %d" % (origcache.MAX_SLOTS + 1)):
                origcache.produce("case", BATTLE_SAV, SCHED, CYCLES, True,
                                  TEST / "produce" / "orig", {"x": b"y"})
        finally:
            origcache.D.run = real
        self.assertEqual(calls, [])
        self.assertFalse((TEST / "produce").exists())

    def test_cap_of_four_runs_and_saves(self):
        dosbox_slots.set_limit(origcache.MAX_SLOTS)
        calls, entry = self.produce("done")
        self.assertEqual(len(calls), 1)
        self.assertIsNotNone(entry)
        self.assertEqual(sorted(p.name for p in entry.iterdir()),
                         sorted(origcache.PAYLOAD + (shared_cache.ENTRY_FILE,)))

    def test_timed_out_run_is_not_saved(self):
        calls, entry = self.produce("timeout")
        self.assertEqual(len(calls), 1)
        self.assertIsNone(entry)

    def test_exited_run_is_not_saved(self):
        # DOSBox-X ending on its own is not told apart from a crash
        self.assertIsNone(self.produce("exited")[1])

    def test_input_changed_during_the_run_is_not_saved(self):
        calls, entry = self.produce("done", after={"x": b"changed while running"})
        self.assertEqual(len(calls), 1)
        self.assertIsNone(entry)

    def test_real_inputs_are_checked_again_after_the_run(self):
        # without recheck, produce computes the inputs of the case again: they differ from the
        # test's made-up ones, so nothing is saved
        run, calls = self.fake_run("done")
        real, origcache.D.run = origcache.D.run, run
        try:
            ins = {"x": b"made up"}
            with contextlib.redirect_stdout(io.StringIO()):
                origcache.produce("case", BATTLE_SAV, SCHED, CYCLES, True,
                                  TEST / "produce" / "orig", ins)
        finally:
            origcache.D.run = real
        self.assertEqual(len(calls), 1)
        self.assertIsNone(shared_cache.lookup(origcache.NAMESPACE, "case", ins))


class Live(unittest.TestCase):
    """A battle case and a town case: cache empty (the original runs and is saved), from the
    cache, and both sides run; the comparisons are the same."""

    @classmethod
    def setUpClass(cls):
        # not skipped: with a higher cap the original cannot be produced, and the comparisons
        # this class checks would go unchecked
        if dosbox_slots.limit() > origcache.MAX_SLOTS:
            raise RuntimeError("the DOSBox-X cap is above %d; set it with "
                               "python tools/dosbox_slots/dosbox_slots.py limit %d"
                               % (origcache.MAX_SLOTS, origcache.MAX_SLOTS))
        shutil.rmtree(TEST / "live", ignore_errors=True)
        (TEST / "live").mkdir(parents=True)
        old_work, wgd.WORK = wgd.WORK, TEST / "live"
        cls.addClassCleanup(setattr, wgd, "WORK", old_work)
        cls.addClassCleanup(cls.discard)
        cls.discard()
        table = cases.read_cases()
        cls.cases = [table[c] for c in LIVE_CASES]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cls.rebuild = cases.build_rebuild()
        cls.rounds, cls.files = {}, {}
        for name, both in (("produced", False), ("cached", False), ("both", True)):
            with contextlib.redirect_stdout(out):
                cls.rounds[name] = cases.run_cases(cls.cases, False, 4, CYCLES, both=both,
                                                   rebuild=cls.rebuild, namespace=LIVE_NS)
            cls.files[name] = {c: {
                "compare": json.loads((wgd.WORK / c / "compare_orig_rebuild.json").read_text(
                    encoding="utf-8")),
                "orig": sorted(p.name for p in (wgd.WORK / c / "orig").iterdir()),
                "orig_run": json.loads((wgd.WORK / c / "orig" / "run.json").read_text(
                    encoding="utf-8")),
                "orig_cps": json.loads((wgd.WORK / c / "orig" / "checkpoints.json").read_text(
                    encoding="utf-8"))} for c in LIVE_CASES}
            if name == "cached":
                # a copy of the cached side for the report test, before --both replaces it
                for c in LIVE_CASES:
                    shutil.copytree(wgd.WORK / c, TEST / "live_cached" / c, dirs_exist_ok=True)
        cls.log = out.getvalue()
        (TEST / "live.log").write_text(cls.log, encoding="utf-8")

    @staticmethod
    def discard():
        for c in LIVE_CASES:
            if not shared_cache.discard(LIVE_NS, c):
                raise RuntimeError("the test's cache key %s/%s is open elsewhere" % (LIVE_NS, c))

    def test_how_the_original_was_taken(self):
        for name, want in (("produced", "produced"), ("cached", "cached"), ("both", "run")):
            for row in self.rounds[name]:
                self.assertEqual(row.get("original"), want, (name, row["case"]))
                self.assertNotIn("error", row, (name, row["case"]))
                self.assertTrue(row["rebuild"]["agree"], (name, row["case"]))
                self.assertGreater(row["rebuild"]["judged"], 0, (name, row["case"]))
        for c in LIVE_CASES:
            # from the cache: the saved files and the marker, no snapshot, no game directory
            self.assertEqual(self.files["cached"][c]["orig"],
                             sorted(origcache.PAYLOAD + (wgd.CACHED_MARKER,)))
            self.assertNotIn(wgd.CACHED_MARKER, self.files["both"][c]["orig"])
            self.assertNotIn(wgd.CACHED_MARKER, self.files["produced"][c]["orig"])
            # what was saved is what the producing run wrote
            self.assertEqual(self.files["cached"][c]["orig_run"],
                             self.files["produced"][c]["orig_run"])
            self.assertEqual(self.files["cached"][c]["orig_cps"],
                             self.files["produced"][c]["orig_cps"])

    def test_comparisons_are_the_same(self):
        for c in LIVE_CASES:
            got = {}
            for name in self.files:
                r = dict(self.files[name][c]["compare"])
                self.assertEqual(r.pop("cached"), ["orig"] if name == "cached" else [], (name, c))
                got[name] = r
            self.assertEqual(got["cached"], got["both"], c)
            self.assertEqual(got["produced"], got["both"], c)
            for name in self.rounds:
                row = next(r for r in self.rounds[name] if r["case"] == c)
                self.assertEqual(row["ticks"], self.rounds["both"][LIVE_CASES.index(c)]["ticks"])

    def test_settled_states_are_the_same(self):
        # a checkpoint settled in both the fresh and the saved original has the same state
        for c in LIVE_CASES:
            a = self.files["cached"][c]["orig_cps"]["checkpoints"]
            b = self.files["both"][c]["orig_cps"]["checkpoints"]
            self.assertEqual(sorted(a), sorted(b), c)
            both = [k for k in a if a[k]["status"] == b[k]["status"] == "settled"]
            self.assertTrue(both, c)
            for k in both:
                self.assertEqual(a[k]["state"], b[k]["state"], (c, k))

    def test_report_of_an_inconsistency_against_the_cache(self):
        # the cached side copied, a seed changed on the rebuild's side at its first settled
        # checkpoint
        c = LIVE_CASES[0]
        work = TEST / "live_cached"
        cps_path = work / c / "rebuild" / "checkpoints.json"
        data = json.loads(cps_path.read_text(encoding="utf-8"))
        k = min((int(k) for k, v in data["checkpoints"].items() if v["status"] == "settled"))
        data["checkpoints"][str(k)]["state"][S.SEED] ^= 1
        cps_path.write_text(json.dumps(data), encoding="utf-8")
        old, wgd.WORK = wgd.WORK, work
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = wgd.compare(c, "orig", "rebuild", prune=False)
            report = out.getvalue()
            # the same compare with the marker removed: the side is then not from the cache
            (work / c / "orig" / wgd.CACHED_MARKER).unlink()
            plain = io.StringIO()
            with contextlib.redirect_stdout(plain):
                wgd.compare(c, "orig", "rebuild", prune=False)
        finally:
            wgd.WORK = old
        self.assertEqual(code, 1)
        self.assertIn("k=%5d  FIRST INCONSISTENCY (orig vs rebuild):" % k, report)
        self.assertRegex(report, r"\n         %s \d+ / \d+\n" % S.SEED)
        hint = "python tools/wgd/cases.py run %s --both" % c
        self.assertIn("orig came from the original-result cache and has no snapshots", report)
        self.assertIn(hint, report)
        self.assertNotIn(hint, plain.getvalue())
        # apart from the hint the report is the one of a side that is not from the cache
        self.assertEqual([ln for ln in report.splitlines() if "cache" not in ln and hint not in ln],
                         plain.getvalue().splitlines())


if __name__ == "__main__":
    unittest.main()
