"""Tests of tools/rewrite_run/merge_queue.py and the time log.

    python tools/rewrite_run/test_merge_queue.py [-k Unit|Queue]

Unit: the static-review-only list, the vocabulary overlap rule, the time log and its sums (no
build). Queue: real builds (DOSBox-X, Watcom) on an experimental mainline branch that never reaches
main: a temporary branch rr-test-main at HEAD checked out in workspace/rewrite_run/test/main and
four unit worktrees beside it, each changing src/ on purpose:
  a  fd2_cursor_move_up writes data_fd2_battle_teleport_dest_world_y from ..._x (static only: case;
     block result for ch01_end_turn)
  b  fd2_cursor_move_down clears data_fd2_battle_teleport_dest_world_y (static only: nocaller;
     block result for ch01_macro_1)
  c  another statement at the end of fd2_cursor_move_up (the function a also changed)
  d  the initial value of data_fd2_battle_teleport_dest_world_x (after a, fd2_cursor_move_up also
     reads it) and a statement at the end of fd2_cursor_move_down (the function b changed)
Merged in that order: a fast-forwards; b is rebased, nothing overlaps, merged; c overlaps a and comes
back as rerun, is refused at submit until the rewriter states the gates ran, then merges; d comes
back as full_path with b's overlap reported too. The lists of a and b are both kept. Everything (worktrees, branches) is removed at the end; the cache keeps the
builds (they are pruned like any other).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TEST = HERE.parents[1] / "workspace" / "rewrite_run" / "test"
os.environ["FD2_REWRITE_TIMES"] = str(TEST / "times.tsv")
import rewrite_common as C  # noqa: E402
import merge_queue as Q  # noqa: E402

REPO = C.REPO
MAIN_BRANCH = "rr-test-main"


class Unit(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(TEST / "unit", ignore_errors=True)
        (TEST / "unit").mkdir(parents=True)

    def test_static_only_keeps_other_units(self):
        p = TEST / "unit" / "static_only.tsv"
        Q.write_static_only(p, "ua", [{"func": "fd2_x", "reason": Q.REASONS["case"]}])
        Q.write_static_only(p, "ub", [{"func": "fd2_a", "reason": Q.REASONS["nocaller"]}])
        rows = Q.read_static_only(p)
        self.assertEqual([(r["func"], r["unit"]) for r in rows], [("fd2_a", "ub"), ("fd2_x", "ua")])
        # a later rewrite of the same function decides again
        Q.write_static_only(p, "uc", [{"func": "fd2_x", "reason": Q.REASONS["nocaller"]}])
        self.assertEqual({r["func"]: r["unit"] for r in Q.read_static_only(p)}, {"fd2_a": "ub", "fd2_x": "uc"})
        self.assertEqual(p.read_text(encoding="utf-8").split("\n")[0], "func\treason\tunit")

    def test_commit_paths_needs_a_path(self):
        with self.assertRaises(ValueError):
            C.commit_paths(TEST / "unit", "x", [])

    def test_touched(self):
        self.assertEqual(Q.touched({"src/include/battle.h", "src/battle/battle.c", "rebuild_info/records/data/x.md",
                                    "rebuild_info/records/review/f.md"}),
                         {"src/include/battle.h", "rebuild_info/records/data/x.md"})

    def test_data_names(self):
        cmp = {"data": {"different": ["a"], "only_old": ["b"], "only_new": [], "renamed": [["c", "d"]]}}
        self.assertEqual(Q.data_names(cmp), {"a", "b", "c", "d"})

    def test_time_log(self):
        log = TEST / "unit" / "times.tsv"
        os.environ["FD2_REWRITE_TIMES"] = str(log)
        try:
            C.log_time("u1", "merge-build", "work", 30.0)
            C.log_time("u1", "merge-lock", "wait", 5.0)
            C.log_time("u2", "merge-build", "work", 10.0, "x y")
            with C.timed("u2", "ghidra-check"):
                pass
            with self.assertRaises(ValueError):
                C.log_time("u1", "s", "sleep", 1)
            with self.assertRaises(ValueError):
                C.log_time("u1", "s\tt", "work", 1)
            rows = C.read_times(log)
            self.assertEqual(len(rows), 4)
            by_unit = {(k, kind): (n, s) for k, kind, n, s in C.summarize(rows, "unit")}
            self.assertEqual(by_unit[("u1", "work")], (1, 30.0))
            self.assertEqual(by_unit[("u1", "wait")], (1, 5.0))
            self.assertEqual(by_unit[("u2", "work")][0], 2)
            by_step = {(k, kind): n for k, kind, n, _ in C.summarize(rows, "step")}
            self.assertEqual(by_step[("merge-build", "work")], 2)
        finally:
            os.environ["FD2_REWRITE_TIMES"] = str(TEST / "times.tsv")


def edit(path: Path, old: str, new: str) -> None:
    t = path.read_text(encoding="utf-8")
    assert t.count(old) == 1, (path, old)
    path.write_text(t.replace(old, new), encoding="utf-8", newline="\n")


class Queue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = TEST / "queue"
        cls.cleanup()
        cls.root.mkdir(parents=True)
        log = Path(os.environ["FD2_REWRITE_TIMES"])
        log.unlink(missing_ok=True)
        head = C.git(REPO, "rev-parse", "HEAD").stdout.strip()
        C.git(REPO, "branch", MAIN_BRANCH, head)
        cls.main = cls.root / "main"
        C.git(REPO, "worktree", "add", str(cls.main), MAIN_BRANCH)
        cls.wt = {}
        for u in "abcd":
            cls.wt[u] = Q.worktree_add(f"rr_test_{u}", MAIN_BRANCH, cls.root / u)

    @classmethod
    def cleanup(cls):
        for u in "abcd":
            p = TEST / "queue" / u
            if p.exists():
                C.git(REPO, "worktree", "remove", "--force", str(p), check=False)
            C.git(REPO, "branch", "-D", f"rewrite/rr_test_{u}", check=False)
        if (TEST / "queue" / "main").exists():
            C.git(REPO, "worktree", "remove", "--force", str(TEST / "queue" / "main"), check=False)
        C.git(REPO, "branch", "-D", MAIN_BRANCH, check=False)
        C.git(REPO, "worktree", "prune", check=False)
        shutil.rmtree(TEST / "queue", ignore_errors=True)

    @classmethod
    def tearDownClass(cls):
        cls.cleanup()

    def commit(self, u: str, msg: str):
        C.git(self.wt[u], "commit", "-am", msg)

    def block_result(self, u: str, case: str, ticks: int):
        src = REPO / "tests" / "wgd" / "blocks" / f"{case}.txt"
        lines = src.read_text(encoding="utf-8").split("\n")
        lines = [f"# ticks {ticks}" if ln.startswith("# ticks ") else ln for ln in lines]
        d = self.wt[u] / Q.BLOCK_RESULTS
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{case}.txt").write_text("\n".join(lines), encoding="utf-8", newline="\n")

    def test_queue(self):
        cur = "src/ui_menu/cursor.c"
        # a
        edit(self.wt["a"] / cur, "void fd2_cursor_move_up(void)\n{\n",
             "void fd2_cursor_move_up(void)\n{\n    data_fd2_battle_teleport_dest_world_y = data_fd2_battle_teleport_dest_world_x;\n")
        self.commit("a", "rr test a")
        self.block_result("a", "ch01_end_turn", 111)
        sa = Q.submit("rr_test_a", self.wt["a"], MAIN_BRANCH, False, ["fd2_cursor_move_up=case"])
        self.assertEqual(sa["affected"], ["fd2_cursor_move_up"])
        # b
        edit(self.wt["b"] / cur, "void fd2_cursor_move_down(void)\n{\n    uint32 y_limit;\n",
             "void fd2_cursor_move_down(void)\n{\n    uint32 y_limit;\n    data_fd2_battle_teleport_dest_world_y = 0;\n")
        self.commit("b", "rr test b")
        self.block_result("b", "ch01_macro_1", 222)
        sb = Q.submit("rr_test_b", self.wt["b"], MAIN_BRANCH, True, ["fd2_cursor_move_down=nocaller"])
        self.assertEqual(sb["affected"], ["fd2_cursor_move_down"])
        # c: the end of fd2_cursor_move_up, far from a's line (no rebase conflict)
        t = (self.wt["c"] / cur).read_text(encoding="utf-8")
        start = t.index("void fd2_cursor_move_up(void)")
        end = t.index("\n}\n", start)
        (self.wt["c"] / cur).write_text(t[:end] + "\n    data_fd2_battle_teleport_dest_world_x = 1;" + t[end:],
                                        encoding="utf-8", newline="\n")
        self.commit("c", "rr test c")
        sc = Q.submit("rr_test_c", self.wt["c"], MAIN_BRANCH, False, [])
        self.assertIn("fd2_cursor_move_up", sc["affected"])
        # d: the data a starts reading, and the end of fd2_cursor_move_down (b's function)
        edit(self.wt["d"] / "src/ui_menu/status.c", "uint32 data_fd2_battle_teleport_dest_world_x = 0x12;",
             "uint32 data_fd2_battle_teleport_dest_world_x = 0x13;")
        t = (self.wt["d"] / cur).read_text(encoding="utf-8")
        start = t.index("void fd2_cursor_move_down(void)")
        end = t.index("\n}\n", start)
        (self.wt["d"] / cur).write_text(t[:end] + "\n    data_fd2_battle_teleport_dest_world_y = 2;" + t[end:],
                                        encoding="utf-8", newline="\n")
        self.commit("d", "rr test d")
        sd = Q.submit("rr_test_d", self.wt["d"], MAIN_BRANCH, False, [])
        self.assertNotIn("fd2_cursor_move_up", sd["affected"])
        self.assertIn("fd2_cursor_move_down", sd["affected"])
        self.assertIn("data_fd2_battle_teleport_dest_world_x", Q.data_names(sd["compare"]))

        # a: the mainline did not move, fast-forward
        out, notes = Q.merge("rr_test_a", MAIN_BRANCH, self.main, self.wt["a"])
        self.assertEqual(out, "merged", notes)
        tip_a = C.git(self.main, "rev-parse", "HEAD").stdout.strip()
        self.assertEqual(C.git(self.main, "merge-base", "--is-ancestor", sa["head"], tip_a, check=False).returncode, 0)
        self.assertIn("rr_test_a", C.trailer_units(self.main, C.MERGE_TRAILER, MAIN_BRANCH))
        self.assertFalse((self.wt["a"] / Q.BLOCK_RESULTS / "ch01_end_turn.txt").exists())   # merged results deleted
        # merging again does nothing
        self.assertEqual(Q.merge("rr_test_a", MAIN_BRANCH, self.main, self.wt["a"])[0], "merged")
        self.assertEqual(C.git(self.main, "rev-parse", "HEAD").stdout.strip(), tip_a)

        # b: rebased on a, no overlap, merged; a's lists stay
        out, notes = Q.merge("rr_test_b", MAIN_BRANCH, self.main, self.wt["b"])
        self.assertEqual(out, "merged", notes)
        self.assertTrue(any("no overlap" in n for n in notes), notes)
        blocks = self.main / "tests" / "wgd" / "blocks"
        self.assertIn("# ticks 111", (blocks / "ch01_end_turn.txt").read_text(encoding="utf-8"))
        self.assertIn("# ticks 222", (blocks / "ch01_macro_1.txt").read_text(encoding="utf-8"))
        rows = {r["func"]: (r["reason"], r["unit"]) for r in Q.read_static_only(self.main / Q.STATIC_ONLY)}
        self.assertEqual(rows, {"fd2_cursor_move_up": (Q.REASONS["case"], "rr_test_a"),
                                "fd2_cursor_move_down": (Q.REASONS["nocaller"], "rr_test_b")})
        self.assertIn("行為修正", C.git(self.main, "log", "-1", "--format=%s").stdout)

        # c: overlaps a (the same function): back to the rewriter, the mainline unchanged
        tip_b = C.git(self.main, "rev-parse", "HEAD").stdout.strip()
        out, notes = Q.merge("rr_test_c", MAIN_BRANCH, self.main, self.wt["c"])
        self.assertEqual(out, "rerun", notes)
        self.assertIn("fd2_cursor_move_up", notes[0])
        self.assertEqual(C.git(self.main, "rev-parse", "HEAD").stdout.strip(), tip_b)
        # the branch now sits on the mainline tip; the old submission no longer matches
        self.assertEqual(Q.mainline_base(self.wt["c"], MAIN_BRANCH), tip_b)
        with self.assertRaises(SystemExit):
            Q.merge("rr_test_c", MAIN_BRANCH, self.main, self.wt["c"])
        ret = json.loads((self.wt["c"] / Q.RETURNED).read_text(encoding="utf-8"))
        self.assertEqual((ret["outcome"], ret["full_path"], ret["rerun"]["functions"]),
                         ("rerun", [], ["fd2_cursor_move_up"]))

        # d: after the rebase fd2_cursor_move_up reads the changed data too (full path), and b
        # changed fd2_cursor_move_down with it (rerun): both go back together
        out, notes = Q.merge("rr_test_d", MAIN_BRANCH, self.main, self.wt["d"])
        self.assertEqual(out, "full_path", notes)
        self.assertIn("fd2_cursor_move_up", notes[0])
        self.assertIn("fd2_cursor_move_down", notes[1])
        ret = json.loads((self.wt["d"] / Q.RETURNED).read_text(encoding="utf-8"))
        self.assertEqual((ret["full_path"], ret["rerun"]["functions"]), (["fd2_cursor_move_up"], ["fd2_cursor_move_down"]))
        self.assertEqual(C.git(self.main, "rev-parse", "HEAD").stdout.strip(), tip_b)

        # c, submitted again on the new base: refused until the rewriter states the gates ran
        with self.assertRaises(SystemExit):
            Q.submit("rr_test_c", self.wt["c"], MAIN_BRANCH, False, [])
        sc2 = Q.submit("rr_test_c", self.wt["c"], MAIN_BRANCH, False, [], gates_rerun=True)
        self.assertEqual(sc2["base"], tip_b)
        self.assertEqual(sc2["gates_rerun"]["outcome"], "rerun")
        self.assertFalse((self.wt["c"] / Q.RETURNED).exists())
        self.assertEqual(Q.merge("rr_test_c", MAIN_BRANCH, self.main, self.wt["c"])[0], "merged")

        # every step was timed, and sums by unit and by step
        rows = C.read_times()
        steps = {(r["unit"], r["step"]) for r in rows}
        for want in [("rr_test_a", "submit-build"), ("rr_test_a", "merge-ff"), ("rr_test_a", "merge-lists"),
                     ("rr_test_a", "merge-commit"), ("rr_test_a", "merge-mainline-build"), ("rr_test_a", "merge-lock"),
                     ("rr_test_b", "merge-rebase"), ("rr_test_b", "merge-build"), ("rr_test_b", "merge-compare"),
                     ("rr_test_d", "merge-compare")]:
            self.assertIn(want, steps)
        units = {k for k, _, _, _ in C.summarize(rows, "unit")}
        self.assertTrue({"rr_test_a", "rr_test_b", "rr_test_c", "rr_test_d"} <= units)

    def test_submit_refuses(self):
        # nothing committed on the branch, an uncommitted change, a bad reason
        u = self.root / "x"
        Q.worktree_add("rr_test_x", MAIN_BRANCH, u)
        try:
            with self.assertRaises(SystemExit):
                Q.submit("rr_test_x", u, MAIN_BRANCH, False, [])
            (u / "src" / "ui_menu" / "cursor.c").write_text("x", encoding="utf-8")
            with self.assertRaises(SystemExit):
                Q.submit("rr_test_x", u, MAIN_BRANCH, False, [])
            for bad in ("fd2_x=maybe", "mainX=case", "x=case"):
                with self.assertRaises(SystemExit):
                    Q.submit("rr_test_x", u, MAIN_BRANCH, False, [bad])
        finally:
            Q.worktree_remove("rr_test_x", MAIN_BRANCH, True)


if __name__ == "__main__":
    unittest.main()
