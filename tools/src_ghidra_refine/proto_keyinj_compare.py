#!/usr/bin/env python3
"""proto_keyinj_compare.py -- PROTOTYPE (src-ghidra-refine 13): compare FD2 state across
proto_keyinj_run.py runs (e.g. normal vs turbo, run 1 vs run 2) at schedule checkpoints.

A checkpoint is a key count (KEYINJ progress in BDA 0040:00F0) at which the schedule idles,
e.g. the quiet gap before each end-turn. Every snapshot taken at that key count with the
play-active flag set is read; within a run they must all agree (the idle state is stable),
and across runs the turn, end code, RNG seed and the full runtime_char bytes must be equal.

Usage:
  python tools/src_ghidra_refine/proto_keyinj_compare.py --runs t3_n1 t3_n2 t3_t1 \
      --at 8 253 498 743
Exit 0 iff every checkpoint is present, stable and equal in every run.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "workspace" / "src_ghidra_refine" / "stall"


def checkpoint(tag, sent):
    run = BASE / tag
    t = json.loads((run / "timeline.json").read_text(encoding="utf-8"))
    states = []
    for s in t["snapshots"]:
        if s.get("sent") != sent or s.get("active") != 1 or "seed" not in s:
            continue
        rc = (run / "snap" / (s["snap"][:3] + ".runchar")).read_bytes()
        states.append(((s["turn"], s["end"], s["seed"], rc), s["bios_tick"]))
    return states


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--at", type=int, nargs="+", required=True, help="checkpoint key counts")
    ap.add_argument("--runs", nargs="+", required=True, help="run tags under stall/")
    args = ap.parse_args()
    ok = True
    for sent in args.at:
        ref = None
        for tag in args.runs:
            states = checkpoint(tag, sent)
            if not states:
                print("sent=%d %s: no settled snapshot" % (sent, tag))
                ok = False
                continue
            # settled = the trailing run of identical snapshots (the window may start while
            # the previous action is still finishing, e.g. the save still loading)
            st = states[-1][0]
            n = 0
            while n < len(states) and states[-1 - n][0] == st:
                n += 1
            line = "sent=%d %-8s settled=%d/%d ticks=%d..%d turn=%d end=%d seed=%04x " \
                   "runchar=%s(%dB)" % (sent, tag, n, len(states), states[-n][1],
                                        states[-1][1], st[0], st[1], st[2],
                                        hashlib.sha1(st[3]).hexdigest()[:10], len(st[3]))
            if n < 2:
                line += "  NOT SETTLED"
                ok = False
            if ref is None:
                ref = st
            elif st != ref:
                line += "  DIFFERS"
                ok = False
            print(line)
    print("ALL EQUAL" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
