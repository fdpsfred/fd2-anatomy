"""PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做", redo item 2.

Joins proto_addr_source.java's output (addrsrc/addr_src.tsv) with the universe (enum_raw.tsv)
and applies the strict address-source rule to every non-stack memory key (M:) and every
non-stack LEA displacement key (D:):

  direct     the key is a direct static operand AND a label sits at the address AND no other
             symbol lies inside the accessed bytes (addrsrc/abs_neighbors.tsv from
             proto_abs_neighbors.java) AND the address is not strictly inside a defined data
             item that starts elsewhere: the fact is that label
  rule       pointer form = G + S*idx + c with exactly one G term (coef 1), no A / STK term,
             at most one index term with coef S > 0, and 0 <= c < S (no index: c >= 0); an
             opaque index (O term) must have S > 1, because with S = 1 the instruction facts
             cannot tell which of G and the opaque value is the pointer (a J induction term is a
             constant step, so S = 1 is allowed for it)
  n/a:<why>  anything else; the key goes to the judge with no recorded source
  D: keys never get "rule": a LEA result is not necessarily an address (LEA EAX,[EDX+1] on a
  count); when it is dereferenced its constant is already inside the M: key's form.

Every key must be matched to exactly one analysed access (else the script fails). Also writes
the judge comparison sheet for the judged functions (judge/judge_*.tsv): every M:/D: key with the
rule outcome next to the judge's class / target / note, for per-row comparison by the judge.

  python proto_addr_source_report.py [--keep]
    -> addrsrc/keys.tsv, addrsrc/judge_compare.tsv, report on stdout
  --keep reads the measurement-only variant addr_src_keep.tsv (CALL keeps ESI/EDI/EBP) and
  writes keys_keep.tsv / judge_compare_keep.tsv
"""
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine"
AS = WS / "addrsrc"

TERM = re.compile(r"(?:(-?\d+)\*)?([GAOJ]:[^ ]+|STK)")


def parse(form: str):
    if form in ("TOP", "UNREACHED"):
        return None
    parts = form.split(" + ")
    terms = {}
    for p in parts[:-1]:
        m = TERM.fullmatch(p)
        if not m:
            raise SystemExit(f"bad term {p!r} in {form!r}")
        terms[m.group(2)] = int(m.group(1) or 1)
    c = parts[-1]
    c = -int(c[3:], 16) if c.startswith("-0x") else int(c, 16)
    return terms, c


def rule(form: str) -> tuple[str, str]:
    """-> (outcome, detail)"""
    if form == "TOP":
        return "n/a:join", ""
    if form == "UNREACHED":
        return "n/a:unreached", ""
    terms, c = parse(form)
    g = [k for k in terms if k.startswith("G:")]
    a = [k for k in terms if k.startswith("A:")]
    idx = [k for k in terms if k[0] in "OJ"]
    if "STK" in terms:
        return "n/a:stack-derived", ""
    if a and not g:
        return ("n/a:static+index" if idx else "n/a:static-const"), ""
    if not g:
        return "n/a:no-global", ""
    if len(g) > 1 or a:
        return "n/a:multi-base", ""
    if terms[g[0]] != 1:
        return "n/a:global-scaled", ""
    if len(idx) > 1:
        return "n/a:multi-index", ""
    if idx:
        s = terms[idx[0]]
        if s <= 0:
            return "n/a:neg-stride", ""
        if idx[0][0] == "O" and s == 1:
            return "n/a:unscaled-index", ""
        if not 0 <= c < s:
            return "n/a:c-range", f"S=0x{s:x} c={c:#x}"
        return "rule", f"G={g[0][2:]} S=0x{s:x} c=0x{c:x} idx={idx[0][0]}"
    if c < 0:
        return "n/a:c-range", f"c={c:#x}"
    return "rule", f"G={g[0][2:]} S=- c=0x{c:x}"


