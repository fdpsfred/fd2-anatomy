#!/usr/bin/env python3
"""proto_func_io_cmp.py -- PROTOTYPE (src-ghidra-refine 20): compare two outputs of
proto_func_io_diff.java (original vs one rebuild variant) case by case: status, EAX, the
callee-saved registers, ESP delta, every output-region hash and every global must be equal.
The instruction count (steps) is printed, never compared (the portable C is not meant to
match it). Every differing field is listed; nothing is filtered.

Usage: python tools/src_ghidra_refine/proto_func_io_cmp.py <orig out.tsv> <variant out.tsv>
Exit 1 if any case differs.
"""
import sys


def load(p):
    d = {}
    for line in open(p):
        f = line.rstrip("\n").split("\t")
        name, status = f[0], f[1]
        kv = {"status": status}
        for x in f[2:]:
            k, v = x.split("=", 1)
            kv[k] = v
        d[name] = kv
    return d


def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    bad = 0
    for name in a:
        x, y = a[name], b.get(name)
        if y is None:
            print("%-22s MISSING in variant" % name)
            bad += 1
            continue
        diffs = [k for k in sorted(set(x) | set(y)) if k != "steps" and x.get(k) != y.get(k)]
        print("%-22s %s  steps %s / %s%s" % (name, "SAME" if not diffs else "DIFF", x.get("steps"), y.get("steps"),
              "".join("\n    %s: %s | %s" % (k, x.get(k), y.get(k)) for k in diffs)))
        bad += bool(diffs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
