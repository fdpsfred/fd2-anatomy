"""PROTOTYPE (throwaway) -- ticket "全集補上 LEA 位移與其他漏收的指令常數".

Join the operand census (operands.tsv, proto_operand_survey.java) with the universe
(enum_raw.tsv, proto_enum_raw.java) and report every operand that carries a constant or a
data address (operand objects S:/A:, excluding ADDR|CODE flow targets) but is covered by no
universe key. Pure measurement: shape buckets, counts, and examples; no classification.

Coverage of an operand:
  imm    an IMM row exists for (instr, opidx)                       -> key I:<instr>:<opidx>
  mem    the instruction has a non-stack memory row (LOAD/STORE/ABSR/ABSW, is_stack=0)
                                                                       -> key M:<instr>:<R|W>
  disp   a DISP row exists for (instr, opidx) (new key kind, once the enumerator emits it)
                                                                       -> key D:<instr>:<opidx>
  stack  the instruction has only stack memory rows (is_stack=1)    -> no key (by design)
  none   none of the above

  python proto_operand_gaps.py
    -> workspace/src_ghidra_refine/operand_gaps.tsv (one row per uncovered operand),
       summary on stdout
"""
from __future__ import annotations

import collections
import csv
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine"


def read_tsv(p: Path):
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main() -> int:
    imm, disp, mem, stk = set(), set(), set(), set()
    for r in read_tsv(WS / "enum_raw.tsv"):
        k = r["kind"]
        if k == "IMM":
            imm.add((r["instr"], r["ord"]))
        elif k == "DISP":
            # stack DISP rows are listed but get no key (same rule as stack memory rows)
            if r["is_stack"] == "1":
                stk.add(r["instr"])
            else:
                disp.add((r["instr"], r["ord"]))
        elif k in ("LOAD", "STORE", "ABSR", "ABSW"):
            (stk if r["is_stack"] == "1" else mem).add(r["instr"])
    ops = read_tsv(WS / "operands.tsv")
    cover = collections.Counter()
    gaps = []
    for r in ops:
        objs = r["objs"].split()
        if not any(o[:2] in ("S:", "A:") for o in objs):
            continue
        if "CODE" in r["optype"]:
            cover["flow target (ADDR|CODE)"] += 1
            continue
        key = (r["instr"], r["opidx"])
        if key in imm:
            how = "imm"
        elif key in disp:
            how = "disp"
        elif r["instr"] in mem:
            how = "mem"
        elif r["instr"] in stk:
            how = "stack"
        else:
            how = "none"
        cover[how] += 1
        if how in ("stack", "none"):
            gaps.append((how, r))
    print("operands carrying a constant / address, by coverage:")
    for k, v in cover.most_common():
        print(f"  {k:26s} {v}")
    shape = collections.defaultdict(list)
    for how, r in gaps:
        shp = " ".join(sorted({o.split(':')[0] for o in r["objs"].split()}))
        shape[(how, r["mnem"], r["optype"].replace(" ", ""), shp, r["ldst"] != "0")].append(r)
    print("\nuncovered operands by (coverage, mnemonic, optype, objects, has LOAD/STORE):")
    for k, rs in sorted(shape.items(), key=lambda kv: -len(kv[1])):
        ex = "; ".join(f"{x['instr']} {x['text']}" for x in rs[:3])
        print(f"  {len(rs):6d}  {k}  e.g. {ex}")
    out = WS / "operand_gaps.tsv"
    with out.open("w", encoding="utf-8", newline="") as fo:
        fo.write("coverage\tfunc\tinstr\topidx\tmnem\toptype\tobjs\tldst\ttext\n")
        for how, r in gaps:
            fo.write("\t".join([how, r["func"], r["instr"], r["opidx"], r["mnem"], r["optype"],
                                r["objs"], r["ldst"], r["text"]]) + "\n")
    print(f"\nwrote {len(gaps)} rows -> {out.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
