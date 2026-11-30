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

Running and decoding one side, and judging its checkpoints, is decode.py. Only checkpoints settled
on both sides are compared; others (an enemy phase running through the rest window, a window too
short for two snapshots, 'unsampled') are listed as not judged. A checkpoint one side never
reached ('missing'), or reached without a snapshot that can be decoded ('undecoded'), is an
inconsistency.

Usage:
  python tools/wgd/wgd.py diff --case ch01_end_turn --sav tests/saves/battle/ch01.sav \
      --sched tests/wgd/end_turn/ch01.sched [--exe REBUILD.EXE --map REBUILD.MAP]
  python tools/wgd/wgd.py run --case C --tag o2 --sav S --sched F [--exe E --map M]
  python tools/wgd/wgd.py compare --case C --a orig --b rebuild
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import covread  # noqa: E402
import decode as D  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot as S  # noqa: E402
# the decoding and the checkpoint judgement, under the names the other tools use
from decode import (digest, from_json, in_emulated_order, judge, rest_window,  # noqa: E402,F401
                    settle, state_key, to_json)

REPO = HERE.parents[1]
WORK = REPO / "workspace" / "wgd"
BUILD = REPO / "workspace" / "fd2_build" / "exe" / "out"
DEFAULT_CYCLES = "fixed 20000"
# written into a run directory whose result came from the original-result cache (origcache.py):
# it has checkpoints.json and run.json but no snapshot
CACHED_MARKER = "cached.json"


def write_coverage(run_dir: Path, readable: list, cov: covread.CoverageReader) -> None:
    """coverage.json: the functions entered as of the last snapshot whose bitmap can be read (the
    bitmap only grows, so that is the whole run up to it)."""
    for ent in reversed(readable):
        try:
            entered = cov.read(S.guest_ram(run_dir / "snap" / ent["snap"]))
        except (LookupError, ValueError) as e:      # before the game is loaded, or mid-write
            ent["coverage_error"] = str(e)[:80]
            continue
        game = [n for n in entered if covread.is_game_function(n)]
        (run_dir / "coverage.json").write_text(json.dumps(
            {"snap": ent["snap"], "keys_read": ent["keys_read"], "tick": ent["tick"],
             "functions": game, "other": [n for n in entered if n not in game]}, indent=1),
            encoding="utf-8")
        return
    raise RuntimeError("%s: no snapshot holds a readable coverage bitmap" % run_dir)


def coverage_writer(exe: Path, map_path: Path | None):
    """For a coverage build (its map has the coverage bitmap): a decode.run before_decode hook
    that writes coverage.json from the run's snapshots; None for any other EXE."""
    map_text = map_path.read_text(encoding="latin-1") if map_path else ""
    if not (map_text and covread.is_coverage_map(map_text)):
        return None

    def write(run_dir: Path, meta: dict) -> None:
        objects = S.le_objects(exe)
        write_coverage(run_dir, in_emulated_order(meta["snapshots"]), covread.CoverageReader(
            objects, map_text, S.Locator(objects)))
    return write


def decode(run_dir: Path, meta: dict, sched: keyinj.Schedule, exe: Path, map_path: Path | None):
    """decode.decode, after writing coverage.json for a coverage build."""
    write = coverage_writer(exe, map_path)
    if write is not None:
        write(run_dir, meta)
    return D.decode(run_dir, meta, sched, exe, map_path)


def run_side(case: str, tag: str, sav: Path, sched_path: Path, exe: Path, map_path: Path | None,
             cycles: str, turbo: bool, timeout: int | None = None) -> dict:
    run_dir = WORK / case / tag
    if map_path is not None:
        # keep the rebuild that runs: a later build must not swap it under a running case
        keep = WORK / case / (tag + "_exe")
        keep.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(exe, keep / "FD2.EXE")
        shutil.copyfile(map_path, keep / "fd2.map")
        exe, map_path = keep / "FD2.EXE", keep / "fd2.map"
    return D.run(run_dir, exe, map_path, sav, sched_path, cycles, turbo, timeout,
                 before_decode=coverage_writer(exe, map_path), label="%s/%s" % (case, tag))


