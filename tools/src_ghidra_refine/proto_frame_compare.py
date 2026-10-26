"""PROTOTYPE (throwaway) -- ticket "全集加入堆疊存取 key 與框架位移證據".

Compare, operand by operand, Ghidra's stack-frame offsets (frame_ghidra.tsv from
proto_enum_raw.java: stored stack references and CallDepthChangeInfo depth) with the independent
ESP tracking (frame_indep*.tsv from proto_frame_indep.java). Every stack operand of the universe
(S: keys and stack D: keys) is compared; nothing is sampled. Pure comparison, no classification.

For each operand (host function = Ghidra's function containing the instruction):
  indep    offset from the host's own walk (walker == host); "?" when unknown
  ghidra   the stored stack reference offset ("" when Ghidra stored none)
  cd       CallDepthChangeInfo depth before the instruction, compared with the host walk's ESP
  status   match / mismatch / ghidra-none / indep-unknown / both-missing
  reason   the instruction fact behind every non-match row (checked, not assumed):
             mismatch, indexed     Ghidra offset - indep offset is a whole multiple k of the scale
             ghidra-none, LEA      address-only operand
             ghidra-none, indexed  operand with an index register
             ghidra-none, ind0     ESP depends on an indirect call; Ghidra's depth is unknown there
             ghidra-none, other    nearest preceding CALL in the function and whether that callee
                                   leaves its own body on the way to its RET
             both-missing          base register does not hold a stack address at that point
  other    offsets from walks of other functions that reach the instruction, as walker=offset

Also prints the per-case summary the ticket asks for (EBP-frame functions, callees with RET n,
functions without SUB ESP, edges leaving a function body, fragments entered with a live frame).

  python proto_frame_compare.py
    -> workspace/src_ghidra_refine/frame_compare.tsv, summary on stdout (exit 1 on an
       unexplained row)
"""
from __future__ import annotations

import collections
import csv
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine"