def main(sfx: str) -> int:
    with (WS / "enum_raw.tsv").open(encoding="utf-8") as f:
        uni = list(csv.DictReader(f, delimiter="\t"))
    with (AS / f"addr_src{sfx}.tsv").open(encoding="utf-8") as f:
        src = list(csv.DictReader(f, delimiter="\t"))
    # p-code LOAD/STORE rows per instruction, in p-code order, on both sides
    mine_ls = defaultdict(list)
    mine_abs = defaultdict(list)
    mine_disp = {}
    for r in src:
        if r["kind"] in ("LOAD", "STORE"):
            mine_ls[r["instr"]].append(r)
        elif r["kind"] in ("ABSR", "ABSW"):
            mine_abs[r["instr"]].append(r)
        else:
            mine_disp[r["instr"]] = r
    uni_ls = defaultdict(list)
    for r in uni:
        if r["kind"] in ("LOAD", "STORE"):
            uni_ls[r["instr"]].append(r)
    keys: dict[str, list] = defaultdict(list)   # key -> [(form, item, text, func)]
    for ins, rows in uni_ls.items():
        mine = mine_ls.get(ins, [])
        if len(mine) != len(rows):
            raise SystemExit(f"{ins}: universe has {len(rows)} LOAD/STORE, analysis has {len(mine)}")
        for u, m in zip(rows, mine):
            if u["kind"] != m["kind"] or u["size"] != m["size"]:
                raise SystemExit(f"{ins}: order mismatch {u['kind']}/{u['size']} vs {m['kind']}/{m['size']}")
            if u["is_stack"] == "0":
                keys[f"M:{ins}:{'R' if u['kind'] == 'LOAD' else 'W'}"].append((m["form"], m["item"], m["text"], u["func"]))
    absn = Counter()
    for r in uni:
        if r["kind"] in ("ABSR", "ABSW"):
            k = f"M:{r['instr']}:{'R' if r['kind'] == 'ABSR' else 'W'}"
            cand = [m for m in mine_abs.get(r["instr"], []) if m["kind"] == r["kind"] and m["form"][2:] == r["consts"].zfill(8)]
            if not cand:
                raise SystemExit(f"{k}: direct operand {r['consts']} not in analysis")
            keys[k].append(("DIRECT", cand[0]["item"], cand[0]["text"], r["func"]))
            absn[k] += 1
    neigh_of = defaultdict(list)
    with (AS / "abs_neighbors.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="	"):
            neigh_of[r["instr"]].append(r)
    dkeys = {}
    for r in uni:
        if r["kind"] == "DISP" and r["is_stack"] == "0":
            m = mine_disp.get(r["instr"])
            if m is None:
                raise SystemExit(f"D:{r['instr']}: not a LEA in analysis ({r['text']})")
            dkeys[f"D:{r['instr']}:{r['ord']}"] = (m["form"], m["item"], m["text"], r["func"])

    out = {}
    for k, lst in keys.items():
        if lst[0][0] == "DIRECT":
            if any(x[0] != "DIRECT" for x in lst):
                raise SystemExit(f"{k}: mixed direct / register accesses")
            items = sorted(set(x[1] for x in lst))
            nb = [n for n in neigh_of[k[2:10]] if n["kind"] == ("ABSR" if k[-1] == "R" else "ABSW")]
            o = "direct"
            if any(n["inner_symbols"] for n in nb):
                o = "n/a:direct-spans-symbol"
            elif any(re.search(r"\+0x(?!0/)[0-9a-f]+/", it) for it in items):
                o = "n/a:direct-inside-item"
            label = sorted(set(n["label_at"] for n in nb))
            out[k] = (o, "; ".join(label) + "  [" + "; ".join(items) + "]", lst[0][2], lst[0][3], "A")
            continue
        res = [rule(x[0]) for x in lst]
        forms = sorted(set(x[0] for x in lst))
        if len(set(res)) != 1:
            out[k] = ("n/a:ops-differ", " / ".join(forms), lst[0][2], lst[0][3], " / ".join(forms))
        else:
            out[k] = (res[0][0], res[0][1] + ("  " + lst[0][1] if res[0][0] == "rule" else ""), lst[0][2], lst[0][3], forms[0])
    for k, (form, item, text, fn) in dkeys.items():
        o, d = rule(form)
        if o == "rule":
            o, d = "n/a:lea-result", "would be: " + d
        out[k] = (o, d, text, fn, form)

    with (AS / f"keys{sfx}.tsv").open("w", encoding="utf-8", newline="") as fo:
        fo.write("key\tfunc\toutcome\tdetail\tform\ttext\n")
        for k in sorted(out, key=lambda k: (k[2:10], k)):
            o, d, t, fn, form = out[k]
            fo.write(f"{k}\t{fn}\t{o}\t{d}\t{form}\t{t}\n")
    nm = sum(1 for k in out if k[0] == "M")
    nd = sum(1 for k in out if k[0] == "D")
    print(f"keys: M {nm}  D(non-stack) {nd}")
    for kind in "MD":
        c = Counter(v[0] for k, v in out.items() if k[0] == kind)
        print(f"  {kind}: " + "  ".join(f"{o} {n}" for o, n in c.most_common()))
    multi = sum(1 for k, n in absn.items() if n > 1)
    print(f"direct keys with >1 direct operand of the same direction: {multi}")

    # judge comparison sheet
    rows = []
    for jf in sorted((WS / "judge").glob("judge_*.tsv")):
        with jf.open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["key"][0] not in "MD":
                    continue
                if r["key"] not in out:
                    if r["key"][0] == "D":
                        continue   # stack D: keys
                    raise SystemExit(f"{jf.name}: {r['key']} not in rule output")
                o, d, t, fn, form = out[r["key"]]
                rows.append((r["key"], jf.stem[6:], o, d, r["class"], r["target"], r["note"], t))
    with (AS / f"judge_compare{sfx}.tsv").open("w", encoding="utf-8", newline="") as fo:
        fo.write("key\tjudged_in\toutcome\tdetail\tj_class\tj_target\tj_note\ttext\n")
        for row in rows:
            fo.write("\t".join(row) + "\n")
    c = Counter(r[2] for r in rows)
    print(f"judged M:/D: keys {len(rows)}: " + "  ".join(f"{o} {n}" for o, n in c.most_common()))
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main("_keep" if "--keep" in sys.argv[1:] else ""))
