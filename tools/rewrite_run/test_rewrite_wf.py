"""Dry-mode tests of tools/rewrite_run/rewrite.wf.js in V8 (py_mini_racer); no agent, no Ghidra.

    python tools/rewrite_run/test_rewrite_wf.py
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
# The Workflow runtime refuses a script that reads the clock or draws random numbers (resume replays it).
FORBIDDEN = re.compile(r"\bDate\.now\s*\(|\bMath\.random\s*\(|\bnew\s+Date\s*\(\s*\)|\bperformance\.now\s*\(")


def run_wf(data: dict, args: dict) -> dict:
    """The workflow in V8: workflow() returns data, agent() fails the test."""
    from py_mini_racer import MiniRacer
    body = (HERE / "rewrite.wf.js").read_text(encoding="utf-8").replace("export const meta", "const meta", 1)
    js = ("var __log = [];\n"
          "Date.now = () => { throw new Error('Date.now() in a workflow') };\n"
          "Math.random = () => { throw new Error('Math.random() in a workflow') };\n"
          "async function __run(args) {\n"
          f"  const workflow = async () => ({json.dumps(data)});\n"
          "  const agent = async () => { throw new Error('agent() called in a dry run') };\n"
          "  const log = (m) => __log.push(m);\n"
          "  const phase = () => {};\n"
          f"{body}\n}}\n"
          f"__run({json.dumps(args)}).then(r => JSON.stringify({{r: r, log: __log}}), e => JSON.stringify({{error: String(e) + (e.stack || '')}}))")
    v8 = MiniRacer()
    out = json.loads(v8.eval(js).get(timeout=60))
    v8.close()
    if "error" in out:
        raise AssertionError(out["error"])
    return out


def data(n: int, merged=(), aligned=(), tickets=None, revisit=None) -> dict:
    units = [{"n": i + 1, "unit": f"u{i + 1}", "level": i // 3, "members": [f"fd2_u{i + 1}"], "deps": [],
              "ticket": (tickets or {}).get(f"u{i + 1}", 36), "compute": False} for i in range(n)]
    return {"total": n, "packages": "workspace/rewrite_run/plan/packages", "merged": list(merged),
            "aligned": list(aligned), "revisit": revisit or {}, "units": units}


class Dry(unittest.TestCase):
    def test_all_done_with_limits(self):
        o = run_wf(data(10), {"plan": "x", "concurrency": 3, "milestone": 0, "dry": {}})["r"]
        self.assertEqual((o["merged"], o["aligned"]), (10, 10))
        self.assertLessEqual(o["maxRewriting"], 3)
        self.assertEqual(o["maxRewriting"], 3)
        self.assertEqual(o["maxMerging"], 1)
        self.assertEqual(o["maxAligning"], 1)
        self.assertEqual(len(o["units"]), 10)
        self.assertTrue(all(" done " in ln for ln in o["units"]), o["units"])
        self.assertEqual(o["failed"], [])
        # every unit has its agents' own work and wait for each of its three agents
        for u in (f"u{i}" for i in range(1, 11)):
            self.assertEqual({f"{r}_agent_{k}" for r in ("rewrite", "merge", "align") for k in ("work", "wait")},
                             set(o["times"][u]), o["times"][u])

    def test_rewriter_is_given_the_roll_call_command_of_the_gate(self):
        # The bare `rollcall.py` reports records the gate allows (--overlap, --transcribed) as failures,
        # so the prompt names the command itself: every rollcall.py command verification.md lists,
        # and the two checks of the records that follow it (tools/data_design/).
        doc = (HERE.parents[1] / "rebuild_info" / "verification.md").read_text(encoding="utf-8")
        gate = sorted({ln.strip() for ln in doc.splitlines()
                       if ln.strip().startswith(("python tools/rollcall/rollcall.py",
                                                 "python tools/data_design/"))})
        self.assertEqual(len(gate), 3, gate)
        # a member without its records must not pass the gate: a tail shared by two functions, which has
        # no src/ definition, is easy to leave out
        rollcall = next(c for c in gate if "rollcall.py" in c)
        self.assertIn("--complete classify,functions,review", rollcall)
        o = run_wf(data(1), {"plan": "x", "concurrency": 1, "milestone": 0, "dry": {}})["r"]
        p = [pr for lb, pr in o["prompts"] if lb.startswith("改寫 ")]
        self.assertTrue(p)
        for pr in p:
            for cmd in gate:
                self.assertIn("`%s`" % cmd, pr)
            # parallel rewriters share the session's scratch directory: outputs stay in the worktree
            self.assertIn("一律寫在這個 worktree 的 workspace/ 底下", pr)
            # a gate started in a process of its own outlives a rewriter that stops: checked before the
            # worktree is rebased and before the rewriter returns
            self.assertIn("`python tools/rewrite_run/merge_queue.py worktree procs --unit u1`", pr)
            # what a rewriter otherwise writes for itself, or pays for on every later call: the tool
            # that lists a function's instructions against the original, reading by range, one way of
            # waiting, and the note the next rewriter of the unit starts from
            self.assertIn("`python tools/compiler_id/fndiff.py <成員函式>...`", pr)
            self.assertTrue((HERE.parent / "compiler_id" / "fndiff.py").is_file())
            self.assertIn("只讀成員函式的範圍", pr)
            self.assertIn("不另外載入 Monitor", pr)
            self.assertIn("`python tools/rewrite_run/detached.py run --log workspace/<名稱>.log -- <指令>`", pr)
            self.assertTrue((HERE / "detached.py").is_file())
            self.assertIn("workspace/rewrite_run/handoff.md（整份重寫）", pr)
            self.assertIn("表格之外不能有其他文字", pr)
            # a spelling changed in src/ is changed in the body of the data record too, not only in its table
            self.assertIn("內文（「## 設計」「## 型別、長度、邊界與依據」等節）陳述成員在那個位址的舊寫法", pr)
            # a first rewriter has no note to read
            self.assertNotIn("前一位改寫者的交接筆記", pr)

    def test_assembly_unit_is_pointed_at_the_two_version_rules(self):
        # a ticket 63 unit: the documents that settle how the two versions are written, each with the
        # section the prompt names, and the family section of its package; other units are not told
        o = run_wf(data(2, tickets={"u1": 63}), {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {}})["r"]
        p = {lb.split()[-1]: pr for lb, pr in o["prompts"] if lb.startswith("改寫 ")}
        root = HERE.parents[1]
        for path, section in (("rebuild_info/equivalence/rules.md", "### 手寫組語函式"),
                              ("rebuild_info/src_conventions.md", "## 手寫組語函式的兩份實作"),
                              ("docs/adr/0001-handwritten-asm-functions-as-inline-asm.md", None),
                              ("tests/timing/_index.md", "## 手寫組語函式的規格"),
                              ("tests/func_io/_index.md", "## 規格的寫法"),
                              ("tests/asm_align/_index.md", None)):
            self.assertIn(path, p["u1"])
            text = (root / path).read_text(encoding="utf-8")
            if section:
                self.assertIn(section + "\n", text, path)
                self.assertIn("「%s」" % section.lstrip("# "), p["u1"])
        self.assertIn("工作包「手寫組語的族」一節", p["u1"])
        import plan as P
        self.assertIn("## 手寫組語的族", P.build_package(
            {"n": 1, "unit": "u1", "level": 0, "members": [], "deps": [], "ticket": 63, "compute": False},
            1, {}, [], [], P.Occurrences(), {}, family=({"u1": "f"}, [], set())))
        self.assertIn("回報 process 範圍的問題並附實測結果", p["u1"])
        self.assertNotIn("手寫組語的單位：", p["u2"])

    def test_failed_rewrite_hands_its_reason_on(self):
        o = run_wf(data(2), {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {"fail": ["u1"]}})["r"]
        p = [pr for lb, pr in o["prompts"] if lb.startswith("改寫 ") and lb.endswith(" u1")]
        self.assertEqual(len(p), 2)
        self.assertNotIn("前一位改寫者回報無法完成", p[0])
        self.assertIn("前一位改寫者回報無法完成（failed）", p[1])
        self.assertEqual([f["unit"] for f in o["failed"]], ["u1"])

    def test_partial_hand_overs_scale_with_the_members(self):
        # a single function may be handed over 6 times, a unit of n members n times; one more is given up
        d = data(4)
        d["units"][1]["members"] = [f"fd2_m{i}" for i in range(10)]
        d["units"][3]["members"] = [f"fd2_k{i}" for i in range(10)]
        o = run_wf(d, {"plan": "x", "concurrency": 4, "milestone": 0, "halt": "repeat",
                       "dry": {"partial": {"u1": 6, "u2": 10, "u3": 7, "u4": 11}}})["r"]
        done = {ln.split()[0] for ln in o["units"] if " done " in ln}
        self.assertEqual(done, {"u1", "u2"})
        self.assertEqual(sorted(f["unit"] for f in o["failed"]), ["u3", "u4"])
        n = lambda u: len([lb for lb in o["labels"] if lb.startswith("改寫 ") and lb.endswith(" " + u)])
        self.assertEqual((n("u1"), n("u2"), n("u3"), n("u4")), (7, 11, 7, 11))
        p = [pr for lb, pr in o["prompts"] if lb.startswith("改寫 ") and lb.endswith(" u1")]
        self.assertNotIn("前一位改寫者中途停止", p[0])
        self.assertIn("前一位改寫者中途停止", p[1])
        self.assertIn("workspace/rewrite_run/handoff.md 是前一位改寫者的交接筆記", p[1])

    def test_renamed_member_is_carried_into_later_dispatches(self):
        # u1 asks for a rename of its own member; u2 has that function as a member too
        d = data(3)
        d["units"][1]["members"] = ["fd2_u2", "fd2_u1"]
        o = run_wf(d, {"plan": "x", "concurrency": 1, "milestone": 0,
                       "dry": {"request": ["u1"], "renames": {"u1": ["fd2_u1 fd2_new", "garbage"]}}})["r"]
        self.assertEqual((o["merged"], o["aligned"]), (3, 3))
        of = lambda role, u: [pr for lb, pr in o["prompts"] if lb.startswith(role + " ") and lb.endswith(" " + u)]
        first, second = of("改寫", "u1")
        self.assertIn("成員：`fd2_u1`", first)
        # the rewriter is told that the build's compiler is the original's and where the table of
        # phrasings is
        self.assertIn("original_compiler.md「原版的指令對應的寫法」", first)
        self.assertIn("src_conventions.md「列舉、旗標與常數」", first)
        self.assertIn("不能當成要容忍的差別", first)
        self.assertIn("成員：`fd2_new`", second)
        self.assertIn("成員函式 fd2_u1 已由詞彙補充請求改名為 fd2_new", second)
        self.assertIn("worktree add --unit u1", second)              # the unit keeps its name
        self.assertIn("--unit u1 --members fd2_new", of("Ghidra 對齊", "u1")[0])
        # u2 was being rewritten when the rename came (a paused unit holds no place): what follows has the name
        self.assertIn("--members fd2_u2,fd2_new", of("Ghidra 對齊", "u2")[0])
        self.assertNotIn("改名為", of("改寫", "u3")[0])

    def test_no_clock_or_random(self):
        for p in (HERE / "rewrite.wf.js", HERE / "plan.py"):
            self.assertIsNone(FORBIDDEN.search(p.read_text(encoding="utf-8")), p)

    def test_labels_name_role_and_unit(self):
        # run_report.py finds each agent's unit and role from its label
        import run_report
        o = run_wf(data(4), {"plan": "x", "concurrency": 2, "milestone": 2,
                             "dry": {"request": ["u2"], "ghidra_down": ["u3"]}})["r"]
        got = {}
        for lb in o["labels"]:
            role, unit = run_report.parse_label(lb)
            got.setdefault(role, set()).add(unit)
        self.assertEqual(got["rewrite"], {"u1", "u2", "u3", "u4"})
        self.assertEqual(got["merge"], {"u1", "u2", "u3", "u4"})
        self.assertEqual(got["align"], {"u1", "u2", "u3", "u4"})
        self.assertEqual(got["review"], {"u2"})
        self.assertEqual(got["restart"], {""})
        self.assertEqual(got["milestone"], {""})

    def test_merge_does_not_wait_for_ghidra(self):
        o = run_wf(data(6), {"plan": "x", "concurrency": 4, "milestone": 0, "dry": {"slow_ghidra": ["u1", "u2"]}})["r"]
        self.assertGreater(o["mergeWhileAligning"], 0)
        self.assertEqual((o["maxMerging"], o["maxAligning"]), (1, 1))
        self.assertEqual(o["aligned"], 6)

    def test_merge_and_review_take_turns_on_the_main_checkout(self):
        # u1's long review edits the main checkout while the others are submitted: no merge runs during it,
        # and no review starts during a merge; everything still completes
        for req in (["u1"], ["u1", "u3", "u5"]):
            o = run_wf(data(8), {"plan": "x", "concurrency": 4, "milestone": 0,
                                 "dry": {"request": req, "slow_review": ["u1"]}})["r"]
            self.assertEqual(o["mergeWhileReviewing"], 0, req)
            self.assertEqual((o["aligned"], o["maxMerging"], o["maxAligning"]), (8, 1, 1), req)

    def test_request_pauses_only_the_unit(self):
        out = run_wf(data(6), {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {"request": ["u1"]}})
        o, log = out["r"], out["log"]
        self.assertEqual(o["aligned"], 6)
        self.assertEqual(o["calls"].get("rewrite:u1"), 2)            # dispatched again after the review
        self.assertEqual(o["calls"].get("review:u1"), None)          # one review
        # another unit merged while u1 was paused
        paused = next(i for i, m in enumerate(log) if m.startswith("u1：提出"))
        u1_merged = next(i for i, m in enumerate(log) if m.endswith("merged：u1"))
        self.assertTrue(any(m.endswith("merged：" + u) for m in log[paused:u1_merged] for u in ("u2", "u3", "u4")), log)
        self.assertLessEqual(o["maxRewriting"], 2)

    def test_merge_outcomes_go_back_to_the_rewriter(self):
        o = run_wf(data(5), {"plan": "x", "concurrency": 3, "milestone": 0,
                             "dry": {"conflict": ["u1"], "rerun": ["u2"], "full_path": ["u3"]}})["r"]
        self.assertEqual(o["aligned"], 5)
        for u in ("u1", "u2", "u3"):
            self.assertEqual(o["calls"][f"rewrite:{u}"], 2)
            self.assertEqual(o["calls"][f"merge:{u}"], 2)
        self.assertNotIn("rewrite:u4", o["calls"])

    def test_milestones_stop_the_run(self):
        # dispatching stops when the merged count reaches a multiple; the rewrites in flight drain,
        # nothing is being rewritten while the milestone runs, and the run goes on after it
        o = run_wf(data(8), {"plan": "x", "concurrency": 1, "milestone": 3, "dry": {}})["r"]
        self.assertEqual(o["milestones"], 2)
        self.assertEqual(o["aligned"], 8)
        self.assertEqual(o["rewritingAtMilestone"], 0)
        self.assertGreaterEqual(o["milestoneAt"][0], 3)
        self.assertLess(o["milestoneAt"][0], 6)
        self.assertGreaterEqual(o["milestoneAt"][1], 6)
        o = run_wf(data(8), {"plan": "x", "concurrency": 4, "milestone": 3, "dry": {}})["r"]
        self.assertGreaterEqual(o["milestones"], 1)
        self.assertEqual((o["aligned"], o["rewritingAtMilestone"]), (8, 0))

    def test_resume_skips_finished(self):
        d = data(6, merged=("u1", "u2", "u3"), aligned=("u1", "u2"))
        o = run_wf(d, {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {}})["r"]
        self.assertEqual((o["merged"], o["aligned"]), (6, 6))
        self.assertEqual(o["dispatched"], 3)                           # u4..u6 only
        self.assertIn("u3 done", " ".join(o["units"]))               # u3 went straight to the Ghidra queue
        t = o["times"]
        self.assertNotIn("u1", t)
        self.assertNotIn("rewrite_agent_work", t["u3"])
        self.assertIn("align_agent_work", t["u3"])

    def test_ghidra_restart_waits_for_the_ghidra_queue(self):
        # rewriters report it while slow alignments run, and an aligner reports it itself
        o = run_wf(data(6), {"plan": "x", "concurrency": 4, "milestone": 0,
                             "dry": {"ghidra_down": ["u3", "u4"], "slow_ghidra": ["u1", "u2"], "align_down": ["u5"]}})["r"]
        self.assertEqual(o["aligned"], 6)
        self.assertGreaterEqual(o["restarts"], 2)
        self.assertEqual(o["restartsWhileAligning"], 0)
        self.assertEqual(o["calls"]["align:u5"], 2)

    def test_overturned_meaning_puts_units_back(self):
        # u1 finishes first (concurrency 1); u3's request overturns a meaning u1 was rewritten with
        o = run_wf(data(4), {"plan": "x", "concurrency": 1, "milestone": 0,
                             "dry": {"request": ["u3"], "overturn": {"u3": ["u1", "nope"]}}})["r"]
        self.assertEqual(o["redone"], ["u1"])
        self.assertEqual((o["merged"], o["aligned"]), (4, 4))
        self.assertEqual(o["calls"]["rewrite:u1"], 2)
        self.assertEqual(o["calls"]["merge:u1"], 2)
        self.assertEqual(o["calls"]["align:u1"], 2)
        self.assertLessEqual(o["maxRewriting"], 1)

    def test_failures_and_tickets(self):
        o = run_wf(data(5, tickets={"u2": 63, "u3": 64}), {"plan": "x", "tickets": [36], "milestone": 0,
                                                            "dry": {"fail": ["u4"]}})["r"]
        self.assertEqual(len(o["units"]), 3)                          # u1, u4, u5
        self.assertEqual([f["unit"] for f in o["failed"]], ["u4"])
        self.assertEqual(o["calls"]["rewrite:u4"], 2)
        o = run_wf(data(5), {"plan": "x", "only": ["u2"], "milestone": 0, "dry": {}})["r"]
        self.assertEqual((o["dispatched"], o["aligned"]), (1, 1))
        with self.assertRaises(AssertionError):
            run_wf(data(3), {"plan": "x", "only": ["nope"], "dry": {}})
        o = run_wf(data(5), {"plan": "x", "limit": 2, "milestone": 0, "dry": {}})["r"]
        self.assertEqual(o["dispatched"], 2)

    def test_process_problem_halts_dispatch(self):
        # strict: the first report that may hold for other units stops new units; what is in flight finishes
        out = run_wf(data(8), {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {"process_problem": ["u1"]}})
        o = out["r"]
        self.assertIn("u1", o["stopped"])
        self.assertEqual(o["dispatched"], 2)
        self.assertEqual((o["merged"], o["aligned"]), (2, 2))          # u1 itself and u2 went through
        self.assertEqual(o["failed"], [])
        self.assertEqual([(p["unit"], p["role"], p["scope"]) for p in o["problems"]], [("u1", "rewrite", "process")])
        self.assertEqual(len(o["troubles"]), 1)
        self.assertEqual(sum("not started" in ln for ln in o["units"]), 6)
        # repeat: one report does not stop the run, the second does
        o = run_wf(data(8), {"plan": "x", "concurrency": 2, "milestone": 0, "halt": "repeat",
                             "dry": {"process_problem": ["u1"]}})["r"]
        self.assertIsNone(o["stopped"])
        self.assertEqual(o["aligned"], 8)
        o = run_wf(data(8), {"plan": "x", "concurrency": 1, "milestone": 0, "halt": "repeat",
                             "dry": {"process_problem": ["u1", "u3"]}})["r"]
        self.assertEqual(o["dispatched"], 3)
        with self.assertRaises(AssertionError):
            run_wf(data(2), {"plan": "x", "halt": "never", "dry": {}})

    def test_stale_knowledge_base_statements_are_not_process_problems(self):
        # The knowledge base is checked sentence by sentence in stage 4: every agent is told to report a
        # stale statement of it with scope kb, outside the returned problems, so it never halts the run.
        # A rewriter is also told that the design records follow a changed prototype.
        o = run_wf(data(2), {"plan": "x", "concurrency": 1, "milestone": 0, "dry": {"request": ["u1"]}})["r"]
        roles = {lb.split(" ")[0] for lb, _ in o["prompts"]}
        self.assertLessEqual({"改寫", "合併", "Ghidra", "審核請求"}, roles)
        for lb, pr in o["prompts"]:
            self.assertIn("--scope kb", pr, lb)
            self.assertIn("不放進回傳的 problems", pr, lb)
        for lb, pr in o["prompts"]:
            if lb.startswith("改寫 "):
                self.assertIn("改了成員的參數或回傳型別", pr, lb)

    def test_given_up_unit_halts_and_others_stop_without_failing(self):
        o = run_wf(data(6), {"plan": "x", "concurrency": 1, "milestone": 0, "dry": {"fail": ["u1"]}})["r"]
        self.assertEqual([f["unit"] for f in o["failed"]], ["u1"])
        self.assertEqual(o["dispatched"], 1)
        self.assertIn("u1 被放棄", o["stopped"])
        # a unit the merge queue sends back after the halt is stopped, not failed: the next launch goes on
        o = run_wf(data(4), {"plan": "x", "concurrency": 4, "milestone": 0,
                             "dry": {"fail": ["u1"], "conflict": ["u2", "u3", "u4"]}})["r"]
        self.assertEqual([f["unit"] for f in o["failed"]], ["u1"])
        self.assertTrue(any(ln.endswith(" stopped") for ln in o["units"]), o["units"])

    def test_given_up_alignment_halts_the_ghidra_queue(self):
        # its changes stay in Ghidra unsaved, so no later unit is aligned and no request is reviewed in this
        # run (either would save them into its own commit); repeat mode halts too
        for halt in ("strict", "repeat"):
            o = run_wf(data(6), {"plan": "x", "concurrency": 6, "milestone": 0, "halt": halt,
                                 "dry": {"align_fail": ["u1"], "request": ["u6"], "slow_review": ["u6"]}})["r"]
            self.assertEqual([f["unit"] for f in o["failed"]], ["u1"], halt)
            self.assertIn("u1", o["stopped"])
            aligned_labels = [x for x in o["labels"] if x.startswith("Ghidra 對齊 ")]
            first_fail = aligned_labels.index("Ghidra 對齊 u1")
            self.assertEqual(aligned_labels[first_fail + 1:], [], halt)
            reviews = [x for x in o["labels"] if x.startswith("審核請求 ")]
            self.assertLess(len(reviews), 2)
            if reviews:   # reviewed before u1 failed, never after
                self.assertLess(o["labels"].index(reviews[0]), o["labels"].index("Ghidra 對齊 u1"))
            self.assertEqual(o["aligned"], first_fail)
            self.assertGreater(sum(ln.endswith(" stopped") for ln in o["units"]), 0, o["units"])
            self.assertFalse(any(ln.endswith(("aligning", "queued_ghidra", "paused")) for ln in o["units"]), o["units"])

    def test_revisit_with_nothing_to_change_is_recorded_not_merged(self):
        d = data(4, merged=("u2", "u3", "u4"), aligned=("u2", "u3", "u4"), revisit={"u1": ["3", "5"]})
        o = run_wf(d, {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {"verified": ["u1"]}})["r"]
        self.assertEqual(o["dispatched"], 1)
        self.assertIn("u1 verified dry", o["units"])
        self.assertEqual(o["aligned"], 4)
        lbs = [lb for lb in o["labels"] if lb.endswith(" u1")]
        self.assertEqual([lb.split(" ")[0] for lb in lbs], ["改寫", "重看確認"])
        p = dict(o["prompts"])
        self.assertIn("問題帳本第 3、5 則", p[lbs[0]])
        self.assertIn("problems.py verified --unit u1", p[lbs[1]])
        import run_report
        self.assertEqual(run_report.parse_label(lbs[1]), ("verify", "u1"))
        # a unit that is not being looked at again cannot answer verified: it is dispatched again
        o = run_wf(data(2), {"plan": "x", "concurrency": 2, "milestone": 0, "halt": "repeat",
                             "dry": {"verified": ["u1"]}})["r"]
        self.assertEqual(o["calls"]["rewrite:u1"], 2)
        self.assertEqual(o["aligned"], 2)

    def test_revisit_that_changes_goes_through_both_queues(self):
        d = data(3, merged=("u2", "u3"), aligned=("u2", "u3"), revisit={"u1": ["1"]})
        o = run_wf(d, {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {}})["r"]
        self.assertEqual((o["merged"], o["aligned"], o["dispatched"]), (3, 3, 1))
        self.assertEqual({lb.split(" ")[0] for lb in o["labels"]}, {"改寫", "合併", "Ghidra"})

    def test_overturn_of_a_unit_in_a_queue_puts_it_back_after_the_queue(self):
        # u1 is being aligned (slow) when u2's request overturns it
        o = run_wf(data(3), {"plan": "x", "concurrency": 2, "milestone": 0,
                             "dry": {"request": ["u2"], "overturn": {"u2": ["u1"]}, "slow_ghidra": ["u1"]}})["r"]
        self.assertEqual(o["redone"], ["u1"])
        self.assertEqual(o["calls"]["rewrite:u1"], 2)
        self.assertEqual(o["calls"]["align:u1"], 2)
        self.assertEqual(o["aligned"], 3)

    def test_overturn_before_a_verified_revisit_is_recorded_dispatches_it_again(self):
        # u2 answers "nothing to change" and waits for the merge turn while u1's review, which holds the
        # main checkout, overturns it: recording it would settle the new revisit too
        o = run_wf(data(2, revisit={"u2": ["3"]}), {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {
            "verified": ["u2"], "request": ["u1"], "slow_review": ["u1"], "overturn": {"u1": ["u2"]}}})["r"]
        self.assertEqual(o["redone"], ["u2"])
        self.assertEqual(o["calls"]["rewrite:u2"], 2)
        self.assertFalse([lb for lb in o["labels"] if lb.startswith("重看確認")])
        self.assertEqual((o["merged"], o["aligned"]), (2, 2))

    def test_every_role_that_meets_a_dead_ghidra_is_sent_again_after_the_restart(self):
        # nobody is given up, no request is turned down and no milestone fails for it
        o = run_wf(data(4, revisit={"u4": ["3"]}), {"plan": "x", "concurrency": 2, "milestone": 4, "dry": {
            "request": ["u1"], "review_down": ["u1"], "merge_down": ["u2"], "verified": ["u4"],
            "verify_down": ["u4"], "milestone_down": True, "slow_ghidra": ["u3"]}})["r"]
        self.assertEqual((o["failed"], o["stopped"], o["aligned"]), ([], None, 4))
        for c in ("review:u1", "merge:u2", "verify:u4", "milestone:"):
            self.assertEqual(o["calls"].get(c), 2, c)
        self.assertGreaterEqual(o["restarts"], 1)
        self.assertEqual(o["restartsWhileAligning"], 0)
        p = [pr for lb, pr in o["prompts"] if lb == "審核請求 u1"]
        self.assertNotIn("前一次執行", p[0])
        self.assertIn("前一次執行", p[1])                    # it goes on from what the first one left

    def test_a_ghidra_that_cannot_be_restarted_gives_no_unit_up(self):
        o = run_wf(data(3), {"plan": "x", "concurrency": 3, "milestone": 0, "dry": {
            "request": ["u1"], "review_down": ["u1"], "merge_down": ["u2"], "restart_fail": True}})["r"]
        self.assertEqual(o["failed"], [])
        self.assertIn("Ghidra 重啟失敗", o["stopped"])
        for u in ("u1", "u2"):
            self.assertIn(f"{u} stopped", o["units"])

    def test_reviewer_names_only_header_identifiers_in_the_spellings_it_orders(self):
        # rollcall's check 4 takes only identifiers of the headers in a classify target: a request
        # that orders `sizeof(<local array>)` sends its unit into a roll call that cannot pass
        o = run_wf(data(2), {"plan": "x", "concurrency": 2, "milestone": 0, "dry": {"request": ["u1"]}})["r"]
        p = [pr for lb, pr in o["prompts"] if lb.startswith("審核請求 ")]
        self.assertTrue(p)
        for pr in p:
            self.assertIn("反引號內的識別字只能是 src/ 的 header 中有的名稱", pr)
            self.assertIn("不指定 `sizeof(<區域陣列>)`", pr)

    def test_reviewer_looks_for_every_statement_of_an_overturned_meaning(self):
        # An overturned meaning is also written where nothing calls or uses the name: in the headers and
        # comments of other functions. The reviewer searches for the wording, not only for the uses, and
        # names every unit that owns one, whatever its state.
        o = run_wf(data(2), {"plan": "x", "concurrency": 1, "milestone": 0, "dry": {"request": ["u1"]}})["r"]
        p = [pr for lb, pr in o["prompts"] if lb.startswith("審核請求 ")]
        self.assertTrue(p)
        for pr in p:
            self.assertIn("src/ 全部的標頭與註解", pr)
            self.assertIn("不只呼叫點與使用點", pr)
            # wording differs from record to record: the value's path through the functions is followed
            self.assertIn("產生、傳遞、讀寫這個值的每個函式", pr)
            self.assertIn("rebuild_info/records/classify/<函式>.tsv", pr)
            self.assertIn("不論改寫、合併了沒有", pr)
            self.assertIn("problems.py revisit", pr)

    def test_revisit_prompt_fits_a_unit_that_was_never_merged(self):
        # a ledger problem may name a unit that is still to be rewritten: it is rewritten as usual and may
        # not answer that nothing is to change
        d = data(2, merged=("u2",), aligned=("u2",), revisit={"u1": ["7"]})
        o = run_wf(d, {"plan": "x", "concurrency": 1, "milestone": 0, "dry": {}})["r"]
        p = [pr for lb, pr in o["prompts"] if lb.startswith("改寫 ") and lb.endswith(" u1")]
        self.assertTrue(p)
        self.assertIn("問題帳本第 7 則", p[0])
        self.assertIn("還沒合併過的單位照常改寫", p[0])

    def test_alignment_does_not_change_src(self):
        # the merge queue builds in the main checkout and src/ only changes through it: an alignment that
        # needs src/ changed reports it and fails
        o = run_wf(data(1), {"plan": "x", "concurrency": 1, "milestone": 0, "dry": {}})["r"]
        p = [pr for lb, pr in o["prompts"] if lb.startswith("Ghidra 對齊 ")]
        self.assertTrue(p)
        for pr in p:
            self.assertIn("不改 src/", pr)
            self.assertIn("status=failed", pr)
            # what an approved request leaves to the alignment is done in it (ghidra_sync.request_lines)
            self.assertIn("REQUEST 列出", pr)

    def test_header_change_that_cannot_stand_alone_goes_through_the_unit(self):
        # Removing the prototype of a function src/ still defines fails the mainline build, and a header
        # change that changes code has gates to pass: the reviewer only commits the request record, which
        # authorizes the unit to make the change in its worktree, and the rewriter may then change the header.
        o = run_wf(data(2), {"plan": "x", "concurrency": 1, "milestone": 0, "dry": {"request": ["u1"]}})["r"]
        review = [pr for lb, pr in o["prompts"] if lb.startswith("審核請求 ")]
        rewrite = [pr for lb, pr in o["prompts"] if lb.startswith("改寫 ")]
        self.assertTrue(review and rewrite)
        import ghidra_sync as GS
        for pr in review:
            self.assertIn("「%s」" % GS.ALIGN_STEPS, pr)       # the words apply finds the steps by
            self.assertIn("不能單獨在主線成立", pr)
            self.assertIn("授權提出的單位在自己的 worktree", pr)
        for pr in rewrite:
            self.assertIn("已通過的請求紀錄", pr)
            self.assertIn("明文授權", pr)


if __name__ == "__main__":
    unittest.main()
