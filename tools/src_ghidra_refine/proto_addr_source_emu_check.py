"""PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做", redo item 2.

Checks proto_addr_source_emu.java's trace against the rule outcomes in addrsrc/keys.tsv, every
executed access, no sampling:
  rule    delta = addr - value(G at the access) - c must be 0 (no index) or a multiple of S
  direct  the accessed address must be the static operand moved to its runtime object
Lists every executed key with its access count, the distinct k = delta / S seen, and every
violation. Keys that ran are counted against all rule / direct keys of the functions that ran.

  python proto_addr_source_emu_check.py <trace.tsv>
"""
from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
AS = REPO / "workspace" / "src_ghidra_refine" / "addrsrc"


def main(trace: Path) -> int:
    keys = {}
    with (AS / "keys.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            keys[r["key"]] = r
    seen = defaultdict(lambda: {"n": 0, "k": set(), "bad": []})
    funcs = set()
    with trace.open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if not r["kind"]:
                continue
            k = f"M:{int(r['pc'], 16):08x}:{r['rw']}"
            kr = keys.get(k)
            if kr is None:
                raise SystemExit(f"{k}: traced as {r['kind']} but not an M: key")
            funcs.add(kr["func"])
            s = seen[k]
            s["n"] += 1
            if r["kind"] == "direct":
                if r["delta"] != "0":
                    s["bad"].append(f"{r['run']} addr={r['addr']}")
                continue
            if kr["outcome"] != "rule":
                raise SystemExit(f"{k}: traced as rule but outcome {kr['outcome']}")
            m = re.search(r"S=(\S+)", kr["detail"])
            d = int(r["delta"])
            if m.group(1) == "-":
                if d != 0:
                    s["bad"].append(f"{r['run']} addr={r['addr']} G={r['gval']} delta={d:#x}")
                s["k"].add(0)
            else:
                S = int(m.group(1), 16)
                if d % S:
                    s["bad"].append(f"{r['run']} addr={r['addr']} G={r['gval']} delta={d:#x} S={S:#x}")
                else:
                    s["k"].add(d // S)
    for kind in ("rule", "direct"):
        allk = [k for k, r in keys.items() if k[0] == "M" and r["func"] in funcs and r["outcome"] == kind]
        ran = [k for k in allk if k in seen]
        bad = [k for k in ran if seen[k]["bad"]]
        acc = sum(seen[k]["n"] for k in ran)
        print(f"{kind}: keys in the {len(funcs)} functions that ran {len(allk)}, executed {len(ran)}, "
              f"accesses {acc}, keys with a violation {len(bad)}")
        for k in bad:
            print(f"  VIOLATION {k} {keys[k]['func']} {keys[k]['detail']}")
            for b in seen[k]["bad"][:5]:
                print(f"    {b}")
    print("rule keys executed (key, func, detail, accesses, k values):")
    for k in sorted(seen):
        if keys[k]["outcome"] == "rule":
            ks = sorted(seen[k]["k"])
            ktxt = ",".join(map(str, ks[:12])) + ("..." if len(ks) > 12 else "")
            print(f"  {k}\t{keys[k]['func']}\t{keys[k]['detail'].split('  ')[0]}\t{seen[k]['n']}\tk={ktxt}")
    print("functions that ran: " + ", ".join(sorted(funcs)))
    return 1 if any(seen[k]["bad"] for k in seen) else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
