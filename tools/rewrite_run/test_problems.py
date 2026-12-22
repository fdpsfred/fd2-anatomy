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

    def test_revisit_names_units_of_the_plan(self):
        # a unit may have many members: a member's name would be a request nobody is ever dispatched for
        plan = WORK / "units.wf.js"
        plan.write_text('export const meta = {}\nreturn {"units": [{"unit": "u1", "members": ["f1", "f2"]}, '
                        '{"unit": "u2", "members": ["u2"]}]}\n', encoding="utf-8")
        P.check_plan_units(["u1", "u2"], [], plan)
        with self.assertRaises(SystemExit) as e:
            P.check_plan_units(["u2", "f2", "zz"], [], plan)
        self.assertIn("f2 (a member of u1)", str(e.exception))
        self.assertIn("zz", str(e.exception))
        with self.assertRaises(SystemExit) as e:          # renamed since the plan was written
            P.check_plan_units(["f9"], [("f1", "f9")], plan)
        self.assertIn("f9 (a member of u1)", str(e.exception))
        with self.assertRaises(SystemExit) as e:
            P.check_plan_units(["u1"], [], WORK / "none.js")
        self.assertIn("plan.py", str(e.exception))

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

    def test_check_fails_while_layer2_is_owed(self):
        # the close of stage 3: the list of owed layer 2 runs has to be empty (no file, or only the header)
        self.assertEqual(P.check(self.repo), [])
        (self.repo / C.EMULATION_RECORDS).mkdir(parents=True)
        C.write_layer2_pending(self.repo, [])
        self.assertEqual(P.check(self.repo), [])
        C.write_layer2_pending(self.repo, [{"func": "fd2_b", "stub": "fd2_wait", "unit": "u2"},
                                           {"func": "fd2_a", "stub": "fd2_load", "unit": "u1"}])
        self.assertEqual([r["func"] for r in C.read_layer2_pending(self.repo)], ["fd2_a", "fd2_b"])
        left = P.check(self.repo)
        self.assertEqual(len(left), 2)
        self.assertIn("fd2_a", left[0])
        self.assertIn("u1", left[0])
        # a checkout that turned the line ends into CRLF reads the same
        (self.repo / C.LAYER2_PENDING).write_bytes(b"func\tstub\tunit\r\nfd2_a\tfd2_load\tu1\r\n")
        self.assertEqual(C.read_layer2_pending(self.repo), [{"func": "fd2_a", "stub": "fd2_load", "unit": "u1"}])
        # a file that is not the list is an error, not an empty list
        (self.repo / C.LAYER2_PENDING).write_text("func\tunit\nfd2_a\tu1\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            P.check(self.repo)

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

    def test_rename_log(self):
        self.assertEqual(C.read_renames(self.repo), [])
        self.assertEqual(C.renames_since(self.repo, self.first), [])
        C.log_rename(self.repo, "fd2_a", "fd2_b")
        C.git(self.repo, "add", "-A")
        one = commit(self.repo, "rename 1")
        C.log_rename(self.repo, "fd2_b", "fd2_c")
        C.log_rename(self.repo, "fd2_x", "fd2_a")          # the freed name goes to another function
        self.assertEqual(C.read_renames(self.repo), [("fd2_a", "fd2_b"), ("fd2_b", "fd2_c"), ("fd2_x", "fd2_a")])
        self.assertEqual(C.read_renames(self.repo, self.first), [])
        self.assertEqual(C.read_renames(self.repo, one), [("fd2_a", "fd2_b")])
        self.assertEqual(C.renames_since(self.repo, one), [("fd2_b", "fd2_c"), ("fd2_x", "fd2_a")])
        self.assertEqual(C.renames_since(self.repo, self.first), C.read_renames(self.repo))
        rn = C.read_renames(self.repo)
        self.assertEqual(C.first_name("fd2_c", rn), "fd2_a")
        self.assertEqual(C.first_name("fd2_a", rn), "fd2_x")
        self.assertEqual(C.first_name("fd2_other", rn), "fd2_other")
        for bad in ("old\tnew", "a\tb\n", "old\tnew\nfd2_a\n", "old\tnew\nfd2_a\tfd2_a\n", "old\tnew\n\tfd2_a\n"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                C.parse_renames(bad)
        # a checkout that wrote the log with CRLF (core.autocrlf) reads the same
        lf = (self.repo / C.RENAMES).read_bytes()
        (self.repo / C.RENAMES).write_bytes(lf.replace(b"\n", b"\r\n"))
        self.assertEqual(C.read_renames(self.repo), rn)
        (self.repo / C.RENAMES).write_bytes(lf)
        # the retired log: units whose function is no game function any more
        self.assertEqual(C.read_retired(self.repo), [])
        (self.repo / C.RETIRED).write_bytes(b"unit\treason\r\nfd2_a\tlibrary code\r\n")
        self.assertEqual(C.read_retired(self.repo), [("fd2_a", "library code")])
        (self.repo / C.RETIRED).unlink()
        for bad in ("unit\treason", "a\tb\n", "unit\treason\nfd2_a\n", "unit\treason\nfd2_a\t \n",
                    "unit\treason\n\tr\n", "unit\treason\nfd2_a\tr\nfd2_a\ts\n"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                C.parse_retired(bad)
        # a log that is not a continuation of the base's log is refused
        (self.repo / C.RENAMES).write_text("old\tnew\nfd2_q\tfd2_r\n", encoding="utf-8", newline="\n")
        with self.assertRaises(ValueError):
            C.renames_since(self.repo, one)

    def test_a_worktree_behind_a_rename_gets_its_own_names_back(self):
        import rename_log as L
        C.git(self.repo, "worktree", "add", "-q", "--detach", str(WORK / "wt"), self.first)
        wt = WORK / "wt"
        self.assertEqual(L.main_checkout(wt), self.repo.resolve())
        self.assertEqual((L.behind(self.repo), L.behind(wt)), ([], []))
        # the rename is in the main checkout's files (and in Ghidra) before it is committed
        C.log_rename(self.repo, "fd2_a", "fd2_b")
        C.log_rename(self.repo, "fd2_b", "fd2_c")
        self.assertEqual(L.behind(wt), [("fd2_a", "fd2_b"), ("fd2_b", "fd2_c")])
        self.assertEqual(L.behind(self.repo), [])
        d = WORK / "facts"
        (d / "sub").mkdir(parents=True)
        (d / "sub" / "funcs.tsv").write_bytes("func\tentry\nfd2_c\t1\nfd2_c_more\t2\nxfd2_c\t3\n".encode())
        (d / "labels.tsv").write_bytes("a\tb\n1\t`fd2_c`,fd2_c+4 fd2_b\n".encode())
        (d / "same.tsv").write_bytes(b"fd2_a\n")
        (d / "note.txt").write_bytes(b"fd2_c\n")
        self.assertEqual(L.translate_back(d, L.behind(wt)), ["labels.tsv", "sub/funcs.tsv"])
        self.assertEqual((d / "sub" / "funcs.tsv").read_bytes(), "func\tentry\nfd2_a\t1\nfd2_c_more\t2\nxfd2_c\t3\n".encode())
        self.assertEqual((d / "labels.tsv").read_bytes(), "a\tb\n1\t`fd2_a`,fd2_a+4 fd2_a\n".encode())
        self.assertEqual((d / "note.txt").read_bytes(), b"fd2_c\n")
        self.assertEqual(L.translate_back(d, []), [])
        # once the worktree has the log of the mainline nothing is behind, nor when it has rows more (a
        # rename tried out in the worktree); logs that each have a row the other lacks are refused
        (wt / C.RENAMES).parent.mkdir(parents=True)
        (wt / C.RENAMES).write_bytes((self.repo / C.RENAMES).read_bytes())
        self.assertEqual(L.behind(wt), [])
        C.log_rename(wt, "fd2_q", "fd2_r")
        self.assertEqual(L.behind(wt), [])
        C.log_rename(self.repo, "fd2_s", "fd2_t")
        with self.assertRaises(ValueError):
            L.behind(wt)

    def test_rows_added_at_the_end_by_two_units_both_survive_the_rebase(self):
        # the real .gitattributes and the real lists: two branches each add a row at the end
        import subprocess
        (self.repo / ".gitattributes").write_bytes((C.REPO / ".gitattributes").read_bytes())
        lists = ["tests/asm_align/functions.tsv", "tests/timing/_index.md", "tests/timing/snap/_index.md",
                 "tests/func_io/_index.md"]
        other = "tests/other.tsv"                       # a file with no such attribute still conflicts
        for f in lists:
            (self.repo / f).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / f).write_bytes((C.REPO / f).read_bytes())
        (self.repo / other).write_bytes(b"h" + bytes([10]))
        C.git(self.repo, "add", "-A")
        base = commit(self.repo, "lists")

        def add_rows(branch: str, files: list[str]) -> None:
            C.git(self.repo, "checkout", "-q", "-b", branch, base)
            for f in files:
                with (self.repo / f).open("ab") as h:
                    h.write(f"row of {branch}".encode() + bytes([10]))
            C.git(self.repo, "add", "-A")
            commit(self.repo, branch)

        add_rows("ua", lists)
        add_rows("ub", lists)
        C.git(self.repo, "rebase", "ua")                # ub onto ua: no conflict
        for f in lists:
            was = (C.REPO / f).read_bytes().decode("utf-8")
            now = (self.repo / f).read_bytes().decode("utf-8")
            self.assertTrue(now.startswith(was), f)
            self.assertEqual(sorted(now[len(was):].split(chr(10))), ["", "row of ua", "row of ub"], f)
        add_rows("uc", [other])
        add_rows("ud", [other])
        r = subprocess.run(["git", "-C", str(self.repo), "rebase", "uc"], capture_output=True)
        self.assertNotEqual(r.returncode, 0)
        C.git(self.repo, "rebase", "--abort")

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

    def test_kb_reports_are_handed_to_the_knowledge_base_stage(self):
        # a stale statement of the knowledge base is no problem of the process: it is reported with scope kb
        # and `kb` copies it, once, into the tracked list the knowledge base stage reads
        log = WORK / "reports.tsv"
        os.environ["FD2_REWRITE_REPORTS"] = str(log)
        try:
            P.report("u1", "rewrite", "kb", "chapters/chapter_01.md line 228\tsays race=6; it is spawn group 6 (0x10BE4)")
            P.report("u1", "rewrite", "process", "a tool problem")
            self.assertEqual(P.kb(self.repo), 1)
            rows = P.read_kb(self.repo)
            self.assertEqual([(r["n"], r["unit"], r["role"], r["text"]) for r in rows],
                             [("1", "u1", "rewrite", "chapters/chapter_01.md line 228 says race=6; it is spawn group 6 (0x10BE4)")])
            self.assertEqual(C.git(self.repo, "status", "--porcelain").stdout.strip(), "")
            body = C.git(self.repo, "log", "-1", "--format=%(trailers:only,unfold)").stdout.strip().split("\n")
            self.assertEqual(body, ATTRIBUTION)
            head = C.git(self.repo, "rev-parse", "HEAD").stdout.strip()
            self.assertEqual(P.kb(self.repo), 0)                       # nothing new: no row, no commit
            self.assertEqual(C.git(self.repo, "rev-parse", "HEAD").stdout.strip(), head)
            P.report("u2", "review", "kb", "program_info/field.md names a parameter by its old meaning")
            self.assertEqual(P.kb(self.repo), 1)
            self.assertEqual([(r["n"], r["unit"]) for r in P.read_kb(self.repo)], [("1", "u1"), ("2", "u2")])
            self.assertEqual(P.check(self.repo), [])                   # the list does not keep stage 3 open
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
