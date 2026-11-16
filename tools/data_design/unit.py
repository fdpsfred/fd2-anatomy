"""One unit of the data-object design (stage 2): its roll-call, its Ghidra snapshot and its commit.

    python tools/data_design/unit.py check  --unit U [--stage design|final]
    python tools/data_design/unit.py commit --unit U --n n --total N --summary TEXT
    python tools/data_design/unit.py done

The workflow hands a unit (tools/data_design/plan.py) to a designer, a reviewer and then the single
applier. This tool never writes or changes a record, a header or Ghidra's analysis; it checks and
commits what the judges wrote:

- check: the data roll-call (tools/data_rollcall/) on a copy of rebuild_info/records/ whose data/
  and exceptions/ hold the committed records of HEAD plus this unit's own files (data/U.md and, when
  present, exceptions/data_U.md), so the half-written designs of other units never take part.
  Reported are the failures that name the unit's files. --stage design checks the record without
  its review and without requiring the identifiers of its src/ writings in the headers (applying the
  design adds them), while it is designed and reviewed; --stage final (the default) also requires the
  review, that every required candidate key of the unit (plan's records.tsv) is claimed or released
  in the record, and that no failure remains on the unit's Ghidra rows (plan's ghidra.tsv: the
  labels, unnamed addresses, unsupported references and defects in its ranges).
- commit: the final check; then, under a lock shared by every agent of the workflow, save FD2.LE
  (Ghidra MCP save_program), export the Ghidra snapshot into ghidra_snapshot/
  (tools/ghidra_snapshot/), and commit the unit's record files, src/, tests/, ghidra_snapshot/ and
  tools/src_refine/data/ with the trailer "Data-Object: <unit>".
- done: the units already committed (their trailers in the history of HEAD).

Ghidra with FD2.LE open, Ghidra MCP on 127.0.0.1:8089. Each check collects afresh (about a minute)
into workspace/data_design/<unit>/, emptied first. Exit 1 when the check fails.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("universe", "evidence", "rollcall", "data_evidence", "data_rollcall"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import importlib.util  # noqa: E402
import data_rollcall as dr  # noqa: E402

# tools/classify_run/unit.py (same file name as this one): its commit lock and attribution
_spec = importlib.util.spec_from_file_location("classify_run_unit", REPO / "tools" / "classify_run" / "unit.py")
classify_unit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(classify_unit)

WORK = REPO / "workspace" / "data_design"
PLAN = WORK / "plan"
RECORDS_REL = Path("rebuild_info") / "records"
TRAILER = "Data-Object"
TRAILER_LINE = re.compile(rf"^{TRAILER}: (\S+)\s*$", re.M)
UNIT_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
COMMIT_PATHS = ("src", "tests", "ghidra_snapshot", "tools/src_refine/data")
SNAPSHOT_SCRIPT = REPO / "tools" / "ghidra_snapshot" / "ExportGhidraSnapshot.java"
ATTRIBUTION = classify_unit.ATTRIBUTION


def unit_files(records: Path, unit: str) -> list[Path]:
    return [records / "data" / f"{unit}.md", records / "exceptions" / f"data_{unit}.md"]


def git(*args: str, check: bool = True, repo: Path = REPO) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          check=check)


def records_copy(unit: str, d: Path, repo: Path = REPO) -> Path:
    """rebuild_info/records/ as committed in HEAD, plus this unit's working files."""
    copy = d / "records"
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(repo / RECORDS_REL, copy)
    for sub in ("data", "exceptions"):
        for p in (copy / sub).glob("*.md"):
            if p.name != "_index.md":
                p.unlink()
        listed = git("ls-tree", "--name-only", "HEAD", f"{RECORDS_REL.as_posix()}/{sub}/", repo=repo).stdout.split()
        for rel in listed:
            name = rel.rsplit("/", 1)[-1]
            if name.endswith(".md") and name != "_index.md":
                blob = git("show", f"HEAD:{rel}", repo=repo).stdout
                (copy / sub / name).write_text(blob, encoding="utf-8", newline="\n")
    for src in unit_files(repo / RECORDS_REL, unit):
        if src.is_file():
            shutil.copyfile(src, copy / src.parent.name / src.name)
    return copy


