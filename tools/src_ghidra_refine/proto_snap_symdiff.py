#!/usr/bin/env python3
"""proto_snap_symdiff.py -- PROTOTYPE (src-ghidra-refine 20): list the data_fd2_* globals
whose bytes differ between two snapshots of two different executables (e.g. the original
and a rebuild), so a judge can see why the same call executes differently on the two sides.

Inputs per side: the proto_snapmap.py prefix (<p>.ram + <p>.layout.json) and a
proto_dump_data_symbols.java dump (name TAB static hex address) of that side's program.
A symbol's extent on each side = up to the next dumped symbol in the same object (capped
at --cap bytes); the compared length is the smaller of the two sides. Values that are
pointers legitimately differ between executables -- this script does not decide which;
it prints the bytes (first 16) and the differing byte count.

Usage: python tools/src_ghidra_refine/proto_snap_symdiff.py <prefA> <symsA> <prefB> <symsB>
       [--cap 4096]
"""
import argparse
import json


def side(prefix, syms, cap):
    lay = json.load(open(prefix + ".layout.json"))
    ram = open(prefix + ".ram", "rb").read()
    objs = lay["objects"]
    rows = []
    for line in open(syms):
        n, a = line.split()
        rows.append((int(a, 16), n))
    rows.sort()
    out = {}
    for i, (a, n) in enumerate(rows):
        o = next((o for o in objs if o["static_base"] <= a < o["static_base"] + o["size"]), None)
        if o is None:
            continue
        end = o["static_base"] + o["size"]
        if i + 1 < len(rows) and rows[i + 1][0] < end:
            end = rows[i + 1][0]
        ln = min(end - a, cap)
        rt = o["runtime_base"] + a - o["static_base"]
        out[n] = ram[rt:rt + ln]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pa"); ap.add_argument("sa"); ap.add_argument("pb"); ap.add_argument("sb")
    ap.add_argument("--cap", type=int, default=4096)
    a = ap.parse_args()
    A, B = side(a.pa, a.sa, a.cap), side(a.pb, a.sb, a.cap)
    common = sorted(set(A) & set(B))
    nd = 0
    for n in common:
        x, y = A[n], B[n]
        ln = min(len(x), len(y))
        d = sum(1 for i in range(ln) if x[i] != y[i])
        if d:
            nd += 1
            print("%-60s len=%-5d diff=%-5d A=%s B=%s" % (n, ln, d, x[:16].hex(), y[:16].hex()))
    print("# common=%d differing=%d onlyA=%d onlyB=%d" % (len(common), nd, len(set(A) - set(B)), len(set(B) - set(A))))


if __name__ == "__main__":
    main()
