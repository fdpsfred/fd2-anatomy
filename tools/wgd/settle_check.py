#!/usr/bin/env python3
"""settle_check.py -- check the settle rule of wgd.py on real runs of the whole case set.

Every run keeps one line per snapshot in run.json (keys read, BIOS tick, the tick that saw the
last key read, the scalars and a digest of each block), so a run can be judged again offline by
any rule. This tool judges the runs of the case set by the rule wgd.py uses (wgd.judge, on the
snapshots in emulated order) and by the rule it replaced (the trailing run of identical states
of a checkpoint's snapshots in capture order, at least two), and reports what changed; it also
runs the original side of every case alone, at a chosen number of runs at the same time, and
checks that every checkpoint the current rule judges settled there is settled, in the same
state, in a reference run. Both checks judge again from run.json, whatever rule the code of the
time wrote into checkpoints.json.

  run-original  run the original side of cases (all by default) under a new tag
  report        old rule against new rule on two tags of every case (orig / rebuild)
  same-state    every checkpoint settled in tag B has the state it has in tag A
  extract       write the snapshot sequence of one checkpoint as test data

Usage:
  python tools/wgd/settle_check.py run-original --tag orig8 --jobs 8
  python tools/wgd/settle_check.py report [--a orig --b rebuild]
  python tools/wgd/settle_check.py same-state --a orig --b orig8
  python tools/wgd/settle_check.py extract --case C --tag T --k K --out FILE.json [--note TEXT]
      [--until N] [--reference TAG]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot as S  # noqa: E402
import wgd  # noqa: E402

REPO = HERE.parents[1]
OUT = wgd.WORK / "settle_check"
FIELDS = tuple(S.SCALARS) + tuple(S.DERIVED) + tuple(S.BLOCKS)


state_key = wgd.state_key


def groups(meta: dict, emulated: bool = True) -> dict:
    """keys read -> [(entry, state key)] of the snapshots whose state was decoded: in emulated
    order, one per BIOS tick (as wgd.decode judges them), or with emulated=False in capture order
    with only consecutive repeats of a tick dropped (as the old rule judged them). A moment
    copied twice is decoded once; the state of its other copies is taken from that one."""
    captured = [e for e in meta["snapshots"] if "error" not in e]
    # a snapshot decoded without error carries every field; one that lacks some was decoded by
    # an older field set and cannot be judged by today's
    old = [e["snap"] for e in captured if "state_error" not in e and "duplicate" not in e
           and not all(f in e for f in FIELDS)]
    if old:
        raise ValueError("run.json decoded with another field set (%s, ...): lacks %s" % (
            old[0], sorted(f for f in FIELDS if f not in next(
                e for e in captured if e["snap"] == old[0]))))
    states = {e["tick"]: state_key(e) for e in captured if all(f in e for f in FIELDS)}
    order = wgd.in_emulated_order(captured) if emulated else captured
    out, last = {}, None
    for e in order:
        if e["tick"] == last:
            continue
        last = e["tick"]
        if e["tick"] in states:
            out.setdefault(e["keys_read"], []).append((e, states[e["tick"]]))
    return out


def schedule_path(meta: dict) -> Path:
    """The run's schedule, relative to the repo (run.json keeps the path it was given)."""
    p = Path(meta["schedule"])
    return p.relative_to(REPO) if p.is_absolute() else p


def old_status(members: list) -> str:
    _, n = wgd.settle([st for _, st in members])
    return "settled" if n >= 2 else "unsettled"


def rejudge(run_dir: Path) -> dict:
    """k -> {old, new, why, state, n} for every checkpoint of a run that has snapshots; `why`
    says what the new rule did differently: 'late N' (snapshots on or after the typing tick
    left out), 'not across the middle' (a run of two or more identical states that does not span
    the window's middle), 'reordered' (the emulated order differs from the capture order)."""
    meta = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    sched = keyinj.parse((REPO / schedule_path(meta)).read_text(encoding="utf-8"))
    g, old = groups(meta), groups(meta, emulated=False)
    out = {}
    for k in sched.checkpoints():
        members = g.get(k)
        if not members:
            continue
        j = wgd.judge(members, k, sched, meta["tail"])
        why = []
        if j["late"]:
            why.append("late %d" % j["late"])
        if j["settled_snaps"] >= 2 and j["status"] != "settled":
            why.append("not across the middle")
        if [e["tick"] for e, _ in old.get(k, [])] != [e["tick"] for e, _ in members]:
            why.append("reordered")
        out[k] = {"old": old_status(old.get(k, [])), "new": j["status"], "why": why,
                  "state": j["state"], "n": len(members)}
    return out


