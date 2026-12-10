"""Delete the fix_off32_ labels that are closed facts, checking each one.

    python tools/data_design/fix_off32_purge.py            # check only: nothing changes
    python tools/data_design/fix_off32_purge.py --apply    # delete, save FD2.LE, verify

A fix_off32_ label is a closed fact (tools/data_rollcall/) when its name is "fix_off32_" plus 8
lowercase hex digits, its source is ANALYSIS and an LE fixup has its site exactly at its address.
PurgeFixupLabels.java checks every stored symbol whose name starts with "fix_off32_" against the
three conditions one by one and deletes only those meeting all three; the others stay and are
printed for a judge (they become ordinary data labels of the data roll-call).

The closed-fact set is computed twice, independently: by PurgeFixupLabels.java and by
DataFacts.java of tools/data_evidence/ (the facts the data roll-call uses). They must be equal
before anything is deleted. After --apply the program is saved and DataFacts.java runs again: no
closed fact may remain, every deleted label must have been a closed fact, and every other label
must still be there. Ghidra (FD2.LE, Ghidra MCP on 127.0.0.1:8089) is changed only by --apply;
export the Ghidra snapshot afterwards (tools/ghidra_snapshot/) into the same commit.

Output: workspace/data_design/fix_off32/ (emptied first): check/checked.tsv, facts_before/,
and with --apply: apply/checked.tsv and facts_after/.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("universe", "evidence", "rollcall", "data_evidence", "data_rollcall"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import data_evidence as de  # noqa: E402
import data_rollcall as dr  # noqa: E402
import universe  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

SCRIPT = REPO / "tools" / "data_design" / "PurgeFixupLabels.java"
WORK = REPO / "workspace" / "data_design" / "fix_off32"
DONE = re.compile(r"^fix_off32=(\d+) closed=(\d+) deleted=(\d+) kept=(\d+) mode=(check|apply)$", re.M)


def post(path: str, body: dict, timeout: int = 1800) -> dict:
    query = urllib.parse.urlencode({"program": universe.PROGRAM})
    req = urllib.request.Request(f"{universe.GHIDRA}/{path}?{query}", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.for_endpoint(path, "data_design"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def run_purge(out: Path, apply: bool) -> tuple[list[dict], tuple[int, ...]]:
    out = de.inside_workspace(out)
    shutil.rmtree(out, ignore_errors=True)
    args = out.as_posix() + (" apply" if apply else "")
    resp = post("run_ghidra_script", {"script_name": SCRIPT.as_posix(), "args": args})
    console = resp.get("console_output", resp.get("error", "")).replace("\r", "")
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == universe.PROGRAM):
        raise RuntimeError(f"script did not run on {universe.PROGRAM}: {console[:400]}")
    m = DONE.search(console)
    if not resp.get("success") or not m or m.group(5) != ("apply" if apply else "check"):
        raise RuntimeError(f"PurgeFixupLabels.java did not complete: {console[-1500:]}")
    rows = de.read_tsv(out / "checked.tsv")
    nums = tuple(int(m.group(i)) for i in range(1, 5))
    if nums[0] != len(rows):
        raise RuntimeError(f"console says {nums[0]} symbols, checked.tsv has {len(rows)}")
    return rows, nums


def closed_by_facts(out: Path) -> tuple[set[tuple[str, str]], set[tuple[str, str]]]:
    """(closed facts, other fix_off32_ labels) as DataFacts.java sees them."""
    de.run_facts(out)
    labels = de.read_facts(out)["labels"]
    closed = {(r["addr"], r["name"]) for r in labels if dr.fixup_closed(r)}
    other = {(r["addr"], r["name"]) for r in labels if r["name"].startswith("fix_off32_") and not dr.fixup_closed(r)}
    return closed, other


def purge(work: Path, apply: bool) -> int:
    work = de.inside_workspace(work)
    shutil.rmtree(work, ignore_errors=True)
    rows, (n, nclosed, ndel, _kept) = run_purge(work / "check", apply=False)
    if ndel:
        raise RuntimeError("the check run deleted symbols")
    closed = {(r["addr"], r["name"]) for r in rows if r["closed"] == "yes"}
    for r in rows:                                     # the script's verdict, recomputed from its own columns
        want = all(r[c] == "yes" for c in ("name_ok", "source_ok", "fixup_ok"))
        if (r["closed"] == "yes") != want or r["deleted"] != "no":
            raise RuntimeError(f"inconsistent row {r}")
    fclosed, fother = closed_by_facts(work / "facts_before")
    if closed != fclosed:
        raise RuntimeError(f"PurgeFixupLabels.java and DataFacts.java disagree: only script "
                           f"{sorted(closed - fclosed)[:5]}, only DataFacts {sorted(fclosed - closed)[:5]}")
    kept = [r for r in rows if r["closed"] == "no"]
    print(f"fix_off32_ symbols {n}: closed facts {nclosed} (DataFacts.java agrees), not closed {len(kept)}")
    for r in kept:
        print(f"  KEEP {r['addr']} {r['name']} type={r['type']} source={r['source']} "
              f"name_ok={r['name_ok']} source_ok={r['source_ok']} fixup_ok={r['fixup_ok']}")
    if not apply:
        return 0
    arows, (_n, _c, adel, _k) = run_purge(work / "apply", apply=True)
    deleted = {(r["addr"], r["name"]) for r in arows if r["deleted"] == "yes"}
    if deleted != closed or adel != len(closed):
        raise RuntimeError(f"deleted {adel}, not the {len(closed)} closed facts of the check run")
    resp = post("save_program", {})
    if not resp.get("success"):
        raise RuntimeError(f"save_program failed: {resp}")
    aclosed, aother = closed_by_facts(work / "facts_after")
    if aclosed:
        raise RuntimeError(f"{len(aclosed)} closed facts remain after the purge: {sorted(aclosed)[:5]}")
    if aother != fother:
        raise RuntimeError(f"the other fix_off32_ labels changed: lost {sorted(fother - aother)[:5]}, "
                           f"gained {sorted(aother - fother)[:5]}")
    print(f"deleted {len(deleted)} closed facts and saved FD2.LE; none remains, the {len(aother)} others are "
          f"unchanged. Export the Ghidra snapshot (tools/ghidra_snapshot/) into the same commit.")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--apply", action="store_true", help="delete the closed facts and save FD2.LE")
    ap.add_argument("--out", type=Path, default=WORK, help="output directory inside workspace/ (emptied first)")
    a = ap.parse_args(argv)
    return purge(a.out, a.apply)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