EXCEPTIONS = REPO / "rebuild_info" / "records" / "exceptions"
EXCEPTION_SECTION = "## 整局差分"


PART = re.compile(r"^([A-Z]+)\[(0x[0-9A-Fa-f]+):(0x[0-9A-Fa-f]+)-(0x[0-9A-Fa-f]+)\]$")
CASE_FIELD = "CASE"


def parse_field(cell: str):
    """`NAME` (a whole block, scalar or derived field) or `NAME[0xS:0xL-0xH]` (bytes L..H of
    every S-byte record of a block) -> (field, None or (S, L, H)); None for a cell that is
    neither."""
    if cell in S.BLOCKS or cell in S.SCALARS + S.DERIVED:
        return cell, None
    m = PART.match(cell)
    if not m or m.group(1) not in S.BLOCKS:
        return None
    stride, lo, hi = (int(g, 16) for g in m.groups()[1:])
    if not 0 <= lo <= hi < stride:
        return None
    return m.group(1), (stride, lo, hi)


def load_exceptions(directory: Path = EXCEPTIONS) -> list[tuple]:
    """(field, part, {field: value}, source file name) for every row of the '## 整局差分' table
    of an exception record (rebuild_info/records/_index.md): at a checkpoint where both states
    have every condition field equal to its value, the field (a block or a scalar, part None) or
    the bytes `part` = (stride, lo, hi) of each record of a block are not compared. The condition
    field CASE matches the case name."""
    out = []
    for p in sorted(directory.glob("*.md")):
        section = False
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                section = line.strip() == EXCEPTION_SECTION
                continue
            if not section or not line.startswith("|"):
                continue
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            if cells[0] in ("欄位", "") or set(cells[0]) <= set("-: "):
                continue
            parsed = parse_field(cells[0]) if len(cells) == 2 else None
            if parsed is None:
                raise ValueError("%s: bad row %r" % (p.name, line))
            cond = {}
            for term in cells[1].replace("`", "").split():
                field, _, value = term.partition("=")
                if field == CASE_FIELD and value:
                    cond[field] = value
                    continue
                if field not in S.SCALARS + S.DERIVED or not value:
                    raise ValueError("%s: bad condition %r" % (p.name, term))
                cond[field] = int(value, 0)
            if not cond:
                raise ValueError("%s: row without a condition %r" % (p.name, line))
            out.append((parsed[0], parsed[1], cond, p.name))
    return out


def excepted_fields(a: dict, b: dict, exceptions: list[tuple], case: str = "") -> dict:
    """field -> [(part, source)] of every exception whose condition both states (and the case
    name, for CASE) meet."""
    out = {}
    for field, part, cond, src in exceptions:
        if all(case == v if f == CASE_FIELD else a[f] == v and b[f] == v
               for f, v in cond.items()):
            out.setdefault(field, []).append((part, src))
    return out


def whole(rows) -> bool:
    return any(part is None for part, _ in rows)


def masked(data: bytes, rows) -> bytes:
    """`data` with the bytes of every part in `rows` zeroed."""
    out = bytearray(data)
    for part, _ in rows:
        stride, lo, hi = part
        for base in range(0, len(out), stride):
            for i in range(base + lo, min(base + hi + 1, len(out))):
                out[i] = 0
    return bytes(out)


