"""Keep the recorded verdicts of ail_fixups_synth.jsonl after the site worklist was made again.

A verdict belongs to one instruction and its target, so it stays valid while both are where they
were. Each site keeps its verdict, extdef_target, evidence and the other fields of the judgement;
the fields that describe the instruction and the function it lies in (site_idx, opcode, disp32,
parent_fn, parent_fn_entry, inst_size, disp32_offset_in_inst) are taken from the new worklist.
No site is judged here, and ail_fixups_midfn.jsonl is not touched.

Inputs, in workspace/ail_extract/:
  pcrel32_worklist.jsonl   the new worklist (enumerate_pcrel32_sites.py)
  ail_fixups_synth.jsonl   the recorded verdicts
Output: ail_fixups_synth.jsonl, rewritten; the file as it was goes to
  audit/ail_fixups_synth.pre_carryover.jsonl

Exits 1 and leaves ail_fixups_synth.jsonl as it was when
  1. the worklist and the record do not name the same inst_addr,
  2. a site's target_addr changed, or
  3. the number of sites per verdict is not the one of main()'s `expected`.
"""
from __future__ import annotations

import json
import shutil
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "ail_extract"
WORKLIST = WS / "pcrel32_worklist.jsonl"
SYNTH = WS / "ail_fixups_synth.jsonl"
BACKUP = WS / "audit" / "ail_fixups_synth.pre_carryover.jsonl"


def load_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(SYNTH, BACKUP)
    print(f"backup pre-carryover synth -> {BACKUP}")

    worklist = load_jsonl(WORKLIST)
    old_synth = load_jsonl(SYNTH)

    old_by_inst = {s["inst_addr"]: s for s in old_synth}
    new_by_inst = {s["inst_addr"]: s for s in worklist}

    only_old = sorted(set(old_by_inst) - set(new_by_inst))
    only_new = sorted(set(new_by_inst) - set(old_by_inst))
    common = sorted(set(old_by_inst) & set(new_by_inst))

    if only_old or only_new:
        print(f"FAIL: site_set diff old={len(old_by_inst)} new={len(new_by_inst)}")
        print(f"  only_in_old (gone): {len(only_old)}")
        for a in only_old[:5]: print(f"    - {a}  verdict={old_by_inst[a].get('verdict')}")
        print(f"  only_in_new (added): {len(only_new)}")
        for a in only_new[:5]: print(f"    + {a}")
        raise SystemExit(1)

    target_mismatches = []
    for inst_addr in common:
        o, n = old_by_inst[inst_addr], new_by_inst[inst_addr]
        if o["target_addr"] != n["target_addr"]:
            target_mismatches.append((inst_addr, o["target_addr"], n["target_addr"]))
    if target_mismatches:
        print(f"FAIL: {len(target_mismatches)} sites have target_addr diff:")
        for ia, ot, nt in target_mismatches[:10]:
            print(f"  {ia}: target {ot} -> {nt}")
        raise SystemExit(1)

    # Carry over: build a new synth with refreshed metadata, preserving the
    # decision (verdict / extdef_target / evidence / target_kind / extra
    # verdict-specific fields like crt_lookup_obj).
    refreshed_count = 0
    refreshed = []
    for site in worklist:
        old = old_by_inst[site["inst_addr"]]
        merged = {
            "site_idx": site["site_idx"],
            "inst_addr": site["inst_addr"],
            "opcode": site["opcode"],
            "disp32": site["disp32"],
            "target_addr": site["target_addr"],
            "parent_fn": site["parent_fn"],
            "parent_fn_entry": site["parent_fn_entry"],
            "inst_size": site["inst_size"],
            "disp32_offset_in_inst": site["disp32_offset_in_inst"],
        }
        # Preserve all verdict-specific fields from old (verdict, extdef_target,
        # target_kind, evidence, plus AIL_to_CRT's crt_lookup_obj, plus mid-fn
        # extras).
        for k in old:
            if k in merged: continue
            merged[k] = old[k]
        if (site["parent_fn"] != old["parent_fn"] or
            site["parent_fn_entry"] != old["parent_fn_entry"]):
            refreshed_count += 1
        refreshed.append(merged)

    refreshed.sort(key=lambda s: s["site_idx"])

    dist = Counter(s["verdict"] for s in refreshed)
    # A target inside a function has verdict "unknown" and target_kind "ail_internal_mid_fn_label".
    expected = {"AIL_to_AIL": 726, "AIL_to_CRT": 301, "unknown": 244, "AIL_to_src": 124}
    if dict(dist) != expected:
        print(f"FAIL: verdicts {dict(dist)}, expected {expected}")
        raise SystemExit(1)

    with SYNTH.open("w", encoding="utf-8") as f:
        for s in refreshed:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
    print(f"wrote {SYNTH} ({len(refreshed)} sites)")
    print(f"  parent_fn / parent_fn_entry changed: {refreshed_count}")
    print(f"  verdicts: {dict(dist)}")


if __name__ == "__main__":
    main()
