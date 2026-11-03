#!/usr/bin/env python3
"""wgd.py -- whole-game differential: the original FD2.EXE and a rebuild run the same save and
the same key schedule (logical key stream, keyinj.py), and their state is compared at the
schedule's rest checkpoints.

  run      one side: run, decode every snapshot, keep one state per checkpoint
  compare  two runs of the same schedule: report the first checkpoint and fields that differ
  diff     run the original and a rebuild side by side, then compare them

Per run (workspace/wgd/<case>/<tag>/):
  run.json          settings, how the run ended, one line per snapshot (keys read, BIOS tick,
                    the scalars and a digest of each block)
  checkpoints.json  per checkpoint k: status, the snapshots in it, and the settled state
  keylog.bin        the injector's buffer log as of the last readable snapshot
  snap/kNNNNN.sav   the snapshot that represents checkpoint k
Snapshots that represent no checkpoint are deleted as soon as the run is decoded. compare then
keeps, per side, only the representatives of the last agreeing checkpoint before the first
inconsistency and of that inconsistency (none when every checkpoint agrees).

A checkpoint k groups the snapshots taken while exactly k keys had been read. Its settled state
is the trailing run of identical states in the group; the checkpoint is 'settled' when that run
holds at least two snapshots. Only checkpoints settled on both sides are compared; others (an
enemy phase running through the rest window, a window too short for two snapshots) are listed as
not judged. A checkpoint one side never reached is an inconsistency.

Usage:
  python tools/wgd/wgd.py diff --case ch01_end_turn --sav tests/saves/battle/ch01.sav \
      --sched tests/wgd/ch01_end_turn.sched [--exe REBUILD.EXE --map REBUILD.MAP]
  python tools/wgd/wgd.py run --case C --tag o2 --sav S --sched F [--exe E --map M]
  python tools/wgd/wgd.py compare --case C --a orig --b rebuild
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot as S  # noqa: E402

REPO = HERE.parents[1]
WORK = REPO / "workspace" / "wgd"
BUILD = REPO / "workspace" / "fd2_build" / "exe" / "out"
DEFAULT_CYCLES = "fixed 20000"


def digest(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()[:12]


def to_json(state: dict) -> dict:
    return {k: (v.hex() if isinstance(v, bytes) else v) for k, v in state.items()}


def from_json(state: dict) -> dict:
    return {k: (bytes.fromhex(v) if k in S.BLOCKS else v) for k, v in state.items()}


def settle(states: list) -> tuple:
    """(settled state, length of the trailing run of identical states)."""
    if not states:
        return None, 0
    last, n = states[-1], 0
    while n < len(states) and states[-1 - n] == last:
        n += 1
    return last, n


def decode(run_dir: Path, meta: dict, sched: keyinj.Schedule, exe: Path, map_path: Path | None):
    """Decode every snapshot, write checkpoints.json and keylog.bin, keep one snapshot per
    checkpoint and the run's last snapshot (last.sav), and delete the rest."""
    reader = S.reader_for(exe, run_dir / "game" / "FDFIELD.DAT", map_path)
    groups, failed = {}, set()
    keylog = None
    last_tick = None
    readable = [e for e in meta["snapshots"] if "error" not in e]
    if readable:
        shutil.copyfile(run_dir / "snap" / readable[-1]["snap"], run_dir / "snap" / "last.sav")
    for ent in meta["snapshots"]:
        if "error" in ent:
            continue
        if ent["tick"] == last_tick:
            # the same emulated moment copied twice (two slot writes within one tick): one
            # moment must not count as two snapshots of a settled state
            ent["duplicate"] = True
            continue
        last_tick = ent["tick"]
        path = run_dir / "snap" / ent["snap"]
        try:
            ram = S.guest_ram(path)
            keylog = S.keylog(ram, meta["log_off"]), S.bda(ram)
            st = reader.read(ram)
        except (LookupError, ValueError) as e:      # before the game is loaded, or mid-write
            ent["state_error"] = str(e)[:80]
            failed.add(ent["keys_read"])
            continue
        ent.update({k: st[k] for k in S.SCALARS})
        ent.update({k: digest(st[k]) for k in S.BLOCKS})
        groups.setdefault(ent["keys_read"], []).append((ent, st))
    cps = {}
    for k in sched.checkpoints():
        members = groups.get(k, [])
        state, n = settle([st for _, st in members])
        if not members:
            # reached but no snapshot of it could be decoded, or never reached
            cps[k] = {"status": "undecoded" if k in failed else "missing"}
            continue
        rep = members[-1][0]
        cps[k] = {"status": "settled" if n >= 2 else "unsettled",
                  "snaps": [e["snap"] for e, _ in members], "settled_snaps": n,
                  "ticks": [members[-n][0]["tick"], rep["tick"]],
                  "rep": "k%05d.sav" % k, "state": to_json(state)}
        (run_dir / "snap" / rep["snap"]).rename(run_dir / "snap" / cps[k]["rep"])
    for p in (run_dir / "snap").glob("[0-9]*.sav"):
        p.unlink()
    if keylog:
        (run_dir / "keylog.bin").write_bytes(keylog[0])
        meta["keylog"] = {k: keylog[1][k] for k in ("keys_read", "log_count", "buf_lo", "buf_hi")}
    (run_dir / "checkpoints.json").write_text(json.dumps(
        {"schedule": digest(sched.payload()), "checkpoints": cps}, indent=1), encoding="utf-8")
    return cps


