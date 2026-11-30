#!/usr/bin/env python3
"""Tests of field_survey.py on checkpoint files written here (the script reads only the
checkpoints.json files wgd.py leaves, so no DOSBox-X run is needed).

  python tools/wgd/test_field_survey.py
"""
from __future__ import annotations

import json
import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases  # noqa: E402
import field_survey as FS  # noqa: E402
import snapshot as S  # noqa: E402
import wgd  # noqa: E402

TEST = wgd.WORK / "test_field_survey"
CURSOR, SCORE = S.VIEW[0], S.VIEW[6]


def state(**kw) -> dict:
    st = {f: 0 for f in S.SCALARS + S.DERIVED}
    st.update({b: b"" for b in S.BLOCKS})
    st.update(kw)
    return wgd.to_json(st)


def write_run(case: str, tag: str, cps: dict) -> None:
    d = TEST / case / tag
    d.mkdir(parents=True, exist_ok=True)
    (d / "checkpoints.json").write_text(json.dumps({"schedule": "x", "checkpoints": {
        str(k): ({"status": "settled", "state": st} if isinstance(st, dict) else {"status": st})
        for k, st in cps.items()}}), encoding="utf-8")


class Survey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST, ignore_errors=True)
        on = {S.ACTIVE: 1, S.CHAPTER: 3}
        write_run("ch03_macro_1", "orig", {
            0: state(**on, **{CURSOR: 1}), 1: state(**on, **{CURSOR: 2, SCORE: -4}),
            2: state(**on), 3: "unsettled", 4: state(**on, **{S.TURN: 2})})
        write_run("ch03_macro_1", "rebuild", {
            0: state(**on, **{CURSOR: 1}), 1: state(**on, **{CURSOR: 5, SCORE: 9}),
            2: state(**on, **{CURSOR: 7}), 3: state(**on), 4: state(**on, **{S.TURN: 3})})
        write_run("ch03_town_menu", "orig", {0: state(**{S.CHAPTER: 3, CURSOR: 1})})
        write_run("ch03_town_menu", "rebuild", {0: state(**{S.CHAPTER: 3, CURSOR: 2})})
        cls.names = ["ch03_macro_1", "ch03_town_menu", "ch04_end_turn"]

    def run_survey(self, exceptions):
        return FS.survey(self.names, [CURSOR, SCORE], [S.ACTIVE], "orig", "rebuild",
                         exceptions, TEST)

    def test_counts_and_groups(self):
        r = self.run_survey([])
        self.assertEqual(r["missing"], ["ch04_end_turn"])
        self.assertEqual(r["totals"], {"checkpoints": 6, "judged": 5})
        g = r["groups"]
        battle = g[(CURSOR, "battle", 1)]
        # every checkpoint judged on both sides is looked at, past the first that differs
        self.assertEqual((battle["judged"], battle["differ"], battle["excepted"]), (4, 2, 0))
        self.assertEqual(battle["chapters"], {3: 2})
        self.assertEqual(battle["examples"], ["ch03_macro_1 k=1 2/5", "ch03_macro_1 k=2 0/7"])
        self.assertEqual(g[(SCORE, "battle", 1)]["examples"], ["ch03_macro_1 k=1 -4/9"])
        self.assertEqual(g[(CURSOR, "town_menu", 0)]["differ"], 1)
        # a field not surveyed that differs is an inconsistency of its own
        self.assertEqual(r["other"], [("ch03_macro_1", 4, ["%s 2 / 3" % S.TURN])])

    def test_exceptions(self):
        r = self.run_survey([(CURSOR, None, {S.ACTIVE: 1}, "c.md"),
                             (S.TURN, None, {S.ACTIVE: 1}, "t.md")])
        battle = r["groups"][(CURSOR, "battle", 1)]
        self.assertEqual((battle["differ"], battle["excepted"], battle["chapters"]), (2, 2, {}))
        self.assertEqual(r["groups"][(CURSOR, "town_menu", 0)]["excepted"], 0)
        self.assertEqual(r["other"], [])
        out = TEST / "out"
        open_rows = FS.write(r, [CURSOR, SCORE], [S.ACTIVE], out)
        self.assertEqual([row[:2] for row in open_rows],
                         [[FS.short(CURSOR), "town_menu"], [FS.short(SCORE), "battle"]])
        lines = (out / "groups.tsv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0].split("\t")[:3], ["field", "kind", FS.short(S.ACTIVE)])
        self.assertEqual(len(lines), 4)     # the header and three groups where a field differs

    def test_every_case_has_a_kind(self):
        kinds = [FS.kind_of(c) for c in cases.read_cases()]
        self.assertEqual({k: kinds.count(k) for k in set(kinds)},
                         {"battle": 90, "town": 29, "town_menu": 23, "new_game": 1})
        with self.assertRaises(ValueError):
            FS.kind_of("ch01_other")


if __name__ == "__main__":
    unittest.main()
