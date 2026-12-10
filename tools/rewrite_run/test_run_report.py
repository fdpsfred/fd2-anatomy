"""Tests of tools/rewrite_run/run_report.py on transcripts written in the Workflow runtime's format
(journal.jsonl started/result lines; agent-<id>.jsonl lines with UTC timestamps, one API answer repeated
over several assistant lines). No agent, Ghidra or DOSBox-X.

    python tools/rewrite_run/test_run_report.py
"""
from __future__ import annotations

import json
import shutil
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402
import merge_queue as Q  # noqa: E402
import run_report as R  # noqa: E402

TEST = C.WORKSPACE / "rewrite_run" / "test" / "run_report"
T0 = datetime(2026, 12, 2, 1, 0, 0, tzinfo=timezone.utc)


def z(s: float) -> str:
    return (T0 + timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def local(s: float) -> str:
    """The tools' logs: local time to the second, no zone."""
    return (T0 + timedelta(seconds=s)).astimezone().strftime("%Y-%m-%dT%H:%M:%S")


class Run:
    """A transcript dir being written."""

    def __init__(self, d: Path):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        self.d, self.journal, self.n = d, [{"type": "launched"}], 0

    def agent(self, label: str, start: float, end: float, result, tokens=(1, 100, 1000, 10), journal=True):
        self.n += 1
        aid = f"a{self.n:016x}"
        i, cw, cr, out = tokens
        usage = {"input_tokens": i, "cache_creation_input_tokens": cw, "cache_read_input_tokens": cr,
                 "output_tokens": out, "service_tier": "standard"}
        lines = [
            {"type": "user", "timestamp": z(start), "message": {"role": "user", "content": "x"}},
            {"type": "data-flow-records", "records": []},
            {"type": "api-request", "timestamp": z(start + 1)},
            # one answer, repeated over two lines (the second carries the final usage)
            {"type": "assistant", "timestamp": z(start + 2),
             "message": {"id": f"msg_{aid}_1", "role": "assistant", "usage": {**usage, "output_tokens": 1}}},
            {"type": "assistant", "timestamp": z(start + 2),
             "message": {"id": f"msg_{aid}_1", "role": "assistant", "usage": usage}},
            {"type": "assistant", "timestamp": z(end),
             "message": {"id": f"msg_{aid}_2", "role": "assistant", "usage": usage}},
        ]
        (self.d / f"agent-{aid}.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
        if journal:
            self.journal.append({"type": "started", "key": "v2:" + aid, "agentId": aid, "label": label, "phase": "P"})
            self.journal.append({"type": "result", "key": "v2:" + aid, "agentId": aid, "result": result})
        return aid

    def close(self):
        (self.d / "journal.jsonl").write_text("\n".join(json.dumps(x) for x in self.journal) + "\n", encoding="utf-8")


def res(status: str) -> dict:
    return {"status": status, "commit": "c", "message": "m", "request": "", "work_seconds": 1, "wait_seconds": 0,
            "redo": []}


class Labels(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(R.parse_label("改寫 3/517 fd2_blit_rectangle"), ("rewrite", "fd2_blit_rectangle"))
        self.assertEqual(R.parse_label("合併 fd2_x"), ("merge", "fd2_x"))
        self.assertEqual(R.parse_label("Ghidra 對齊 fd2_x"), ("align", "fd2_x"))
        self.assertEqual(R.parse_label("審核請求 fd2_x"), ("review", "fd2_x"))
        self.assertEqual(R.parse_label("里程碑 100"), ("milestone", ""))
        self.assertEqual(R.parse_label("Ghidra 檢查／重啟"), ("restart", ""))
        for bad in ("探查 u1", "改寫", "合併", "改寫者 fd2_x", ""):
            with self.assertRaises(ValueError, msg=bad):
                R.parse_label(bad)


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = Run(TEST / "run")
        # u1: straight through; its rewriter waits 20 s for a DOSBox-X slot in its worktree, the merge
        # agent 10 s for one in the main checkout and 5 s for a lock
        r.agent("改寫 1/2 u1", 0, 100, res("submitted"))
        r.agent("合併 u1", 130, 160, res("merged"))
        r.agent("Ghidra 對齊 u1", 200, 260, res("done"), tokens=(2, 0, 0, 3))
        # u2: a request, a review, a conflict, then through; its result comes as a JSON string once
        r.agent("改寫 2/2 u2", 0, 50, res("request"))
        r.agent("審核請求 u2", 70, 90, res("approved"))
        r.agent("改寫 2/2 u2", 100, 200, json.dumps(res("submitted")))
        r.agent("合併 u2", 210, 220, res("conflict"))
        r.agent("改寫 2/2 u2", 230, 260, res("submitted"))
        r.agent("合併 u2", 270, 280, res("merged"))
        r.agent("Ghidra 對齊 u2", 290, 300, res("done"))
        r.agent("Ghidra 檢查／重啟", 120, 125, res("recovered"))
        r.agent("anything", 10, 20, "x", tokens=(5, 0, 0, 5), journal=False)   # e.g. an agent's own subagent
        r.close()
        wt = Q.wt_root()
        cls.waits = [
            {"acquired": local(50), "worktree": str(wt / "u1"), "tool": "build_fd2", "wait_s": "20.0"},
            {"acquired": local(140), "worktree": str(C.REPO), "tool": "build_fd2", "wait_s": "10.0"},
            {"acquired": local(40), "worktree": str(wt / "u9"), "tool": "build_fd2", "wait_s": "7.0"},   # no agent
            {"acquired": local(30), "worktree": r"C:\elsewhere", "tool": "x", "wait_s": "9.0"},          # not ours
            {"acquired": local(-3600), "worktree": str(wt / "u1"), "tool": "x", "wait_s": "50.0"},       # before
        ]
        cls.times = [
            {"time": local(150), "unit": "u1", "step": "merge-lock", "kind": "wait", "seconds": "5.0", "detail": ""},
            {"time": local(158), "unit": "u1", "step": "merge-build", "kind": "work", "seconds": "20.0", "detail": ""},
            {"time": local(-7200), "unit": "u1", "step": "merge-build", "kind": "work", "seconds": "99.0", "detail": ""},
        ]
        cls.agents, cls.others = R.read_run(r.d)
        cls.ag, cls.units, cls.steps = R.report(cls.agents, cls.times, cls.waits)
        cls.u = {x["unit"]: x for x in cls.units}

    def test_agents_and_tokens(self):
        self.assertEqual(len(self.agents), 11)
        a = next(x for x in self.ag if x["label"] == "改寫 1/2 u1")
        # the repeated answer counts once, with its last usage
        self.assertEqual((a["calls"], a["input"], a["cache_write"], a["cache_read"], a["output"]), (2, 2, 200, 2000, 20))
        self.assertEqual(a["tokens"], 2222)
        self.assertEqual(a["seconds"], 100.0)
        self.assertEqual([x["status"] for x in self.ag if x["unit"] == "u2"],
                         ["request", "approved", "submitted", "conflict", "submitted", "merged", "done"])
        self.assertEqual(len(self.others), 1)
        self.assertIn("20 tokens", self.others[0])       # two answers of 10

    def test_work_excludes_slot_and_lock_waits(self):
        a = {x["label"]: x for x in self.ag if x["unit"] == "u1"}
        self.assertEqual((a["改寫 1/2 u1"]["dosbox_wait"], a["改寫 1/2 u1"]["work"]), (20.0, 80.0))
        self.assertEqual((a["合併 u1"]["dosbox_wait"], a["合併 u1"]["lock_wait"], a["合併 u1"]["work"]), (10.0, 5.0, 15.0))
        self.assertEqual(a["Ghidra 對齊 u1"]["work"], 60.0)

    def test_parallel_jobs_of_one_checkout_do_not_wait_for_each_other(self):
        wt = R.Q.wt_root()
        at = lambda s: local(s)
        row = lambda s, u, wait, slot: {"acquired": at(s), "worktree": str(wt / u), "tool": "wgd",
                                        "wait_s": str(float(wait)), "slot": str(slot)}
        # two slots. ua takes both at 0 and its third job waits behind its own two until 100 (own work);
        # ub waits 0-100 holding nothing, takes slot 1 at 100 and its second job waits 100-200 behind its
        # own first (own work) while ua's job on slot 0 runs to 200; then ua's last job waited 150-200
        # holding slot 0 (own work)
        waits = [row(0, "ua", 0, 0), row(0, "ua", 0, 1), row(100, "ua", 100, 0), row(100, "ub", 100, 1),
                 row(200, "ub", 100, 1), row(200, "ua", 50, 0)]
        got = R.slot_waits(waits)
        base = R.ts(at(0)).timestamp()
        rel = {u: [(round(a - base), round(b - base)) for a, b in v] for u, v in got.items()}
        self.assertEqual(rel, {"ua": [], "ub": [(0, 100)]})
        # overlapping waits of one checkout that holds nothing count once
        waits = [row(0, "uc", 0, 0), row(0, "uc", 0, 1), row(60, "ud", 60, 0), row(80, "ud", 80, 1)]
        got = R.slot_waits(waits)
        self.assertEqual([(round(a - base), round(b - base)) for a, b in got["ud"]], [(0, 60)])
        self.assertEqual(R.minus([(0, 10), (5, 20), (30, 40)], [(8, 12), (35, 50), (-5, 1)]), [(1, 8), (12, 20), (30, 35)])
        self.assertEqual(R.length(R.clip([(0, 10), (20, 30)], 5, 25)), 10)

    def test_ghidra_slot_waits(self):
        wt = R.Q.wt_root()
        g = lambda s, where, tool, wait, held: {"acquired": local(s), "worktree": str(where), "tool": tool,
                                                "wait_s": str(float(wait)), "held_s": str(float(held)),
                                                "slot": "ghidra", "pid": "1"}
        ghidra = [
            g(40, wt / "u1", "rollcall", 15, 5),          # u1's rewriter waited 25-40; 30-40 is also its DOSBox-X wait
            g(60, wt / "u1", "emu", 0, 30),               # holds 60-90 ...
            g(90, wt / "u1", "asm_align", 20, 2),         # ... so this wait behind its own script is its work
            g(150, C.REPO, "code_compare", 4, 1),         # the main checkout, a merge's script: the merge agent
            g(240, C.REPO, "ghidra_align", 12, 3),        # the main checkout, the Ghidra queue: the align agent
            g(295, C.REPO, "english_check", 2, 1),        # u2's align agent
            g(20, wt / "u9", "emu", 9, 1),                # no agent
            g(30, r"C:\elsewhere", "x", 9, 1),            # not ours
        ]
        spans = R.ghidra_waits(ghidra)
        base = R.ts(local(0)).timestamp()
        rel = {k: [(round(a - base), round(b - base)) for a, b in v] for k, v in spans.items()}
        self.assertEqual(rel[("u1", False)], [(25, 40)])
        self.assertEqual(rel[("", True)], [(146, 150)])
        self.assertEqual(rel[("", False)], [(228, 240), (293, 295)])
        ag, units, _ = R.report(R.read_run(TEST / "run")[0], self.times, self.waits, ghidra)
        a = {x["label"]: x for x in ag}
        self.assertEqual((a["改寫 1/2 u1"]["dosbox_wait"], a["改寫 1/2 u1"]["ghidra_wait"], a["改寫 1/2 u1"]["work"]),
                         (20.0, 5.0, 75.0))
        self.assertEqual((a["合併 u1"]["ghidra_wait"], a["合併 u1"]["work"]), (4.0, 11.0))
        self.assertEqual((a["Ghidra 對齊 u1"]["ghidra_wait"], a["Ghidra 對齊 u1"]["work"]), (12.0, 48.0))
        self.assertEqual(a["Ghidra 對齊 u2"]["ghidra_wait"], 2.0)
        self.assertEqual(a["合併 u2"]["ghidra_wait"], 0.0)
        u = {x["unit"]: x for x in units}
        self.assertEqual((u["u1"]["wait_ghidra"], u["u2"]["wait_ghidra"]), (21.0, 2.0))
        self.assertEqual(u["u1"]["wait"], 126.0)
        # without the rows nothing is counted
        self.assertEqual(self.u["u1"]["wait_ghidra"], 0.0)

    def test_waits_between_agents(self):
        u1, u2 = self.u["u1"], self.u["u2"]
        self.assertEqual((u1["wait_merge_queue"], u1["wait_ghidra_queue"]), (30.0, 40.0))
        self.assertEqual((u1["wait_dosbox"], u1["wait_lock"]), (30.0, 5.0))   # its worktree's and the merge's
        self.assertEqual(u1["wait"], 105.0)
        self.assertEqual(u1["work"], 155.0)
        self.assertFalse(u1["slow"])
        self.assertEqual(u2["wait_review_queue"], 20.0)
        self.assertEqual(u2["wait_resume"], 20.0)          # after the review, after the conflict
        self.assertEqual(u2["wait_merge_queue"], 20.0)
        self.assertEqual(u2["wait_ghidra_queue"], 10.0)
        self.assertEqual(u2["agents"], 7)
        self.assertEqual(u2["tokens"], 7 * 2222)
        self.assertEqual(u2["tokens_review"], 2222)
        self.assertEqual(u2["work_rewrite"], 180.0)
        self.assertEqual(set(self.u), {"u1", "u2"})        # the restart agent belongs to no unit

    def test_slow(self):
        r = Run(TEST / "slow")
        r.agent("改寫 1/1 u1", 0, 10, res("submitted"))
        r.agent("合併 u1", 100, 110, res("merged"))
        r.close()
        _, units, _ = R.report(R.read_run(r.d)[0], [], [])
        self.assertEqual((units[0]["work"], units[0]["wait"], units[0]["slow"]), (20.0, 90.0, True))

    def test_steps_in_the_run_only(self):
        self.assertEqual(self.steps, [
            {"unit": "u1", "step": "merge-build", "kind": "work", "count": 1, "seconds": 20.0},
            {"unit": "u1", "step": "merge-lock", "kind": "wait", "count": 1, "seconds": 5.0}])

    def test_cli_writes_three_tables(self):
        import csv
        import subprocess
        out = TEST / "out"
        shutil.rmtree(out, ignore_errors=True)
        wf, tf, gf = TEST / "waits.tsv", TEST / "times.tsv", TEST / "ghidra_waits.tsv"
        gf.write_text("acquired\tworktree\ttool\twait_s\theld_s\tslot\tpid\n", encoding="utf-8")
        with wf.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, ["acquired", "worktree", "tool", "wait_s"], delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(self.waits)
        tf.write_text("\t".join(C.TIME_COLS) + "\n" + "".join(
            "\t".join(r[c] for c in C.TIME_COLS) + "\n" for r in self.times), encoding="utf-8")
        p = subprocess.run([sys.executable, str(HERE / "run_report.py"), str(TEST / "run"), "--out", str(out),
                            "--waits", str(wf), "--times", str(tf), "--ghidra-waits", str(gf)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("run: 11 agents", p.stdout)
        self.assertIn("not attributed", p.stdout)
        with (out / "units.tsv").open(encoding="utf-8") as f:
            rows = {r["unit"]: r for r in csv.DictReader(f, delimiter="\t")}
        self.assertEqual((rows["u1"]["work"], rows["u1"]["wait"], rows["u1"]["wait_merge_queue"]), ("155.0", "105.0", "30.0"))
        self.assertEqual(rows["u2"]["wait_review_queue"], "20.0")
        self.assertEqual(rows["u1"]["wait_review_queue"], "0")
        self.assertEqual(len((out / "agents.tsv").read_text(encoding="utf-8").splitlines()), 12)

    def test_bad_journal(self):
        r = Run(TEST / "bad")
        r.agent("探查 u1", 0, 1, "ok")
        r.close()
        with self.assertRaises(ValueError):
            R.read_run(r.d)


if __name__ == "__main__":
    unittest.main()
