"""PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做", redo item 3.

Tests proto_rollcall.py on the judge's real records: the untouched records must pass; each case
copies them, injects exactly one fault, and must fail with the expected message (and only
failures of that case's kind). Cases are written under workspace/src_ghidra_refine/rollcall/neg/.

  python proto_rollcall_test.py
"""
from __future__ import annotations

import csv
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "src_ghidra_refine"
JUDGE = WS / "judge"
NEG = WS / "rollcall" / "neg"
ROLL = Path(__file__).resolve().parent / "proto_rollcall.py"
INIT = "judge_fd2_init_runtime_char_for_battle.tsv"
HIT = "judge_fd2_calculate_combat_hit_outcome.tsv"


def load(name):
    with (JUDGE / name).open(encoding="utf-8") as f:
        rd = csv.DictReader(f, delimiter="\t")
        return rd.fieldnames, [dict(r) for r in rd]


def save(d: Path, name, fields, rows):
    with (d / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def edit(name, which, **chg):
    def f(d: Path):
        fields, rows = load(name)
        hit = [r for r in rows if r["key"] == which]
        assert len(hit) == 1, (name, which)
        hit[0].update(chg)
        save(d, name, fields, rows)
    return f


def drop(name, key):
    def f(d: Path):
        fields, rows = load(name)
        save(d, name, fields, [r for r in rows if r["key"] != key])
    return f


def dup_into(src, key, dst):
    def f(d: Path):
        _, rows = load(src)
        fields, drows = load(dst)
        r = dict(next(r for r in rows if r["key"] == key))
        drows.append({k: r.get(k, "") for k in fields})
        save(d, dst, fields, drows)
    return f


def first(name, cls):
    return next(r["key"] for r in load(name)[1] if r["class"] == cls)


CASES = [
    ("empty basis", edit(INIT, "M:00010c69:R", basis=""), "empty basis"),
    ("basis not an instruction start", edit(INIT, "M:00010c69:R", basis="00010c6a"), "is not an instruction start"),
    ("basis not an address", edit(INIT, "M:00010c69:R", basis="see above"), "is not an address or range"),
    ("basis range descending", edit(INIT, "M:00010c69:R", basis="00010c7f-00010c69"), "descending"),
    ("empty target", edit(INIT, "M:00010c69:R", target=""), "empty target"),
    ("empty judge", edit(INIT, "M:00010c69:R", judge=""), "empty judge"),
    ("unknown class", edit(INIT, "M:00010c69:R", **{"class": "pointer_global"}), "not in the vocabulary"),
    ("script judge on a decision", edit(INIT, "M:00010c69:R", judge="script"), "judge 'script' on non-fact"),
    ("stale key", edit(INIT, "M:00010c69:R", key="M:00010c6a:R"), "stale"),
    ("duplicate key", dup_into(INIT, "M:00010c69:R", HIT), "duplicate"),
    ("missing key (partial function)", drop(INIT, "M:00010c69:R"), "universe keys unrecorded"),
    ("closed fact recorded as a decision", edit(INIT, first(INIT, "fact_stack_adj"), **{"class": "plain_value"}), "closed-list fact fact_stack_adj recorded as plain_value"),
    ("fixup recorded as a decision", edit("judge_fd2_get_char_base_entry.tsv", "I:0004e4f5:1", **{"class": "global"}), "closed-list fact fact_fixup recorded as global"),
    ("fact class without the fact", edit(INIT, "I:00010c61:1", **{"class": "fact_stack_adj"}), "but the instruction facts say no closed fact"),
    ("fact class on a memory key", edit(INIT, "M:00010c69:R", **{"class": "fact_fixup"}), "fact class fact_fixup on a non-immediate key"),
    ("range malformed", edit(INIT, "I:00010f73:1", range="6 bytes"), "malformed"),
    ("range length key not in the universe", edit(INIT, "I:00010f73:1", range="len=I:00010f6c:0"), "not in the universe"),
    ("range length key pending", edit(INIT, "I:00010f73:1", range="len=I:00010ca3:0"), "still pending"),
    ("range length key in another function", edit(INIT, "I:00010f73:1", range="len=I:00029fbe:1"), "is in fd2_calculate_combat_hit_outcome"),
]


def run(d: Path):
    p = subprocess.run([sys.executable, str(ROLL), str(d)], capture_output=True, text=True, encoding="utf-8")
    fails = [l.strip()[5:] for l in p.stdout.splitlines() if l.strip().startswith("FAIL ")]
    return p.returncode, fails, p.stdout


def main() -> int:
    bad = 0
    rc, fails, out = run(JUDGE)
    ok = rc == 0 and not fails
    print(f"[{'ok' if ok else 'BAD'}] untouched records pass (rc={rc}, failures={len(fails)})")
    bad += not ok
    if NEG.exists():
        shutil.rmtree(NEG)
    for i, (name, mk, want) in enumerate(CASES, 1):
        d = NEG / f"case{i:02d}"
        d.mkdir(parents=True)
        for jf in JUDGE.glob("judge_*.tsv"):
            shutil.copy(jf, d / jf.name)
        mk(d)
        rc, fails, out = run(d)
        hit = [f for f in fails if want in f]
        other = [f for f in fails if want not in f]
        # a stale or dropped key also leaves its function partial; that follow-on is expected
        if name in ("stale key",):
            other = [f for f in other if "universe keys unrecorded" not in f]
        ok = rc == 1 and hit and not other
        print(f"[{'ok' if ok else 'BAD'}] {i:02d} {name}: rc={rc} expected={len(hit)} other={len(other)}")
        for f in hit[:1] + other:
            print(f"       {f}")
        bad += not ok
    print(f"{len(CASES) + 1 - bad}/{len(CASES) + 1} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
