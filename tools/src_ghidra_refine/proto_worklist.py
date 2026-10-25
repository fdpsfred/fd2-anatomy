"""PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做" (redo).

List every universe key (non-stack memory access M:<instr>:<R|W>, immediate operand
I:<instr>:<opidx>, non-stack constant inside an address operand that accesses no memory (LEA)
D:<instr>:<opidx>) of the named functions, with the instruction text, so the judge can
walk them one by one. Pure listing: no classification, no evidence beyond the raw row.

  python proto_worklist.py <func> [<func> ...]
    -> workspace/src_ghidra_refine/judge/worklist_<func>.tsv, counts on stdout
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine"
RW = {"LOAD": "R", "STORE": "W", "ABSR": "R", "ABSW": "W"}


def main(funcs: list[str]) -> int:
    with (WS / "enum_raw.tsv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    out_dir = WS / "judge"
    out_dir.mkdir(parents=True, exist_ok=True)
    rc = 0
    for fn in funcs:
        keys: dict[str, dict] = {}
        for r in rows:
            if r["func"] != fn:
                continue
            if r["kind"] in RW and r["is_stack"] == "0":
                k = f"M:{r['instr']}:{RW[r['kind']]}"
            elif r["kind"] == "IMM":
                k = f"I:{r['instr']}:{r['ord']}"
            elif r["kind"] == "DISP" and r["is_stack"] == "0":
                k = f"D:{r['instr']}:{r['ord']}"
            else:
                continue
            keys.setdefault(k, r)
        if not keys:
            print(f"{fn}: not found in universe")
            rc = 1
            continue
        out = out_dir / f"worklist_{fn}.tsv"
        with out.open("w", encoding="utf-8", newline="") as fo:
            fo.write("key\tsize\tregs\tconsts\ttext\n")
            for k, r in sorted(keys.items(), key=lambda kv: (kv[0][2:10], kv[0])):
                fo.write(f"{k}\t{r['size']}\t{r['regs']}\t{r['consts']}\t{r['text']}\n")
        n = {c: sum(1 for k in keys if k[0] == c) for c in "MID"}
        print(f"{fn}: memory {n['M']}  immediate {n['I']}  lea-displacement {n['D']}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
