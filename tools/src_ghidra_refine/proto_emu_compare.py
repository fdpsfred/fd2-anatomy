#!/usr/bin/env python3
"""proto_emu_compare.py -- PROTOTYPE (src-ghidra-refine 05): compare two ProtoEmuDiff.java
outputs (original vs rebuild), run by run.

  behaviour  status, EAX (unless --void) and OUT(game) must be equal
  inputs     IN(game) must be CONSISTENT: a location read by both sides has the same
             value; a location read by one side only (codegen may read more or less, e.g.
             the original copies a whole table to the stack) is looked up in the other
             side's snapshot, which must hold the same value.  Locations whose symbol
             does not exist in the other program are counted as 'unresolved'.
  A run with inconsistent inputs is not a valid comparison (reported separately).

Usage:
  python tools/src_ghidra_refine/proto_emu_compare.py ORIG.tsv REB.tsv \
      --orig-prefix P --reb-prefix P --orig-syms S.tsv --reb-syms S.tsv [--void] [--ignore SYM]...
  (prefix = proto_snapmap.py output prefix: <prefix>.ram + <prefix>.layout.json;
   syms = proto_dump_data_symbols.java output)
Exit 0 iff every run has equal behaviour and consistent inputs.
"""
import argparse
import json
from collections import Counter


def load(p):
    rows = {}
    for line in open(p, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if len(f) < 6:
            continue
        rows[f[0]] = {"status": f[1], "eax": f[2], "steps": int(f[3]),
                      "out": parse(f[4]), "in": parse(f[5])}
    return rows


def parse(s):
    """'NAME:off=val,off=val, NAME2:...' -> {(NAME, off): val}"""
    d = {}
    for grp in s.split(" "):
        if not grp:
            continue
        name, _, body = grp.partition(":")
        for item in body.split(","):
            if item:
                off, _, val = item.partition("=")
                d[(name, int(off, 16))] = val
    return d


class Side:
    def __init__(self, prefix, syms):
        self.ram = open(prefix + ".ram", "rb").read()
        self.objs = json.load(open(prefix + ".layout.json"))["objects"]
        self.sym = {}
        for line in open(syms, encoding="utf-8"):
            n, _, a = line.rstrip("\n").partition("\t")
            if n:
                self.sym[n] = int(a, 16)

    def rt(self, a):
        for o in self.objs:
            if o["static_base"] <= a < o["static_base"] + o["size"]:
                return o["runtime_base"] + a - o["static_base"]
        return None

    def byte(self, name, off):
        """initial byte of NAME+off (or *OWNER+off) in this snapshot; None if unresolvable"""
        if name.startswith("*"):
            a = self.sym.get(name[1:])
            r = self.rt(a) if a is not None else None
            if r is None:
                return None
            p = int.from_bytes(self.ram[r:r + 4], "little")
            return self.ram[p + off]
        a = self.sym.get(name)
        r = self.rt(a + off) if a is not None else None
        return None if r is None else self.ram[r]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("orig")
    ap.add_argument("reb")
    ap.add_argument("--orig-prefix", required=True)
    ap.add_argument("--reb-prefix", required=True)
    ap.add_argument("--orig-syms", required=True)
    ap.add_argument("--reb-syms", required=True)
    ap.add_argument("--void", action="store_true", help="function returns void: EAX not compared")
    ap.add_argument("--ignore", action="append", default=[],
                    help="game symbol excluded from OUT (a reviewed equivalence exception, "
                         "e.g. scratch the original uses as a hand-rolled recursion stack)")
    args = ap.parse_args()
    a, b = load(args.orig), load(args.reb)
    for rows in (a, b):
        for r in rows.values():
            r["out"] = {k: v for k, v in r["out"].items() if k[0] not in args.ignore}
    sa, sb = Side(args.orig_prefix, args.orig_syms), Side(args.reb_prefix, args.reb_syms)
    keys = sorted(set(a) | set(b))
    beh_bad, in_bad, st, unresolved = [], [], Counter(), Counter()
    for k in keys:
        x, y = a.get(k), b.get(k)
        if x is None or y is None:
            beh_bad.append((k, "missing run"))
            continue
        st[x["status"].split("@")[0]] += 1
        diffs = []
        if x["status"] != y["status"]:
            diffs.append("status %s | %s" % (x["status"], y["status"]))
        if not args.void and x["eax"] != y["eax"]:
            diffs.append("eax %s | %s" % (x["eax"], y["eax"]))
        if x["out"] != y["out"]:
            ks = sorted(set(x["out"]) | set(y["out"]))
            diffs += ["out %s+%x: %s | %s" % (n, o, x["out"].get((n, o)), y["out"].get((n, o)))
                      for n, o in ks if x["out"].get((n, o)) != y["out"].get((n, o))][:6]
        if diffs:
            beh_bad.append((k, diffs))
        bad = []
        for (n, o) in set(x["in"]) | set(y["in"]):
            vx, vy = x["in"].get((n, o)), y["in"].get((n, o))
            if vx is not None and vy is not None:
                if vx != vy:
                    bad.append("%s+%x %s|%s" % (n, o, vx, vy))
                continue
            known, other = (vx, sb) if vx is not None else (vy, sa)
            if known.startswith("&"):
                unresolved["(pointer value)"] += 1
                continue
            v = other.byte(n, o)
            if v is None:
                unresolved[n] += 1
            elif "%02X" % v != known:
                bad.append("%s+%x %s|snapshot %02X" % (n, o, known, v))
        if bad:
            in_bad.append((k, sorted(bad)[:6]))
    print("runs=%d behaviour_match=%d behaviour_mismatch=%d input_inconsistent=%d status=%s"
          % (len(keys), len(keys) - len(beh_bad), len(beh_bad), len(in_bad), dict(st)))
    distinct = len({(r["eax"] if not args.void else "",
                     tuple(sorted((kk, v) for kk, v in r["out"].items() if "rng_seed" not in kk[0])))
                    for r in a.values()})
    print("distinct outcomes (excl. seed)=%d  steps orig %d..%d rebuild %d..%d" % (
        distinct, min(r["steps"] for r in a.values()), max(r["steps"] for r in a.values()),
        min(r["steps"] for r in b.values()), max(r["steps"] for r in b.values())))
    if unresolved:
        print("one-sided reads not resolvable in the other program:", dict(unresolved.most_common(8)))
    for k, d in beh_bad[:6]:
        print("BEHAVIOUR run %s: %s" % (k, d))
    for k, d in in_bad[:6]:
        print("INPUT run %s: %s" % (k, d))
    return 1 if beh_bad or in_bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
