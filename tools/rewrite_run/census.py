"""Census of the stage-3 units before the run: what every unit will meet, without dispatching an agent.

    python tools/rewrite_run/census.py [--plan FILE] [--only U1,U2] [--skip-ghidra] [--out DIR]

For every unit of the plan (tools/rewrite_run/plan.py) that is not aligned yet:

1. Ghidra (needs Ghidra with FD2.LE): `ghidra_sync.py apply --dry` on the unit's members, the same call
   the Ghidra queue makes, rolled back. Its LEFT lines (members the script cannot express), PROBLEM lines
   (the trial refused), the kinds left per owner and the exit code are recorded.
2. Coverage (committed lists only): per member, the number of block-coverage cases (tests/wgd/blocks/)
   and golden scenarios (tests/play/functions/) that entered it.

Writes <out>/units.tsv (one row per unit), <out>/members.tsv (one row per member), <out>/detail/<unit>.txt
(the full output of step 1) and <out>/summary.txt; <out> (default workspace/rewrite_run/census/) is
emptied first. The step times of the dry runs go to <out>/times.tsv, not to the run's own record.
It reports facts only: which unit is a problem and what to do about it is decided by whoever reads it.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402

PLAN = C.WORKSPACE / "rewrite_run" / "plan" / "units.wf.js"
OUT = C.WORKSPACE / "rewrite_run" / "census"
BLOCKS = REPO / "tests" / "wgd" / "blocks"
GOLDEN = REPO / "tests" / "play" / "functions"
LEFT_LINE = re.compile(r"^LEFT (\w+): (.*)$")
KIND_LINE = re.compile(r"^left ([\w-]+) \((script|rewriter)\): (\d+)$")
UNIT_COLS = ["n", "unit", "ticket", "level", "members", "rc", "left", "problems", "script_kinds",
             "rewriter_kinds", "no_case", "no_golden"]
MEMBER_COLS = ["unit", "member", "left", "cases", "golden"]


def read_plan(path: Path) -> dict:
    """The data of units.wf.js: the JSON after its `return `."""
    text = path.read_text(encoding="utf-8")
    return json.loads(text[text.index("\nreturn ") + len("\nreturn "):])


def left_reason(text: str) -> str:
    """The reason of a LEFT line without what differs from member to member (paths, counts, lists)."""
    text = re.sub(r"\(.*\)", "", text)
    text = re.sub(r"^\d+ ", "N ", text)
    return text.split(":")[0].strip()


def parse_dry(stdout: str) -> dict:
    """{left: {member: reason text}, problems: [text], kinds: {kind: (owner, count)}} of one dry run."""
    out = {"left": {}, "problems": [], "kinds": {}}
    for ln in stdout.split("\n"):
        ln = ln.rstrip("\r")
        m = LEFT_LINE.match(ln)
        if m:
            out["left"][m.group(1)] = m.group(2)
            continue
        if ln.startswith("PROBLEM "):
            out["problems"].append(ln[len("PROBLEM "):])
            continue
        m = KIND_LINE.match(ln)
        if m:
            out["kinds"][m.group(1)] = (m.group(2), int(m.group(3)))
    return out


def entered(folder: Path, first_field_only: bool) -> dict[str, int]:
    """function -> number of lists in `folder` that name it (one name per line, `#` lines skipped)."""
    count: collections.Counter = collections.Counter()
    for f in sorted(folder.glob("*.txt")):
        names = set()
        for ln in f.read_text(encoding="utf-8").split("\n"):
            if not ln or ln.startswith("#"):
                continue
            names.add(ln.split(" ")[0] if first_field_only else ln.strip())
        count.update(names)
    return dict(count)


def dry_run(unit: dict, out: Path) -> tuple[int, str]:
    env = dict(os.environ, FD2_REWRITE_TIMES=str(out / "times.tsv"), PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(HERE / "ghidra_sync.py"), "apply", "--unit", unit["unit"],
                        "--members", ",".join(unit["members"]), "--dry"], capture_output=True, text=True,
                       encoding="utf-8", env=env, cwd=REPO)
    return r.returncode, r.stdout + ("\n--- stderr\n" + r.stderr if r.stderr.strip() else "")


def summarize(units: list[dict], members: list[dict]) -> list[str]:
    L = [f"units {len(units)}, members {len(members)}"]
    rc = collections.Counter(u["rc"] for u in units)
    L.append("exit codes of the dry run: " + ", ".join(f"{k}: {v}" for k, v in sorted(rc.items())))
    for title, col in (("LEFT reasons (members)", "left"),):
        c = collections.Counter(left_reason(m[col]) for m in members if m[col])
        L += ["", title] + [f"  {v:4d}  {k}" for k, v in c.most_common()]
    for title, col in (("script kinds left (units)", "script_kinds"), ("rewriter kinds left (units)", "rewriter_kinds")):
        c = collections.Counter(k.split("=")[0] for u in units for k in u[col].split(" ") if k)
        L += ["", title] + [f"  {v:4d}  {k}" for k, v in c.most_common()]
    bad = [u for u in units if u["problems"] or u["rc"] not in ("0", "-")]
    L += ["", f"units whose dry run is not clean ({len(bad)})"] + [f"  {u['unit']} rc={u['rc']} {u['problems']}" for u in bad]
    for title, col in (("members no block-coverage case entered", "cases"), ("members no golden scenario entered", "golden")):
        none = [m for m in members if m[col] == "0"]
        L += ["", f"{title}: {len(none)} of {len(members)} (members.tsv names them)"]
    return L


def write_tsv(path: Path, cols: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", type=Path, default=PLAN)
    ap.add_argument("--only", default="")
    ap.add_argument("--skip-ghidra", action="store_true")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    out = a.out.resolve()
    if C.WORKSPACE.resolve() not in out.parents:
        raise SystemExit("--out must be under workspace/")
    data = read_plan(a.plan)
    only = set(filter(None, a.only.split(",")))
    unknown = only - {u["unit"] for u in data["units"]}
    if unknown:
        raise SystemExit(f"--only: not units: {sorted(unknown)}")
    aligned = set(data["aligned"])
    todo = [u for u in data["units"] if u["unit"] not in aligned and (not only or u["unit"] in only)]
    shutil.rmtree(out, ignore_errors=True)
    (out / "detail").mkdir(parents=True)
    cases, golden = entered(BLOCKS, True), entered(GOLDEN, False)
    units, members = [], []
    for i, u in enumerate(todo, 1):
        if a.skip_ghidra:
            rc, d = "-", {"left": {}, "problems": [], "kinds": {}}
        else:
            code, text = dry_run(u, out)
            (out / "detail" / f"{u['unit']}.txt").write_text(text, encoding="utf-8")
            rc, d = str(code), parse_dry(text)
        kinds = lambda who: " ".join(f"{k}={n}" for k, (w, n) in sorted(d["kinds"].items()) if w == who)  # noqa: E731
        ms = [{"unit": u["unit"], "member": m, "left": d["left"].get(m, ""), "cases": str(cases.get(m, 0)),
               "golden": str(golden.get(m, 0))} for m in u["members"]]
        members += ms
        units.append({"n": u["n"], "unit": u["unit"], "ticket": u["ticket"], "level": u["level"],
                      "members": len(u["members"]), "rc": rc, "left": len(d["left"]),
                      "problems": " | ".join(d["problems"]), "script_kinds": kinds("script"),
                      "rewriter_kinds": kinds("rewriter"),
                      "no_case": sum(m["cases"] == "0" for m in ms), "no_golden": sum(m["golden"] == "0" for m in ms)})
        print(f"{i}/{len(todo)} {u['unit']} rc={rc} left={len(d['left'])} problems={len(d['problems'])}", flush=True)
    write_tsv(out / "units.tsv", UNIT_COLS, units)
    write_tsv(out / "members.tsv", MEMBER_COLS, members)
    summary = summarize(units, members)
    (out / "summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print(f"census: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
