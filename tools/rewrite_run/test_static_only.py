"""Tests of tools/rewrite_run/static_only.py: the coverage of the lists together, what `check` reports, the
functions the specs trace, and what `add` and `drop` write.

    python tools/rewrite_run/test_static_only.py

No external tool; the last class reads the committed records.
"""
from __future__ import annotations

import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import merge_queue as Q  # noqa: E402
import rewrite_common as C  # noqa: E402
import static_only as S  # noqa: E402

TEST = C.WORKSPACE / "rewrite_run" / "test" / "static_only"
CASE, NOCALLER = Q.REASONS["case"], Q.REASONS["nocaller"]


def blocks(**functions) -> S.cases.BlockList:
    return S.cases.BlockList(1, 1, "s", {f: (fp, frozenset(o)) for f, (fp, o) in functions.items()})


class Rules(unittest.TestCase):
    def test_union_of_the_lists(self):
        lists = {"a": blocks(fd2_x=("1", {0, 1}), fd2_old=("0", {0})), "b": blocks(fd2_x=("1", {0, 2}))}
        u = S.block_union(lists, {"fd2_x": ("1", 3), "fd2_old": ("9", 1)})
        self.assertEqual(u, {"fd2_x": (2, 3, 3), "fd2_old": (1, None, None)})
        # one list of an older build is enough to say nothing about the blocks
        lists["c"] = blocks(fd2_x=("0", {0}))
        self.assertEqual(S.block_union(lists, {"fd2_x": ("1", 3)})["fd2_x"], (3, None, None))

    def test_judge(self):
        records = {"fd2_full", "fd2_part", "fd2_gap", "fd2_calc", "fd2_tail", "fd2_dead", "fd2_stale"}
        union = {"fd2_full": (1, 2, 2), "fd2_part": (1, 1, 2), "fd2_stale": (1, None, None)}
        listed = [{"func": f, "reason": r, "unit": "u"} for f, r in
                  [("fd2_full", CASE), ("fd2_part", CASE), ("fd2_dead", NOCALLER), ("fd2_stale", CASE),
                   ("fd2_gone", CASE)]]
        self.assertEqual(S.judge(listed, records, {"fd2_tail"}, union, {"fd2_calc"}),
                         {"MISSING": ["fd2_gap"], "COVERED": ["fd2_full"], "UNKNOWN": ["fd2_gone"]})
        # a shared tail has no function in src/, so it does not belong on the list
        listed.append({"func": "fd2_tail", "reason": CASE, "unit": "u"})
        self.assertIn("fd2_tail", S.judge(listed, records, {"fd2_tail"}, union, set())["UNKNOWN"])

    def test_specs(self):
        shutil.rmtree(TEST, ignore_errors=True)
        (TEST / "tests" / "timing").mkdir(parents=True)
        (TEST / "tests" / "timing" / "a.md").write_text(
            "track fd2_text\n```timing\ncall fd2_called 1\ntrack fd2_a arg0:v\ntrack fd2_a\n```\n", encoding="utf-8")
        (TEST / "tests" / "timing" / "b.md").write_text("```timing\ntrack fd2_a\n```\n", encoding="utf-8")
        self.assertEqual(S.specs(TEST, "timing", "timing", ("track",)), {"fd2_a": 2})


class Committed(unittest.TestCase):
    def test_add_refuses(self):
        for row in ("fd2_noop_stub_1011=case", "fd2_add_item_to_inventory=why", "fd2_no_such=case"):
            with self.assertRaises(SystemExit):
                S.main(["add", row])

    def test_add_and_drop(self):
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)
        copy = TEST / "static_only.tsv"
        Q.write_static_only(copy, "u", [{"func": "fd2_add_item_to_inventory", "reason": CASE}])
        before, real = copy.read_bytes(), Q.STATIC_ONLY
        Q.STATIC_ONLY = copy            # absolute, so joining it to the repository gives the copy
        try:
            S.main(["add", "fd2_noop_ret_pad=nocaller"])
            self.assertEqual([(r["func"], r["reason"], r["unit"]) for r in Q.read_static_only(copy)],
                             [("fd2_add_item_to_inventory", CASE, "u"), ("fd2_noop_ret_pad", NOCALLER, "-")])
            with self.assertRaises(SystemExit):
                S.main(["drop", "fd2_no_such"])
            S.main(["drop", "fd2_noop_ret_pad"])
            self.assertEqual(copy.read_bytes(), before)
        finally:
            Q.STATIC_ONLY = real


if __name__ == "__main__":
    unittest.main()
