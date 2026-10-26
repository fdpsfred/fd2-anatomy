"""PROTOTYPE (throwaway) -- ticket "全集加入堆疊存取 key 與框架位移證據".

Check the stack keys emitted by proto_enum_raw.java (SLOAD / SSTORE rows -> S:<instr>:<R|W>,
stack DISP rows -> stack D:<instr>:<opidx>) against independent facts. Pure checks, no
classification:

  1. every row of enum_raw.tsv other than SLOAD / SSTORE equals, in order, the rows of the
     universe before the change (a copy of enum_raw.tsv made before re-running the enumerator,
     passed as the argument; skipped without it);
  2. operand census (operands.tsv): every dynamic operand whose objects contain ESP (or EBP in a
     function with MOV EBP,ESP), in an instruction that has LOAD/STORE p-code, either has an
     SLOAD/SSTORE row or is listed; every SLOAD/SSTORE operand is such an operand; the operands
     that carry a scalar are compared with the census gap count (operand_gaps.tsv, coverage
     "stack", non-DISP);
  3. each stack LOAD/STORE row of the instruction (is_stack=1) is accounted for: either its
     direction is covered by an SLOAD/SSTORE row of the same instruction, or it is listed by
     mnemonic as an access with no operand (implicit);
  4. the direction R/W agrees with Ghidra's operand reference type (frame_ghidra.tsv).

  python proto_stack_keys_check.py [<previous enum_raw.tsv>]   (exit 1 on any failed check)
"""
from __future__ import annotations

import collections
import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine"


def read_tsv(p: Path):
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main(argv: list[str]) -> int:
    bad = 0
    lines = (WS / "enum_raw.tsv").read_text(encoding="utf-8").splitlines()
    if argv:
        old = Path(argv[0]).read_text(encoding="utf-8").splitlines()
        kept = [ln for ln in lines if not ln.startswith(("SLOAD\t", "SSTORE\t"))]
        same = kept == old
        print(f"1. non-S rows identical to the previous universe: {same} ({len(kept)} vs {len(old)} lines)")
        bad += not same
    else:
        print("1. skipped (no previous universe given)")

    rows = read_tsv(WS / "enum_raw.tsv")
    s_rows = [r for r in rows if r["kind"] in ("SLOAD", "SSTORE")]
    s_ops = {(r["instr"], r["ord"]) for r in s_rows}
    ebp_funcs = {r["func"] for r in rows if r["kind"] == "FRAME" and r["text"].startswith("MOV EBP,ESP")}
    ldst_stack = collections.defaultdict(list)
    for r in rows:
        if r["kind"] in ("LOAD", "STORE") and r["is_stack"] == "1":
            ldst_stack[r["instr"]].append(r)
    disp_stack = {(r["instr"], r["ord"]) for r in rows if r["kind"] == "DISP" and r["is_stack"] == "1"}
    n_s = collections.Counter(r["kind"] for r in s_rows)
    print(f"   S: keys {len(s_rows)} (R {n_s['SLOAD']}, W {n_s['SSTORE']}) on {len(s_ops)} operands, "
          f"{len({r['func'] for r in s_rows})} functions; stack D: keys {len(disp_stack)}")
    dup = [k for k, v in collections.Counter((r["instr"], r["kind"]) for r in s_rows).items() if v > 1]
    print(f"   instructions with two operands giving the same S: key: {len(dup)} {dup[:5]}")
    bad += bool(dup)

    ops = read_tsv(WS / "operands.tsv")
    cand = {}
    for o in ops:
        if "DYN" not in o["optype"] or o["ldst"] == "0":
            continue
        regs = {x[2:] for x in o["objs"].split() if x.startswith("R:")}
        if "ESP" in regs or "SP" in regs or (o["func"] in ebp_funcs and "EBP" in regs):
            cand[(o["instr"], o["opidx"])] = o
    miss = [k for k in cand if k not in s_ops and k not in disp_stack]
    extra = [k for k in s_ops if k not in cand]
    print(f"2. census stack memory operands (dynamic, ESP/EBP-frame, instruction has LOAD/STORE): {len(cand)}")
    print(f"   without S: row: {len(miss)}")
    for k in miss[:20]:
        print(f"     {k[0]} op{k[1]} {cand[k]['text']}")
    print(f"   S: operands not in that census set: {len(extra)} {extra[:5]}")
    bad += bool(miss) + bool(extra)
    scal = {k for k in s_ops if k in cand and any(x.startswith("S:") for x in cand[k]["objs"].split())}
    gaps = read_tsv(WS / "operand_gaps.tsv")
    gap_ops = {(g["instr"], g["opidx"]) for g in gaps if g["coverage"] == "stack" and g["mnem"] != "LEA"}
    gap_lea = {(g["instr"], g["opidx"]) for g in gaps if g["coverage"] == "stack" and g["mnem"] == "LEA"}
    print(f"   S: operands carrying a scalar: {len(scal)}; census gap (stack, non-LEA): {len(gap_ops)}; "
          f"equal sets: {scal == gap_ops}")
    print(f"   stack D: keys equal to census gap (stack, LEA): {disp_stack == gap_lea} ({len(gap_lea)})")
    for k in sorted(gap_ops - scal)[:10]:
        print(f"     gap only: {k}")
    for k in sorted(scal - gap_ops)[:10]:
        print(f"     S: only: {k} {cand[k]['text']}")
    bad += (scal != gap_ops) + (disp_stack != gap_lea)
    noscal = [k for k in s_ops if k not in scal]
    print(f"   S: operands with no scalar (e.g. [ESP]): {len(noscal)}")

    dirs = collections.defaultdict(set)
    for r in s_rows:
        dirs[r["instr"]].add("R" if r["kind"] == "SLOAD" else "W")
    implicit = collections.Counter()
    unexplained = []
    for ins, lst in ldst_stack.items():
        have = dirs.get(ins, set())
        for r in lst:
            d = "R" if r["kind"] == "LOAD" else "W"
            if d in have:
                continue
            # an implicit access: the instruction's operands give no stack operand of this direction
            implicit[(r["mnem"], d)] += 1
    print("3. stack LOAD/STORE p-code not covered by an S: key of the same direction, by mnemonic:")
    for k, v in implicit.most_common():
        print(f"     {v:6d} {k}")
    # every instruction with an S: key must have a stack LOAD/STORE row of that direction
    for ins, ds in dirs.items():
        got = {"R" if r["kind"] == "LOAD" else "W" for r in ldst_stack.get(ins, [])}
        if not ds <= got:
            unexplained.append(ins)
    print(f"   S: keys without a matching stack LOAD/STORE row: {len(unexplained)} {unexplained[:5]}")
    bad += bool(unexplained)

    fg = read_tsv(WS / "frame_ghidra.tsv")
    want = {"R": "READ", "W": "WRITE", "RW": "READ_WRITE", "LEA": None}
    rt = collections.Counter()
    mism = []
    for r in fg:
        exp = want[r["rw"]]
        rt[(r["rw"], r["reftype"])] += 1
        if exp is not None and r["reftype"] != exp:
            mism.append(r)
    print("4. direction vs Ghidra operand reference type:")
    for k, v in sorted(rt.items()):
        print(f"     {v:6d} {k}")
    print(f"   mismatches: {len(mism)}")
    for r in mism[:20]:
        print(f"     {r['instr']} op{r['opidx']} {r['rw']} {r['reftype']} {r['text']}")
    bad += bool(mism)
    print("FAILED" if bad else "all checks passed")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
