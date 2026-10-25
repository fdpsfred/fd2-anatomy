"""PROTOTYPE (throwaway) -- ticket "立即數全集歸類試做".

Measures the immediate-operand universe produced by proto_imm_uses.java
(workspace/src_ghidra_refine/imm/imm_uses.tsv + edges.tsv):

  1. top-level split: fixup address / mechanical kinds / absolute DOS address / other values
  2. use-site groups for the other values: (family, subject); size and distinct-value distribution
  3. value domains: subjects merged through value-flow edges (store, call argument, return, compare);
     how many immediates reach a runtime_char field directly vs through a domain
  4. candidate mechanical rules for "plain numbers"

Usage: python proto_imm_groups.py [--top N]   (report to stdout + imm/groups.tsv, imm/domains.tsv)
"""
from __future__ import annotations

import argparse
import collections
import csv
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine" / "imm"

FAMILY = {
    "arg": "value", "cmp": "value", "store": "value", "ret": "value", "local": "value",
    "and": "mask", "or": "mask", "xor": "mask",
    "add": "arith", "sub": "arith", "mul": "arith", "div": "arith", "shift": "arith", "ptr": "arith",
}
# subjects that carry no identity and must not merge domains
GENERIC = ("?", "const", "stack", "ret:?ind", "param:?ind")
RC = "m:f:runtime_char."


def read(p: Path):
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def parts(subject: str):
    return [s for s in subject.split("|") if s]


def generic(s: str) -> bool:
    # no identity: an arbitrary expression, the stack frame, or memory based on such a thing
    return (s.startswith(GENERIC) or s.startswith("expr:") or s == "" or s.startswith("m:stack") or
            s.startswith("m:b:expr:") or s.startswith("m:b:?") or s.startswith("ptr:b:?") or
            s.startswith("ptr:b:expr:") or s.startswith("ptr:stack") or s.startswith("m:b:ptr:stack"))


class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[ra] = rb