def mentions(x: str, unit: str) -> bool:
    return f"data/{unit}.md" in x or f"exceptions/data_{unit}.md" in x


def ghidra_fail(x: str, rows: list[dict]) -> bool:
    for r in rows:
        if r["kind"] == "defect":
            if f"defect {r['label']}:" in x or f"defect {r['label']} " in x:
                return True
        elif r["kind"] == "label":
            if f"label {r['label']} at {r['addr']} " in x:
                return True
        elif r["kind"] == "dat":
            if x.startswith(f"4. {r['label']}:"):
                return True
        elif r["kind"] == "ref":
            if x.startswith(f"5. reference {r['label'][4:]} -> {r['addr']} "):
                return True
    return False


def cmd_check(unit: str, stage: str, plan: Path, work: Path = WORK, repo: Path = REPO,
              f: "dr.Facts | None" = None) -> tuple[int, dict]:
    """f: facts already collected (tests); None collects afresh into <work>/<unit>/facts."""
    if not UNIT_NAME.match(unit):
        raise SystemExit(f"malformed unit name {unit!r}")
    pdir = plan / "units" / unit
    if not (pdir / "records.tsv").is_file():
        raise SystemExit(f"{pdir} has no records.tsv: run tools/data_design/plan.py with this unit")
    d = work / unit
    shutil.rmtree(d, ignore_errors=True)
    rec = records_copy(unit, d, repo)
    if not (rec / "data" / f"{unit}.md").is_file():
        print(f"FAIL no record data/{unit}.md")
        return 1, {}
    if f is None:
        f = dr.load(d / "facts", dr.collect_fresh(d / "facts"))
    res = dr.data_rollcall(f, rec, reviewed=(stage == "final"))
    (d / "rollcall").mkdir(parents=True, exist_ok=True)
    (d / "rollcall" / "report.txt").write_text("\n".join(res.lines) + "\n", encoding="utf-8", newline="\n")
    (d / "rollcall" / "failures.txt").write_text("".join(x + "\n" for x in res.fails), encoding="utf-8",
                                                 newline="\n")
    fails = [x for x in res.fails if mentions(x, unit)]
    if stage == "design":
        # the src/ writings of a design name what applying it adds to the headers
        fails = [x for x in fails if "not in the headers of src/" not in x]
    mine = {k: c for k, c in res.claims.items() if c.file == f"data/{unit}.md"}
    listed = set()
    for c in dr.read_claims(rec, []):
        if c.file == f"data/{unit}.md":
            listed.add(c.key)
    cand = dr.rollcall.universe.read_tsv(pdir / "records.tsv")
    ghidra = dr.rollcall.universe.read_tsv(pdir / "ghidra.tsv")
    if stage == "final":
        for r in cand:
            if r["required"] == "yes" and r["key"] not in listed:
                fails.append(f"candidate {r['key']} ({r['class']}, {r['func']}) is neither claimed nor released")
        fails.extend(f"ghidra row still failing: {x}" for x in res.fails if ghidra_fail(x, ghidra))
    left = sum(1 for x in res.fails if ghidra_fail(x, ghidra))
    stats = {"claimed": len(mine), "listed": len(listed), "candidates": len(cand),
             "required": sum(1 for r in cand if r["required"] == "yes"), "ghidra_rows": len(ghidra),
             "ghidra_failing": left}
    for x in fails:
        print(f"FAIL {x}")
    print(f"unit {unit} ({stage}): claimed {stats['claimed']}, listed {stats['listed']} of {stats['candidates']} "
          f"candidates (required {stats['required']}); Ghidra rows {stats['ghidra_rows']}, still failing {left}; "
          f"failures {len(fails)} (data roll-call report {d / 'rollcall' / 'report.txt'})")
    return (1 if fails else 0), stats


