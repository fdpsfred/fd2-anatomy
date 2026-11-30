"""Tests for the CH01 new-game case (newgame.py, tests/wgd/ch01_new_game.sched) and for the
partial-block and CASE rows of the exception records (wgd.load_exceptions, wgd.field_diff).

    python tools/wgd/test_newgame.py

Needs DOSBox-X, Watcom and LLVM like test_wgd.py. Every run builds the rebuild (build_fd2.py
--map), then into an emptied workspace/wgd/test_newgame/ probes the new-game path on the original
and on the rebuild and runs the case on both; nothing is assumed to exist there. About four
minutes.

The schedule is checked against a key list written out here by hand from the path in newgame.py's
docstring and against keyinj.py's own checkpoint rule; the battlefield against the CH01
battle-start save decoded here; the exceptions against the bytes that actually differ.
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
import newgame  # noqa: E402
import snapshot as S  # noqa: E402
import town  # noqa: E402
import wgd  # noqa: E402

sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
import gen_scenario as gs  # noqa: E402

TEST = REPO / "workspace" / "wgd" / "test_newgame"
OFF_UNITS, OFF_MENU = 0x30C4, 0x30CC   # battle save (resource_info/save_format.md)
MENU_COUNT = "data_fd2_shared_menu_party_member_count"
BOOT = "boot-title-heap-residue.md"
NEWGAME = "new-game-roster-position-bytes.md"
LIVE = {}


def committed_k() -> int:
    return newgame.enters_of(newgame.SCHED.read_text(encoding="utf-8"))


def setUpModule():
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    wgd.WORK = TEST
    r = subprocess.run([sys.executable, str(REPO / "tools" / "fd2_build" / "build_fd2.py"),
                        "--map"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]
    exe, mp = wgd.BUILD / "FD2.EXE", wgd.BUILD / "fd2.map"
    enters = committed_k() + 6
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            probes = {tag: pool.submit(newgame.probe, enters, wgd.DEFAULT_CYCLES, e, m)
                      for tag, e, m in (("orig", None, None), ("rebuild", exe, mp))}
            jobs = [pool.submit(wgd.run_side, newgame.CASE, tag, newgame.SAVE, newgame.SCHED,
                                e, m, wgd.DEFAULT_CYCLES, True)
                    for tag, e, m in (("orig", dosrun.ORIGINAL_EXE, None),
                                      ("rebuild", exe, mp))]
            LIVE["probe_rc"] = {tag: p.result() for tag, p in probes.items()}
            for j in jobs:
                j.result()
        LIVE["rc"] = wgd.compare(newgame.CASE, "orig", "rebuild", prune=False)
    LIVE["out"] = out.getvalue()


def names(sched: keyinj.Schedule) -> list[str]:
    rev = {w: n for n, w in keyinj.KEYS.items()}
    return [rev[w] for _, w in sched.keys]


class Schedule(unittest.TestCase):
    def test_keys_delays_and_checkpoints(self):
        sched = keyinj.parse(newgame.generate(9))
        self.assertEqual(names(sched), ["esc"] * 6 + ["enter"] + ["enter"] * 9 + ["g"])
        self.assertEqual([d for d, _ in sched.keys],
                         [60] + [1] * 5 + [500] + [18] + [1] * 8 + [500])
        self.assertEqual(sched.rest, 500)
        # the title main menu, the battlefield arrival, the end
        self.assertEqual(sched.checkpoints(), [6, 16, 17])
        self.assertEqual(newgame.prefix_len(), 7)
        self.assertEqual(newgame.enters_of(newgame.generate(9)), 9)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            newgame.generate(0)
        for argv in (["write", "--enters", "0"], ["probe", "--exe", "x"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                newgame.main(argv)

    def test_probe_schedule(self):
        sched = keyinj.parse(newgame.generate_probe(40))
        self.assertEqual(names(sched), ["esc"] * 6 + ["enter"] * 41)
        self.assertTrue(all(d == town.PROBE_GAP for d, _ in sched.keys[7:]))
        self.assertEqual(sched.checkpoints(), [6, len(sched.keys)])

    def test_committed_schedule_and_case(self):
        text = newgame.SCHED.read_text(encoding="utf-8")
        self.assertEqual(text, newgame.generate(newgame.enters_of(text)))
        self.assertEqual(cases.read_cases()[newgame.CASE],
                         cases.Case(newgame.CASE, newgame.SAVE, newgame.SCHED))


def state(**kw) -> dict:
    st = {f: 0 for f in S.SCALARS + S.DERIVED}
    st.update({b: b"" for b in S.BLOCKS})
    st.update(kw)
    return st


WORLD_X, SCREEN_X = "data_fd2_battle_cursor_world_x", "data_fd2_battle_cursor_screen_x"
PHYS_SCORE = "data_fd2_battle_ai_best_physical_score"


class Exceptions(unittest.TestCase):
    def table(self, rows: str) -> Path:
        d = Path(tempfile.mkdtemp(dir=TEST))
        (d / "a.md").write_text("## 整局差分\n\n| 欄位 | 條件 |\n| --- | --- |\n%s\n" % rows,
                                encoding="utf-8")
        return d

    def test_committed_rows(self):
        rows = wgd.load_exceptions()
        cond = {S.RUNCHAR_ALLOC: 0xA0, S.TURN: 0, MENU_COUNT: 0}
        self.assertIn(("ROSTER", None, cond, BOOT), rows)
        self.assertIn(("CONSUMED", None, cond, BOOT), rows)
        self.assertIn(("ROSTER", (0x50, 0, 4), {"CASE": newgame.CASE}, NEWGAME), rows)

    def test_part_and_case_rows(self):
        d = self.table("| ROSTER[0x50:0x00-0x04] | `CASE=x %s=1` |\n| TILEMAP | `CASE=y` |"
                       % S.TURN)
        self.assertEqual(wgd.load_exceptions(d),
                         [("ROSTER", (0x50, 0, 4), {"CASE": "x", S.TURN: 1}, "a.md"),
                          ("TILEMAP", None, {"CASE": "y"}, "a.md")])

    def test_scalar_rows(self):
        """A scalar or derived field as the excepted field; condition values may be negative."""
        cursor = SCREEN_X
        d = self.table("| %s | `%s=-1 %s=1` |\n| %s | `CASE=z` |"
                       % (cursor, PHYS_SCORE, S.ACTIVE, S.RUNCHAR_ALLOC))
        self.assertEqual(wgd.load_exceptions(d),
                         [(cursor, None, {PHYS_SCORE: -1, S.ACTIVE: 1}, "a.md"),
                          (S.RUNCHAR_ALLOC, None, {"CASE": "z"}, "a.md")])

    def test_bad_rows(self):
        for row in ("| ROSTER[0x50:0x05-0x04] | `CASE=x` |", "| ROSTER[0x50:0x00-0x50] | `CASE=x` |",
                    "| BOGUS[0x50:0x00-0x04] | `CASE=x` |", "| ROSTER[50:0-4] | `CASE=x` |",
                    "| ROSTER | `CASE=` |",
                    # a byte range applies to blocks only
                    "| %s[0x50:0x00-0x04] | `CASE=x` |" % S.RUNCHAR_ALLOC,
                    # the old column heading is not a header any more
                    "| 區塊 | 條件 |"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                wgd.load_exceptions(self.table(row))

    def test_case_and_both_sides(self):
        rows = [("ROSTER", (0x50, 0, 4), {"CASE": "c"}, "p.md"),
                ("CONSUMED", None, {S.TURN: 0}, "w.md")]
        a, b = state(), state(**{S.TURN: 1})
        self.assertEqual(wgd.excepted_fields(a, a, rows, "c"),
                         {"ROSTER": [((0x50, 0, 4), "p.md")], "CONSUMED": [(None, "w.md")]})
        self.assertEqual(wgd.excepted_fields(a, a, rows, "d"), {"CONSUMED": [(None, "w.md")]})
        self.assertEqual(wgd.excepted_fields(a, b, rows, "d"), {})

    def test_scalar_exception(self):
        """An excepted scalar is left out only where both states meet the condition; the other
        scalars are still compared."""
        cursor, score = WORLD_X, PHYS_SCORE
        rows = [(cursor, None, {S.ACTIVE: 1}, "c.md")]
        a = state(**{S.ACTIVE: 1, cursor: 3, score: -5})
        b = state(**{S.ACTIVE: 1, cursor: 4, score: -5})
        exc = wgd.excepted_fields(a, b, rows)
        self.assertEqual(exc, {cursor: [(None, "c.md")]})
        self.assertEqual(wgd.field_diff(a, b, exc), [])
        self.assertEqual(wgd.field_diff(a, b), ["%s 3 / 4" % cursor])
        b[score] = 7
        self.assertEqual(wgd.field_diff(a, b, exc), ["%s -5 / 7" % score])
        c = dict(b, **{S.ACTIVE: 0})
        self.assertEqual(wgd.excepted_fields(a, c, rows), {})

    def test_masked_compare(self):
        rows = {"ROSTER": [((0x50, 0, 4), "p.md")]}
        x = bytes(0xA0)
        inside = bytearray(x)
        inside[0x50 + 4] = 1                    # record 1 +4: excepted
        inside[2] = 9                           # record 0 +2: excepted
        self.assertEqual(wgd.field_diff(state(ROSTER=x), state(ROSTER=bytes(inside)), rows), [])
        for off in (5, 0x50 + 5, 0x9F):
            outside = bytearray(inside)
            outside[off] = 7
            self.assertEqual(wgd.field_diff(state(ROSTER=x), state(ROSTER=bytes(outside)), rows),
                             ["ROSTER length 160 / 160, 1 bytes differ, first at +0x%X" % off])
        # a short tail record is masked only as far as it reaches, and lengths still count
        self.assertEqual(wgd.masked(bytes([1] * 0x52), [((0x50, 0, 4), "p")]),
                         bytes(5) + bytes([1] * 0x4B) + bytes(2))
        self.assertEqual(wgd.field_diff(state(ROSTER=x), state(ROSTER=x[:0x50]), rows),
                         ["ROSTER length 160 / 80, 0 bytes differ, first at +0x50"])


class Live(unittest.TestCase):
    def cps(self, tag):
        return json.loads((TEST / newgame.CASE / tag / "checkpoints.json").read_text(
            encoding="utf-8"))["checkpoints"]

    def test_probes_arrive_at_the_committed_k(self):
        self.assertEqual(LIVE["probe_rc"], {"orig": 0, "rebuild": 0}, LIVE["out"])
        line = "CH01 new game: arrival at %d keys read" % (newgame.prefix_len() + committed_k())
        self.assertEqual(LIVE["out"].count(line), 2, LIVE["out"])

    def test_original_and_rebuild_agree(self):
        self.assertEqual(LIVE["rc"], 0, LIVE["out"])
        d = TEST / newgame.CASE
        sched = keyinj.parse(newgame.SCHED.read_text(encoding="utf-8"))
        for tag in ("orig", "rebuild"):
            run = json.loads((d / tag / "run.json").read_text(encoding="utf-8"))
            self.assertEqual((run["ended"], run["keylog"]["keys_read"]), ("done", len(sched.keys)))
            self.assertFalse((d / tag / "game").exists())
        res = json.loads((d / "compare_orig_rebuild.json").read_text(encoding="utf-8"))
        ca, cb = self.cps("orig"), self.cps("rebuild")
        self.assertEqual(sorted(int(k) for k in ca), sched.checkpoints())
        self.assertEqual(sorted(cb), sorted(ca))
        self.assertEqual(res["judged"], len(ca))
        title, arrive, end = sched.checkpoints()
        st = wgd.from_json(ca[str(title)]["state"])
        self.assertEqual((st[S.RUNCHAR_ALLOC], st[S.TURN], st[MENU_COUNT], st[S.ACTIVE]),
                         (0xA0, 0, 0, 1))
        self.assertEqual(res["excepted"][str(title)], {
            "CONSUMED": BOOT, "ROSTER": "%s, %s" % (BOOT, NEWGAME),
            "RUNCHAR": "title-attract-runtime-char.md"})
        save = gs.crypt(newgame.SAVE.read_bytes())
        for k in (arrive, end):
            st = wgd.from_json(ca[str(k)]["state"])
            self.assertEqual((st[S.ACTIVE], st[S.CHAPTER], st[S.TURN], st[S.COUNT], st[MENU_COUNT]),
                             (1, 0, 1, save[OFF_UNITS], save[OFF_MENU]), k)
            self.assertEqual(len(st["RUNCHAR"]), st[S.COUNT] * S.RUNTIME_CHAR_SIZE)
            self.assertTrue(st["TILEMAP"] and st["TILEEVT"])
            self.assertEqual(res["excepted"][str(k)], {"ROSTER": NEWGAME})

    def test_exceptions_hide_only_heap_residue(self):
        """On the battlefield the rosters differ only in +0..+4 of the members, and those bytes are
        the same at every checkpoint (never written since the title)."""
        title, arrive, end = keyinj.parse(newgame.SCHED.read_text(encoding="utf-8")).checkpoints()
        for tag in ("orig", "rebuild"):
            cps = self.cps(tag)
            members = wgd.from_json(cps[str(end)]["state"])[MENU_COUNT]
            size = S.RUNTIME_CHAR_SIZE
            heads = {k: [wgd.from_json(cps[str(k)]["state"])["ROSTER"][i * size:i * size + 5]
                         for i in range(members)] for k in (title, arrive, end)}
            self.assertEqual(heads[title], heads[arrive], tag)
            self.assertEqual(heads[title], heads[end], tag)
        ca, cb = self.cps("orig"), self.cps("rebuild")
        for k in (arrive, end):
            x = wgd.from_json(ca[str(k)]["state"])["ROSTER"]
            y = wgd.from_json(cb[str(k)]["state"])["ROSTER"]
            diff = {i for i in range(len(x)) if x[i] != y[i]}
            self.assertTrue(all(i % S.RUNTIME_CHAR_SIZE < 5 for i in diff), sorted(diff))


if __name__ == "__main__":
    unittest.main(verbosity=2)
