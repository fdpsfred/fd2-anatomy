#!/usr/bin/env python3
"""proto_speed_calls_cmp.py -- PROTOTYPE (src-ghidra-refine 20): compare two per-call logs of
proto_speed_emu.java (<out.tsv>.calls; original vs rebuild) for the tracked functions.

A call is identified by (function, fingerprint) -- the argument values / pointed-to data the
judge chose to fingerprint. Checks, per function:
  * every fingerprint seen on both sides: each side's calls with it have one (ins, rep) value,
    and the two sides' values are equal -> "same";
  * fingerprints seen on one side only are listed with their counts (different input: the
    two snapshots drew different things there; not a count mismatch).
Exit 1 if any common fingerprint has unequal or non-unique counts.

Usage: python tools/src_ghidra_refine/proto_speed_calls_cmp.py <a.calls> <b.calls>
"""
import sys
from collections import defaultdict


def load(p):
    d = defaultdict(lambda: defaultdict(list))
    for line in open(p):
        if line.startswith("#"):
            continue
        fn, seq, frame, fp, ins, rep = line.rstrip("\n").split("\t")
        d[fn][fp].append((int(ins), int(rep)))
    return d


def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    bad = 0
    for fn in sorted(set(a) | set(b)):
        fa, fb = a.get(fn, {}), b.get(fn, {})
        common = sorted(set(fa) & set(fb))
        same = 0
        for fp in common:
            va, vb = set(fa[fp]), set(fb[fp])
            if len(va) == 1 and va == vb:
                same += 1
            else:
                bad += 1
                print("  MISMATCH %s %s: a=%s b=%s" % (fn, fp, sorted(va), sorted(vb)))
        na = sum(len(fa[f]) for f in fa)
        nb = sum(len(fb[f]) for f in fb)
        ca = sum(len(fa[f]) for f in common)
        cb = sum(len(fb[f]) for f in common)
        print("%-36s calls a=%d b=%d | common fingerprints %d (%d / %d calls), equal counts %d"
              % (fn, na, nb, len(common), ca, cb, same))
        for side, fx, fy in (("a", fa, fb), ("b", fb, fa)):
            only = [f for f in fx if f not in fy]
            for f in only:
                print("    only %s: %s x%d %s" % (side, f, len(fx[f]), sorted(set(fx[f]))))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