def field_diff(a: dict, b: dict, excepted=None) -> list[str]:
    """Every differing field, scalars first; blocks by first differing offset (runtime_char also
    by unit and field offset) and length. `excepted` (excepted_fields) leaves out whole scalars
    and blocks and the excepted bytes of the other blocks."""
    excepted = excepted or {}
    out = []
    for f in S.SCALARS + S.DERIVED:
        if a[f] != b[f] and not whole(excepted.get(f, [])):
            out.append("%s %d / %d" % (f, a[f], b[f]))
    for f in S.BLOCKS:
        rows = excepted.get(f, [])
        if whole(rows):
            continue
        x, y = masked(a[f], rows), masked(b[f], rows)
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
    exceptions = load_exceptions()
    excepted = {}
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
                k, a_tag, x["status"], x.get("settled_snaps", 0), len(x.get("snaps", [])),
                b_tag, y["status"], y.get("settled_snaps", 0), len(y.get("snaps", []))))
            continue
        judged += 1
        sa, sb = from_json(x["state"]), from_json(y["state"])
        rows = excepted_fields(sa, sb, exceptions, case)
        skip = {blk: ", ".join(sorted({src for _, src in r})) for blk, r in rows.items()}
        if skip:
            excepted[k] = skip
        diff = field_diff(sa, sb, rows)
        if diff:
            bad = (k, diff)
            break
        agreed = k
        lines.append("k=%5d  match  chapter %d turn %d active %d seed %04x  %s%s" % (
            k, sa[S.CHAPTER], sa[S.TURN], sa[S.ACTIVE], sa[S.SEED],
            " ".join("%s=%d" % (f, len(sa[f])) for f in S.BLOCKS
                     if not whole(rows.get(f, []))),
            "".join("  %s excepted (%s)" % kv for kv in sorted(skip.items()))))
    print("\n".join(lines))
    cached = [t for t, d in zip((a_tag, b_tag), dirs) if (d / CACHED_MARKER).is_file()]
    if bad:
        print("k=%5d  FIRST INCONSISTENCY (%s vs %s):" % (bad[0], a_tag, b_tag))
        for line in bad[1]:
            print("         " + line)
        for tag in cached:
            print("         %s came from the original-result cache and has no snapshots; to get "
                  "them, run the original of the case again:\n"
                  "           python tools/wgd/cases.py run %s --both" % (tag, case))
    print("%d checkpoints, %d judged and equal, %d settled on one side only%s" % (
        len(ks), judged, one_sided, "" if bad is None else "; stopped at k=%d" % bad[0]))
    keep = {}
    for tag, cps in ((a_tag, ca), (b_tag, cb)):
        ks_kept = set() if bad is None else {k for k in (agreed, bad[0]) if k is not None}
        # a side that has no snapshot of the inconsistent checkpoint keeps its last one
        keep[tag] = (sorted(ks_kept), bad is not None and "rep" not in cps[str(bad[0])])
    result = {"a": a_tag, "b": b_tag, "ended": ended, "checkpoints": len(ks), "judged": judged,
              "one_sided": one_sided, "cached": cached,
              "first_inconsistency": None if bad is None else {"k": bad[0], "fields": bad[1]},
              "last_agreeing": agreed, "excepted": excepted, "keep": keep}
    (WORK / case / ("compare_%s_%s.json" % (a_tag, b_tag))).write_text(
        json.dumps(result, indent=1), encoding="utf-8")
    if prune:
        prune_snapshots(case, [result])
    return 0 if bad is None else 1


def prune_snapshots(case: str, results: list[dict]) -> None:
    """Delete every snapshot of the runs in `results` (compare results of one case) that none of
    them keeps: per run, the representatives of the checkpoints a result keeps, and last.sav when
    a result keeps it."""
    keep = {}
    for r in results:
        for tag, (ks, last) in r["keep"].items():
            k0, l0 = keep.get(tag, (set(), False))
            keep[tag] = (k0 | set(ks), l0 or last)
    for tag, (ks, last) in keep.items():
        d = WORK / case / tag
        cps = json.loads((d / "checkpoints.json").read_text(encoding="utf-8"))["checkpoints"]
        for k, c in cps.items():
            p = d / "snap" / c.get("rep", "")
            if c.get("rep") and int(k) not in ks and p.exists():
                p.unlink()
        p = d / "snap" / "last.sav"
        if p.exists() and not last:
            p.unlink()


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