def case_dirs(tag: str) -> dict:
    return {d.name: d / tag for d in sorted(wgd.WORK.iterdir())
            if (d / tag / "run.json").is_file() and d.name in C.read_cases()}


def report(a: str, b: str) -> int:
    da, db = case_dirs(a), case_dirs(b)
    names = sorted(set(da) & set(db))
    tot = {"checkpoints": 0, "old_both": 0, "new_both": 0, "old_one": 0, "new_one": 0,
           "lost": 0, "late_one_sided": 0, "late_changed": 0, "half_changed": 0}
    lines = []
    for name in names:
        ra, rb = rejudge(da[name]), rejudge(db[name])
        for k in sorted(set(ra) | set(rb)):
            x, y = ra.get(k), rb.get(k)
            tot["checkpoints"] += 1
            if x is None or y is None:
                lines.append("%-20s k=%5d  one side has no snapshot" % (name, k))
                continue
            old_both = x["old"] == y["old"] == "settled"
            new_both = x["new"] == y["new"] == "settled"
            tot["old_both"] += old_both
            tot["new_both"] += new_both
            tot["old_one"] += (x["old"] == "settled") != (y["old"] == "settled")
            new_one = (x["new"] == "settled") != (y["new"] == "settled")
            tot["new_one"] += new_one
            for side, r in ((a, x), (b, y)):
                if r["old"] != r["new"]:
                    tot["late_changed" if any(w.startswith("late") for w in r["why"])
                        else "half_changed"] += 1
                    lines.append("%-20s k=%5d  %s: %s -> %s (%s)" % (
                        name, k, side, r["old"], r["new"], ", ".join(r["why"])))
            if old_both and not new_both:
                tot["lost"] += 1
                lines.append("%-20s k=%5d  judged by the old rule only" % (name, k))
            if new_one:
                # settled on one side only: is the other side's failure a late snapshot?
                other = x if x["new"] != "settled" else y
                late = any(w.startswith("late") for w in other["why"])
                tot["late_one_sided"] += late
                lines.append("%-20s k=%5d  settled on one side only (new rule): %s %s (%s), "
                             "%s %s (%s)" % (name, k, a, x["new"], ", ".join(x["why"]) or "-",
                                             b, y["new"], ", ".join(y["why"]) or "-"))
    OUT.mkdir(parents=True, exist_ok=True)
    text = "\n".join(lines + ["", "%d cases, %s" % (len(names), json.dumps(tot))])
    (OUT / ("report_%s_%s.txt" % (a, b))).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if tot["lost"] == 0 else 1


def same_state(a: str, b: str) -> int:
    """Every checkpoint wgd.decode settled in tag b has the same state as in tag a; and when a
    has it unsettled, it is listed (not an error: a is the reference of what a state is)."""
    da, db = case_dirs(a), case_dirs(b)
    bad = checked = alone = 0
    lines = []
    for name in sorted(set(da) & set(db)):
        ra, rb = rejudge(da[name]), rejudge(db[name])
        for k, y in rb.items():
            if y["new"] != "settled":
                continue
            x = ra.get(k, {})
            if x.get("new") != "settled":
                alone += 1
                lines.append("%-20s k=%5d  settled in %s only (%s %s)" % (
                    name, k, b, a, x.get("new", "no snapshot")))
                continue
            checked += 1
            if x["state"] != y["state"]:
                bad += 1
                fields = [f for f, p, q in zip(FIELDS, x["state"], y["state"]) if p != q]
                lines.append("%-20s k=%5d  DIFFERENT STATE: %s" % (name, k, ", ".join(fields)))
    OUT.mkdir(parents=True, exist_ok=True)
    text = "\n".join(lines + ["", "%d checkpoints settled in both, %d with a different state, "
                              "%d settled in %s only" % (checked, bad, alone, b)])
    (OUT / ("same_state_%s_%s.txt" % (a, b))).write_text(text + "\n", encoding="utf-8")
    print(text)
    # a checkpoint the reference cannot judge has no state to agree with: settled in b alone,
    # it is a state b claims that the reference never shows
    return 1 if bad or alone else 0


