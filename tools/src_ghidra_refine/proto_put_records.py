"""PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做" (redo).

Turn the judge's hand-written rows into judge_<func>.tsv and check that the keys are exactly
the function's worklist (no missing, no extra, no duplicate). It copies the judge's text as is;
it never fills in or changes a decision.

  python proto_put_records.py <func> <rows.txt>
    rows.txt: one row per line, key|class|target|basis|note[|range]
      range (optional): block-range reference whose start is this key, written by the judge as
      len=<key>[*<unit>] (the length is the value of that key, times unit bytes) or len=0x<n>
    -> workspace/src_ghidra_refine/judge/judge_<func>.tsv (judge column = "agent")
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
JUDGE = REPO / "workspace" / "src_ghidra_refine" / "judge"


def main(fn: str, src: str) -> int:
    rows = [l.rstrip("\n") for l in open(src, encoding="utf-8") if l.strip()]
    with (JUDGE / f"worklist_{fn}.tsv").open(encoding="utf-8") as f:
        wl = {r["key"] for r in csv.DictReader(f, delimiter="\t")}
    keys = [r.split("|")[0] for r in rows]
    bad = [r for r in rows if len(r.split("|")) not in (5, 6)]
    print(f"{fn}: rows {len(rows)} worklist {len(wl)} missing {sorted(wl - set(keys))} "
          f"extra {sorted(set(keys) - wl)} dup {len(keys) - len(set(keys))} malformed {len(bad)}")
    if bad or set(keys) != wl or len(keys) != len(set(keys)):
        return 1
    with (JUDGE / f"judge_{fn}.tsv").open("w", encoding="utf-8", newline="") as f:
        f.write("key\tclass\ttarget\tbasis\tjudge\tnote\trange\n")
        for r in rows:
            k, c, t, b, n, *rg = r.split("|")
            f.write("\t".join([k, c, t, b, "agent", n, rg[0] if rg else ""]) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
