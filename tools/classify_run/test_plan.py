"""Tests for tools/classify_run/plan.py, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/classify_run/test_plan.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089. Every run plans into an emptied
directory under workspace/classify_run/test/ and only reads what it wrote itself.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan as P  # noqa: E402

OUT = P.U.WORK / "test" / "plan"
JS_HEAD = "export const meta = { name: 'classify-run-plan', description: "


def read_js(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    first, ret = text.split("\n")[0], text.split("\n")[1]
    assert first.startswith(JS_HEAD), first
    assert ret.startswith("return {") and text.endswith("\n") and text.count("\n") == 2, text[:200]
    return json.loads(ret[len("return "):])


class PlanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # the records are past the vocabulary design: they roll-call with --overlap --transcribed
        with contextlib.redirect_stdout(io.StringIO()):
            cls.d = P.plan(OUT, after_vocabulary=True)
        cls.js = read_js(OUT / "units.wf.js")

    def test_groups_are_the_shared_tails_with_keys_to_judge(self):
        """Each shared tail the same run's roll-call lists with only_closed_facts "no" is one group of
        its owner and entrants, and the worklist was given exactly those groups."""
        tails = P.R.universe.read_tsv(OUT / "rollcall" / "shared_tails.tsv")
        want = [[t["owner"], *[e for e in t["entrants"].split(",") if e and e != t["owner"]]]
                for t in tails if t["only_closed_facts"] == "no"]
        self.assertTrue(want)
        self.assertEqual(self.d["groups"], want)
        units = {m: u["unit"] for u in self.js["units"] for m in u["members"]}
        for g in want:
            self.assertEqual(len({units[f] for f in g}), 1, g)
        units_tsv = P.R.universe.read_tsv(OUT / "worklist" / "units.tsv")
        reasons = " ".join(r["reasons"] for r in units_tsv)
        for g in want:
            self.assertIn("group:" + ",".join(g), reasons)

    def test_units_are_the_worklist_units(self):
        rows = P.R.universe.read_tsv(OUT / "worklist" / "units.tsv")
        self.assertEqual(len(self.js["units"]), len(rows))
        self.assertEqual(self.js["total"], len(rows))
        # a unit named after a function renamed since keeps its first name (the log of renames); the
        # worklist, made from Ghidra now, has today's
        log = P.rename_log.read_renames(P.REPO)
        first = lambda name: P.rename_log.first_name(name, log)
        renamed = 0
        for u, r in zip(self.js["units"], rows):
            self.assertEqual((str(u["n"]), u["unit"], str(u["level"]), ",".join(u["members"]), ",".join(u["deps"])),
                             (r["n"], first(r["unit"]), r["level"], r["members"],
                              ",".join(first(d) for d in r["deps"].split(",") if d)))
            renamed += u["unit"] != r["unit"]
        self.assertEqual(renamed, len({new for _, new in log} & {r["unit"] for r in rows}))
        self.assertEqual([u["n"] for u in self.js["units"]], list(range(1, len(rows) + 1)))
        self.assertIn("all checks passed", (OUT / "worklist.log").read_text(encoding="utf-8"))
        for u in self.js["units"]:
            self.assertTrue((P.REPO / self.js["worklist"] / "units" / f"{u['unit']}.tsv").is_file(), u["unit"])

    def test_done_is_the_committed_units(self):
        self.assertEqual(self.js["done"], P.U.committed_units(P.REPO))

    def test_stray_committed_unit_stops_the_plan(self):
        real = P.U.committed_units
        P.U.committed_units = lambda repo: ["fd2_no_such_unit"]
        try:
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()):
                P.plan(P.U.WORK / "test" / "plan_stray", after_vocabulary=True)
            self.assertIn("fd2_no_such_unit", str(e.exception))
        finally:
            P.U.committed_units = real

    def test_retired_committed_unit_is_no_stray(self):
        # the log of this repository names only committed units that are no units any more
        retired = [u for u, _ in P.rename_log.read_retired(P.REPO)]
        done = P.U.committed_units(P.REPO)
        names = {u["unit"] for u in self.js["units"]}
        for u in retired:
            self.assertIn(u, done)
            self.assertNotIn(u, names)
        real = P.U.committed_units
        P.U.committed_units = lambda repo: ["fd2_no_such_unit"]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                d = P.plan(P.U.WORK / "test" / "plan_stray", after_vocabulary=True,
                           retired=[("fd2_no_such_unit", "library code")])
            self.assertEqual(d["done"], ["fd2_no_such_unit"])
            live = self.js["units"][0]["unit"]
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()):
                P.plan(P.U.WORK / "test" / "plan_stray", after_vocabulary=True, retired=[(live, "x")])
            self.assertIn(live, str(e.exception))
        finally:
            P.U.committed_units = real

    def test_out_outside_workspace(self):
        with self.assertRaises(SystemExit):
            P.plan(P.REPO / "tools" / "x")


if __name__ == "__main__":
    unittest.main(verbosity=2)