def run_original(tag: str, jobs: int, names: list[str]) -> int:
    cases = C.read_cases()
    chosen = [cases[n] for n in names] if names else list(cases.values())
    errors = {}
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        futs = {c.name: pool.submit(wgd.run_side, c.name, tag, c.save_for_run(), c.sched,
                                    exe=dosrun.ORIGINAL_EXE, map_path=None,
                                    cycles=wgd.DEFAULT_CYCLES, turbo=True)
                for c in chosen}
        for i, (name, f) in enumerate(futs.items(), 1):
            try:
                f.result()
            except Exception:       # one run failing must not stop the others
                errors[name] = traceback.format_exc(limit=3)
            print("[%d/%d] %s%s" % (i, len(futs), name, " FAILED" if name in errors else ""),
                  flush=True)
    for name in sorted(futs):
        # keep no snapshot: the states are in checkpoints.json and run.json
        for p in (wgd.WORK / name / tag / "snap").glob("*.sav"):
            p.unlink()
    for name, tb in errors.items():
        print("%s:\n%s" % (name, tb))
    return 1 if errors else 0


def extract(case: str, tag: str, k: int, out: Path, note: str, until: int | None = None,
            reference: str | None = None) -> None:
    """Test data for wgd.judge: checkpoint k's snapshots as run.json keeps them (in emulated
    order, one per tick), with the schedule (by path and digest) and the run's tail. `until`
    keeps only the snapshots at most that many ticks into the rest window (thinning a real
    sequence the way a sampling gap would); `reference` adds the state the checkpoint settles in
    in that tag's run of the same case."""
    run_dir = wgd.WORK / case / tag
    meta = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    sched_path = schedule_path(meta)
    sched = keyinj.parse((REPO / sched_path).read_text(encoding="utf-8"))
    members = groups(meta).get(k)
    if not members:
        raise SystemExit("%s/%s has no snapshot of checkpoint %d" % (case, tag, k))
    if until is not None:
        members = [m for m in members if m[0]["tick"] - m[0]["last_read_tick"] <= until]
    states = {e["tick"]: st for e, st in members}
    snaps = [dict({f: e[f] for f in ("snap", "keys_read", "tick", "last_read_tick")},
                  **dict(zip(FIELDS, states[e["tick"]])))
             for e, _ in members]
    data = {"case": case, "tag": tag, "k": k, "note": note, "until": until,
            "schedule": sched_path.as_posix(), "schedule_digest": wgd.digest(sched.payload()),
            "tail": meta["tail"], "snapshots": snaps}
    if reference:
        r = rejudge(wgd.WORK / case / reference).get(k)
        if not r or r["new"] != "settled":
            raise SystemExit("%s/%s: checkpoint %d is not settled" % (case, reference, k))
        data["reference"] = dict(zip(FIELDS, r["state"]))
        data["reference_tag"] = reference
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run-original")
    p.add_argument("case", nargs="*")
    p.add_argument("--tag", required=True)
    p.add_argument("--jobs", type=int, default=4)
    for name in ("report", "same-state"):
        p = sub.add_parser(name)
        p.add_argument("--a", default="orig")
        p.add_argument("--b", default="rebuild")
    p = sub.add_parser("extract")
    p.add_argument("--case", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--k", type=int, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--note", default="")
    p.add_argument("--until", type=int, help="keep snapshots at most N ticks into the window")
    p.add_argument("--reference", help="a tag whose settled state of k to keep alongside")
    args = ap.parse_args(argv)
    if args.cmd == "run-original":
        if args.tag in ("orig", "rebuild", "cov"):
            ap.error("use a tag of its own: %s is a side of cases.py run" % args.tag)
        return run_original(args.tag, args.jobs, args.case)
    if args.cmd == "report":
        return report(args.a, args.b)
    if args.cmd == "same-state":
        return same_state(args.a, args.b)
    extract(args.case, args.tag, args.k, args.out, args.note, args.until, args.reference)
    return 0


if __name__ == "__main__":
    sys.exit(main())
