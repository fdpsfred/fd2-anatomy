#!/usr/bin/env python3
"""proto_asmalign_insncmp.py -- PROTOTYPE (src-ghidra-refine 20): compare two dumps of
proto_asmalign_insncmp.java (original vs rebuild) function by function, instruction by
instruction: same offset from the entry, same length, same normalized text (mnemonic,
operands, symbols, in-function targets). The bytes may differ (reg,reg encodings); every
byte difference is listed so the reader sees which encodings changed.

A rebuild instruction past the original's last one is reported as "extra" (e.g. the
compiler's own RET after an aux body that already ends in RET -- unreachable, but listed).

Usage: python tools/src_ghidra_refine/proto_asmalign_insncmp.py <orig.tsv> <rebuild.tsv>
Exit 1 if any function differs in offset / length / text (extra trailing instructions alone
do not fail but are printed).
"""
import sys
from collections import OrderedDict


def load(p):
    d = OrderedDict()
    for line in open(p, encoding="utf-8"):
        fn, off, ln, txt, by = line.rstrip("\n").split("\t")
        d.setdefault(fn, []).append((int(off, 16), int(ln), txt, by))
    return d


def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    bad = 0
    for fn in a:
        xa, xb = a[fn], b.get(fn, [])
        diffs, enc = [], 0
        for i in range(max(len(xa), len(xb))):
            ia = xa[i] if i < len(xa) else None
            ib = xb[i] if i < len(xb) else None
            if ia is None:
                diffs.append("  extra  +%x %s [%s]" % (ib[0], ib[2], ib[3]))
                continue
            if ib is None or ia[:3] != ib[:3]:
                diffs.append("  DIFF   orig +%x/%d %s | rebuild %s" % (
                    ia[0], ia[1], ia[2], "-" if ib is None else "+%x/%d %s" % ib[:3]))
                bad += 1
            elif ia[3] != ib[3]:
                enc += 1
        status = "SAME" if not any(d.startswith("  DIFF") for d in diffs) else "DIFFERENT"
        print("%-48s %s  orig=%d rebuild=%d  byte-encoding differences=%d"
              % (fn, status, len(xa), len(xb), enc))
        for d in diffs[:12]:
            print(d)
        if len(diffs) > 12:
            print("  ... %d more" % (len(diffs) - 12))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
