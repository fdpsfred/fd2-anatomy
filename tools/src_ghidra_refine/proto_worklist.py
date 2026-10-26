"""PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做" (redo).

List every universe key (non-stack memory access M:<instr>:<R|W>, explicit stack memory operand
S:<instr>:<R|W>, immediate operand I:<instr>:<opidx>, constant inside an address operand that
accesses no memory (LEA) D:<instr>:<opidx>, stack or not) of the named functions, with the
instruction text, so the judge can walk them one by one. Pure listing: no classification.
For S: keys and stack D: keys the frame offset evidence is attached (frame_compare.tsv from
proto_frame_compare.py): frame = independent ESP tracking, offset relative to the function's
entry ESP with the return address at 0 ("idx" = index register taken as 0, "ind0" = after an
indirect call taken as purge 0); ghidra = Ghidra's stored stack reference; reason = why the two
differ or one is missing. A fragment entered with a live frame (shared tail) is normalized to its
own entry; other_walks gives the offsets seen from the functions that enter it.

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
SRW = {"SLOAD": "R", "SSTORE": "W"}


def main(funcs: list[str]) -> int:
    with (WS / "enum_raw.tsv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    frame = {}
    fc = WS / "frame_compare.tsv"
    if fc.exists():
        with fc.open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                frame[(r["instr"], r["opidx"])] = r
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
            elif r["kind"] in SRW:
                k = f"S:{r['instr']}:{SRW[r['kind']]}"
            elif r["kind"] == "DISP":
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
            fo.write("key\tsize\tregs\tconsts\tstack\tframe\tghidra\treason\tother_walks\ttext\n")
            for k, r in sorted(keys.items(), key=lambda kv: (kv[0][2:10], kv[0])):
                stk = r["is_stack"] if r["kind"] in SRW or r["kind"] == "DISP" else "0"
                fr = frame.get((r["instr"], r["ord"])) if stk == "1" else None
                if stk == "1" and not fr:
                    raise SystemExit(f"no frame evidence for {k}: run proto_frame_compare.py first")
                ev = ["", "", "", ""]
                if fr:
                    ev = [fr["indep"] + (f" ({fr['note']})" if fr["note"] else ""),
                          fr["ghidra"], fr["reason"], fr["other_walks"]]
                fo.write("\t".join([k, r["size"], r["regs"], r["consts"], stk] + ev + [r["text"]]) + "\n")
        n = {c: sum(1 for k in keys if k[0] == c) for c in "MSID"}
        nds = sum(1 for k, r in keys.items() if k[0] == "D" and r["is_stack"] == "1")
        print(f"{fn}: memory {n['M']}  stack {n['S']}  immediate {n['I']}  "
              f"lea-displacement {n['D'] - nds} (+ stack {nds})")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
