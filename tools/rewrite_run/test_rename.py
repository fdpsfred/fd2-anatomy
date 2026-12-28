"""Tests of tools/rewrite_run/rename.py.

    python tools/rewrite_run/test_rename.py [-k Text|Live]

Text: whole-identifier replacement, file renames and refusals on a small tree of its own.
Live (Ghidra, DOSBox-X, Watcom): a detached worktree of HEAD under workspace/rewrite_run/test/rename/;
a data_fd2_ global named in the records is renamed there in src/, the records and (in a probe, rolled
back) Ghidra. Then the worktree builds to the same machine code (tools/code_compare/), its roll-call
(--overlap --transcribed) passes, and ghidra_align on the probe's facts and the worktree's src/ has
exactly the differences it has on the live program and HEAD's src/, with the name carried over.
A function is renamed too (Ghidra left alone): its record files move and the golden and block lists
find it under the new name. The worktree is removed at the end; Ghidra is as before (snapshots).
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402
import rename as RN  # noqa: E402
import ghidra_sync as GS  # noqa: E402
import test_ghidra_sync as TG  # noqa: E402

ga = GS.ga
REPO = C.REPO
TEST = C.WORKSPACE / "rewrite_run" / "test" / "rename"
sys.path.insert(0, str(REPO / "tools" / "rollcall"))


class Text(unittest.TestCase):
    def setUp(self):
        self.r = TEST / "text"
        shutil.rmtree(self.r, ignore_errors=True)
        for d in ("src/x", "tests/play/functions", "rebuild_info/records/classify", "rebuild_info/records/functions",
                  "rebuild_info/records/requests"):
            (self.r / d).mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(self.r)], check=True)
        (self.r / "src/x/a.c").write_text("int fd2_old;\nint fd2_old_more; /* fd2_old */\nx.fd2_old = 1;\n",
                                          encoding="utf-8", newline="\n")
        (self.r / "rebuild_info/records/classify/fd2_old.tsv").write_text("key\ttarget\nM:1\t`fd2_old`\n", encoding="utf-8")
        (self.r / "rebuild_info/records/functions/fd2_old.md").write_text("# fd2_old\n", encoding="utf-8")
        (self.r / "tests/play/functions/boot.txt").write_text("fd2_old\n", encoding="utf-8")   # a list: not text
        # a request record states the old and the new name: neither rewritten nor a reason to refuse
        (self.r / "rebuild_info/records/requests/1-x.md").write_text("fd2_old -> fd2_new\n", encoding="utf-8")
        C.git(self.r, "add", "-A")

    def test_whole_identifiers_and_files(self):
        changed = RN.rename_text("fd2_old", "fd2_new", self.r)
        self.assertEqual((self.r / "src/x/a.c").read_text(encoding="utf-8"),
                         "int fd2_new;\nint fd2_old_more; /* fd2_new */\nx.fd2_new = 1;\n")
        self.assertFalse((self.r / "rebuild_info/records/classify/fd2_old.tsv").exists())
        self.assertIn("`fd2_new`", (self.r / "rebuild_info/records/classify/fd2_new.tsv").read_text(encoding="utf-8"))
        self.assertEqual((self.r / "rebuild_info/records/functions/fd2_new.md").read_text(encoding="utf-8"), "# fd2_new\n")
        self.assertEqual((self.r / "tests/play/functions/boot.txt").read_text(encoding="utf-8"), "fd2_old\n")
        self.assertEqual((self.r / "rebuild_info/records/requests/1-x.md").read_text(encoding="utf-8"),
                         "fd2_old -> fd2_new\n")
        self.assertEqual(len(changed), 6)                                       # 3 contents, 2 moves, the log
        self.assertEqual(sum(" -> " in c for c in changed), 2)
        # every rename is logged, in order
        self.assertEqual(C.read_renames(self.r), [("fd2_old", "fd2_new")])
        (self.r / "src/x/c.c").write_text("int data_fd2_g;\n", encoding="utf-8", newline="\n")
        self.assertEqual(RN.rename_text("data_fd2_g", "data_fd2_h", self.r), ["src/x/c.c", C.RENAMES.as_posix()])
        self.assertEqual(C.read_renames(self.r), [("fd2_old", "fd2_new"), ("data_fd2_g", "data_fd2_h")])
        with self.assertRaises(SystemExit):                                    # the new name is used now
            RN.rename_text("fd2_old", "fd2_new", self.r)

    def test_moves_the_emulator_test_file(self):
        """tests/emu/ has one file per function, named after it."""
        (self.r / "tests/emu").mkdir()
        (self.r / "tests/emu/fd2_old.md").write_text("# fd2_old\n", encoding="utf-8")
        (self.r / "rebuild_info/records/kb/tests/emu").mkdir(parents=True)
        (self.r / "rebuild_info/records/kb/tests/emu/fd2_old.md").write_text("# fd2_old\n", encoding="utf-8")
        C.git(self.r, "add", "-A")
        changed = RN.rename_text("fd2_old", "fd2_new", self.r)
        self.assertIn("tests/emu/fd2_old.md -> tests/emu/fd2_new.md", changed)
        self.assertFalse((self.r / "tests/emu/fd2_old.md").exists())
        self.assertEqual((self.r / "tests/emu/fd2_new.md").read_text(encoding="utf-8"), "# fd2_new\n")
        self.assertIn("rebuild_info/records/kb/tests/emu/fd2_old.md -> "
                      "rebuild_info/records/kb/tests/emu/fd2_new.md", changed)
        self.assertFalse((self.r / "rebuild_info/records/kb/tests/emu/fd2_old.md").exists())

    def test_left_names_what_the_rename_does_not_reach(self):
        """Tracked files outside what rename_text rewrites that still write the old name: a tool or
        a test that names the function, a knowledge-base page. Each is listed with its lines for the
        reviewer; request records, the ticket folder, the Ghidra snapshot and the two function
        lists are not."""
        for rel, text in (("tools/t/test_t.py", "A = 'fd2_old'\nB = 'fd2_old_more'\nfd2_old()\n"),
                          ("tools/t/data.tsv", "fd2_old_more\n"),
                          ("rebuild_info/page.md", "x\n`fd2_old` y\n"),
                          (".scratch/t/issues/1.md", "fd2_old\n"),
                          ("ghidra_snapshot/functions.tsv", "fd2_old\n"),
                          ("tools/t/untracked.py", "fd2_old\n")):
            (self.r / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.r / rel).write_text(text, encoding="utf-8", newline="\n")
        C.git(self.r, "add", "--", "tools/t/test_t.py", "tools/t/data.tsv", "rebuild_info/page.md", ".scratch",
              "ghidra_snapshot")
        want = ["rebuild_info/page.md:2", "tools/t/test_t.py:1,3"]
        self.assertEqual(RN.left("fd2_old", self.r), want)
        RN.rename_text("fd2_old", "fd2_new", self.r)          # what is listed is left as it was
        self.assertEqual(RN.left("fd2_old", self.r), want)
        self.assertEqual((self.r / "tools/t/test_t.py").read_text(encoding="utf-8"),
                         "A = 'fd2_old'\nB = 'fd2_old_more'\nfd2_old()\n")
        self.assertEqual(RN.left("fd2_absent", self.r), [])

    def test_refusals_change_nothing(self):
        before = (self.r / "src/x/a.c").read_text(encoding="utf-8")
        with self.assertRaises(SystemExit):
            RN.rename_text("fd2_old", "fd2_old_more", self.r)                # the new name is used
        (self.r / "rebuild_info/records/review").mkdir()
        (self.r / "rebuild_info/records/functions/fd2_taken.md").write_text("x", encoding="utf-8")
        (self.r / "src/x/b.c").write_text("int fd2_other;", encoding="utf-8")
        with self.assertRaises(SystemExit):
            RN.rename_text("fd2_old", "fd2_taken", self.r)                   # a record file would be overwritten
        self.assertEqual((self.r / "src/x/a.c").read_text(encoding="utf-8"), before)
        for bad in (("fd2_old", "fd2_old"), ("fd2_old", "1x"), ("a b", "c")):
            with self.assertRaises(SystemExit):
                RN.rename(*bad, repo=self.r, ghidra="skip")


    def test_list(self):
        """Many names in one step: every pair replaced and logged; a pair that is refused changes nothing."""
        lst = self.r / "names.txt"
        lst.write_text("# comment\n\nfd2_old fd2_new\nfd2_old_more fd2_more text\n", encoding="utf-8")
        pairs, text_only = RN.read_list(lst)
        self.assertEqual((pairs, text_only), ([("fd2_old", "fd2_new"), ("fd2_old_more", "fd2_more")], {"fd2_old_more"}))
        before = (self.r / "src/x/a.c").read_text(encoding="utf-8")
        for bad in ([("fd2_old", "fd2_z"), ("fd2_old_more", "x")], [("fd2_old", "fd2_z"), ("fd2_old_more", "fd2_z")],
                    [("fd2_old", "fd2_old_more"), ("fd2_old_more", "fd2_z")], []):
            with self.assertRaises(RN.Refused):                            # x is used; a name given twice; none
                RN.rename_all(bad, self.r, "skip")
        self.assertEqual((self.r / "src/x/a.c").read_text(encoding="utf-8"), before)
        RN.rename_text_all(pairs, self.r)
        self.assertEqual((self.r / "src/x/a.c").read_text(encoding="utf-8"),
                         "int fd2_new;\nint fd2_more; /* fd2_new */\nx.fd2_new = 1;\n")
        self.assertEqual(C.read_renames(self.r), pairs)
        lst.write_text("fd2_old fd2_new skip\n", encoding="utf-8")
        with self.assertRaises(RN.Refused):
            RN.read_list(lst)


def overlap_objects() -> set[str]:
    """The objects that roll-call --overlap requires in the targets of recorded keys that became
    direct-address closed facts (those must keep the Ghidra label's name)."""
    import rollcall as R
    out = TEST / "rollcall"
    fx = R.load(out, *R.collect_fresh(out))
    res = R.rollcall(fx, R.RECORDS, set(), overlap=True, transcribed=True)
    return {o for x in res.overlaps for o in x["objects"].split(",") if o}


class Live(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST / "live", ignore_errors=True)
        (TEST / "live").mkdir(parents=True)
        cls.wt = TEST / "live" / "wt"          # the global rename (and its roll-call)
        cls.wt_f = TEST / "live" / "wt_f"      # the function rename (Ghidra left alone)
        for w in (cls.wt, cls.wt_f):
            C.git(REPO, "worktree", "add", "--detach", str(w), "HEAD")
        cls.snap_before = TG.snapshot(TEST / "live" / "snap_before")

    @classmethod
    def tearDownClass(cls):
        for w in (cls.wt, cls.wt_f):
            C.git(REPO, "worktree", "remove", "--force", str(w), check=False)
        C.git(REPO, "worktree", "prune", check=False)
        after = TG.snapshot(TEST / "live" / "snap_after")
        diff = TG.same_dirs(cls.snap_before, after)
        if diff:
            raise AssertionError(f"the test left Ghidra changed: {diff}")

    def pick_global(self) -> str:
        """A data_fd2_ global written in backticks in the classify records, declared in a header,
        with one Ghidra label, not an overlap object."""
        used = set()
        for p in (REPO / "rebuild_info/records/classify").glob("*.tsv"):
            used |= set(re.findall(r"`[^`]*?\b(data_fd2_\w+)", p.read_text(encoding="utf-8")))
        heads = "".join(p.read_text(encoding="utf-8") for p in (REPO / "src").rglob("*.h"))
        d = TEST / "live" / "labels"
        ga.collect(d, ["main"])
        labels = {}
        for r in ga.read_facts_tsv(d / "globals.tsv"):
            labels[r["name"]] = labels.get(r["name"], 0) + 1
        bad = overlap_objects()
        for g in sorted(used):
            if g not in bad and labels.get(g) == 1 and re.search(rf"\b{g}\b", heads):
                return g
        raise AssertionError("no global to rename")

    def test_rename_global(self):
        old = self.pick_global()
        new = old + "_rr"
        d0 = TEST / "live" / "facts_live"
        ga.collect(d0, ["main"])
        before = ga.analyze(d0)
        r = RN.rename(old, new, self.wt, "probe", TEST / "live" / "facts_probe", ["main"])
        self.assertTrue(r["text"])
        self.assertTrue(any("Label" in g for g in r["ghidra"]), r["ghidra"])
        for top in ("src", "rebuild_info/records"):
            for p in (self.wt / top).rglob("*"):
                if p.is_file() and p.suffix in (".c", ".h", ".md", ".tsv"):
                    self.assertIsNone(RN.word(old).search(p.read_text(encoding="utf-8", errors="replace")), p)
        # build: the same machine code
        self.assertEqual(RN_build(self.wt), "")
        cmp = subprocess.run([sys.executable, str(self.wt / "tools/code_compare/code_compare.py"), "compare",
                              C.git(REPO, "rev-parse", "HEAD").stdout.strip(), "workspace/fd2_build/exe", "--tag", "rename"],
                             cwd=self.wt, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(cmp.returncode, 0, cmp.stdout[-2000:])
        # roll-call of the worktree's records and src/
        rc = subprocess.run([sys.executable, str(self.wt / "tools/rollcall/rollcall.py"),
                             "--complete", "classify,functions,review", "--overlap", "--transcribed"],
                            cwd=self.wt, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(rc.returncode, 0, rc.stdout[-2000:])
        # ghidra_align: the probe's facts against the worktree's src/ have the same differences
        after = ga.analyze(TEST / "live" / "facts_probe", src_root=self.wt / "src",
                           rec_dir=self.wt / "rebuild_info/records/ghidra")
        carry = lambda s: RN.word(old).sub(new, s)
        # a detail names the declaration by its path: the worktree's src/ is the repository's, seen from elsewhere
        here = self.wt.relative_to(REPO).as_posix() + "/"
        key = lambda x: (x.scope, x.kind, carry(x.name), carry(x.detail).replace(here, ""))
        self.assertEqual(sorted(map(key, after.diffs)), sorted(map(key, before.diffs)))
        self.assertEqual([e.replace(here, "") for e in after.errs], before.errs)

    def test_rename_function_lists(self):
        func = "fd2_cursor_move_up"
        new = "fd2_cursor_step_up_rr"
        gold = [p.stem for p in (REPO / "tests/play/functions").glob("*.txt")
                if func in p.read_text(encoding="utf-8").split("\n")]
        blocks = [p.stem for p in (REPO / "tests/wgd/blocks").glob("*.txt")
                  if re.search(rf"^{func} ", p.read_text(encoding="utf-8"), re.M)]
        self.assertTrue(gold or blocks)
        wt = self.wt_f
        r = RN.rename(func, new, wt, "skip")
        self.assertIsNone(r["ghidra"])
        self.assertTrue((wt / f"rebuild_info/records/classify/{new}.tsv").is_file())
        self.assertFalse((wt / f"rebuild_info/records/functions/{func}.md").exists())
        for s in gold:
            self.assertIn(new, (wt / f"tests/play/functions/{s}.txt").read_text(encoding="utf-8").split("\n"))
        for s in blocks:
            self.assertRegex((wt / f"tests/wgd/blocks/{s}.txt").read_text(encoding="utf-8"), rf"(?m)^{new} ")
        sel = subprocess.run([sys.executable, str(wt / "tools/fd2_play/golden_cov.py"), "select", new],
                             cwd=wt, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(sel.returncode, 0, sel.stderr)
        for s in gold:
            self.assertIn(s, sel.stdout)


def RN_build(repo: Path) -> str:
    sys.path.insert(0, str(HERE))
    import merge_queue as Q
    return Q.build(repo)


if __name__ == "__main__":
    unittest.main()