def run_side(case: str, tag: str, sav: Path, sched_path: Path, exe: Path, map_path: Path | None,
             cycles: str, turbo: bool, timeout: int | None = None) -> dict:
    sched = keyinj.parse(sched_path.read_text(encoding="utf-8"))
    run_dir = WORK / case / tag
    if map_path is not None:
        # keep the rebuild that runs: a later build must not swap it under a running case
        keep = WORK / case / (tag + "_exe")
        keep.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(exe, keep / "FD2.EXE")
        shutil.copyfile(map_path, keep / "fd2.map")
        exe, map_path = keep / "FD2.EXE", keep / "fd2.map"
    meta = dosrun.run(run_dir, exe, sav, sched, cycles=cycles, turbo=turbo, timeout=timeout)
    meta.update(side="rebuild" if map_path else "original", schedule=str(sched_path))
    cps = decode(run_dir, meta, sched, exe, map_path)
    (run_dir / "run.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    shutil.rmtree(run_dir / "save", ignore_errors=True)
    status = {}
    for c in cps.values():
        status[c["status"]] = status.get(c["status"], 0) + 1
    print("%s/%s: %s after %ss, %d snapshots, checkpoints %s" % (
        case, tag, meta["ended"], meta["wall"], len(meta["snapshots"]), status), flush=True)
    return meta


def field_diff(a: dict, b: dict) -> list[str]:
    """Every differing field, scalars first; blocks by first differing offset (runtime_char also
    by unit and field offset) and length."""
    out = []
    for f in S.SCALARS:
        if a[f] != b[f]:
            out.append("%s %d / %d" % (f, a[f], b[f]))
    for f in S.BLOCKS:
        x, y = a[f], b[f]
        if x == y:
            continue
        i = next((i for i in range(min(len(x), len(y))) if x[i] != y[i]), min(len(x), len(y)))
        where = "+0x%X" % i
        if f == "RUNCHAR":
            where += " (unit %d +0x%02X)" % divmod(i, S.RUNTIME_CHAR_SIZE)
        n = sum(1 for j in range(min(len(x), len(y))) if x[j] != y[j])
        out.append("%s length %d / %d, %d bytes differ, first at %s" % (f, len(x), len(y), n, where))
    return out


def compare(case: str, a_tag: str, b_tag: str, prune: bool = True) -> int:
    dirs = [WORK / case / t for t in (a_tag, b_tag)]
    data = [json.loads((d / "checkpoints.json").read_text(encoding="utf-8")) for d in dirs]
    if data[0]["schedule"] != data[1]["schedule"]:
        raise SystemExit("%s and %s ran different schedules" % (a_tag, b_tag))
    ca, cb = (d["checkpoints"] for d in data)
    ended = [json.loads((d / "run.json").read_text(encoding="utf-8"))["ended"] for d in dirs]
    print("runs ended: %s %s, %s %s" % (a_tag, ended[0], b_tag, ended[1]))
    ks = sorted(int(k) for k in ca)
    lines, agreed, bad, judged, one_sided = [], None, None, 0, 0
    for k in ks:
        x, y = ca[str(k)], cb[str(k)]
        if {"missing", "undecoded"} & {x["status"], y["status"]}:
            bad = (k, ["checkpoint not available: %s %s, %s %s" % (
                a_tag, x["status"], b_tag, y["status"])])
            break
        if x["status"] != "settled" or y["status"] != "settled":
            one_sided += x["status"] != y["status"]
            lines.append("k=%5d  not judged: %s %s (%d/%d), %s %s (%d/%d)" % (
                k, a_tag, x["status"], x["settled_snaps"], len(x["snaps"]),
                b_tag, y["status"], y["settled_snaps"], len(y["snaps"])))
            continue
        judged += 1
        sa, sb = from_json(x["state"]), from_json(y["state"])
        diff = field_diff(sa, sb)
        if diff:
            bad = (k, diff)
            break
        agreed = k
        lines.append("k=%5d  match  chapter %d turn %d active %d seed %04x  %s" % (
            k, sa[S.CHAPTER], sa[S.TURN], sa[S.ACTIVE], sa[S.SEED],
            " ".join("%s=%d" % (f, len(sa[f])) for f in S.BLOCKS)))
    print("\n".join(lines))
    if bad:
        print("k=%5d  FIRST INCONSISTENCY (%s vs %s):" % (bad[0], a_tag, b_tag))
        for line in bad[1]:
            print("         " + line)
    print("%d checkpoints, %d judged and equal, %d settled on one side only%s" % (
        len(ks), judged, one_sided, "" if bad is None else "; stopped at k=%d" % bad[0]))
    if prune:
        keep = set() if bad is None else {k for k in (agreed, bad[0]) if k is not None}
        for d, cps in zip(dirs, (ca, cb)):
            for k, c in cps.items():
                p = d / "snap" / c.get("rep", "")
                if c.get("rep") and int(k) not in keep and p.exists():
                    p.unlink()
            # a side that has no snapshot of the inconsistent checkpoint keeps its last one
            last = d / "snap" / "last.sav"
            if last.exists() and not (bad is not None and "rep" not in cps[str(bad[0])]):
                last.unlink()
    result = {"a": a_tag, "b": b_tag, "ended": ended, "checkpoints": len(ks), "judged": judged,
              "one_sided": one_sided,
              "first_inconsistency": None if bad is None else {"k": bad[0], "fields": bad[1]},
              "last_agreeing": agreed}
    (WORK / case / ("compare_%s_%s.json" % (a_tag, b_tag))).write_text(
        json.dumps(result, indent=1), encoding="utf-8")
    return 0 if bad is None else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def run_args(p, tag_default):
        p.add_argument("--case", required=True)
        p.add_argument("--sav", required=True, type=Path)
        p.add_argument("--sched", required=True, type=Path)
        p.add_argument("--cycles", default=DEFAULT_CYCLES)
        p.add_argument("--no-turbo", action="store_true")
        p.add_argument("--timeout", type=int, help="wall seconds per run")
        if tag_default:
            p.add_argument("--tag", required=True)
        p.add_argument("--exe", type=Path, help="a rebuild FD2.EXE (needs --map)")
        p.add_argument("--map", type=Path, help="its wlink map")

    run_args(sub.add_parser("run", help="one side"), True)
    run_args(sub.add_parser("diff", help="original and rebuild, then compare"), False)
    p = sub.add_parser("compare", help="compare two runs of one case")
    p.add_argument("--case", required=True)
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    p.add_argument("--keep-snapshots", action="store_true")
    args = ap.parse_args(argv)

    if args.cmd == "compare":
        return compare(args.case, args.a, args.b, prune=not args.keep_snapshots)
    turbo = not args.no_turbo
    if args.cmd == "run":
        if (args.exe is None) != (args.map is None):
            ap.error("--exe and --map go together (a rebuild); neither = the original")
        run_side(args.case, args.tag, args.sav, args.sched, args.exe or dosrun.ORIGINAL_EXE,
                 args.map, args.cycles, turbo, args.timeout)
        return 0
    if (args.exe is None) != (args.map is None):
        ap.error("--exe and --map go together")
    if args.exe is None:
        # build the rebuild from the current src/ with its map
        r = subprocess.run([sys.executable, str(REPO / "tools" / "fd2_build" / "build_fd2.py"),
                            "--map"], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("build_fd2.py --map failed:\n" + r.stdout[-2000:])
    exe, map_path = args.exe or BUILD / "FD2.EXE", args.map or BUILD / "fd2.map"
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(run_side, args.case, "orig", args.sav, args.sched,
                            dosrun.ORIGINAL_EXE, None, args.cycles, turbo, args.timeout),
                pool.submit(run_side, args.case, "rebuild", args.sav, args.sched, exe, map_path,
                            args.cycles, turbo, args.timeout)]
        for j in jobs:
            j.result()
    return compare(args.case, "orig", "rebuild")


if __name__ == "__main__":
    sys.exit(main())