def read_tsv(p: Path):
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main() -> int:
    g = {(r["instr"], r["opidx"]): r for r in read_tsv(WS / "frame_ghidra.tsv")}
    walks = collections.defaultdict(list)
    for r in read_tsv(WS / "frame_indep.tsv"):
        walks[(r["instr"], r["opidx"])].append(r)
    funcs = {r["func"]: r for r in read_tsv(WS / "frame_indep_funcs.tsv")}
    by_entry = {int(r["entry"], 16): r["func"] for r in funcs.values()}
    exits = read_tsv(WS / "frame_indep_exits.tsv")
    leaves_body = {r["walker"] for r in exits}
    calls = collections.defaultdict(list)          # host -> [(instr, target)]
    for r in read_tsv(WS / "enum_raw.tsv"):
        if r["kind"] == "STORE" and r["is_stack"] == "1":
            m = re.fullmatch(r"CALL 0x([0-9a-f]+)", r["text"])
            if m:
                calls[r["func"]].append((int(r["instr"], 16), int(m.group(1), 16)))
    for v in calls.values():
        v.sort()

    out_rows = []
    stat = collections.Counter()
    reason_stat = collections.Counter()
    cdstat = collections.Counter()
    by_func = collections.defaultdict(collections.Counter)
    unexplained = []
    for k, gr in g.items():
        host = gr["func"]
        own = [w for w in walks.get(k, []) if w["walker"] == host]
        other = [w for w in walks.get(k, []) if w["walker"] != host]
        if len({w["offset"] for w in own}) > 1:
            raise SystemExit(f"duplicate walk rows for {k}")
        ind = own[0]["offset"] if own else "?"
        esp = own[0]["esp"] if own else "?"
        ebp = own[0]["ebp"] if own else "?"
        note = own[0]["note"] if own else "not reached"
        gs = gr["stkref"]
        text = gr["text"]
        if "," in gs:
            st = "ghidra-multiple"
        elif ind == "?":
            st = "indep-unknown" if gs else "both-missing"
        elif gs == "":
            st = "ghidra-none"
        else:
            st = "match" if int(gs) == int(ind) else "mismatch"
        reason = ""
        if st == "mismatch":
            m = re.search(r"\*0x([0-9a-f]+)", text)
            d = int(gs) - int(ind)
            if "idx" in note and m and d % int(m.group(1), 16) == 0:
                reason = f"indexed; Ghidra = base+disp + k*scale, k={d // int(m.group(1), 16)}"
        elif st == "ghidra-none":
            if gr["rw"] == "LEA":
                reason = "address-only operand (LEA)"
            elif "idx" in note:
                reason = "indexed operand"
            elif "ind0" in note:
                reason = "after an indirect call"
            else:
                a = int(k[0], 16)
                prev = [t for (c, t) in calls.get(host, []) if c < a]
                if prev:
                    cal = by_entry.get(prev[-1], hex(prev[-1]))
                    reason = f"after CALL {cal} ({'leaves' if cal in leaves_body else 'stays in'} own body)"
                else:
                    reason = "no preceding CALL"
        elif st == "both-missing":
            mem = re.search(r"\[([^\]]*)\]", text)
            if esp != "?" and mem and "EBP" in mem.group(1) and "ESP" not in mem.group(1) and ebp == "?":
                reason = "EBP holds no stack address here"
        if st != "match" and not reason:
            unexplained.append((host, k, st, text))
        stat[st] += 1
        if reason:
            reason_stat[(st, re.sub(r"k=-?\d+|CALL \S+|\(leaves own body\)|\(stays in own body\)",
                                    lambda mm: mm.group(0) if "body" in mm.group(0) else "", reason).strip())] += 1
        by_func[host][st] += 1
        cd = gr["cd_depth"]
        if esp == "?" or cd == "?":
            cs = "cd-unknown" if cd == "?" else "indep-esp-unknown"
        else:
            cs = "cd-match" if int(cd) == int(esp) else "cd-mismatch"
        cdstat[cs] += 1
        out_rows.append([host, k[0], k[1], gr["rw"], gs, ind, cd, esp, st, cs, note, reason,
                         ",".join(sorted({f"{w['walker']}={w['offset']}" for w in other})), text])
    out_rows.sort(key=lambda r: (r[1], r[2]))
    with (WS / "frame_compare.tsv").open("w", encoding="utf-8", newline="") as fo:
        fo.write("host\tinstr\topidx\trw\tghidra\tindep\tcd_depth\tindep_esp\tstatus\tcd_status\tnote\treason\tother_walks\ttext\n")
        for r in out_rows:
            fo.write("\t".join(r) + "\n")

    print(f"stack operands compared: {len(out_rows)} in {len(by_func)} functions")
    for k, v in stat.most_common():
        print(f"  {k:18s} {v}")
    print("reasons of non-match rows:")
    for k, v in sorted(reason_stat.items(), key=lambda kv: -kv[1]):
        print(f"  {v:5d}  {k}")
    print(f"unexplained non-match rows: {len(unexplained)}")
    for u in unexplained[:20]:
        print(f"    {u}")
    print("CallDepthChangeInfo depth vs independent ESP:")
    for k, v in cdstat.most_common():
        print(f"  {k:18s} {v}")

    def case(name, fset):
        c = collections.Counter()
        for fn in fset:
            c.update(by_func.get(fn, {}))
        n_ops = sum(c.values())
        print(f"case {name}: {len(fset)} functions, {sum(1 for f in fset if f in by_func)} with stack operands, "
              f"{n_ops} operands {dict(c)}")
    facts = {fn: r["facts"] for fn, r in funcs.items()}
    case("EBP frame (COPY EBP <- ESP)", {f for f, x in facts.items() if "ebp-frame" in x})
    callees = collections.Counter()
    for x in facts.values():
        for p in x.split(" | "):
            if p.startswith("callee "):
                callees[p] += 1
    print("callees with a nonzero RET n (functions calling them):")
    for p, n in callees.most_common():
        print(f"  {n:5d}  {p}")
    for p in callees:
        case(f"calls {p}", {f for f, x in facts.items() if p in x.split(" | ")})
    hosts = set(by_func)
    case("hosts with no SUB ESP,imm", {f for f in hosts if "esp-lowered-without-store" not in facts.get(f, "")})
    ret_bad = {f: r["ret_esp"] for f, r in funcs.items() if any(not x.endswith("=0") for x in r["ret_esp"].split(",") if x)}
    no_ret = sorted(f for f, r in funcs.items() if not r["ret_esp"])
    print(f"functions whose own walk reaches a RET with ESP != 0: {len(ret_bad)}; without any reachable RET: {no_ret}")
    ent = collections.defaultdict(set)
    for r in exits:
        if r["to_is_entry"] == "1":
            ent[r["to_host"]].add((r["walker"], r["esp"]))
    print(f"edges leaving a function body: {len(exits)} (to a function entry {sum(r['to_is_entry'] == '1' for r in exits)}, "
          f"into a function body {sum(r['to_is_entry'] == '0' for r in exits)})")
    mid = collections.defaultdict(set)
    for r in exits:
        if r["to_is_entry"] == "0":
            mid[r["to"]].add(r["esp"])
    print(f"  mid-function targets: {len(mid)}, with one ESP value from every walker: "
          f"{sum(len(v) == 1 for v in mid.values())}")
    for t, v in sorted(mid.items()):
        if len(v) > 1:
            ws = sorted({(r['walker'], r['esp']) for r in exits if r['to'] == t})
            print(f"    {t} ({next(r['to_host'] for r in exits if r['to'] == t)}) reached with ESP {sorted(v)} by {ws}")
    bad = 0
    for fn, rets in sorted(ret_bad.items()):
        vals = {x.split("=")[1] for x in rets.split(",") if x}
        es = {e for _, e in ent.get(fn, ())}
        ok = len(vals) == 1 and "?" not in vals and es and all(e != "?" and int(e) == -int(next(iter(vals))) for e in es)
        bad += not ok
        print(f"  fragment {fn}: own RET ESP {sorted(vals)}, entered by {sorted(ent.get(fn, ()))} -> "
              f"{'consistent' if ok else 'INCONSISTENT'}")
    tails = [r for r in out_rows if r[12]]
    print(f"stack operands also reached by another function's walk: {len(tails)}")
    return 1 if unexplained or bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
