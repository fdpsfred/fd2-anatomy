"""Tests of tools/rewrite_run/plan.py against the running Ghidra (FD2.LE) and the real records.

    python tools/rewrite_run/test_plan.py

One real plan into workspace/rewrite_run/test/plan/ (about 8 minutes: the roll-call, the worklist
and tools/proper_noun_occurrences/), then:
- the units and their members are the stage-1 units as committed: for every unit, the functions
  whose classify/ or functions/ files its first Classify-Unit commit added;
- every unit's ticket from an independent reading of rebuild_info/records/functions/ (line by line,
  not the plan's regular expression); the three tickets' units are disjoint and cover every unit;
- every follow-up of ticket 36 and every reminder is in the package of the unit the closed facts
  name (and only such packages); unassigned.tsv is empty; a reminder of a function that is no
  member, and a follow-up naming no member of a unit not in the plan, are listed as unassigned;
- units.wf.js is one meta line and one return line whose units are the plan's.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan as P  # noqa: E402

REPO = P.REPO
TEST = P.WORKSPACE / "rewrite_run" / "test" / "plan"


def stage1_history() -> dict[str, set[str]]:
    """unit -> members, from the first commit of each Classify-Unit trailer: tools/classify_run/
    unit.py commits exactly the members' two record files (added, or modified where a record already
    existed, such as the format example)."""
    log = subprocess.run(["git", "-C", str(REPO), "log", "--reverse",
                          "--format=@@%H%x09%(trailers:key=Classify-Unit,valueonly,separator=)%x09%s", "--name-status"],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    units: dict[str, set[str]] = {}
    count: dict[str, int] = {}
    cur = None
    for ln in log.split("\n"):
        m = re.match(r"^@@([0-9a-f]{40})\t([^\t]*)\t(.*)$", ln)
        if m:
            u = m.group(2).strip()
            cur = u if u and u not in units else None
            if cur:
                units[cur] = set()
                k = re.search(r"——\S+（(\d+) 個函式", m.group(3))
                count[cur] = int(k.group(1))
            continue
        m = re.match(r"^[AM]\trebuild_info/records/(classify|functions)/([^/]+)\.(tsv|md)$", ln)
        if cur and m:
            units[cur].add(m.group(2))
    for u, ms in units.items():
        if not ms:
            # a commit without files marks a unit whose records an earlier ticket committed; the
            # message counts its functions: one function is the unit itself
            assert count[u] == 1, (u, count[u])
            ms.add(u)
        assert len(ms) == count[u], (u, sorted(ms), count[u])
    return units


def kinds_by_lines(func: str) -> dict[str, bool]:
    sec, out = None, {}
    for ln in (REPO / "rebuild_info/records/functions" / f"{func}.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            sec = ln[3:].strip()
        elif sec in ("手寫組語函式", "時序敏感", "計算類函式") and sec not in out and ln.startswith("- "):
            out[sec] = ln[2:].startswith("是")
    return {"asm": out["手寫組語函式"], "timing": out["時序敏感"], "compute": out["計算類函式"]}


class Plan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = P.plan(TEST)

    def test_units_are_stage1(self):
        hist = stage1_history()
        got = {u["unit"]: set(u["members"]) for u in self.d["units"]}
        self.assertEqual(set(got), set(hist))
        self.assertEqual(got, hist)
        self.assertEqual([u["n"] for u in self.d["units"]], list(range(1, len(got) + 1)))

    def test_tickets(self):
        seen = set()
        for u in self.d["units"]:
            ks = [kinds_by_lines(m) for m in u["members"]]
            want = 63 if any(k["asm"] for k in ks) else 64 if any(k["timing"] for k in ks) else 36
            self.assertEqual(u["ticket"], want, u["unit"])
            self.assertEqual(u["compute"], any(k["compute"] for k in ks), u["unit"])
            seen.add(u["unit"])
        by = {t: {u["unit"] for u in self.d["units"] if u["ticket"] == t} for t in (36, 63, 64)}
        self.assertEqual(by[36] | by[63] | by[64], seen)
        self.assertFalse(by[36] & by[63] or by[36] & by[64] or by[63] & by[64])
        funcs = [m for u in self.d["units"] for m in u["members"]]
        self.assertEqual(len(funcs), len(set(funcs)))
        # every function with a function-level judgement is a member of exactly one unit
        judged = {p.stem for p in (REPO / "rebuild_info/records/functions").glob("*.md") if p.name != "_index.md"}
        self.assertEqual(set(funcs), judged)

    def test_packages(self):
        pk = TEST / "packages"
        texts = {p.stem: p.read_text(encoding="utf-8") for p in pk.glob("*.md")}
        self.assertEqual(set(texts), {u["unit"] for u in self.d["units"]})
        unit_of = {m: u["unit"] for u in self.d["units"] for m in u["members"]}
        with P.FOLLOWUPS.open(encoding="utf-8", newline="") as f:
            rows = [r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE) if "36" in r["tickets"].split(",")]
        self.assertTrue(rows)
        self.assertEqual(sorted(int(r["n"]) for r in rows), sorted(int(r["n"]) for r in P.followups_36()))
        for r in rows:
            want = {unit_of[f] for f in re.findall(r"\bfd2_\w+", r["text"]) if f in unit_of}
            if r["unit"] in texts:
                want.add(r["unit"])
            self.assertTrue(want, r["n"])
            have = {u for u, t in texts.items() if re.search(rf"^- 第 {r['n']} 則（", t, re.M)}
            self.assertEqual(have, want, r["n"])
        rems = P.reminders()
        for r in rems:
            have = {u for u, t in texts.items() if re.search(rf"^- 第 {r['n']} 列 ", t, re.M)}
            self.assertEqual(have, {unit_of[r["func"]]}, r["n"])
        self.assertEqual((TEST / "unassigned.tsv").read_text(encoding="utf-8"), "source\tn\twhy\n")
        # members without a src/ definition (an independent regex over src/) are named in their package
        defined = set()
        for p in (REPO / "src").rglob("*.c"):
            # a definition starts at column 0 with its type words (an /* enum X */ comment may sit
            # among them), the name, a parameter list and "{"
            defined |= set(re.findall(r"^(?:(?:[A-Za-z_]\w*|/\*[^*]*\*/)[ \t*]+)+(fd2_\w+|main)\s*\([^;{]*?\)\s*\{",
                                      p.read_text(encoding="utf-8", errors="replace"), re.M))
        for u in self.d["units"]:
            line = next((ln for ln in texts[u["unit"]].split("\n") if ln.startswith("src/ 沒有定義的成員")), "")
            named = set(re.findall(r"`(\w+)`", line))
            self.assertEqual(named, {m for m in u["members"] if m not in defined}, u["unit"])

    def test_unassigned_listed(self):
        rems = P.reminders() + [{"n": "999", "func": "fd2_not_a_member", "addr": "00010000", "section": "1", "text": "x"}]
        fups = [{"n": "998", "unit": "fd2_no_unit", "tickets": "36", "text": "no function named"}]
        orig_r, orig_f = P.reminders, P.followups_36
        P.reminders, P.followups_36 = (lambda: rems), (lambda: fups)
        try:
            stage1 = {"units": [{k: u[k] for k in ("n", "unit", "level", "members", "deps")} for u in self.d["units"]]}
            d = P.plan(TEST.parent / "plan_unassigned", occ=P.Occurrences(), stage1=stage1)
        finally:
            P.reminders, P.followups_36 = orig_r, orig_f
        self.assertEqual(sorted((s, n) for s, n, _ in d["unassigned"]), [("followup", "998"), ("reminder", "999")])

    def test_workflow_data(self):
        lines = (TEST / "units.wf.js").read_text(encoding="utf-8").split("\n")
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("export const meta = {"))
        self.assertEqual(lines[2], "")
        data = json.loads(lines[1][len("return "):])
        self.assertEqual(data["total"], len(self.d["units"]))
        self.assertEqual(data["units"], self.d["units"])
        self.assertEqual(data["packages"], "workspace/rewrite_run/test/plan/packages")

    def test_out_inside_workspace(self):
        with self.assertRaises(SystemExit):
            P.plan(REPO / "ghidra_snapshot")


if __name__ == "__main__":
    unittest.main()
