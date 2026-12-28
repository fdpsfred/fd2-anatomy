"""Tests for tools/classify_run/unit.py, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/classify_run/test_unit.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089. Every run works in emptied directories
under workspace/classify_run/test/ and only reads what it wrote itself. The records used are the
real record of the leaf fd2_debug_print_ans_and_length (rebuild_info/records/) and copies of it
with one injected error; the commits go into a scratch git repository under the test directory,
never into this repository.
"""
from __future__ import annotations

import contextlib
import io
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unit as U  # noqa: E402

WORK = U.WORK / "test"
LEAF = "fd2_debug_print_ans_and_length"
REAL = U.REPO / U.RECORDS_REL
ATTRIBUTION = ["Co-Authored-By: Test Model <test@example.invalid>", "Claude-Session: https://example.invalid/s"]


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **kw)
    return r, buf.getvalue()


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          check=True).stdout


def judgment_md(func: str, addr: str) -> str:
    """A well-formed function-level judgment whose every item cites addr (test input only)."""
    secs = ("參數", "手寫組語函式", "時序敏感", "計算類函式", "痕跡候選", "只以位址傳出的堆疊實體")
    body = [f"# {func}", "", "判斷者：agent", ""]
    for s in secs:
        item = "否：測試" if s in ("手寫組語函式", "時序敏感", "計算類函式") else "無"
        body += [f"## {s}", f"- {item}。依據：{addr}", ""]
    return "\n".join(body)


class UnitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(WORK, ignore_errors=True)
        cls.fx, cls.d = U.collect("probe", WORK)
        lines = WORK / "attribution.txt"
        lines.write_text("\n".join(ATTRIBUTION) + "\n", encoding="utf-8", newline="\n")
        os.environ["FD2_REWRITE_ATTRIBUTION"] = str(lines)      # lines of its own, not those of a run
        res = U.roll(cls.fx, [LEAF], REAL, cls.d)
        cls.closed = res.closed
        bodies = U.rollcall.bodies(cls.fx)
        copied = {c["func"] for c in cls.fx.copies}
        keyed = {}
        for k, key in cls.fx.keys.items():
            keyed.setdefault(key.func, []).append(k)
        # a game function with no key to judge and no stack-address copy, and one with keys to judge
        cls.quiet_func = next(f for f in sorted(bodies)
                              if f != LEAF and f not in copied and all(k in res.closed for k in keyed.get(f, [])))
        cls.busy_func = next(f for f in sorted(bodies) if f != LEAF and any(k not in res.closed for k in keyed.get(f, [])))
        cls.entry = {f: f"{a:08x}" for f, a in cls.fx.entries.items()}

    def scratch_records(self, name: str) -> Path:
        """A records tree under the test directory holding copies of the real leaf records."""
        root = WORK / name
        shutil.rmtree(root, ignore_errors=True)
        rec = root / U.RECORDS_REL
        for sub in ("classify", "functions"):
            (rec / sub).mkdir(parents=True)
        for p in U.member_files(REAL, LEAF):
            shutil.copyfile(p, rec / p.parent.name / p.name)
        return root

    def check(self, unit, members, records):
        return quiet(U.cmd_check, unit, members, records, WORK, self.fx)

    # todo ------------------------------------------------------------------------------------

    def test_todo_matches_universe_minus_closed_facts(self):
        """todo lists each member's keys that are not closed facts, in universe order, and its stack
        copies; compared with the universe and closed facts the same run wrote to disk."""
        members = [LEAF, self.busy_func]
        rc, _ = quiet(U.cmd_todo, "todo_case", members, REAL, WORK)
        self.assertEqual(rc, 0)
        d = WORK / "todo_case"
        uni = U.rollcall.universe.read_tsv(d / "rollcall" / "evidence" / "universe" / "universe.tsv")
        closed = {r["key"] for r in U.rollcall.universe.read_tsv(d / "rollcall" / "closed_facts.tsv")}
        want = [(r["func"], r["key"]) for f in members for r in uni if r["func"] == f and r["key"] not in closed]
        got = [(r["func"], r["key"]) for r in U.rollcall.universe.read_tsv(d / "todo.tsv")]
        self.assertEqual(got, want)
        self.assertTrue(any(f == self.busy_func for f, _ in got))
        copies = [(r["func"], r["instr"]) for r in U.rollcall.universe.read_tsv(d / "rollcall" / "stack_copies.tsv")
                  if r["func"] in members]
        got_c = [(r["func"], r["instr"]) for r in U.rollcall.universe.read_tsv(d / "copies.tsv")]
        self.assertEqual(sorted(got_c), sorted(copies))
        self.assertTrue(any(f == LEAF for f, _ in got_c))   # the leaf copies stack addresses

    # check -----------------------------------------------------------------------------------

    def test_real_leaf_passes(self):
        (rc, counts), out = self.check(LEAF, [LEAF], REAL)
        self.assertEqual(rc, 0, out)
        self.assertEqual(counts, {"records": 3, "pending": 0})

    def test_record_overlapping_a_closed_fact_passes(self):
        """The records are roll-called with --overlap, as the whole of them is: a member with a
        record of a key that became a direct-address closed fact is no failure."""
        res = U.rollcall.rollcall(self.fx, REAL, set(), overlap=True)
        func = res.overlaps[0]["func"]
        (rc, _), out = self.check(func, [func], REAL)
        self.assertEqual(rc, 0, out)

    def test_missing_function_judgment(self):
        root = self.scratch_records("no_md")
        (root / U.RECORDS_REL / "functions" / f"{LEAF}.md").unlink()
        (rc, _), out = self.check(LEAF, [LEAF], root / U.RECORDS_REL)
        self.assertEqual(rc, 1)
        self.assertIn(f"{LEAF}: no function-level judgment", out)

    def test_missing_classification_record(self):
        root = self.scratch_records("no_tsv")
        (root / U.RECORDS_REL / "classify" / f"{LEAF}.tsv").unlink()
        (rc, _), out = self.check(LEAF, [LEAF], root / U.RECORDS_REL)
        self.assertEqual(rc, 1)
        self.assertIn("keys to judge and no classification record", out)

    def test_classification_record_without_keys(self):
        root = self.scratch_records("extra_tsv")
        rec = root / U.RECORDS_REL
        f = self.quiet_func
        (rec / "functions" / f"{f}.md").write_text(judgment_md(f, self.entry[f]), encoding="utf-8")
        (rec / "classify" / f"{f}.tsv").write_text("\t".join(U.rollcall.CLASSIFY_COLS) + "\n", encoding="utf-8")
        (rc, _), out = self.check(LEAF, [LEAF, f], rec)
        self.assertEqual(rc, 1)
        self.assertIn(f"{f}: classify/{f}.tsv exists but the function has no key to judge", out)

    def test_member_without_keys_needs_only_its_judgment(self):
        root = self.scratch_records("quiet_member")
        rec = root / U.RECORDS_REL
        f = self.quiet_func
        (rec / "functions" / f"{f}.md").write_text(judgment_md(f, self.entry[f]), encoding="utf-8")
        (rc, _), out = self.check(LEAF, [LEAF, f], rec)
        self.assertEqual(rc, 0, out)

    def test_roll_call_failure_is_a_failure(self):
        root = self.scratch_records("dropped_row")
        p = root / U.RECORDS_REL / "classify" / f"{LEAF}.tsv"
        lines = p.read_text(encoding="utf-8").splitlines(keepends=True)
        p.write_text("".join(lines[:-1]), encoding="utf-8")
        (rc, _), out = self.check(LEAF, [LEAF], root / U.RECORDS_REL)
        self.assertEqual(rc, 1)
        self.assertIn(f"6. {LEAF}: 1 keys that are not closed facts unrecorded", out)

    def test_not_a_game_function(self):
        (rc, _), out = self.check(LEAF, [LEAF, "fd2_no_such_function"], REAL)
        self.assertEqual(rc, 1)
        self.assertIn("fd2_no_such_function is not a game function", out)

    def test_records_of_other_functions_take_no_part(self):
        """A broken half-written record of another function in the same tree does not fail the unit."""
        root = self.scratch_records("other_broken")
        rec = root / U.RECORDS_REL
        (rec / "classify" / f"{self.busy_func}.tsv").write_text("garbage\n", encoding="utf-8")
        (rec / "functions" / f"{self.busy_func}.md").write_text("garbage\n", encoding="utf-8")
        (rc, _), out = self.check(LEAF, [LEAF], rec)
        self.assertEqual(rc, 0, out)
        copy = WORK / LEAF / "records"
        self.assertEqual(sorted(p.name for p in copy.rglob("*") if p.is_file()), [f"{LEAF}.md", f"{LEAF}.tsv"])

    def test_bad_arguments(self):
        for bad in ("", "a,a", "a b"):
            with self.assertRaises(SystemExit):
                U.parse_members(bad)
        with self.assertRaises(SystemExit):
            U.unit_dir("../x", WORK)
        with self.assertRaises(SystemExit):
            U.main(["done", "--work", str(U.REPO / "tools")])

    # commit ----------------------------------------------------------------------------------

    def scratch_repo(self, name: str) -> Path:
        root = self.scratch_records(name)
        git(root, "init", "-q")
        git(root, "config", "user.name", "test")
        git(root, "config", "user.email", "test@example.invalid")
        (root / "base.txt").write_text("base\n", encoding="utf-8")
        git(root, "add", "base.txt")
        git(root, "commit", "-q", "-m", "base")
        return root

    def test_commit(self):
        repo = self.scratch_repo("repo_commit")
        (repo / "other.txt").write_text("staged by someone else\n", encoding="utf-8")
        git(repo, "add", "other.txt")
        (repo / "untracked.txt").write_text("x\n", encoding="utf-8")
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 3, 517, "測試摘要", repo, WORK, self.fx)
        self.assertEqual(rc, 0, out)
        files = git(repo, "show", "--name-only", "--format=", "HEAD").split()
        self.assertEqual(sorted(files), sorted([f"rebuild_info/records/classify/{LEAF}.tsv",
                                                f"rebuild_info/records/functions/{LEAF}.md"]))
        msg = git(repo, "log", "-1", "--format=%B")
        self.assertIn(f"第 1 階段全集逐筆歸類 3/517——{LEAF}（1 個函式、3 筆紀錄、待決 0 筆）：測試摘要", msg)
        self.assertIn(f"\n{U.TRAILER}: {LEAF}\n", msg)
        self.assertEqual(msg.rstrip("\n").split("\n")[-2:], ATTRIBUTION)
        status = git(repo, "status", "--porcelain")
        self.assertIn("A  other.txt", status)          # still staged, not committed
        self.assertIn("?? untracked.txt", status)
        self.assertEqual(U.committed_units(repo), [LEAF])
        # the same unit twice is refused and makes no commit
        head = git(repo, "rev-parse", "HEAD")
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 3, 517, "again", repo, WORK, self.fx)
        self.assertEqual(rc, 1)
        self.assertIn("already committed", out)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)

    def edit_note(self, repo: Path):
        """Changes the note of the first record of the leaf (what a judge does on a review)."""
        p = repo / U.RECORDS_REL / "classify" / f"{LEAF}.tsv"
        lines = p.read_text(encoding="utf-8").split("\n")
        cols = lines[1].split("\t")
        cols[U.rollcall.CLASSIFY_COLS.index("note")] += "（重看）"
        lines[1] = "\t".join(cols)
        p.write_text("\n".join(lines), encoding="utf-8")

    def test_redo_commit(self):
        """A committed unit is committed again with --redo: the message says it is a review, the trailer
        is the same and the unit is listed once."""
        repo = self.scratch_repo("repo_redo")
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 3, 517, "第一次", repo, WORK, self.fx)
        self.assertEqual(rc, 0, out)
        first = git(repo, "rev-parse", "HEAD")
        self.edit_note(repo)
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 3, 517, "重看摘要", repo, WORK, self.fx, redo=True)
        self.assertEqual(rc, 0, out)
        self.assertIn("1 changed files", out)          # the files in the commit, not the member files
        self.assertEqual(git(repo, "rev-parse", "HEAD~1"), first)
        files = git(repo, "show", "--name-only", "--format=", "HEAD").split()
        self.assertEqual(files, [f"rebuild_info/records/classify/{LEAF}.tsv"])
        msg = git(repo, "log", "-1", "--format=%B")
        self.assertIn(f"第 1 階段全集逐筆歸類 3/517（依類別定義重看）——{LEAF}（1 個函式、3 筆紀錄、待決 0 筆）：重看摘要", msg)
        self.assertIn(f"\n{U.TRAILER}: {LEAF}\n", msg)
        self.assertEqual(U.committed_units(repo), [LEAF])
        self.assertEqual(git(repo, "status", "--porcelain", "--", "rebuild_info"), "")

    def test_redo_unchanged_is_not_a_failure(self):
        """A review that keeps every record ends normally without a commit (through the command line)."""
        repo = self.scratch_repo("repo_redo_same")
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 1, 2, "第一次", repo, WORK, self.fx)
        self.assertEqual(rc, 0, out)
        head = git(repo, "rev-parse", "HEAD")
        r = subprocess.run([sys.executable, str(HERE / "unit.py"), "commit", "--redo", "--unit", LEAF,
                            "--members", LEAF, "--n", "1", "--total", "2", "--summary", "全部維持",
                            "--repo", str(repo), "--work", str(WORK / "redo_same")],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("unchanged", r.stdout)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)

    def test_redo_of_an_uncommitted_unit_is_refused(self):
        repo = self.scratch_repo("repo_redo_new")
        head = git(repo, "rev-parse", "HEAD")
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 1, 2, "x", repo, WORK, self.fx, redo=True)
        self.assertEqual(rc, 1)
        self.assertIn("not committed yet", out)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)
        self.assertEqual(U.committed_units(repo), [])

    def test_redo_refused_when_check_fails(self):
        repo = self.scratch_repo("repo_redo_fail")
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 1, 2, "第一次", repo, WORK, self.fx)
        self.assertEqual(rc, 0, out)
        head = git(repo, "rev-parse", "HEAD")
        (repo / U.RECORDS_REL / "functions" / f"{LEAF}.md").unlink()
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 1, 2, "x", repo, WORK, self.fx, redo=True)
        self.assertEqual(rc, 1)
        self.assertIn("not committed", out)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)

    def test_commit_refused_when_check_fails(self):
        repo = self.scratch_repo("repo_fail")
        (repo / U.RECORDS_REL / "functions" / f"{LEAF}.md").unlink()
        head = git(repo, "rev-parse", "HEAD")
        rc, out = quiet(U.cmd_commit, LEAF, [LEAF], 1, 2, "x", repo, WORK, self.fx)
        self.assertEqual(rc, 1)
        self.assertIn("not committed", out)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)
        self.assertEqual(U.committed_units(repo), [])

    def test_commit_arguments(self):
        repo = self.scratch_repo("repo_args")
        for n, total, summary, members in ((0, 5, "x", [LEAF]), (6, 5, "x", [LEAF]), (1, 5, "", [LEAF]),
                                           (1, 5, "a\nb", [LEAF]), (1, 5, "x", [self.quiet_func])):
            with self.assertRaises(SystemExit):
                quiet(U.cmd_commit, LEAF, members, n, total, summary, repo, WORK, self.fx)

    def test_concurrent_commits(self):
        """Two judges committing different units into one working tree at the same time (separate
        processes, each collecting afresh): both commits land, each with only its own files."""
        repo = self.scratch_repo("repo_concurrent")
        f = self.quiet_func
        (repo / U.RECORDS_REL / "functions" / f"{f}.md").write_text(judgment_md(f, self.entry[f]), encoding="utf-8")
        tool = str(HERE / "unit.py")
        procs = [subprocess.Popen([sys.executable, tool, "commit", "--unit", u, "--members", u, "--n", str(i + 1),
                                   "--total", "2", "--summary", "concurrent", "--repo", str(repo),
                                   "--work", str(WORK / "concurrent")],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
                 for i, u in enumerate((LEAF, f))]
        outs = [p.communicate()[0] for p in procs]
        for p, o in zip(procs, outs):
            self.assertEqual(p.returncode, 0, o)
        self.assertEqual(sorted(U.committed_units(repo)), sorted([LEAF, f]))
        for u in (LEAF, f):
            sha = git(repo, "log", "--format=%H", f"--grep={U.TRAILER}: {u}$").split()
            self.assertEqual(len(sha), 1)
            names = git(repo, "show", "--name-only", "--format=", sha[0]).split()
            self.assertTrue(names and all(n.endswith((f"/{u}.tsv", f"/{u}.md")) for n in names), names)
        out = subprocess.run([sys.executable, tool, "done", "--repo", str(repo), "--work", str(WORK / "concurrent")],
                             capture_output=True, text=True, encoding="utf-8", check=True).stdout.split()
        self.assertEqual(sorted(out), sorted([LEAF, f]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
