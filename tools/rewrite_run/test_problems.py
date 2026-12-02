"""Tests of tools/rewrite_run/problems.py and of the "done" rules of rewrite_common (a scratch git repository).

    python tools/rewrite_run/test_problems.py
"""
from __future__ import annotations

import os
import shutil
import stat
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402
import problems as P  # noqa: E402
import merge_queue as MQ  # noqa: E402

WORK = C.WORKSPACE / "rewrite_run" / "test" / "problems"
ATTRIBUTION = ["Co-Authored-By: Test Model <test@example.invalid>", "Claude-Session: https://example.invalid/s"]
os.environ["FD2_REWRITE_ATTRIBUTION"] = str(WORK.parent.parent / "test_attribution.txt")   # outside what tests wipe
C.set_attribution(ATTRIBUTION)


def commit(repo: Path, msg: str, *trailers: str) -> str:
    C.git(repo, "commit", "--allow-empty", "-m", msg + ("\n\n" + "\n".join(trailers) if trailers else ""))
    return C.git(repo, "rev-parse", "HEAD").stdout.strip()


class Ledger(unittest.TestCase):
    def setUp(self):
        def writable(func, path, _exc):                     # git's object files are read-only
            os.chmod(path, stat.S_IWRITE)
            func(path)
        if WORK.exists():
            shutil.rmtree(WORK, onexc=writable)
        self.repo = WORK / "repo"
        self.repo.mkdir(parents=True)
        C.git(self.repo, "init", "-q", "-b", "main")
        C.git(self.repo, "config", "user.email", "test@example.invalid")
        C.git(self.repo, "config", "user.name", "test")
        C.git(self.repo, "config", "core.autocrlf", "false")
        (self.repo / ".gitignore").write_text("workspace/\n", encoding="utf-8")
        C.git(self.repo, "add", ".gitignore")
        self.first = commit(self.repo, "first")

    def merge(self, unit: str, base: str | None, path: str = "full") -> str:
        t = [f"{C.MERGE_TRAILER}: {unit}"] + ([f"{C.BASE_TRAILER}: {base}", f"{C.PATH_TRAILER}: {path}"] if base else [])
        return commit(self.repo, f"merge {unit}", *t)

    def align(self, unit: str) -> str:
        return commit(self.repo, f"align {unit}", f"{C.ALIGN_TRAILER}: {unit}")

    def done(self) -> tuple[list[str], list[str]]:
        return C.done_units(self.repo, C.MERGE_TRAILER), C.done_units(self.repo, C.ALIGN_TRAILER)

    def test_revisit_reopens_a_unit_until_it_is_merged_and_aligned_again(self):
        self.merge("u1", self.first, "fast")
        self.align("u1")
        self.merge("u2", self.first)
        self.assertEqual(self.done(), (["u1", "u2"], ["u1"]))
        n = P.add(self.repo, "the tool  missed\ta case", "u2")
        self.assertEqual(n, "1")
        # the ledger's commits end with the lines the run set, and are refused when it set none
        body = C.git(self.repo, "log", "-1", "--format=%(trailers:only,unfold)").stdout.strip().split("\n")
        self.assertEqual(body, ATTRIBUTION)
        os.environ["FD2_REWRITE_ATTRIBUTION"] = str(WORK / "none.txt")
        try:
            with self.assertRaises(SystemExit):
                P.add(self.repo, "never written", "u2")
        finally:
            os.environ["FD2_REWRITE_ATTRIBUTION"] = str(WORK.parent.parent / "test_attribution.txt")
        self.assertEqual(len(P.read_ledger(self.repo)), 1)
        self.assertEqual(P.read_ledger(self.repo)[0]["text"], "the tool missed a case")
        self.assertEqual(P.check(self.repo), ["open problem 1: the tool missed a case"])
        fx = commit(self.repo, "fix the tool")
        P.fix(self.repo, n, fx)
        self.assertEqual(P.check(self.repo), [])
        asked = P.revisit(self.repo, n, ["u1"])
        self.assertEqual(self.done(), (["u2"], []))
        self.assertEqual(P.pending(self.repo), {"u1": ["1"]})
        self.assertEqual(len(P.check(self.repo)), 1)
        self.assertEqual(P.read_ledger(self.repo)[0]["revisit"], "u1")
        # a submission made before the request (it was in the merge queue then) does not answer it,
        # nor does a merge commit that names no base
        self.merge("u1", fx)
        self.merge("u1", None)
        self.assertEqual(self.done(), (["u2"], []))
        self.assertEqual(P.pending(self.repo), {"u1": ["1"]})
        self.align("u1")
        self.assertEqual(self.done(), (["u2"], []))
        # merged again from a worktree on the request: through the merge queue, not yet through the Ghidra queue
        self.merge("u1", asked)
        self.assertEqual(self.done(), (["u1", "u2"], []))
        self.assertEqual(P.pending(self.repo), {})
        self.align("u1")
        self.assertEqual(self.done(), (["u1", "u2"], ["u1"]))
        self.assertEqual(P.check(self.repo), [])

    def test_two_problems_and_verified(self):
        self.merge("u1", self.first)
        self.align("u1")
        a = P.add(self.repo, "first", "")
        b = P.add(self.repo, "second", "u1")
        self.assertEqual((a, b), ("1", "2"))
        P.revisit(self.repo, a, ["u1"])
        P.revisit(self.repo, b, ["u1", "u9"])              # u9 was never merged: in flight
        self.assertEqual(P.pending(self.repo), {"u1": ["1", "2"], "u9": ["2"]})
        self.assertEqual(P.read_ledger(self.repo)[1]["revisit"], "u1,u9")
        P.verified(self.repo, "u1", "read 0x1234: the case\ndoes not arise")
        self.assertEqual(self.done(), (["u1"], ["u1"]))
        self.assertEqual(P.pending(self.repo), {"u9": ["2"]})
        rows = P.read_tsv(self.repo / P.VERIFIED, P.VERIFIED_COLS)
        self.assertEqual([(r["n"], r["unit"], r["note"]) for r in rows],
                         [("1", "u1", "read 0x1234: the case does not arise"), ("2", "u1", "read 0x1234: the case does not arise")])
        with self.assertRaises(SystemExit):
            P.verified(self.repo, "u1", "again")
        # a unit never through a queue is not done because it was verified
        P.verified(self.repo, "u9", "nothing to change yet")
        self.assertEqual(self.done(), (["u1"], ["u1"]))
        self.assertEqual(P.pending(self.repo), {})
        # asked again after the verification: open again
        P.revisit(self.repo, a, ["u1"])
        self.assertEqual(self.done(), ([], []))
        self.assertEqual(P.pending(self.repo), {"u1": ["1"]})
        with self.assertRaises(SystemExit):
            P.revisit(self.repo, "7", ["u1"])
        with self.assertRaises(SystemExit):
            P.revisit(self.repo, a, ["u1", "u1"])
        # nothing but the ledger went into those commits, and the checkout is clean
        self.assertEqual(C.git(self.repo, "status", "--porcelain").stdout.strip(), "")

    def test_a_unit_merged_and_not_aligned_is_still_to_align_after_verified(self):
        self.merge("u1", self.first)
        n = P.add(self.repo, "x", "")
        P.revisit(self.repo, n, ["u1"])
        P.verified(self.repo, "u1", "nothing to change")
        self.assertEqual(self.done(), (["u1"], []))
        self.align("u1")
        self.assertEqual(self.done(), (["u1"], ["u1"]))
        st = C.unit_states(self.repo)["u1"]
        self.assertEqual((st["merged"], st["aligned"], st["open"]), (True, True, []))

    def test_affected_lists_the_base_of_every_merge(self):
        self.merge("old", None)                             # merged before the trailers existed
        self.merge("u1", self.first, "fast")
        fx = commit(self.repo, "fix")
        self.merge("u2", fx, "full")
        later = commit(self.repo, "later")
        self.merge("u1", later, "full")                     # merged again: the newest merge counts
        got = {m["unit"]: (m["had_fix"], m["path"]) for m in P.affected(self.repo, fx)}
        self.assertEqual(got, {"old": ("unknown", ""), "u1": ("yes", "full"), "u2": ("yes", "full")})
        got = {m["unit"]: m["had_fix"] for m in P.affected(self.repo, later)}
        self.assertEqual(got, {"old": "unknown", "u1": "yes", "u2": "no"})

    def test_reports(self):
        log = WORK / "reports.tsv"
        os.environ["FD2_REWRITE_REPORTS"] = str(log)
        try:
            P.report("u1", "rewrite", "process", "gate 3 of verification.md\nnames a tool option that is gone")
            P.report("u2", "align", "unit", "x")
            rows = P.read_reports()
            self.assertEqual([(r["unit"], r["role"], r["scope"], r["text"]) for r in rows],
                             [("u1", "rewrite", "process", "gate 3 of verification.md names a tool option that is gone"),
                              ("u2", "align", "unit", "x")])
            for bad in (("u1", "rewrite", "all", "x"), ("u 1", "rewrite", "unit", "x"), ("u1", "rewrite", "unit", "  ")):
                with self.assertRaises(SystemExit):
                    P.report(*bad)
            self.assertEqual(len(P.read_reports()), 2)
        finally:
            del os.environ["FD2_REWRITE_REPORTS"]


class Rules(unittest.TestCase):
    def test_merge_path(self):
        self.assertEqual(MQ.merge_path({"compare": {"identical": True}, "behavior_fix": False}), "fast")
        self.assertEqual(MQ.merge_path({"compare": {"identical": True}, "behavior_fix": True}), "full")
        self.assertEqual(MQ.merge_path({"compare": {"identical": False}, "behavior_fix": False}), "full")

    def test_the_repository_history(self):
        # no unit of this repository is waiting: done is every unit with the trailer
        if not P.pending(C.REPO):
            self.assertEqual(C.done_units(C.REPO, C.MERGE_TRAILER), C.trailer_units(C.REPO, C.MERGE_TRAILER))
            self.assertEqual(C.done_units(C.REPO, C.ALIGN_TRAILER), C.trailer_units(C.REPO, C.ALIGN_TRAILER))
        self.assertGreaterEqual(len(C.trailer_units(C.REPO, C.MERGE_TRAILER)), 6)


if __name__ == "__main__":
    unittest.main()
