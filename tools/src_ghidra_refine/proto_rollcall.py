"""PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做".

Two subcommands over the enumeration produced by proto_enum_raw.java / proto_enum_high.java:

  gen       write classification records for runtime_char accesses + field-linked immediates
            (workspace/src_ghidra_refine/records/runtime_char.tsv)
  rollcall  check every key of the universe has exactly one record; report missing / stale / duplicate

Universe keys
  memory    M:<instr>:<R|W>      non-stack LOAD/STORE or absolute read/write (instruction level, deduped)
  immediate I:<instr>:<opidx>    explicit scalar operand
  stack     S:<instr>:<R|W>      explicit stack memory operand (not the implicit PUSH/POP/CALL/RET access)
  lea-disp  D:<instr>:<opidx>    constant (displacement / scale) inside an address operand of an
                                 instruction that accesses no memory (LEA); stack ones are counted apart

Record columns: key  class  target  evidence  note
  class    struct_field | array_elem | field_selector | needs_review | field_const
  evidence auto (decompiler resolved through the struct type) | dataflow (slice offset only) | manual
"""
from __future__ import annotations

import collections
import csv
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine"
REC_DIR = WS / "records"
RW = {"LOAD": "R", "STORE": "W", "ABSR": "R", "ABSW": "W"}
STRIDE = 0x50


def read_tsv(p: Path):
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def universe():
    keys = {}
    for r in read_tsv(WS / "enum_raw.tsv"):
        if r["kind"] in RW and r["is_stack"] == "0":
            keys.setdefault(f"M:{r['instr']}:{RW[r['kind']]}", r)
        elif r["kind"] == "IMM":
            keys.setdefault(f"I:{r['instr']}:{r['ord']}", r)
        elif r["kind"] in ("SLOAD", "SSTORE"):
            keys.setdefault(f"S:{r['instr']}:{'R' if r['kind'] == 'SLOAD' else 'W'}", r)
        elif r["kind"] == "DISP":
            keys.setdefault(f"D:{r['instr']}:{r['ord']}", r)
    return keys


def src_fields():
    """runtime_char field table parsed from src/include/types.h (src/ is the naming authority)."""
    text = (REPO / "src" / "include" / "types.h").read_text(encoding="utf-8")
    start = text.index("typedef struct {", text.index("runtime_char  (80"))
    body = text[start:text.index("} runtime_char;")]
    out = []
    for m in re.finditer(r"(uint8|uint16)\s+(\w+)(?:\[(\d+)\])?;\s*/\*\s*\+0x([0-9A-Fa-f]+)", body):
        t, name, cnt, off = m.groups()
        es = 1 if t == "uint8" else 2
        n = int(cnt or 1)
        out.append((int(off, 16), es * n, name, es))
    return out


def field_of(fields, off):
    for f in fields:
        if f[0] <= off < f[0] + f[1]:
            return f
    return None


def gen():
    fields = src_fields()
    uni = universe()
    high = read_tsv(WS / "enum_high.tsv")
    by_key = collections.defaultdict(list)
    for h in high:
        by_key[f"M:{h['instr']}:{RW[h['kind']]}"].append(h)
    recs = []
    for key, hs in sorted(by_key.items()):
        if not any(h["origin"] == "1" or h["auto"] in ("runtime_char", "inventory_slot") for h in hs):
            continue
        if key not in uni:
            continue  # high-only (stack array) -- not part of the universe
        h = next((x for x in hs if x["origin"] == "1"), hs[0])
        auto = any(x["auto"] in ("runtime_char", "inventory_slot") for x in hs)
        dyn = any(x.get("dyn") == "1" for x in hs)
        size = int(h["size"])
        off = int(h["cofs"], 16) % STRIDE if h["cofs"] else None
        f = field_of(fields, off) if off is not None else None
        if dyn:
            cls, target, note = "needs_review", "runtime_char.?", "dynamic offset: array index or field selector"
        elif f is None:
            cls, target, note = "needs_review", "runtime_char.?", "offset unknown (decompiler folded the base)"
        elif f[1] > f[3] and size != f[3]:
            cls, target, note = "needs_review", f"runtime_char.{f[2]}", f"{size}-byte access inside byte block at +{off:#x}: hidden field"
        elif f[1] > f[3]:
            cls, target, note = "array_elem", f"runtime_char.{f[2]}[{(off - f[0]) // f[3]}]", ""
        else:
            cls, target, note = "struct_field", f"runtime_char.{f[2]}", ""
        recs.append((key, cls, target, "auto" if auto else "dataflow", note))
    # immediates tied to a field via data flow
    imm = collections.defaultdict(list)
    for k, r in uni.items():
        if k.startswith("I:"):
            imm[r["instr"]].append((k, int(r["consts"], 16)))
    seen = set()
    for c in read_tsv(WS / "enum_const.tsv"):
        v = int(c["const"], 16)
        off = int(c["field_cofs"], 16) % STRIDE
        f = field_of(fields, off)
        for k, rv in imm.get(c["instr"], []):
            if k in seen:
                continue
            if any((rv & m) == (v & m) for m in (0xFF, 0xFFFF, 0xFFFFFFFF)):
                seen.add(k)
                recs.append((k, "field_const", f"runtime_char.{f[2] if f else '?'}", "dataflow", f"{c['op']} {v:#x}"))
    REC_DIR.mkdir(parents=True, exist_ok=True)
    out = REC_DIR / "runtime_char.tsv"
    with out.open("w", encoding="utf-8", newline="") as fo:
        fo.write("key\tclass\ttarget\tevidence\tnote\n")
        for r in recs:
            fo.write("\t".join(r) + "\n")
    cnt = collections.Counter(r[1] for r in recs)
    print(f"wrote {len(recs)} records -> {out.relative_to(REPO)}")
    for k, v in sorted(cnt.items()):
        print(f"  {k:14s} {v}")


def rollcall():
    uni = universe()
    recs = {}
    dup = []
    for p in sorted(REC_DIR.glob("*.tsv")):
        for r in read_tsv(p):
            if r["key"] in recs:
                dup.append(r["key"])
            recs[r["key"]] = r
    stale = [k for k in recs if k not in uni]
    done = {k for k, r in recs.items() if r["class"] != "needs_review"}
    review = {k for k, r in recs.items() if r["class"] == "needs_review"}
    mem = [k for k in uni if k.startswith("M:")]
    stk = [k for k in uni if k.startswith("S:")]
    imm = [k for k in uni if k.startswith("I:")]
    lea = [k for k in uni if k.startswith("D:") and uni[k]["is_stack"] == "0"]
    slea = [k for k in uni if k.startswith("D:") and uni[k]["is_stack"] == "1"]
    print(f"universe: memory {len(mem)}  stack {len(stk)}  immediate {len(imm)}  "
          f"lea-displacement {len(lea)}  stack lea-displacement {len(slea)}  total {len(uni)}")
    print(f"records : {len(recs)}  classified {len(done)}  needs_review {len(review)}  "
          f"duplicate {len(dup)}  stale {len(stale)}")
    for name, ks in (("memory", mem), ("stack", stk), ("immediate", imm), ("lea-disp", lea),
                     ("stack-lea", slea)):
        missing = [k for k in ks if k not in recs]
        print(f"{name:9s}: classified {sum(1 for k in ks if k in done)}  review {sum(1 for k in ks if k in review)}"
              f"  unclassified {len(missing)}")
    return 1 if (dup or stale) else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "rollcall"
    if cmd == "gen":
        gen()
    else:
        sys.exit(rollcall())
