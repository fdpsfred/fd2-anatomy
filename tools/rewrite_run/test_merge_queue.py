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
back as full_path with b's overlap reported too. The lists of a and b are both kept. Each merge
commits the baseline (tools/src_refine/data/) of its own build: a's submit build, b's rebased build,
checked against the shared cache's build of the merged commit. Everything (worktrees, branches) is
removed at the end; the cache keeps the builds (they are pruned like any other).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TEST = HERE.parents[1] / "workspace" / "rewrite_run" / "test"
os.environ["FD2_REWRITE_TIMES"] = str(TEST / "times.tsv")
ATTRIBUTION = ["Co-Authored-By: Test Model <test@example.invalid>", "Claude-Session: https://example.invalid/s"]
os.environ["FD2_REWRITE_ATTRIBUTION"] = str(TEST.parent / "test_attribution.txt")   # outside what tests wipe
import rewrite_common as C  # noqa: E402
import merge_queue as Q  # noqa: E402

C.set_attribution(ATTRIBUTION)
REPO = C.REPO
MAIN_BRANCH = "rr-test-main"
MAIN_BRANCH2 = "rr-test-main2"        # test_mainline_moves_during_merge: a mainline of its own


class Unit(unittest.TestCase):
    def test_compare_never_reads_an_earlier_result(self):
        """A code_compare that failed without exit 2 and wrote nothing must not be answered with
        the compare.json an earlier run left under the same tag."""
        repo = TEST / "unit_compare"
        old = repo / "workspace" / "code_compare" / "submit" / "compare.json"
        old.parent.mkdir(parents=True, exist_ok=True)
        old.write_text('{"earlier": true}', encoding="utf-8")
        with mock.patch.object(Q, "py", return_value=mock.Mock(returncode=1, stdout="", stderr="Traceback")):
            with self.assertRaises(RuntimeError) as e:
                Q.compare(repo, "a", "b", "submit")
        self.assertIn("Traceback", str(e.exception))

    def test_no_worktree_on_a_nearly_full_disk(self):
        usage = mock.Mock(free=Q.MIN_FREE - 1)
        with mock.patch.object(Q.shutil, "disk_usage", return_value=usage), \
                mock.patch.object(Q.C, "git") as git:
            with self.assertRaises(SystemExit) as e:
                Q.worktree_add("fd2_some_unit", "main", None)
        self.assertIn("free space first", str(e.exception))
        git.assert_not_called()                              # refused before anything is created

    def test_removing_a_worktree_that_is_already_gone_is_not_an_unmerged_branch(self):
        # the unit's branch and worktree were removed before (the step is run again): nothing is left to
        # remove, which is no reason to tell the caller to force anything
        unit = "rr_test_never_added"
        self.assertNotEqual(C.git(REPO, "rev-parse", "--verify", "--quiet", "refs/heads/" + Q.branch(unit),
                                  check=False).returncode, 0)
        for force in (False, True):
            Q.worktree_remove(unit, "main", force)

    def test_rebase_tells_a_conflict_from_a_failure(self):
        import subprocess
        import tempfile

        def git(d, *a):
            return subprocess.run(["git", "-C", str(d)] + list(a), check=True, capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            git(d, "init", "-q", "-b", "main")
            for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("core.autocrlf", "false")):
                git(d, "config", k, v)
            (d / "a.txt").write_text("base\n", encoding="utf-8")
            (d / "b.txt").write_text("base\n", encoding="utf-8")
            git(d, "add", "-A")
            git(d, "commit", "-q", "-m", "base")
            git(d, "checkout", "-q", "-b", "unit")
            (d / "a.txt").write_text("unit\n", encoding="utf-8")
            git(d, "commit", "-q", "-am", "unit")
            head = git(d, "rev-parse", "HEAD").stdout.strip()
            git(d, "checkout", "-q", "main")
            (d / "b.txt").write_text("main\n", encoding="utf-8")
            git(d, "commit", "-q", "-am", "main: another file")
            clean = git(d, "rev-parse", "HEAD").stdout.strip()
            (d / "a.txt").write_text("main\n", encoding="utf-8")
            git(d, "commit", "-q", "-am", "main: the same file")
            clash = git(d, "rev-parse", "HEAD").stdout.strip()
            git(d, "checkout", "-q", "unit")
            gd = d / ".git"
            # git cannot start (a state directory it cannot use is in the way, as a full disk leaves it):
            # not a conflict, the merge ends with the error, the leftover state is dropped
            (gd / "rebase-merge").mkdir()
            with self.assertRaises(SystemExit) as e:
                Q.rebase_onto(d, clean)
            self.assertIn("no file is in conflict", str(e.exception))
            self.assertFalse((gd / "rebase-merge").exists())
            self.assertEqual(git(d, "rev-parse", "HEAD").stdout.strip(), head)
            # both sides changed a.txt: a conflict, aborted, the branch as it was
            note = Q.rebase_onto(d, clash)
            self.assertTrue(note and "a.txt" in note[0], note)
            self.assertFalse((gd / "rebase-merge").exists())
            self.assertEqual(git(d, "rev-parse", "HEAD").stdout.strip(), head)
            self.assertEqual(git(d, "status", "--short").stdout, "")
            # no overlap: rebased
            self.assertIsNone(Q.rebase_onto(d, clean))
            self.assertEqual(git(d, "rev-parse", "HEAD~1").stdout.strip(), clean)

    def test_processes_in_a_worktree(self):
        wt = Path(r"C:\Users\u\Documents\fd2-anatomy-wt\fd2_x")
        rows = [(10, r'cmd /v:on /c "cd /d C:\Users\u\Documents\fd2-anatomy-wt\fd2_x && python tools/a.py"'),
                (11, "python tools/a.py"),                                     # names no path
                (12, r"clang.exe -c c:/users/u/documents/FD2-anatomy-wt/fd2_x/workspace/keyinj.S"),
                (13, r"python C:\Users\u\Documents\fd2-anatomy-wt\fd2_x_2\tools\a.py"),   # a sibling
                (14, r"python C:\Users\u\Documents\fd2-anatomy\tools\a.py"),             # main checkout
                (15, r"git -C C:\Users\u\Documents\fd2-anatomy-wt\fd2_x status"),
                (16, "")]
        self.assertEqual([p for p, _ in Q.processes_in(rows, wt, set())], [10, 12, 15])
        self.assertEqual([p for p, _ in Q.processes_in(rows, wt, {15})], [10, 12])     # the asker itself
        # the real list: this test's own process chain names no worktree, and is left out anyway
        rows, parent = Q.running_processes()
        self.assertIn(os.getpid(), {p for p, _ in rows})
        self.assertIn(os.getpid(), parent)
        self.assertEqual(Q.worktree_procs("no_such_unit_of_this_test", None), [])

    def test_processes_with_chinese_command_lines(self):
        # in cp950 the second byte of these characters is a backslash: the list has to come as UTF-8
        text = "\u529f\u80fd\u8a31\u84cb"
        p = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()", text], stdin=subprocess.PIPE)
        try:
            rows, _ = Q.running_processes()
        finally:
            p.communicate()
        line = [c for pid, c in rows if pid == p.pid]
        self.assertEqual(len(line), 1)
        self.assertIn(text, line[0])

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

    def test_count_gaps(self):
        # a small tree: the judge records say which functions are counted, the specs which are tracked
        r = TEST / "unit" / "tree"
        (r / Q.FUNCTION_RECORDS).mkdir(parents=True)
        (r / Q.TIMING_SPECS / "snap").mkdir(parents=True)
        rec = "# {0}\n\n## 手寫組語函式\n- {1}：x\n\n## 時序敏感\n- {2}：y\n\n## 計算類函式\n- 否：z\n"
        for f, a, t in (("fd2_plain", "否", "否"), ("fd2_timed", "否", "是"), ("fd2_asm", "是", "否"),
                        ("fd2_timed_tracked", "否", "是"), ("fd2_timed_static", "否", "是"),
                        ("fd2_timed_in_text", "否", "是"), ("fd2_timed_in_snap", "否", "是")):
            (r / Q.FUNCTION_RECORDS / f"{f}.md").write_text(rec.format(f, a, t), encoding="utf-8", newline="\n")
        (r / Q.TIMING_SPECS / "a.md").write_text(
            "# a\n\ntrack fd2_timed_in_text arg0:v\n\n```timing\nsnapshot standby 30\ncall fd2_timed 1\n"
            "track fd2_timed_tracked arg0:v\n```\n", encoding="utf-8", newline="\n")
        # a snapshot spec is not a count spec, and the index has no timing block
        (r / Q.TIMING_SPECS / "snap" / "s.md").write_text("```timing\ntrack fd2_timed_in_snap\n```\n", encoding="utf-8")
        (r / Q.TIMING_SPECS / "_index.md").write_text("| `a.md` | x | `fd2_timed` |\n", encoding="utf-8")
        self.assertEqual(Q.tracked_functions(r), {"fd2_timed_tracked"})
        self.assertFalse(Q.counted(r, "fd2_plain"))
        self.assertTrue(Q.counted(r, "fd2_timed") and Q.counted(r, "fd2_asm"))
        self.assertFalse(Q.counted(r, "fd2_no_record"))
        funcs = {"fd2_plain", "fd2_timed", "fd2_asm", "fd2_timed_tracked", "fd2_timed_static", "fd2_timed_in_text",
                 "fd2_timed_in_snap", "fd2_no_record"}
        self.assertEqual(Q.count_gaps(r, funcs, {"fd2_timed_static"}),
                         ["fd2_asm", "fd2_timed", "fd2_timed_in_snap", "fd2_timed_in_text"])
        self.assertEqual(Q.count_gaps(r, {"fd2_plain", "fd2_timed_tracked"}, set()), [])
        # a record whose section does not say 是 or 否 is an error, not a function left unchecked
        (r / Q.FUNCTION_RECORDS / "fd2_bad.md").write_text("## 手寫組語函式\n- 否：x\n\n## 時序敏感\n- 也許\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            Q.counted(r, "fd2_bad")
        self.assertEqual(Q.reviewed_functions({"rebuild_info/records/review/fd2_a.md", "src/gfx/blit.c",
                                               "rebuild_info/records/review/static_only.tsv",
                                               "rebuild_info/records/review/_index.md",
                                               "rebuild_info/records/functions/fd2_b.md"}), {"fd2_a"})
        # the real records, read here line by line; what the real specs track is never a gap, whether it is
        # counted or a function a spec only adds the arguments of
        want = {}
        for p in sorted((REPO / Q.FUNCTION_RECORDS).glob("fd2_*.md")):
            sec, first = None, {}
            for ln in p.read_text(encoding="utf-8").splitlines():
                if ln.startswith("## "):
                    sec = ln[3:]
                elif ln.startswith("- "):
                    first.setdefault(sec, ln[2])
            want[p.stem] = "是" in (first["手寫組語函式"], first["時序敏感"])
        self.assertEqual({f: Q.counted(REPO, f) for f in want}, want)
        real = Q.tracked_functions(REPO)
        self.assertIn("fd2_blit_money_digit_sprite", real)
        self.assertTrue(Q.counted(REPO, "fd2_blit_money_digit_sprite"))
        self.assertFalse(Q.counted(REPO, "fd2_cursor_move_up"))
        self.assertEqual(Q.count_gaps(REPO, real | {"fd2_cursor_move_up"}, set()), [])

    def test_layer2_pending(self):
        # a small tree: judge records say which functions are computation functions, emulation/ which have a spec
        r = TEST / "unit" / "tree2"
        (r / Q.FUNCTION_RECORDS).mkdir(parents=True)
        (r / C.EMULATION_RECORDS).mkdir(parents=True)
        rec = "# {0}\n\n## 手寫組語函式\n- 否：x\n\n## 時序敏感\n- 否：y\n\n## 計算類函式\n- {1}：z\n"
        for f, c in (("fd2_plain", "否"), ("fd2_calc", "是"), ("fd2_calc_spec", "是"), ("fd2_cutscene", "是"),
                     ("fd2_cutscene2", "是"), ("fd2_unreached", "是")):
            (r / Q.FUNCTION_RECORDS / f"{f}.md").write_text(rec.format(f, c), encoding="utf-8", newline="\n")
        (r / C.EMULATION_RECORDS / "fd2_calc_spec.md").write_text("```emu\n```\n", encoding="utf-8")
        self.assertTrue(Q.computation(r, "fd2_calc") and not Q.computation(r, "fd2_plain"))
        self.assertFalse(Q.computation(r, "fd2_no_record"))
        (r / Q.FUNCTION_RECORDS / "fd2_bad.md").write_text("## 計算類函式\n- 也許\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            Q.computation(r, "fd2_bad")
        # the option: FUNC=CALLEE of a computation function without a spec that is not the unit itself
        self.assertEqual(Q.parse_layer2_pending(r, "fd2_unit", ["fd2_cutscene=fd2_load_dat_resource"]),
                         [{"func": "fd2_cutscene", "stub": "fd2_load_dat_resource"}])
        for bad in ("fd2_cutscene", "fd2_cutscene=", "fd2_cutscene=x y", "x=fd2_wait",      # not FUNC=CALLEE
                    "fd2_plain=fd2_wait",                                                  # no computation function
                    "fd2_no_record=fd2_wait",
                    "fd2_calc_spec=fd2_wait",                                              # has its spec: run it
                    "fd2_unit=fd2_wait"):                                                  # the unit's own function
            with self.assertRaises(SystemExit, msg=bad):
                Q.parse_layer2_pending(r, "fd2_unit", [bad])
        with self.assertRaises(SystemExit):
            Q.parse_layer2_pending(r, "fd2_unit", ["fd2_cutscene=fd2_a", "fd2_cutscene=fd2_b"])
        # what a submission still owes: affected computation functions with no spec, no deferral, not nocaller
        aff = {"fd2_plain", "fd2_calc", "fd2_calc_spec", "fd2_cutscene", "fd2_unreached", "fd2_no_record"}
        self.assertEqual(Q.layer2_gaps(r, aff, set(), set()), (["fd2_calc", "fd2_cutscene", "fd2_unreached"], []))
        self.assertEqual(Q.layer2_gaps(r, aff, {"fd2_cutscene"}, {"fd2_unreached"}), (["fd2_calc"], []))
        self.assertEqual(Q.layer2_gaps(r, aff - {"fd2_calc"}, {"fd2_cutscene", "fd2_cutscene2"}, {"fd2_unreached"}),
                         ([], ["fd2_cutscene2"]))       # deferred, but this build does not affect it
        # the list: units add what they deferred, a function already listed keeps its row
        self.assertFalse(Q.update_layer2_pending(r, "ua", []))
        self.assertFalse((r / C.LAYER2_PENDING).exists())
        self.assertTrue(Q.update_layer2_pending(r, "ua", [{"func": "fd2_cutscene", "stub": "fd2_load"}]))
        self.assertTrue(Q.update_layer2_pending(r, "ub", [{"func": "fd2_cutscene", "stub": "fd2_wait"},
                                                           {"func": "fd2_cutscene2", "stub": "fd2_wait"}]))
        self.assertEqual([(x["func"], x["stub"], x["unit"]) for x in C.read_layer2_pending(r)],
                         [("fd2_cutscene", "fd2_load", "ua"), ("fd2_cutscene2", "fd2_wait", "ub")])
        self.assertEqual((r / C.LAYER2_PENDING).read_text(encoding="utf-8").split("\n")[0], "func\tstub\tunit")
        self.assertFalse(Q.update_layer2_pending(r, "uc", []))
        # the function's own unit merged with its spec: off the list at that merge, whoever merges
        (r / C.EMULATION_RECORDS / "fd2_cutscene.md").write_text("```emu\n```\n", encoding="utf-8")
        self.assertTrue(Q.update_layer2_pending(r, "fd2_cutscene", []))
        self.assertEqual([x["func"] for x in C.read_layer2_pending(r)], ["fd2_cutscene2"])
        (r / C.EMULATION_RECORDS / "fd2_cutscene2.md").write_text("```emu\n```\n", encoding="utf-8")
        self.assertTrue(Q.update_layer2_pending(r, "ud", []))
        self.assertEqual(C.read_layer2_pending(r), [])
        self.assertTrue((r / C.LAYER2_PENDING).is_file())
        # the real records: every function with a spec is a computation function, and the real list reads
        specs = sorted(p.stem for p in (REPO / C.EMULATION_RECORDS).glob("fd2_*.md"))
        self.assertIn("fd2_recalculate_combat_stats", specs)
        self.assertTrue(all(Q.computation(REPO, f) for f in specs), [f for f in specs if not Q.computation(REPO, f)])
        self.assertTrue(Q.computation(REPO, "fd2_execute_special_attack_skill"))
        for row in C.read_layer2_pending(REPO):
            self.assertTrue(Q.computation(REPO, row["func"]), row)
            self.assertFalse(Q.has_emulation_spec(REPO, row["func"]), row)

    def test_baseline_text_keeps_the_notes(self):
        """The merge queue changes the hash line and its own one note line; every other note of
        the real baseline_hash.txt stays, in order."""
        real = (REPO / Q.BASELINE_HASH).read_text(encoding="utf-8")
        # the notes that stay: all but a merge queue note a real merge may have written
        old = [ln for ln in real.replace("\r\n", "\n").split("\n") if not ln.startswith(Q.BASELINE_NOTE)]
        once = Q.baseline_text(real, "a" * 64, "ua")
        lines = once.split("\n")
        self.assertEqual(lines[0], "a" * 64)
        self.assertEqual([lines[1]] + lines[3:], old[1:])
        self.assertTrue(lines[2].startswith(Q.BASELINE_NOTE) and "ua" in lines[2])
        twice = Q.baseline_text(once, "b" * 64, "ub").split("\n")
        self.assertEqual(twice[0], "b" * 64)
        self.assertEqual(sum(ln.startswith(Q.BASELINE_NOTE) for ln in twice), 1)
        self.assertIn("ub", twice[2])
        self.assertNotIn("ua", twice[2])
        self.assertEqual([twice[1]] + twice[3:], old[1:])
        # a file of the hash alone keeps nothing else and still gets the note
        self.assertEqual(Q.baseline_text("c" * 64, "d" * 64, "uc").split("\n")[0], "d" * 64)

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

    def test_attribution(self):
        own = TEST / "unit" / "attribution.txt"
        os.environ["FD2_REWRITE_ATTRIBUTION"] = str(own)
        try:
            # not set: every tool that commits refuses before it does anything
            with self.assertRaises(SystemExit) as e:
                C.attribution()
            self.assertIn("attribution set", str(e.exception))
            with self.assertRaises(SystemExit) as e:
                Q.merge_locked("u", "main", TEST / "unit", TEST / "unit" / "no-worktree")
            self.assertIn("attribution set", str(e.exception))
            lines = ["Co-Authored-By: Some Model <m@example.invalid>", "Claude-Session: https://example.invalid/1"]
            C.set_attribution(lines)
            self.assertEqual(C.attribution(), "\n".join(lines))
            self.assertEqual(own.read_bytes(), ("\n".join(lines) + "\n").encode())
            self.assertEqual(Q.main(["attribution", "show"]), 0)
            self.assertEqual(Q.main(["attribution", "set", "--line", "Co-Authored-By: Other <o@example.invalid>"]), 0)
            self.assertEqual(C.attribution(), "Co-Authored-By: Other <o@example.invalid>")
            # lines that are no trailer, or that are the queues' own trailers, are refused and change nothing
            for bad in ([], ["no colon"], ["Key:no-space"], ["Key: "], [" Key: v"], ["Key: v\nX: y"], ["K y: v"],
                        [f"{C.MERGE_TRAILER}: u1"], [f"{C.ALIGN_TRAILER}: u1"], ["Co-Authored-By: a", ""]):
                with self.assertRaises(ValueError, msg=str(bad)):
                    C.set_attribution(bad)
                with self.assertRaises(SystemExit, msg=str(bad)):
                    Q.main(["attribution", "set"] + [x for ln in bad for x in ("--line", ln)])
            self.assertEqual(C.attribution(), "Co-Authored-By: Other <o@example.invalid>")
            # a file edited by hand into something else is refused when read
            own.write_text("Co-Authored-By: a\n\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                C.attribution()
        finally:
            os.environ["FD2_REWRITE_ATTRIBUTION"] = str(TEST.parent / "test_attribution.txt")

    def test_results_follow_renames(self):
        # real lists: one block list and one golden list, a function both have
        d = TEST / "unit"
        br, gr = d / "blocks", d / "golden"
        br.mkdir(); gr.mkdir()
        src_b = sorted((REPO / "tests" / "wgd" / "blocks").glob("*.txt"))[0]
        src_g = sorted((REPO / "tests" / "play" / "functions").glob("*.txt"))[0]
        shutil.copyfile(src_b, br / src_b.name)
        shutil.copyfile(src_g, gr / src_g.name)
        both = sorted(set(Q.cases.read_block_list(src_b).functions) & set(Q.golden_cov.read_list(src_g).functions))
        f, g = both[0], both[1]
        static = [{"func": f, "reason": "r"}, {"func": g, "reason": "r"}]
        # f -> fd2_tmp_a -> fd2_tmp_b in two steps, then the freed name f is given to g
        out = Q.carry_renames([(f, "fd2_tmp_a"), ("fd2_tmp_a", "fd2_tmp_b"), (g, f)], br, gr, static)
        self.assertEqual([r["func"] for r in out], ["fd2_tmp_b", f])
        self.assertEqual([r["func"] for r in static], [f, g])              # the submission's rows are not edited
        was_b, now_b = Q.cases.read_block_list(src_b).functions, Q.cases.read_block_list(br / src_b.name).functions
        self.assertEqual(now_b["fd2_tmp_b"], was_b[f])
        self.assertEqual(now_b[f], was_b[g])
        self.assertEqual(set(now_b), (set(was_b) - {g}) | {"fd2_tmp_b"})
        was_g, now_g = Q.golden_cov.read_list(src_g).functions, Q.golden_cov.read_list(gr / src_g.name).functions
        self.assertEqual(set(now_g), (set(was_g) - {g}) | {"fd2_tmp_b"})
        # nothing to carry, or directories that do not exist: nothing changes
        before = (br / src_b.name).read_bytes()
        self.assertEqual(Q.carry_renames([], br, gr, []), [])
        self.assertEqual(Q.carry_renames([("fd2_absent", "fd2_x")], d / "no", d / "none", static), static)
        self.assertEqual((br / src_b.name).read_bytes(), before)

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
        for u in "abcdefg":
            p = TEST / "queue" / u
            if p.exists():
                C.git(REPO, "worktree", "remove", "--force", str(p), check=False)
            C.git(REPO, "branch", "-D", f"rewrite/rr_test_{u}", check=False)
        for m, b in (("main", MAIN_BRANCH), ("main2", MAIN_BRANCH2)):
            if (TEST / "queue" / m).exists():
                C.git(REPO, "worktree", "remove", "--force", str(TEST / "queue" / m), check=False)
            C.git(REPO, "branch", "-D", b, check=False)
        C.git(REPO, "worktree", "prune", check=False)
        shutil.rmtree(TEST / "queue", ignore_errors=True)

    @classmethod
    def tearDownClass(cls):
        cls.cleanup()

    def commit(self, u: str, msg: str):
        C.git(self.wt[u], "commit", "-am", msg)

    def assert_baseline(self, tip: str, before: str):
        """The commit `tip` carries the baseline of its own build, which the merge changed from
        the one at `before`: the first token of baseline_hash.txt is the sha256 of the shared
        cache's build of tip (built apart from the merge queue's worktree build), and
        baseline_eq.json is eqcheck's profile of that EXE."""
        sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
        sys.path.insert(0, str(REPO / "tools" / "src_refine"))
        import eqcheck
        import shared_cache
        exe = Path(shared_cache.mainline_build(tip)) / "FD2.EXE"

        def at(c, p):
            return C.git(self.main, "show", f"{c}:{p.as_posix()}").stdout

        self.assertEqual(at(tip, Q.BASELINE_HASH).split()[0], Q.sha256(exe))
        self.assertNotEqual(at(before, Q.BASELINE_HASH).split()[0], Q.sha256(exe))
        prof = json.loads(at(tip, Q.BASELINE_EQ))
        want = eqcheck.profile(exe.read_bytes())
        self.assertEqual({k: v for k, v in prof.items() if not k.startswith("_")}, want)
        self.assertEqual(C.git(self.main, "status", "--porcelain", "--", "tools/src_refine").stdout.strip(), "")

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
        # the first statement of the body, whatever the function's locals are called (the function is rewritten
        # by the phase the queue serves; the compiler takes a declaration after a statement)
        edit(self.wt["b"] / cur, "void fd2_cursor_move_down(void)\n{\n",
             "void fd2_cursor_move_down(void)\n{\n    data_fd2_battle_teleport_dest_world_y = 0;\n")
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
        tip0 = C.git(self.main, "rev-parse", "HEAD").stdout.strip()
        out, notes = Q.merge("rr_test_a", MAIN_BRANCH, self.main, self.wt["a"])
        self.assertEqual(out, "merged", notes)
        tip_a = C.git(self.main, "rev-parse", "HEAD").stdout.strip()
        self.assertIn("baseline", notes)
        self.assert_baseline(tip_a, tip0)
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
        # the rows the mainline had before the test (the units merged so far) are kept, those of the two
        # functions replaced
        before = {r["func"]: (r["reason"], r["unit"]) for r in Q.read_static_only(REPO / Q.STATIC_ONLY)}
        self.assertEqual(rows, {**before, "fd2_cursor_move_up": (Q.REASONS["case"], "rr_test_a"),
                                "fd2_cursor_move_down": (Q.REASONS["nocaller"], "rr_test_b")})
        self.assertIn("行為修正", C.git(self.main, "log", "-1", "--format=%s").stdout)
        # the rebased build of b is the new baseline
        self.assert_baseline(C.git(self.main, "rev-parse", "HEAD").stdout.strip(), tip_a)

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

        # every merge commit names the mainline commit its gates ran on and its path
        import problems as P
        got = {m["unit"]: (m["base"], m["path"]) for m in P.merges(self.main, MAIN_BRANCH)}
        self.assertEqual(got["rr_test_a"], (tip0, "full"))
        self.assertEqual(got["rr_test_b"], (tip0, "full"))          # submitted on tip0, rebased by the merge
        self.assertEqual(got["rr_test_c"], (tip_b, "full"))

        # a is asked to be looked at again: it is not merged any more, and its next submission merges
        n = P.add(self.main, "rr test: a problem that reaches rr_test_a", "rr_test_c")
        P.revisit(self.main, n, ["rr_test_a"])
        self.assertNotIn("rr_test_a", C.done_units(self.main, C.MERGE_TRAILER, MAIN_BRANCH))
        self.assertIn("rr_test_c", C.done_units(self.main, C.MERGE_TRAILER, MAIN_BRANCH))
        tip_r = C.git(self.main, "rev-parse", "HEAD").stdout.strip()
        C.git(self.wt["a"], "rebase", MAIN_BRANCH)
        t = (self.wt["a"] / cur).read_text(encoding="utf-8")
        start = t.index("void fd2_cursor_move_left(void)")
        end = t.index("\n}\n", start)
        (self.wt["a"] / cur).write_text(t[:end] + "\n    data_fd2_battle_teleport_dest_world_x = 3;" + t[end:],
                                        encoding="utf-8", newline="\n")
        self.commit("a", "rr test a, looked at again")
        sa2 = Q.submit("rr_test_a", self.wt["a"], MAIN_BRANCH, False, [])
        self.assertEqual(sa2["base"], tip_r)
        out, notes = Q.merge("rr_test_a", MAIN_BRANCH, self.main, self.wt["a"])
        self.assertEqual(out, "merged", notes)
        self.assertNotIn("already merged", notes)
        self.assertIn("rr_test_a", C.done_units(self.main, C.MERGE_TRAILER, MAIN_BRANCH))
        # what the mainline was already waiting on before the test stays; rr_test_a is answered
        self.assertEqual(P.pending(self.main, MAIN_BRANCH), P.pending(REPO))
        got = {m["unit"]: (m["base"], m["path"]) for m in P.merges(self.main, MAIN_BRANCH)}
        self.assertEqual(got["rr_test_a"], (tip_r, "full"))
        self.assertEqual(C.git(self.main, "status", "--porcelain", "--", ".scratch").stdout.strip(), "")

    def test_mainline_moves_during_merge(self):
        """The Ghidra queue commits on the mainline while a merge builds (it did in the stage-3 pilot):
        over its commits the branch moves without building again; over anything else it goes round."""
        cur = "src/ui_menu/cursor.c"
        main = self.root / "main2"
        C.git(REPO, "branch", MAIN_BRANCH2, C.git(REPO, "rev-parse", "HEAD").stdout.strip())
        C.git(REPO, "worktree", "add", str(main), MAIN_BRANCH2)
        wt = {u: Q.worktree_add(f"rr_test_{u}", MAIN_BRANCH2, self.root / u) for u in "efg"}
        for u, fn in (("e", "fd2_cursor_move_left"), ("f", "fd2_cursor_move_right"), ("g", "fd2_cursor_move_up")):
            t = (wt[u] / cur).read_text(encoding="utf-8")
            start = t.index(f"void {fn}(void)")
            end = t.index("\n}\n", start)
            (wt[u] / cur).write_text(t[:end] + f"\n    data_fd2_battle_teleport_dest_world_x = {ord(u)};" + t[end:],
                                          encoding="utf-8", newline="\n")
            C.git(wt[u], "commit", "-am", f"rr test {u}")
            Q.submit(f"rr_test_{u}", wt[u], MAIN_BRANCH2, False, [])
        self.assertEqual(Q.merge("rr_test_e", MAIN_BRANCH2, main, wt["e"])[0], "merged")
        real_build, builds = Q.build, []

        def build_then_commit(path, inject):
            def b(repo):
                err = real_build(repo)
                builds.append(repo)
                if len(builds) == 1:            # once, while the first build of this merge ran
                    f = main / inject
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_text(f"rr test {len(builds)} {inject}\n", encoding="utf-8", newline="\n")
                    C.commit_paths(main, f"rr test: {inject}", [inject])
                return err
            return b

        # f: a Ghidra queue commit lands during its build: moved over, built once
        Q.build = build_then_commit(main, "rebuild_info/records/ghidra/rr_test.tsv")
        try:
            out, notes = Q.merge("rr_test_f", MAIN_BRANCH2, main, wt["f"])
        finally:
            Q.build = real_build
        self.assertEqual(out, "merged", notes)
        self.assertEqual(len(builds), 1, builds)
        self.assertTrue(any("Ghidra queue" in n for n in notes), notes)
        log = C.git(main, "log", "-3", "--format=%s").stdout.split("\n")
        self.assertIn("rr_test_f", log[0])
        self.assertIn("rr test f", log[1])
        self.assertIn("rr test: rebuild_info/records/ghidra/rr_test.tsv", log[2])
        self.assert_baseline(C.git(main, "rev-parse", "HEAD").stdout.strip(),
                             C.git(main, "rev-parse", "HEAD~3").stdout.strip())     # e's merge

        # g: something else lands during its build: rebased and built again, then merged
        builds.clear()
        Q.build = build_then_commit(main, "tests/rr_test_other.txt")
        try:
            out, notes = Q.merge("rr_test_g", MAIN_BRANCH2, main, wt["g"])
        finally:
            Q.build = real_build
        self.assertEqual(out, "merged", notes)
        self.assertEqual(len(builds), 2, builds)
        self.assertTrue(any("building again" in n for n in notes), notes)
        log = C.git(main, "log", "-3", "--format=%s").stdout.split("\n")
        self.assertIn("rr_test_g", log[0])
        self.assertIn("rr test g", log[1])
        self.assertIn("rr test: tests/rr_test_other.txt", log[2])
        steps = {(r["unit"], r["step"]) for r in C.read_times()}
        self.assertIn(("rr_test_f", "merge-rebase-align"), steps)
        self.assertIn(("rr_test_f", "merge-ff-lock"), steps)

    def test_align_paths(self):
        for f in C.align_commit_paths(["fd2_x", "fd2_y"]):
            self.assertTrue(C.is_align_path(f), f)
        for f in ("ghidra_snapshot/functions.tsv", "rebuild_info/records/ghidra/flow_overrides.tsv",
                  "rebuild_info/records/functions/fd2_x.md"):
            self.assertTrue(C.is_align_path(f), f)
        for f in ("src/gfx/blitspr.c", "rebuild_info/records/functions/sub/x.md", "rebuild_info/records/review/fd2_x.md",
                  "ghidra_snapshotx/a", "tests/wgd/blocks/x.txt", "rebuild_info/records/functions/fd2_x.txt"):
            self.assertFalse(C.is_align_path(f), f)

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
            # a timing sensitive function no count spec tracks: refused before any build, unless it is
            # listed as static review only (then the next refusal is the baseline's, below)
            C.git(u, "checkout", "--", "src")
            # a deferred layer 2 that is no computation function, or has its spec: refused before any build
            for bad in ("fd2_cursor_move_up=fd2_wait_for_vsync", "fd2_recalculate_combat_stats=fd2_wait_for_vsync"):
                with self.assertRaises(SystemExit) as cm:
                    Q.submit("rr_test_x", u, MAIN_BRANCH, False, [], layer2_pending=[bad])
                self.assertIn("--layer2-pending", str(cm.exception))
            names = sorted(p.stem for p in (u / Q.FUNCTION_RECORDS).glob("fd2_*.md"))
            # (not a computation function: that refusal has its own step below)
            gap = next(f for f in names if Q.count_gaps(u, {f}, set()) and not Q.computation(u, f))
            (u / Q.REVIEW_RECORDS / f"{gap}.md").write_text("# x\n", encoding="utf-8")
            C.git(u, "add", "-A")
            C.git(u, "commit", "-m", "rr test x review record")
            with self.assertRaises(SystemExit) as cm:
                Q.submit("rr_test_x", u, MAIN_BRANCH, False, [])
            self.assertIn(gap, str(cm.exception))
            self.assertIn("tests/timing", str(cm.exception))
            self.assertFalse((u / "workspace" / "fd2_build").exists())
            # text that is not English in the header of a function the unit reviewed: refused before any build
            plain = "fd2_cursor_move_up"
            src = u / "src" / "ui_menu" / "cursor.c"
            text = src.read_text(encoding="utf-8")
            at = text.index("\n", text.index(" * " + plain)) + 1          # the line after the header's first
            src.write_text(text[:at] + " * \u6e38\u6a19\u5f80\u4e0a\n" + text[at:], encoding="utf-8", newline="\n")
            rec = u / Q.REVIEW_RECORDS / f"{plain}.md"
            rec.write_text(rec.read_text(encoding="utf-8") + "\n", encoding="utf-8", newline="\n")
            C.git(u, "commit", "-am", "rr test x not english")
            with self.assertRaises(SystemExit) as cm:
                Q.submit("rr_test_x", u, MAIN_BRANCH, False, [f"{gap}=case"])
            self.assertIn("not English", str(cm.exception))
            self.assertIn("\u6e38\u6a19", str(cm.exception))
            self.assertFalse((u / "workspace" / "fd2_build").exists())
            C.git(u, "reset", "--hard", "HEAD~1")
            # a computation function the unit reviewed that has no layer 2 spec: refused before any build,
            # also when nothing else would make it an affected function (none left without a spec: nothing to try)
            calc = [f for f in names if Q.computation(u, f) and not Q.has_emulation_spec(u, f)
                    and not Q.count_gaps(u, {f}, set())]         # (a count gap is refused first)
            if calc:
                crec = u / Q.REVIEW_RECORDS / f"{calc[0]}.md"
                crec.write_text((crec.read_text(encoding="utf-8") if crec.is_file() else "# x") + "\n",
                                encoding="utf-8", newline="\n")
                C.git(u, "add", "-A")
                C.git(u, "commit", "-m", "rr test x computation")
                with self.assertRaises(SystemExit) as cm:
                    Q.submit("rr_test_x", u, MAIN_BRANCH, False, [f"{gap}=case"])
                self.assertIn(calc[0], str(cm.exception))
                self.assertIn("layer 2", str(cm.exception))
                self.assertFalse((u / "workspace" / "fd2_build").exists())
                # deferred instead: the deferral survives the checks before the build (the English check has
                # nothing pending) and reaches the submission; build and comparison are stood in for
                exe = u / Q.BUILD_EXE / "out" / "FD2.EXE"
                exe.parent.mkdir(parents=True)
                exe.write_bytes(b"x")

                def cmp_of(different):
                    return {"identical": False, "functions": {"different": different, "only_old": [], "only_new": [],
                                                              "renamed": [], "affected_by_data": []},
                            "data": {"different": [], "only_old": [], "only_new": [], "renamed": []}}
                defer = [f"{calc[0]}=fd2_load_dat_resource"]
                try:
                    with mock.patch.object(Q, "build", lambda repo: ""), \
                            mock.patch.object(Q, "compare", lambda *a: cmp_of([calc[0]])):
                        sub = Q.submit("rr_test_x", u, MAIN_BRANCH, False, [f"{gap}=case"], layer2_pending=defer)
                    self.assertEqual(sub["layer2_pending"], [{"func": calc[0], "stub": "fd2_load_dat_resource"}])
                    self.assertEqual(json.loads((u / Q.SUBMISSION).read_text(encoding="utf-8"))["layer2_pending"],
                                     sub["layer2_pending"])
                    # affected and neither deferred nor specified: refused after the comparison; deferred
                    # but not affected by this build: refused too
                    with mock.patch.object(Q, "build", lambda repo: ""), \
                            mock.patch.object(Q, "compare", lambda *a: cmp_of([calc[0], calc[-1]])):
                        if len(calc) > 1:
                            with self.assertRaises(SystemExit) as cm:
                                Q.submit("rr_test_x", u, MAIN_BRANCH, False, [f"{gap}=case"], layer2_pending=defer)
                            self.assertIn(calc[-1], str(cm.exception))
                            self.assertNotIn(calc[0], str(cm.exception).split(";")[0])
                    with mock.patch.object(Q, "build", lambda repo: ""), \
                            mock.patch.object(Q, "compare", lambda *a: cmp_of([])):
                        with self.assertRaises(SystemExit) as cm:
                            Q.submit("rr_test_x", u, MAIN_BRANCH, False, [f"{gap}=case"], layer2_pending=defer)
                        self.assertIn("does not affect", str(cm.exception))
                finally:
                    shutil.rmtree(u / "workspace" / "fd2_build")
                    (u / Q.SUBMISSION).unlink(missing_ok=True)
                C.git(u, "reset", "--hard", "HEAD~1")
            # the prototype of a function the unit reviewed does not have the definition's types: refused
            # before any build
            hdr = u / "src" / "include" / "ui_menu.h"
            text = hdr.read_text(encoding="utf-8")
            proto = "void %s(void);" % plain
            self.assertEqual(text.count(proto), 1)
            hdr.write_text(text.replace(proto, "int %s(void);" % plain), encoding="utf-8", newline="\n")
            rec.write_text(rec.read_text(encoding="utf-8") + "\n", encoding="utf-8", newline="\n")
            C.git(u, "commit", "-am", "rr test x prototype")
            with self.assertRaises(SystemExit) as cm:
                Q.submit("rr_test_x", u, MAIN_BRANCH, False, [f"{gap}=case"])
            self.assertIn("proto-type", str(cm.exception))
            self.assertIn(plain, str(cm.exception))
            self.assertFalse((u / "workspace" / "fd2_build").exists())
            C.git(u, "reset", "--hard", "HEAD~1")
            # a function the unit reviewed has no header of its own (a comment shared by several functions
            # begins with the name of none): the Ghidra queue would have no plate for it; refused before any build
            text = src.read_text(encoding="utf-8")
            own = " * " + plain + " @ "
            self.assertEqual(text.count(own), 1)
            src.write_text(text.replace(own, " * The cursor handlers below: " + plain + " @ "), encoding="utf-8",
                           newline="\n")
            rec.write_text(rec.read_text(encoding="utf-8") + "\n", encoding="utf-8", newline="\n")
            C.git(u, "commit", "-am", "rr test x shared header")
            with self.assertRaises(SystemExit) as cm:
                Q.submit("rr_test_x", u, MAIN_BRANCH, False, [f"{gap}=case"])
            self.assertIn("header-missing", str(cm.exception))
            self.assertIn(plain, str(cm.exception))
            self.assertFalse((u / "workspace" / "fd2_build").exists())
            C.git(u, "reset", "--hard", "HEAD~1")
            # a unit that writes the baseline itself (the merge queue does), before any build
            p = u / Q.BASELINE_HASH
            p.write_text("0" * 64 + p.read_text(encoding="utf-8")[64:], encoding="utf-8")
            C.git(u, "commit", "-am", "rr test x baseline")
            with self.assertRaises(SystemExit) as cm:
                Q.submit("rr_test_x", u, MAIN_BRANCH, False, [f"{gap}=case"])
            self.assertIn("baseline", str(cm.exception))
            self.assertFalse((u / Q.SUBMISSION).exists())
        finally:
            Q.worktree_remove("rr_test_x", MAIN_BRANCH, True)


if __name__ == "__main__":
    unittest.main()
