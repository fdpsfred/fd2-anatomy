#!/usr/bin/env python3
"""Tests of golden_cov.py and run_all.py's scenario selection.

  Unit    : list format, merge, selection and the scenario digest, on temporary directories and
            the repo's golden scenarios (no build).
  Mapping : COV.BIN -> functions on the coverage replay build with made-up bitmaps.
  Lists   : every committed golden list equals running its scenario alone on the coverage build
            and mapping COV.BIN back with the independent prototype mapper
            (tools/src_ghidra_refine/proto_cov_map.py).
  RunAll  : run_all.py's arguments, a selection that picks nothing builds and runs nothing, a
            --cov run writes only the scenarios it ran, a failed scenario's earlier result goes.

Mapping, Lists and RunAll build the coverage replay build of the current src/ once (DOSBox-X and
Watcom); Lists and RunAll run scenarios in DOSBox-X.
  python tools/fd2_play/test_golden_cov.py [-k Unit|Mapping|Lists|RunAll]
"""
from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import build_replay  # noqa: E402
import golden_cov as G  # noqa: E402
import run_all  # noqa: E402

PROTO_MAP = REPO / "tools" / "src_ghidra_refine" / "proto_cov_map.py"
_BUILD = {}


def cov_build():
    """The coverage replay build of the current src/, built once per test run."""
    if "B" not in _BUILD:
        if build_replay.build(cov=True, timeout=600) != 0:
            raise RuntimeError("build_replay.py --cov failed")
        _BUILD["B"] = G.replay_build()
    return _BUILD["B"]


