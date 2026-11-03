"""Tests for the town-to-battle cases: town.py, tests/wgd/town.tsv, tests/wgd/town/.

    python tools/wgd/test_town.py

Needs DOSBox-X, Watcom and LLVM like test_wgd.py. Every run builds the rebuild (build_fd2.py
--map), then into an emptied workspace/wgd/test_town/ probes CH02 on the original and runs three
town cases on the original and on the rebuild: CH02 (story chapter, no deployment screen), CH17
(story chapter, deployment screen with a Right run) and CH23 (battle chapter, deployment screen);
nothing is assumed to exist there. About three minutes.

The schedules are checked against key lists written out here by hand from the path in town.py's
docstring and against keyinj.py's own checkpoint rule; the slots and party sizes against each
town-save slot decoded here (not through gen_battle_saves); the live runs against the table's K,
the battle-start saves' unit counts and the battlefield state.
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import cases  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot as S  # noqa: E402
import town  # noqa: E402
import wgd  # noqa: E402

sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
import gen_scenario as gs  # noqa: E402

TEST = REPO / "workspace" / "wgd" / "test_town"
LIVE_CHAPTERS = (2, 17, 23)
OFF_UNITS = 0x30C4          # battle party count in a battle save (resource_info/save_format.md)
LIVE = {}


def case(ch: int) -> str:
    return "ch%02d_town" % ch


def setUpModule():
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    wgd.WORK = TEST
    r = subprocess.run([sys.executable, str(REPO / "tools" / "fd2_build" / "build_fd2.py"),
                        "--map"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]
    table = town.read_table()
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            probe = pool.submit(town.probe, town.plan_for(2, table[2]), 60, wgd.DEFAULT_CYCLES)
            jobs = [pool.submit(wgd.run_side, case(ch), tag, town.plan_for(ch, table[ch]).town,
                                town.sched_path(ch), exe, mp, wgd.DEFAULT_CYCLES, True)
                    for ch in LIVE_CHAPTERS
                    for tag, exe, mp in (("orig", dosrun.ORIGINAL_EXE, None),
                                         ("rebuild", wgd.BUILD / "FD2.EXE",
                                          wgd.BUILD / "fd2.map"))]
            LIVE["probe_rc"] = probe.result()
            for j in jobs:
                j.result()
        for ch in LIVE_CHAPTERS:
            LIVE[ch] = wgd.compare(case(ch), "orig", "rebuild", prune=False)
    LIVE["out"] = out.getvalue()


def names(sched: keyinj.Schedule) -> list[str]:
    rev = {w: n for n, w in keyinj.KEYS.items()}
    return [rev[w] for _, w in sched.keys]


def plan(slot=2, story=True, deploy=False, right=0, enters=7) -> town.Plan:
    return town.Plan(9, Path("x.sav"), slot, story, town.Row(deploy, right, enters))


class Schedule(unittest.TestCase):
    def check(self, p: town.Plan, expect: list[str], rests: list[int]):
        sched = keyinj.parse(town.generate(p))
        self.assertEqual(names(sched), expect)
        self.assertEqual(sched.rest, 500)
        self.assertEqual(sched.checkpoints(), rests + [len(expect) - 1, len(expect)])
        self.assertEqual(town.prefix_len(p), len(expect) - p.row.enters - 1)

    def test_story_without_deployment(self):
        load = ["esc"] * 6 + ["down", "enter", "down", "down", "enter"]
        self.check(plan(), load + ["left", "left", "enter", "enter"] + ["enter"] * 7 + ["g"],
                   [11])

    def test_story_with_deployment_and_right(self):
        load = ["esc"] * 6 + ["down", "enter", "enter"]
        p = plan(slot=0, deploy=True, right=3)
        self.check(p, load + ["left", "left", "enter", "enter"] + ["right"] * 3 + ["enter"] * 7
                   + ["g"], [9, 13])

    def test_story_with_deployment_no_right(self):
        load = ["esc"] * 6 + ["down", "enter", "enter"]
        self.check(plan(slot=0, deploy=True), load + ["left", "left", "enter", "enter"]
                   + ["enter"] * 7 + ["g"], [9, 13])

    def test_battle_chapter(self):
        load = ["esc"] * 6 + ["down", "enter", "down", "enter"]
        self.check(plan(slot=1, story=False, deploy=True), load + ["esc"] + ["enter"] * 7
                   + ["g"], [11])
        self.check(plan(slot=1, story=False, deploy=True, right=2),
                   load + ["esc", "right", "right"] + ["enter"] * 7 + ["g"], [11])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            town.generate(plan(right=2))
        with self.assertRaises(ValueError):
            town.generate_probe(plan(right=2))
        with self.assertRaises(ValueError):
            town.generate(plan(enters=0))
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            town.main(["probe", "--chapter", "17", "--right", "16"])
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            town.main(["probe", "--chapter", "1"])

    def test_probe_schedule(self):
        p = plan(slot=0, deploy=True, right=3)
        sched = keyinj.parse(town.generate_probe(p, 40))
        n = town.prefix_len(p)
        self.assertEqual(names(sched)[n:], ["enter"] * 40)
        self.assertTrue(all(d == town.PROBE_GAP for d, _ in sched.keys[n:]))
        self.assertEqual(sched.checkpoints(), [9, 13, len(sched.keys)])


class Table(unittest.TestCase):
    def test_committed_table(self):
        table = town.read_table()
        self.assertEqual(sorted(table), list(range(2, 31)))
        self.assertEqual(town.chapters(), range(2, 31))
        categories = town.gbs.chapter_category_table()
        for ch, row in table.items():
            p = town.plan_for(ch, row, categories)
            # decoded here: the slot's chapter byte and party count (resource_info/save_format.md)
            plain = gs.crypt(p.town.read_bytes())
            base = gs.OFF_SLOTS + p.slot * gs.SLOT_SIZE
            self.assertEqual(plain[base + gs.SLOT_CHAPTER], ch - 1, ch)
            # the grid holds party members 1.., positions 0 .. count - 2
            self.assertLessEqual(row.right, plain[base + gs.SLOT_CHAPTER + 1] - 2, ch)
            if not p.story:
                self.assertTrue(row.deploy, "a battle chapter always deploys: CH%02d" % ch)

    def test_bad_rows(self):
        good = "2\tno\t0\t5\tnote\n"
        for bad in ("2\tno\t1\t5\tx\n", "1\tno\t0\t5\tx\n", "31\tno\t0\t5\tx\n",
                    "2\tmaybe\t0\t5\tx\n", "2\tno\t0\t0\tx\n", "2\tno\t0\t5\n", good):
            with tempfile.TemporaryDirectory() as d:
                f = Path(d) / "t.tsv"
                # `good` twice is a repeated row
                f.write_text("# c\n" + (good if bad == good else "") + bad, encoding="utf-8")
                with self.assertRaises(ValueError, msg=bad):
                    town.read_table(f)

    def test_committed_schedules(self):
        categories = town.gbs.chapter_category_table()
        for ch, row in town.read_table().items():
            self.assertEqual(town.sched_path(ch).read_text(encoding="utf-8"),
                             town.generate(town.plan_for(ch, row, categories)), ch)

    def test_cases(self):
        table = cases.read_cases()
        rows = town.read_table()
        for ch in range(2, 31):
            p = town.plan_for(ch, rows[ch])
            self.assertEqual(table[case(ch)], cases.Case(case(ch), p.town, town.sched_path(ch)))


class Arrival(unittest.TestCase):
    def snap(self, k, active, alloc, **kw):
        e = {"keys_read": k, S.ACTIVE: active, S.RUNCHAR_ALLOC: alloc}
        e.update(kw)
        return e

    def test_rules(self):
        snaps = [self.snap(3, 1, 0xA0),                 # the title: before the Enters
                 self.snap(12, 0, 0),
                 self.snap(15, 0, 0xA00),               # deployment: play-active 0
                 self.snap(20, 1, 0x1E00, duplicate=True),
                 self.snap(21, 1, 0x1E00, state_error="x"),
                 self.snap(22, 1, 0),
                 {"keys_read": 23, "error": "x"},
                 self.snap(24, 1, 0x1E00),
                 self.snap(25, 1, 0x1E00)]
        self.assertEqual(town.arrival(snaps, 10), 24)
        self.assertEqual(town.arrival(snaps, 2), 3)
        self.assertIsNone(town.arrival(snaps[:-2], 10))


class Live(unittest.TestCase):
    def test_probe_finds_the_table_k(self):
        self.assertEqual(LIVE["probe_rc"], 0)
        p = town.plan_for(2, town.read_table()[2])
        self.assertIn("CH02: arrival at %d keys read" % (town.prefix_len(p) + p.row.enters),
                      LIVE["out"])

    def test_original_and_rebuild_agree(self):
        rows = town.read_table()
        for ch in LIVE_CHAPTERS:
            with self.subTest(chapter=ch):
                self.check_case(ch, town.plan_for(ch, rows[ch]))

    def check_case(self, ch: int, p: town.Plan):
        self.assertEqual(LIVE[ch], 0, LIVE["out"])
        d = TEST / case(ch)
        res = json.loads((d / "compare_orig_rebuild.json").read_text(encoding="utf-8"))
        sched = keyinj.parse(town.sched_path(ch).read_text(encoding="utf-8"))
        units = gs.crypt((REPO / "tests" / "saves" / "battle" / ("ch%02d.sav" % ch))
                         .read_bytes())[OFF_UNITS]
        for tag in ("orig", "rebuild"):
            run = json.loads((d / tag / "run.json").read_text(encoding="utf-8"))
            self.assertEqual((run["ended"], run["keylog"]["keys_read"]), ("done", len(sched.keys)))
            self.assertFalse((d / tag / "game").exists())
        cps = json.loads((d / "orig" / "checkpoints.json").read_text(
            encoding="utf-8"))["checkpoints"]
        self.assertEqual(sorted(int(k) for k in cps), sched.checkpoints())
        self.assertEqual(res["judged"], len(cps))
        *menus, arrive, end = sched.checkpoints()
        # the place menu (pointer 0) and the deployment screen (pointer on the 0xA00 roster)
        self.assertEqual(len(menus), int(p.story) + int(p.row.deploy))
        expect_alloc = ([0] if p.story else []) + ([0xA00] if p.row.deploy else [])
        for k, alloc in zip(menus, expect_alloc):
            st = wgd.from_json(cps[str(k)]["state"])
            self.assertEqual((st[S.RUNCHAR_ALLOC], st[S.CHAPTER], st[S.ACTIVE]),
                             (alloc, ch - 1, 0), k)
            self.assertEqual(res["excepted"][str(k)], {"CONSUMED": "town-consumed-flags.md"})
        for k in (arrive, end):
            st = wgd.from_json(cps[str(k)]["state"])
            self.assertEqual((st[S.ACTIVE], st[S.CHAPTER], st[S.TURN], st[S.COUNT]),
                             (1, ch - 1, 1, units), k)
            self.assertEqual(len(st["RUNCHAR"]), units * S.RUNTIME_CHAR_SIZE)
            self.assertTrue(st["TILEMAP"] and st["TILEEVT"])
            self.assertNotIn(str(k), res["excepted"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
