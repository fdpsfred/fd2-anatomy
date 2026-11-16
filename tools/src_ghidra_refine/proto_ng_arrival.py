#!/usr/bin/env python3
"""proto_ng_arrival.py -- PROTOTYPE (src-ghidra-refine 22): find where a probe run reached the
battlefield.

A probe run (proto_keyinj_run.py --stream, one Enter every N ticks) is decoded snapshot by
snapshot with proto_t2b_state's readers (original: src/include/ vaddrs; rebuild: its wlink map).
Per keys-read group it prints chapter, play-active flag, runtime_char block length and seed;
the arrival point is the first group whose snapshot has play_active == 1 and a non-empty
runtime_char block -- the replay harness's at_battlefield test (play_active alone is also 1 on
the title screen). Only reports; the schedule's K is chosen by the reader.

Usage:
  python tools/src_ghidra_refine/proto_ng_arrival.py --tag ng_po --side o
  python tools/src_ghidra_refine/proto_ng_arrival.py --tag ng_pr --side r --exe X.EXE --map X.MAP
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import proto_t2b_state as t2b        # noqa: E402
import proto_wgd_sym as sym          # noqa: E402
from expect import LEImage           # noqa: E402  (path set by proto_wgd_orig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--side", choices=["o", "r"], required=True)
    ap.add_argument("--exe")
    ap.add_argument("--map")
    args = ap.parse_args()
    if args.side == "o":
        read = t2b.reader_orig(LEImage(t2b.wo.LE))
    else:
        if not (args.exe and args.map):
            raise SystemExit("--side r needs --exe and --map")
        syms, ro = sym.read_map(args.map)
        read = t2b.reader_rebuild(syms, LEImage(args.exe), ro)
    groups = t2b.collect(args.tag, read)
    arrival = None
    for k in sorted(groups):
        rows = groups[k]
        seen = sorted({(r["chapter"], r["active"], len(r["RUNCHAR"]), r["seed"]) for r in rows})
        print("read=%4d  %d snaps  %s" % (k, len(rows), "  ".join(
            "ch %d act %d runchar %d seed %04x" % s for s in seen)))
        if arrival is None and any(r["active"] == 1 and r["RUNCHAR"] for r in rows):
            arrival = k
    print("arrival (first keys-read group at the battlefield): %s" % arrival)
    return 0 if arrival is not None else 1


if __name__ == "__main__":
    sys.exit(main())