def signed(v: int, size: int) -> int:
    bits = 8 * max(size, 1)
    return v - (1 << bits) if v >= 1 << (bits - 1) else v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=40)
    a = ap.parse_args()
    rows = read(WS / "imm_uses.tsv")
    edges = read(WS / "edges.tsv")
    print(f"universe {len(rows)}")

    # 1. top-level split
    top = collections.Counter()
    other = []
    for r in rows:
        if r["fixup"]:
            top["address (fixup)"] += 1
        elif r["mech"]:
            top["mech:" + r["mech"]] += 1
        elif r["op"] == "memaddr":
            top["absolute DOS address (no fixup)"] += 1
        else:
            other.append(r)
    top["other values"] = len(other)
    for k, v in top.most_common():
        print(f"  {k:36s} {v}")

    # 2. use-site groups
    unresolved = [r for r in other if r["op"] not in FAMILY]
    resolved = [r for r in other if r["op"] in FAMILY]
    print(f"\nother values: resolved use {len(resolved)}  unresolved {len(unresolved)}")
    print("  unresolved by op:", dict(collections.Counter(r["op"] for r in unresolved)))
    print("  resolved by family/op:", dict(collections.Counter(FAMILY[r["op"]] + "/" + r["op"] for r in resolved)))
    print("  how:", dict(collections.Counter(r["how"] for r in resolved)))
    groups = collections.defaultdict(list)
    for r in resolved:
        groups[(FAMILY[r["op"]], r["subject"])].append(r)
    size_hist = collections.Counter()
    for g in groups.values():
        n = len(g)
        size_hist["1" if n == 1 else "2-4" if n <= 4 else "5-19" if n <= 19 else "20-99" if n <= 99 else "100+"] += 1
    nvals = {k: len({r["value"] for r in g}) for k, g in groups.items()}
    print(f"\nuse-site groups: {len(groups)}")
    for fam in ("value", "mask", "arith"):
        ks = [k for k in groups if k[0] == fam]
        print(f"  {fam:6s} groups {len(ks):5d}  immediates {sum(len(groups[k]) for k in ks):6d}"
              f"  single-value groups {sum(1 for k in ks if nvals[k] == 1)}")
    print("  group size histogram:", dict(size_hist))
    sizes = sorted((len(g) for g in groups.values()), reverse=True)
    total = sum(sizes)
    acc, marks = 0, {}
    for i, n in enumerate(sizes, 1):
        acc += n
        for pct in (50, 80, 90, 95):
            if pct not in marks and acc * 100 >= pct * total:
                marks[pct] = i
    print("  groups needed to cover % of resolved immediates:", marks)
    kind = collections.Counter()
    for k, g in groups.items():
        s = k[1]
        kind["param" if s.startswith("param:") else "global" if s.startswith("m:g:") else
             "struct field" if s.startswith("m:f:") else "return value" if s.startswith("ret:") else
             "local" if s.startswith("local:") else "based memory" if s.startswith("m:b:") else "other"] += 1
    print("  groups by subject kind:", dict(kind))
    generic_g = [k for k in groups if all(generic(p) for p in parts(k[1]))]
    print(f"  groups with a generic subject (expr/?/stack): {len(generic_g)}"
          f"  immediates {sum(len(groups[k]) for k in generic_g)}")
    local_g = [k for k in groups if k[1].startswith("local:")]
    print(f"  groups keyed by a local variable: {len(local_g)}  immediates {sum(len(groups[k]) for k in local_g)}")
    with (WS / "groups.tsv").open("w", encoding="utf-8", newline="") as fo:
        fo.write("family\tsubject\tcount\tvalues\tops\tfuncs\n")
        for k, g in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            vals = collections.Counter(r["value"] for r in g)
            fo.write(f"{k[0]}\t{k[1]}\t{len(g)}\t{' '.join(f'{v}x{c}' for v, c in vals.most_common())}\t"
                     f"{','.join(sorted({r['op'] for r in g}))}\t{len({r['func'] for r in g})}\n")
    print(f"\ntop {a.top} groups:")
    for k, g in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:a.top]:
        vals = collections.Counter(r["value"] for r in g)
        print(f"  {len(g):5d} {k[0]:5s} {k[1][:70]:70s} vals={len(vals)} {' '.join(v for v, _ in vals.most_common(6))}")

    # 3. value domains
    for kinds, label in ((("store", "ret", "cmp"), "store+ret+cmp"), (("store", "ret", "cmp", "arg"), "all edges")):
        uf = UF()
        for e in edges:
            if e["kind"] not in kinds:
                continue
            ss = [s for s in parts(e["from"]) + parts(e["to"]) if not generic(s)]
            for s in ss[1:]:
                uf.union(ss[0], s)
        for k in groups:
            ps = [s for s in parts(k[1]) if not generic(s)]
            for s in ps[1:]:
                uf.union(ps[0], s)
        members = collections.defaultdict(set)
        for x in list(uf.p):
            members[uf.find(x)].add(x)
        dom_imm = collections.Counter()
        dom_of = {}
        for k, g in groups.items():
            if k[0] != "value":
                continue
            ps = [s for s in parts(k[1]) if not generic(s)]
            if not ps:
                continue
            d = uf.find(ps[0])
            dom_of[k] = d
            dom_imm[d] += len(g)
        big = sorted(dom_imm.items(), key=lambda kv: -len(members[kv[0]]))[:5]
        rc_direct = sum(len(g) for k, g in groups.items() if any(p.startswith(RC) for p in parts(k[1])))
        rc_dom = {d for d in dom_imm if any(m.startswith(RC) for m in members[d])}
        rc_via = sum(len(groups[k]) for k, d in dom_of.items() if d in rc_dom)
        print(f"\nvalue domains ({label}): domains holding value immediates {len(dom_imm)}"
              f" (value groups {len(dom_of)})")
        print(f"  largest domains by member subjects: " +
              "; ".join(f"{len(members[d])} subjects/{n} imm" for d, n in big))
        print(f"  runtime_char: immediates whose own subject is a field {rc_direct};"
              f" in a domain containing a field {rc_via} ({len(rc_dom)} domains)")
        if label == "store+ret+cmp":
            with (WS / "domains.tsv").open("w", encoding="utf-8", newline="") as fo:
                fo.write("domain\timmediates\tvalues\tsubjects\n")
                for d, n in dom_imm.most_common():
                    vals = collections.Counter()
                    for k, dd in dom_of.items():
                        if dd == d:
                            vals.update(r["value"] for r in groups[k])
                    fo.write(f"{d}\t{n}\t{' '.join(v for v, _ in vals.most_common())}\t{' '.join(sorted(members[d]))[:4000]}\n")
            single = [d for d, n in dom_imm.items() if n == 1]
            print(f"  domains with exactly one immediate: {len(single)}")

    # 3b. directional field linking: parameters forward (store / compare / pass on), return values backward
    fwd = collections.defaultdict(set)
    for e in edges:
        fr = [s for s in parts(e["from"]) if not generic(s)]
        to = [s for s in parts(e["to"]) if not generic(s)]
        if e["kind"] in ("store", "arg"):
            for f in fr:
                fwd[f].update(to)
        elif e["kind"] == "cmp":
            for f in fr:
                fwd[f].update(to)
            for t in to:
                fwd[t].update(fr)
        elif e["kind"] == "ret":
            for t in to:
                fwd[t].update(fr)

    def reach(s, depth, seen):
        if s.startswith(RC):
            return {s}
        if depth > 4 or s in seen:
            return set()
        seen.add(s)
        out = set()
        for t in fwd.get(s, ()):
            out |= reach(t, depth + 1, seen)
        return out

    for maxd in (0, 1, 4):
        linked = collections.Counter()
        n = 0
        for k, g in groups.items():
            fs = set()
            for p in parts(k[1]):
                if generic(p):
                    continue
                if p.startswith(RC):
                    fs.add(p)
                elif maxd > 0:
                    fs |= {x for x in reach(p, 5 - maxd, set())}
            if fs:
                n += len(g)
                for f in fs:
                    linked[f] += len(g)
        print(f"  directional link depth<={maxd}: immediates tied to runtime_char fields {n}"
              f" (fields {len(linked)})")
        if maxd == 4:
            print("   ", ", ".join(f"{f[len(RC):]}:{c}" for f, c in linked.most_common(25)))

    # 4. candidate plain-number rules (counted, overlapping rules reported in order of application)
    rule = collections.Counter()
    for r in resolved:
        v = signed(int(r["value"], 16), int(r["size"] or 4))
        fam = FAMILY[r["op"]]
        if fam == "arith" and r["op"] in ("add", "sub") and abs(v) == 1:
            rule["R1 add/sub +-1 (increment/decrement)"] += 1
        elif fam == "arith" and r["op"] in ("add", "sub", "ptr"):
            rule["R2 add/sub other (offset / scale step)"] += 1
        elif fam == "arith" and r["op"] in ("mul", "div"):
            rule["R3 mul/div (stride, unit conversion)"] += 1
        elif fam == "mask":
            rule["R4 mask (and/or/xor)"] += 1
        elif fam == "value" and r["op"] == "cmp" and r["subject"].startswith("local:"):
            rule["R5 compare with a local (loop bound, counter)"] += 1
        elif fam == "value" and v in (0, 1, -1) and r["op"] in ("store", "local", "ret"):
            rule["R6 store/return/init of 0, 1, -1"] += 1
        elif fam == "value" and r["op"] == "arg":
            rule["R7 call argument"] += 1
        elif fam == "value" and r["op"] == "cmp":
            rule["R8 compare with a field/global/param/return"] += 1
        else:
            rule["R9 other value use"] += 1
    print("\nrule buckets (disjoint, first match):")
    for k, v in sorted(rule.items()):
        print(f"  {k:48s} {v}")

    # 5. constant-kind probes: simple observable signatures, counted over the other values (overlapping)
    def callee(r):
        return r["subject"].split("#")[0][len("param:"):] if r["subject"].startswith("param:") else ""
    probes = {
        "VGA address 0xA0000-0xAFFFF (no fixup)": lambda r: 0xA0000 <= int(r["value"], 16) <= 0xAFFFF,
        "I/O port (outp/inp argument 0)": lambda r: callee(r) in ("outp", "inp", "outpw", "inpw") and r["subject"].endswith("#0"),
        "byte count (malloc/memset/memmove/memcpy size)": lambda r: (callee(r) == "malloc" and r["subject"].endswith("#0")) or
            (callee(r) in ("memset", "memmove", "memcpy") and r["subject"].endswith("#2")),
        "time (fd2_delay_ms / fd2_wait_n_bios_ticks)": lambda r: callee(r) in ("fd2_delay_ms", "fd2_wait_n_bios_ticks"),
        "subject named *key* (input codes)": lambda r: "key" in r["subject"].lower(),
        "subject named *chapter_id*": lambda r: "chapter_id" in r["subject"],
        "subject named *sfx* / *sequence* (sound)": lambda r: "sfx" in r["subject"].lower() or "sequence" in r["subject"].lower(),
        "fd2_display_dialog_scene arguments": lambda r: callee(r) == "fd2_display_dialog_scene",
        "fd2_cutscene_event_trigger argument 0": lambda r: r["subject"] == "param:fd2_cutscene_event_trigger#0",
        "fd2_load_dat_resource arguments": lambda r: callee(r) == "fd2_load_dat_resource",
        "runtime_char field subject": lambda r: any(p.startswith(RC) for p in parts(r["subject"])),
        "mul/div (stride, scale)": lambda r: r["op"] in ("mul", "div"),
        "add/sub on a based pointer or buffer (offset)": lambda r: r["op"] in ("add", "sub", "ptr"),
    }
    print("\nconstant-kind probes over other values (overlapping):")
    for name, fn in probes.items():
        hit = [r for r in other if fn(r)]
        print(f"  {name:52s} {len(hit):5d}  groups {len({(r['op'], r['subject']) for r in hit})}")


if __name__ == "__main__":
    main()