class Temp(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="golden-cov-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


# ---------------------------------------------------------------- unit --------------------------
class Unit(Temp):
    def test_round_trip_and_refusals(self):
        s = G.blessed_scenarios()[0]
        p = G.write_list(s, ["fd2_b", "main", "fd2_a"], self.tmp)
        lst = G.read_list(p)
        self.assertEqual(lst.functions, frozenset({"fd2_a", "fd2_b", "main"}))
        self.assertEqual(lst.digest, G.scenario_digest(s))
        good = p.read_text(encoding="utf-8")
        for bad in (good.replace("# scenario ", "# scenery "),      # no scenario line
                    good + "fd2_a\n",                                # repeated name
                    good + "fd2_c fd2_d\n",                          # two words
                    good.replace(lst.digest, lst.digest[:10]),       # short digest
                    "\n".join(ln for ln in good.splitlines() if ln.startswith("#")) + "\n"):
            p.write_text(bad, encoding="utf-8")
            with self.assertRaises(G.GoldenError):
                G.read_list(p)

    def test_list_of_scenario_without_golden_refused(self):
        G.write_list(G.blessed_scenarios()[0], ["main"], self.tmp)
        (self.tmp / "no_such_scenario.txt").write_text("# scenario %s\nmain\n" % ("0" * 64),
                                                       encoding="utf-8")
        with self.assertRaises(G.GoldenError):
            G.read_lists(self.tmp)

    def test_digest_ignores_description_only(self):
        s = G.blessed_scenarios()[0]
        scen = json.loads((G.SCEN_DIR / (s + ".json")).read_text(encoding="utf-8"))
        d = self.tmp / "scen"
        d.mkdir()
        with mock.patch.object(G, "SCEN_DIR", d):
            (d / (s + ".json")).write_text(json.dumps(scen), encoding="utf-8")
            base = G.scenario_digest(s)
            (d / (s + ".json")).write_text(json.dumps(dict(scen, _desc="other")), encoding="utf-8")
            self.assertEqual(G.scenario_digest(s), base)
            (d / (s + ".json")).write_text(json.dumps(dict(scen, script=scen["script"] + ["CAP"])),
                                           encoding="utf-8")
            self.assertNotEqual(G.scenario_digest(s), base)
        self.assertEqual(G.scenario_digest(s), base)

    def test_merge_writes_only_its_scenarios(self):
        a, b = G.blessed_scenarios()[:2]
        lists, r1, r2 = self.tmp / "lists", self.tmp / "r1", self.tmp / "r2"
        G.write_list(a, ["fd2_old_a"], lists)
        G.write_list(b, ["fd2_old_b"], lists)
        G.write_result(a, ["fd2_new_a"], r1)
        G.write_result(b, ["fd2_new_b"], r2)
        self.assertEqual(G.merge_results(r1, lists), [a])
        self.assertEqual(G.read_list(lists / (b + ".txt")).functions, {"fd2_old_b"})
        self.assertEqual(G.merge_results(r2, lists), [b])       # the second does not undo the first
        got = G.read_lists(lists)
        self.assertEqual((got[a].functions, got[b].functions), ({"fd2_new_a"}, {"fd2_new_b"}))
        self.assertEqual(list(r1.iterdir()) + list(r2.iterdir()), [])   # results consumed
        self.assertEqual(G.merge_results(self.tmp / "none", lists), [])

    def test_merge_refuses_all_when_one_is_bad(self):
        a, b = G.blessed_scenarios()[:2]
        lists, res = self.tmp / "lists", self.tmp / "res"
        G.write_list(a, ["fd2_old_a"], lists)
        G.write_result(a, ["fd2_new_a"], res)
        p = G.write_result(b, ["fd2_new_b"], res)
        p.write_text(p.read_text(encoding="utf-8").replace(G.scenario_digest(b), "f" * 64),
                     encoding="utf-8")                          # made from another scenario version
        with self.assertRaises(G.GoldenError):
            G.merge_results(res, lists)
        self.assertEqual(G.read_list(lists / (a + ".txt")).functions, {"fd2_old_a"})
        self.assertEqual(len(list(res.iterdir())), 2)
        p.unlink()
        (res / "no_such_scenario.txt").write_text(
            "# scenario %s\nmain\n" % ("0" * 64), encoding="utf-8")
        with self.assertRaises(G.GoldenError):
            G.merge_results(res, lists)
        self.assertEqual(G.read_list(lists / (a + ".txt")).functions, {"fd2_old_a"})

    def lists(self, table):
        return {s: G.GoldenList(G.scenario_digest(s), frozenset(f)) for s, f in table.items()}

    def test_select(self):
        sc = G.blessed_scenarios()
        self.assertGreaterEqual(len(sc), 3)
        table = {s: {"main"} for s in sc}
        table[sc[0]] |= {"fd2_x"}
        table[sc[1]] |= {"fd2_x", "fd2_y"}
        lists = self.lists(table)
        sel = G.select(["fd2_x", "fd2_z"], lists)
        self.assertEqual(sel.entering, {"fd2_x": sorted(sc[:2])})   # every scenario entering it
        self.assertEqual(sel.not_entered, ["fd2_z"])
        self.assertEqual((sel.unknown, sel.run), ([], sorted(sc[:2])))
        sel = G.select(["fd2_z"], lists)                            # entered by none: no run
        self.assertEqual((sel.entering, sel.run), ({}, []))
        self.assertEqual(G.select(["main"], lists).run, sc)
        self.assertEqual(G.select([], lists).run, [])

    def test_select_runs_unknown_scenarios(self):
        sc = G.blessed_scenarios()
        table = {s: {"main"} for s in sc}
        lists = self.lists(table)
        del lists[sc[0]]                                            # no list
        lists[sc[1]] = G.GoldenList("e" * 64, frozenset({"main"}))  # another scenario version
        sel = G.select(["fd2_z"], lists)
        self.assertEqual(sel.unknown, sorted(sc[:2]))
        self.assertEqual(sel.not_entered, ["fd2_z"])
        self.assertEqual(sel.run, sorted(sc[:2]))
        self.assertEqual(G.select([], lists).run, [])

    def test_select_by_old_name_of_a_rename(self):
        sc = G.blessed_scenarios()
        table = {s: {"main"} for s in sc}
        table[sc[0]] |= {"fd2_old"}
        lists = self.lists(table)
        self.assertEqual(G.select(["fd2_new"], lists).run, [])
        sel = G.select(["fd2_new"], lists, {"fd2_new": "fd2_old"})
        self.assertEqual((sel.entering, sel.run), ({"fd2_new": [sc[0]]}, [sc[0]]))
        res = {"functions": {"different": ["fd2_new"], "only_new": [], "affected_by_data": [],
                             "only_old": [], "renamed": [["fd2_old", "fd2_new"]]}}
        p = self.tmp / "compare.json"
        p.write_text(json.dumps(res), encoding="utf-8")
        self.assertEqual(G.targets_from_args([], None, str(p)),
                         (["fd2_new"], {"fd2_new": "fd2_old"}))

    def test_rename_in_lists(self):
        a, b = G.blessed_scenarios()[:2]
        G.write_list(a, ["fd2_old", "main"], self.tmp)
        G.write_list(b, ["main"], self.tmp, "d" * 64)          # an out-of-date list keeps its digest
        G.write_list(G.blessed_scenarios()[2], ["fd2_old"], self.tmp, "d" * 64)
        done = G.rename_in_lists("fd2_old", "fd2_new", self.tmp)
        self.assertEqual(done, sorted([a, G.blessed_scenarios()[2]]))
        got = G.read_lists(self.tmp)
        self.assertEqual(got[a].functions, {"fd2_new", "main"})
        self.assertEqual(got[a].digest, G.scenario_digest(a))
        self.assertEqual(got[G.blessed_scenarios()[2]].digest, "d" * 64)
        self.assertEqual(got[b].functions, {"main"})
        G.write_list(b, ["fd2_x", "fd2_y"], self.tmp)
        with self.assertRaises(G.GoldenError):
            G.rename_in_lists("fd2_x", "fd2_y", self.tmp)

    def test_select_cli_reads_the_committed_lists(self):
        lists = G.read_lists()
        some = sorted(next(iter(lists.values())).functions)[0]
        want = sorted(s for s, v in lists.items() if some in v.functions)
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(G.main(["select", some, "fd2_no_such_function"]), 0)
        text = out.getvalue()
        self.assertIn("scenarios to run: %s" % " ".join(want), text)
        self.assertNotIn("unknown scenario", text)

    def test_select_refuses_a_changes_file_that_is_no_compare_result(self):
        """Exit 2 as for every other input it cannot read, not the traceback's 1."""
        p = self.tmp / "compare.json"
        for text in ("{}", "[]"):
            p.write_text(text, encoding="utf-8")
            with mock.patch("sys.stderr", io.StringIO()) as err:
                self.assertEqual(G.main(["select", "--changes", str(p)]), 2, text)
            self.assertIn("compare.json", err.getvalue())

    def test_committed_lists_read(self):
        lists = G.read_lists()
        self.assertEqual(sorted(lists), G.blessed_scenarios())
        for s, lst in lists.items():
            self.assertEqual(lst.digest, G.scenario_digest(s), s)


# ---------------------------------------------------------------- mapping -----------------------
class Mapping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.B = cov_build()

    def bitmap(self, ref_rt, entries):
        bits = bytearray(G.make_pro_obj.BITMAP_BYTES)
        for a in entries:
            i = (a + G.PRO_RET) // G.GRAIN
            bits[i // 8] |= 1 << (i % 8)
        return ref_rt.to_bytes(4, "little") + bytes(bits)

    def test_made_up_bitmaps(self):
        B = self.B
        game = sorted(G.game_functions(B))
        self.assertIn(G.REF, game)
        pick = game[::37] + ["main"]
        shift = 0x2340                                          # a load offset
        cov = self.bitmap(B.functions[G.REF][0] + shift,
                          [B.functions[n][0] + shift for n in pick])
        self.assertEqual(G.entered(B, cov), set(pick))
        self.assertEqual(G.entered(B, self.bitmap(B.functions[G.REF][0], [])), set())
        with self.assertRaises(G.GoldenError):                  # a bit no function entry explains
            mid = B.functions[G.REF][0] + G.GRAIN               # inside REF's -ep prologue
            G.entered(B, self.bitmap(B.functions[G.REF][0], [mid]))
        with self.assertRaises(G.GoldenError):
            G.entered(B, cov[:-1])

    def test_harness_is_not_game_code(self):
        game = G.game_functions(self.B)
        harness = {n for n in self.B.functions if n.startswith("fd2_") and n not in game}
        self.assertTrue(harness)
        for n in harness:
            self.assertFalse((G.SRC / self.B.module_of[n]).is_file(), n)


# ---------------------------------------------------------------- committed lists ---------------
class Lists(unittest.TestCase):
    def test_lists_equal_single_runs(self):
        cov_build()
        lists = G.read_lists()
        for s in G.blessed_scenarios():
            out = "golden_cov_test_" + s
            p = subprocess.run([sys.executable, str(HERE / "run_play.py"), "--scenario", s,
                                "--out", out, "--timeout", "300"], capture_output=True, text=True)
            self.assertEqual(json.loads(p.stdout)["failure_mode"], "completed", s)
            q = subprocess.run([sys.executable, str(PROTO_MAP), str(G.RUN_BASE / out)],
                               capture_output=True, text=True, check=True)
            # the prototype reads no static symbol (map flag s): their bits are its unmapped
            # ones, and none of them is a game function (the harness's statics)
            B = G.replay_build()
            hit = G.entered(B, (G.RUN_BASE / out / "COV.BIN").read_bytes())
            statics = sorted(n for n in hit if "@" in n)
            self.assertFalse(set(statics) & G.game_functions(B), s)
            head = q.stdout.splitlines()[0]
            self.assertIn("unmapped bits: %d)" % len(statics), head)
            names = {ln.strip() for ln in q.stdout.splitlines()[1:] if ln.strip()}
            self.assertEqual(lists[s].functions, names, s)
            self.assertEqual(set(G.entered_game_functions(B, G.RUN_BASE / out)), names, s)
            shutil.rmtree(G.RUN_BASE / out, ignore_errors=True)


# ---------------------------------------------------------------- run_all -----------------------
class RunAll(Temp):
    def test_bad_arguments(self):
        self.assertEqual(run_all.main(["no_such_scenario"]), 2)
        self.assertEqual(run_all.main([G.blessed_scenarios()[0], "--for", "main"]), 2)

    def test_unreadable_change_is_a_bad_argument(self):
        self.assertEqual(run_all.main(["--changes", str(self.tmp / "missing.json")]), 2)

    def test_failed_scenario_removes_its_earlier_result(self):
        s = G.blessed_scenarios()[0]
        res = self.tmp / "results"
        G.write_result(s, ["main"], res)
        with mock.patch.object(G, "RESULTS", res), \
                mock.patch.object(run_all, "run", return_value=(0, "", "")), \
                mock.patch.object(G, "replay_build", return_value=object()), \
                mock.patch.object(run_all, "run_one", return_value=("DIFF", "completed", "")):
            self.assertEqual(run_all.main([s, "--cov"]), 1)
        self.assertEqual(list(res.iterdir()), [])

    def test_nothing_selected_builds_nothing(self):
        lists = G.read_lists()
        entered = set().union(*(v.functions for v in lists.values()))
        never = next(n for n in sorted(G.game_functions(cov_build())) if n not in entered)
        with mock.patch.object(run_all, "run") as run:
            self.assertEqual(run_all.main(["--for", never, "--build", "--cov"]), 0)
        run.assert_not_called()

    def test_selected_run_writes_only_its_lists(self):
        B = cov_build()
        lists = G.read_lists()
        # a function some but not all scenarios enter
        fn = next(n for n in sorted(G.game_functions(B))
                  if 0 < sum(n in v.functions for v in lists.values()) < len(lists))
        want = sorted(s for s, v in lists.items() if fn in v.functions)
        res = self.tmp / "results"
        with mock.patch.object(G, "RESULTS", res):
            self.assertEqual(run_all.main(["--for", fn, "--cov"]), 0)
        self.assertEqual(sorted(p.stem for p in res.iterdir()), want)
        for s in want:
            self.assertEqual(G.read_list(res / (s + ".txt")).functions, lists[s].functions, s)


if __name__ == "__main__":
    unittest.main(verbosity=2)
