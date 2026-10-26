"""PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做", redo item 3.

Roll-call over the judge's records: every universe key of every function the records touch must
carry the judge's decision and the asm locations it rests on. The script only checks facts about
the records; it never fills in or changes a decision.

Universe keys (from enum_raw.tsv)
  M:<instr>:<R|W>   non-stack memory access (register pointer or direct operand)
  S:<instr>:<R|W>   explicit stack memory operand
  I:<instr>:<op>    immediate operand
  D:<instr>:<op>    constant inside an address operand of an instruction that accesses no memory
                    (LEA); stack ones are counted apart

Records: <dir>/judge_*.tsv with columns key class target basis judge note [range]
  class   closed vocabulary below; adding a class is an explicit change to this script
  basis   comma list of instruction addresses or addr-addr ranges the decision rests on
  judge   who decided ("agent", a person); "script" only for the closed fact list
  range   block-range reference whose start is this key: len=<key>[*<unit>] (length = value of
          that key times unit bytes) or len=0x<n>

Checks (each failure is listed; any failure -> exit 1)
  - key in the universe (stale otherwise), recorded once across all files
  - class in the vocabulary; target, judge, basis non-empty
  - every basis address is an instruction start (rollcall/instr_addrs.tsv from
    proto_instr_addrs.java), ranges ascending
  - closed fact list, both directions: an I: key is fact_fixup / fact_stack_adj /
    fact_chk_stack / fact_ret_n exactly when imm/imm_uses.tsv (or the RET mnemonic) says so
  - judge = "script" only on fact classes
  - range: the length key is in the universe, recorded, decided, and in the same function
  - every universe key of a function that has any record is recorded (no partial functions)
Report: per key kind, universe / decided / pending / fact / unrecorded counts; block ranges.

  python proto_rollcall.py [<records dir>]   (default workspace/src_ghidra_refine/judge)
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine"
RW = {"LOAD": "R", "STORE": "W", "ABSR": "R", "ABSW": "W"}

DECIDED = {"struct_field", "array_elem", "field_selector", "global", "local_var", "stack_param",
           "local_array_elem", "spill", "named_const", "plain_value", "flag_value", "field_offset",
           "stride_part", "compiler_idiom", "block_range"}
PENDING = {"needs_callee", "needs_review"}
FACT = {"fact_fixup", "fact_stack_adj", "fact_chk_stack", "fact_ret_n"}
MECH_FACT = {"stack_adj": "fact_stack_adj", "chk_frame": "fact_chk_stack"}
ADDR = re.compile(r"^([0-9a-fA-F]{1,8})(?:-([0-9a-fA-F]{1,8}))?$")
RANGE = re.compile(r"^len=(?:(0x[0-9a-fA-F]+)|([MSID]:[0-9a-f]{8}:[RW0-9])(?:\*(\d+))?)$")


def read_tsv(p: Path):
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def universe():
    keys = {}
    for r in read_tsv(WS / "enum_raw.tsv"):
        if r["kind"] in RW and r["is_stack"] == "0":
            k = f"M:{r['instr']}:{RW[r['kind']]}"
        elif r["kind"] == "IMM":
            k = f"I:{r['instr']}:{r['ord']}"
        elif r["kind"] in ("SLOAD", "SSTORE"):
            k = f"S:{r['instr']}:{'R' if r['kind'] == 'SLOAD' else 'W'}"
        elif r["kind"] == "DISP":
            k = f"D:{r['instr']}:{r['ord']}"
        else:
            continue
        keys.setdefault(k, r)
    return keys


def main(rec_dir: Path) -> int:
    uni = universe()
    instr = {int(r["addr"], 16) for r in read_tsv(WS / "rollcall" / "instr_addrs.tsv")}
    imm = {r["key"]: r for r in read_tsv(WS / "imm" / "imm_uses.tsv")}
    fails: list[str] = []
    recs: dict[str, dict] = {}
    files = sorted(rec_dir.glob("judge_*.tsv"))
    for jf in files:
        for r in read_tsv(jf):
            r = {k: (v or "").rstrip("\r") for k, v in r.items()}
            k = r["key"]
            where = f"{jf.name} {k}"
            if k in recs:
                fails.append(f"{where}: duplicate (also in {recs[k]['_file']})")
                continue
            r["_file"] = jf.name
            recs[k] = r
            if k not in uni:
                fails.append(f"{where}: stale, not in the universe")
            c = r["class"]
            if c not in DECIDED | PENDING | FACT:
                fails.append(f"{where}: class {c!r} not in the vocabulary")
            for col in ("target", "judge", "basis"):
                if not r.get(col):
                    fails.append(f"{where}: empty {col}")
            if r.get("judge") == "script" and c not in FACT:
                fails.append(f"{where}: judge 'script' on non-fact class {c}")
            for tok in filter(None, (t.strip() for t in r.get("basis", "").split(","))):
                m = ADDR.match(tok)
                if not m:
                    fails.append(f"{where}: basis token {tok!r} is not an address or range")
                    continue
                lo = int(m.group(1), 16)
                hi = int(m.group(2), 16) if m.group(2) else lo
                for a in (lo, hi):
                    if a not in instr:
                        fails.append(f"{where}: basis {a:08x} is not an instruction start")
                if hi < lo:
                    fails.append(f"{where}: basis range {tok} descending")
            # closed fact list, both directions (immediates only)
            if k.startswith("I:") and k in uni:
                want = None
                ev = imm.get(k)
                if ev is None:
                    fails.append(f"{where}: no immediate evidence row in imm_uses.tsv")
                else:
                    if ev["fixup"]:
                        want = "fact_fixup"
                    elif ev["mech"] in MECH_FACT:
                        want = MECH_FACT[ev["mech"]]
                    elif uni[k]["mnem"] == "RET":
                        want = "fact_ret_n"
                if want and c != want:
                    fails.append(f"{where}: closed-list fact {want} recorded as {c}")
                if c in FACT and c != want:
                    fails.append(f"{where}: class {c} but the instruction facts say {want or 'no closed fact'}")
            elif c in FACT:
                fails.append(f"{where}: fact class {c} on a non-immediate key")
    # ranges (after all records are loaded)
    ranges = []
    for k, r in recs.items():
        rg = r.get("range", "")
        if not rg:
            continue
        where = f"{r['_file']} {k}"
        m = RANGE.match(rg)
        if not m:
            fails.append(f"{where}: range {rg!r} malformed")
            continue
        if m.group(1):
            ranges.append((k, f"{int(m.group(1), 16)} bytes (literal)"))
            continue
        lk, unit = m.group(2), int(m.group(3) or 1)
        if lk not in uni:
            fails.append(f"{where}: range length key {lk} not in the universe")
            continue
        if lk not in recs:
            fails.append(f"{where}: range length key {lk} not recorded")
        elif recs[lk]["class"] in PENDING:
            fails.append(f"{where}: range length key {lk} still pending ({recs[lk]['class']})")
        if k in uni and uni[lk]["func"] != uni[k]["func"]:
            fails.append(f"{where}: range length key {lk} is in {uni[lk]['func']}, not {uni[k]['func']}")
        if lk.startswith("I:"):
            ranges.append((k, f"{int(uni[lk]['consts'], 16) * unit} bytes (= {lk} 0x{uni[lk]['consts']} * {unit})"))
        else:
            ranges.append((k, f"dynamic: value of {lk} * {unit} bytes"))
    # no partial functions
    funcs = {uni[k]["func"] for k in recs if k in uni}
    by_func = defaultdict(list)
    for k, r in uni.items():
        by_func[r["func"]].append(k)
    for fn in sorted(funcs):
        miss = [k for k in by_func[fn] if k not in recs]
        if miss:
            fails.append(f"{fn}: {len(miss)} universe keys unrecorded, e.g. {', '.join(sorted(miss)[:5])}")

    print(f"record files {len(files)}, records {len(recs)}, functions {len(funcs)}")
    print("kind    universe  recorded  decided  pending  fact  unrecorded")
    for kind, test in (("M", lambda k, r: k[0] == "M"), ("S", lambda k, r: k[0] == "S"),
                       ("I", lambda k, r: k[0] == "I"),
                       ("D", lambda k, r: k[0] == "D" and r["is_stack"] == "0"),
                       ("D-stk", lambda k, r: k[0] == "D" and r["is_stack"] == "1")):
        ks = [k for k, r in uni.items() if test(k, r)]
        cl = Counter(recs[k]["class"] for k in ks if k in recs)
        dec = sum(n for c, n in cl.items() if c in DECIDED)
        pen = sum(n for c, n in cl.items() if c in PENDING)
        fac = sum(n for c, n in cl.items() if c in FACT)
        rec = sum(cl.values())
        print(f"{kind:6} {len(ks):9} {rec:9} {dec:8} {pen:8} {fac:5} {len(ks) - rec:11}")
    pend = [(k, recs[k]["class"]) for k in sorted(recs) if recs[k]["class"] in PENDING]
    print(f"pending decisions {len(pend)}" + (": " + ", ".join(f"{k} ({c})" for k, c in pend[:8]) + (" ..." if len(pend) > 8 else "") if pend else ""))
    print(f"block ranges {len(ranges)}")
    for k, t in ranges:
        print(f"  {k}: {t}")
    print(f"failures {len(fails)}")
    for f in fails:
        print("  FAIL " + f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else WS / "judge"))