def post(path: str, body: dict, timeout: int = 1800) -> dict:
    u = dr.rollcall.universe
    query = urllib.parse.urlencode({"program": u.PROGRAM})
    req = urllib.request.Request(f"{u.GHIDRA}/{path}?{query}", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def save_and_export(repo: Path = REPO) -> None:
    r = post("save_program", {})
    if not r.get("success"):
        raise SystemExit(f"save_program failed: {r}")
    r = post("run_ghidra_script", {"script_name": SNAPSHOT_SCRIPT.as_posix(),
                                   "args": (repo / "ghidra_snapshot").as_posix()})
    console = r.get("console_output", r.get("error", "")).replace("\r", "")
    if not r.get("success") or "SCRIPT COMPLETED SUCCESSFULLY" not in console:
        raise SystemExit(f"snapshot export failed: {console[-1500:]}")


def committed_units(repo: Path = REPO) -> list[str]:
    if git("rev-parse", "--verify", "-q", "HEAD", check=False, repo=repo).returncode:
        return []
    log = git("log", "--format=%B%x00", "HEAD", repo=repo).stdout
    seen, out = set(), []
    for body in log.split("\x00"):
        for u in TRAILER_LINE.findall(body):
            if u not in seen:
                seen.add(u)
                out.append(u)
    return out


def cmd_commit(unit: str, n: int, total: int, summary: str, plan: Path, work: Path = WORK,
               repo: Path = REPO, export: bool = True, f: "dr.Facts | None" = None) -> int:
    """export: save FD2.LE and export the snapshot (False in tests); f: as for cmd_check."""
    if not summary.strip() or "\n" in summary:
        raise SystemExit("--summary must be one non-empty line")
    if not (1 <= n <= total):
        raise SystemExit(f"--n {n} outside 1..{total}")
    rc, st = cmd_check(unit, "final", plan, work, repo, f)
    if rc:
        print("not committed: the check failed")
        return 1
    with classify_unit.commit_lock(work / "commit.lock"):
        if unit in committed_units(repo):
            print(f"{unit} is already committed")
            return 1
        if export:
            save_and_export(repo)
        paths = [p.relative_to(repo).as_posix() for p in unit_files(repo / RECORDS_REL, unit) if p.is_file()]
        paths += [p for p in COMMIT_PATHS if (repo / p).exists()]
        git("add", "-A", "--", *paths, repo=repo)
        msg = (f"rebuild_info/records: 第 2 階段資料物件設計 {n}/{total}——{unit}（認領 {st['claimed']} 筆紀錄、"
               f"Ghidra 項目 {st['ghidra_rows']} 個）：{summary.strip()}\n\n{TRAILER}: {unit}\n{ATTRIBUTION}\n")
        r = subprocess.run(["git", "-C", str(repo), "commit", "-q", "-F", "-", "--", *paths], input=msg,
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            print(r.stdout + r.stderr)
            return 1
        head = git("rev-parse", "--short", "HEAD", repo=repo).stdout.strip()
        changed = git("show", "--name-only", "--format=", "HEAD", repo=repo).stdout.split()
        left = git("status", "--porcelain", "--", *paths, repo=repo).stdout.strip()
    if left:
        print(f"committed {head} but these paths still differ from HEAD:\n{left}")
        return 1
    print(f"committed {head}: {unit} {n}/{total}, {len(changed)} changed files")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("check", "commit", "done"))
    ap.add_argument("--unit")
    ap.add_argument("--stage", choices=("design", "final"), default="final")
    ap.add_argument("--n", type=int)
    ap.add_argument("--total", type=int)
    ap.add_argument("--summary", default="")
    ap.add_argument("--plan", type=Path, default=PLAN, help="plan.py's output directory")
    a = ap.parse_args(argv)
    if a.cmd == "done":
        for u in committed_units():
            print(u)
        return 0
    if not a.unit:
        ap.error(f"{a.cmd} needs --unit")
    if a.cmd == "check":
        return cmd_check(a.unit, a.stage, a.plan.resolve())[0]
    if a.n is None or a.total is None:
        ap.error("commit needs --n and --total")
    return cmd_commit(a.unit, a.n, a.total, a.summary, a.plan.resolve())


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
