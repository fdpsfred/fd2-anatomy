"""The units of the universe classification (stage 1), their order and which are already committed.

    python tools/classify_run/plan.py [--out DIR]

Every unit is classified and committed; tools/rewrite_run/plan.py calls plan() for the same units
(after_vocabulary=True). The command line roll-calls without --overlap, so it stops at step 1 while
rebuild_info/records/ holds a record of a key that became a direct-address closed fact. Needs Ghidra
open (FD2.LE, Ghidra MCP on 127.0.0.1:8089). Into the emptied output directory (default
workspace/classify_run/plan/, must be inside workspace/):

1. the roll-call of rebuild_info/records/ (tools/rollcall/, collected afresh into rollcall/); any
   failure stops the plan;
2. the shared tails the roll-call lists with keys to judge (only_closed_facts "no"): the owner and
   every entrant of each become one --group (implementation ticket 08's decision);
3. tools/worklist/ with those groups into worklist/ (its checks must pass);
4. units.wf.js: a workflow script that returns the units of worklist/units.tsv in processing order
   (n, unit, level, members, deps), the units already committed (unit.py done), the worklist
   directory and the total. A unit whose naming function was renamed since keeps its first name
   (tools/rewrite_run/rename_log.py), also in deps and in the file names of worklist/units/.

A committed unit that is not a unit of this worklist stops the plan: the units changed under
committed work. The exceptions are a unit that more_groups put into a larger unit, and a unit the
retired log names (tools/rewrite_run/rename_log.py: its function turned out to be library code and
is no game function any more); a retired unit that is still a unit of the worklist stops the plan
too. Nothing here classifies anything.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unit as U  # noqa: E402

R = U.rollcall
rename_log = R.rename_log
REPO = U.REPO
WORK = U.WORK / "plan"


def shared_tail_groups(res) -> list[list[str]]:
    groups = []
    for t in res.tails:
        if t["only_closed_facts"] == "no":
            ents = [e for e in t["entrants"].split(",") if e]
            groups.append([t["owner"], *[e for e in ents if e != t["owner"]]])
    return groups


def read_units(path: Path) -> list[dict]:
    out = []
    for r in R.universe.read_tsv(path):
        out.append({"n": int(r["n"]), "unit": r["unit"], "level": int(r["level"]),
                    "members": [m for m in r["members"].split(",") if m],
                    "deps": [d for d in r["deps"].split(",") if d]})
    return out


def plan(out: Path, after_vocabulary: bool = False, more_groups=None,
         renames: list[tuple[str, str]] | None = None,
         retired: list[tuple[str, str]] | None = None) -> dict:
    """after_vocabulary: roll-call the records the way they are roll-called after the vocabulary
    design (--overlap --transcribed), for tools/rewrite_run/plan.py; the command line runs without.
    more_groups: called with the roll-call's facts, returns further groups for tools/worklist/ (a
    judge's record read by the caller: tools/rewrite_run/plan.py's register-state groups). A
    committed stage-1 unit that now lies inside the unit of such a group is not a stray.
    renames, retired: the rename log and the retired log of tools/rewrite_run/rename_log.py (read
    from the checkout when None; tests pass their own)."""
    out = out.resolve()
    if REPO / "workspace" not in out.parents:
        raise SystemExit(f"--out must be inside {REPO / 'workspace'}: {out}")
    shutil.rmtree(out, ignore_errors=True)
    rc_out = out / "rollcall"
    fx = R.load(rc_out, *R.collect_fresh(rc_out))
    res = R.rollcall(fx, R.RECORDS, set(), overlap=after_vocabulary, transcribed=after_vocabulary)
    R.write_all(res, fx, rc_out)
    if res.fails:
        raise SystemExit("the roll-call of rebuild_info/records/ fails:\n" + "\n".join(res.fails))
    groups = shared_tail_groups(res)
    more = more_groups(fx) if more_groups else []
    wl = out / "worklist"
    cmd = [sys.executable, str(REPO / "tools" / "worklist" / "worklist.py"), "--out", str(wl)]
    for g in groups + more:
        cmd += ["--group", ",".join(g)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    (out / "worklist.log").write_text(r.stdout + r.stderr, encoding="utf-8", newline="\n")
    if r.returncode:
        raise SystemExit(f"tools/worklist/ failed (exit {r.returncode}); see {out / 'worklist.log'}")
    units = read_units(wl / "units.tsv")
    # a unit is named after one of its functions; when a later rename (tools/rewrite_run/rename_log.py)
    # changed that function's name, the unit keeps the name it was committed, planned and worked on under
    renames = rename_log.read_renames(REPO) if renames is None else renames
    for u in units:
        today, u["unit"] = u["unit"], rename_log.first_name(u["unit"], renames)
        u["deps"] = [rename_log.first_name(d, renames) for d in u["deps"]]
        if today != u["unit"]:                 # the unit's worklist files are found under the unit's name
            for f in sorted((wl / "units").glob(today + ".*")):
                f.rename(f.with_name(u["unit"] + f.suffix))
    if len({u["unit"] for u in units}) != len(units):
        raise SystemExit(f"{rename_log.RENAMES.as_posix()} gives two units the same name")
    names = {u["unit"] for u in units}
    done = U.committed_units(REPO)
    regrouped = {m for u in units if any(f in u["members"] for g in more for f in g) for m in u["members"]}
    retired = {u for u, _ in (rename_log.read_retired(REPO) if retired is None else retired)}
    if retired & names:
        raise SystemExit(f"{rename_log.RETIRED.as_posix()} lists units of this worklist: {sorted(retired & names)}")
    stray = [d for d in done if d not in names and d not in regrouped and d not in retired]
    if stray:
        raise SystemExit(f"committed units that are not units of this worklist: {stray}")
    data = {"total": len(units), "worklist": wl.relative_to(REPO).as_posix(), "done": done, "units": units}
    js = ("export const meta = { name: 'classify-run-plan', description: "
          "'Units of the stage-1 classification (written by tools/classify_run/plan.py)' }\n"
          f"return {json.dumps(data, ensure_ascii=False)}\n")
    (out / "units.wf.js").write_text(js, encoding="utf-8", newline="\n")
    return {"groups": groups, "more_groups": more, **data}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK)
    a = ap.parse_args(argv)
    d = plan(a.out)
    left = [u for u in d["units"] if u["unit"] not in set(d["done"])]
    print(f"shared-tail groups {len(d['groups'])}; units {d['total']}, levels {max(u['level'] for u in d['units']) + 1}; "
          f"committed {len(d['done'])}, to do {len(left)} ({sum(len(u['members']) for u in left)} functions)")
    print(f"wrote {(a.out.resolve() / 'units.wf.js')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
