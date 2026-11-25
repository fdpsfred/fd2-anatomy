"""The decision tables of a data record and their expansion into its '## 紀錄對應' table.

A designer decides the constants of a unit group by group: every required immediate of the unit
that has a use belongs to the group of its (use, value) -- closed facts of tools/evidence/ imm.tsv,
listed in the unit's groups.tsv (tools/data_design/plan.py). The record holds

    ## 決定

    | 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
    | --- | --- | --- | --- | --- | --- |
    | param:fd2_display_dialog_scene#5 | 0x4c | 330 | DIALOG_TEXT_SHADOW_COLOR | 00016f15 | |

    ## 個別決定

    | key | src/ 寫法 | 說明 |
    | --- | --- | --- |
    | I:0001d7e4:1 | 8 | 除數，保留字面 |

'位置' is the subject cell of imm.tsv as written ('|' escaped as '\\|'), '值' the immediate, '筆數' the
number of members of the group the judge read (the group's count in groups.tsv): when the group has
another number of members now -- a key list grew, another unit released a key -- the decision no
longer stands until a judge has read the new members and corrected the count. A row of
'## 決定' decides every member of its group that '## 個別決定' does not list; '## 個別決定' holds the
members a judge decided apart, and every record that has no group (memory accesses, immediates
without a use). The src/ cell '-' releases (the note then starts with the destination, '→ <unit>').

expand() turns the two tables into the rows of '## 紀錄對應' (one per key, in address order): a
format conversion that decides no writing. It reports a group decided twice, a decision without a
member left, a decision written for another number of members, a key listed twice, and every
required candidate that neither table covers. derive()
is the inverse used to test it: the decision tables that give back a per-key table.
"""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("universe", "evidence", "rollcall", "data_evidence", "data_rollcall"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import data_rollcall as dr  # noqa: E402

DECISION_HEAD = "決定"
DECISION_COLS = ("位置", "值", "筆數", "src/ 寫法", "依據", "說明")
SINGLE_HEAD = "個別決定"
SINGLE_COLS = ("key", "src/ 寫法", "說明")
VALUE_CELL = re.compile(r"^0[xX][0-9a-fA-F]+$")
KEY_CELL = re.compile(r"^[MSID]:[0-9a-f]{8}:[RW0-9]+$")
DESTINATION = re.compile(r"^→\s*(new:)?([A-Za-z_][A-Za-z0-9_]*)(?![A-Za-z0-9_])")
SHOWN = 20          # uncovered candidates printed one by one


def numbered(text: str) -> list[tuple[int, str]]:
    return [(n, l.rstrip("\r")) for n, l in enumerate(text.split("\n"), 1)]


def has_tables(text: str) -> bool:
    heads = {l.strip() for _, l in numbered(text)}
    return f"## {DECISION_HEAD}" in heads or f"## {SINGLE_HEAD}" in heads


def order(key: str) -> tuple[str, str]:
    """Address order: the instruction of the key, then the key."""
    return key[2:10], key


def group_of(row: dict) -> tuple[str, int] | None:
    """The (use, value) group of a candidate row of plan.py's records.tsv; None when it has none:
    not required, not an immediate, or an immediate without a use."""
    if row["required"] != "yes" or not row.get("subject") or not row.get("value"):
        return None
    return row["subject"], int(row["value"], 16)


def expand(text: str, cand: list[dict], where: str, basis_errors=None) -> tuple[list[tuple[str, str, str]], list[str]]:
    """The rows (key, src/ writing, note) of '## 紀錄對應' that the decision tables of the record
    give over the unit's candidate rows, and the errors. basis_errors: a function giving the errors
    of a basis cell (the data roll-call's), or None to leave the basis unchecked."""
    errs: list[str] = []
    lines = numbered(text)
    dec = dr.table_rows(lines, DECISION_HEAD, DECISION_COLS, where, errs) or []
    one = dr.table_rows(lines, SINGLE_HEAD, SINGLE_COLS, where, errs) or []
    single: dict[str, tuple[str, str]] = {}
    for n, (key, src, note) in one:
        if not KEY_CELL.match(key):
            errs.append(f"{where}: line {n}: {key!r} is not a key")
        elif key in single:
            errs.append(f"{where}: line {n}: {key} is listed twice in '## {SINGLE_HEAD}'")
        elif not src:
            errs.append(f"{where}: line {n}: {key} has no src/ writing")
        else:
            single[key] = (src, note)
    members = collections.defaultdict(list)
    for r in cand:
        g = group_of(r)
        if g is not None:
            members[g].append(r["key"])
    decided: dict[tuple[str, int], int] = {}
    rows: dict[str, tuple[str, str]] = dict(single)
    for n, (pos, val, count, src, basis, note) in dec:
        if not pos or not VALUE_CELL.match(val):
            errs.append(f"{where}: line {n}: a decision needs the use and the value (0x...), not {pos!r} {val!r}")
            continue
        g = (pos, int(val, 16))
        if g in decided:
            errs.append(f"{where}: line {n}: the group {pos} {val} is already decided on line {decided[g]} "
                        f"(its keys would match two decisions)")
            continue
        decided[g] = n
        if not src:
            errs.append(f"{where}: line {n}: the decision of {pos} {val} has no src/ writing")
            continue
        if basis_errors is not None:
            errs.extend(f"{where}: line {n}: {e}" for e in basis_errors(basis))
        if g not in members:
            errs.append(f"{where}: line {n}: no required candidate of the unit has the use {pos} and the value {val}")
            continue
        if count != str(len(members[g])):
            errs.append(f"{where}: line {n}: the group {pos} {val} has {len(members[g])} members, the decision was "
                        f"written for {count!r}: a judge reads the members (groups.tsv) and corrects the count")
            continue
        left = [k for k in members[g] if k not in single]
        if not left:
            errs.append(f"{where}: line {n}: every member of {pos} {val} is in '## {SINGLE_HEAD}'; the decision "
                        f"decides nothing")
        for k in left:
            rows[k] = (src, note)
    missing = sorted((r["key"] for r in cand if r["required"] == "yes" and r["key"] not in rows), key=order)
    for k in missing[:SHOWN]:
        r = next(x for x in cand if x["key"] == k)
        g = group_of(r)
        errs.append(f"{where}: candidate {k} ({r['class']}, {r['func']}) is covered by no decision"
                    + (f" (its group: {g[0]} {g[1]:#x})" if g else " and has no group: list it in "
                       f"'## {SINGLE_HEAD}'"))
    if len(missing) > SHOWN:
        errs.append(f"{where}: ... and {len(missing) - SHOWN} more candidates covered by no decision")
    return [(k, *rows[k]) for k in sorted(rows, key=order)], errs


def cell(s: str) -> str:
    return s.replace("|", "\\|")


def render(rows: list[tuple[str, str, str]]) -> list[str]:
    """The lines of the '## 紀錄對應' section."""
    out = [f"## {dr.CLAIM_HEAD}", "", "| " + " | ".join(dr.CLAIM_COLS) + " |", "| --- | --- | --- |"]
    out += [f"| {k} | {cell(s)} | {cell(n)} |" for k, s, n in rows]
    return out


def rewrite(text: str, rows: list[tuple[str, str, str]]) -> str:
    """The record with its '## 紀錄對應' section replaced by the rows (appended when it has none)."""
    lines = text.split("\n")
    idx = [i for i, l in enumerate(lines) if l.strip() == f"## {dr.CLAIM_HEAD}"]
    if len(idx) > 1:
        raise SystemExit(f"the record holds {len(idx)} sections '## {dr.CLAIM_HEAD}'")
    i = idx[0] if idx else len(lines)
    end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    head, tail = lines[:i], lines[end:]
    while head and not head[-1].strip():
        head.pop()
    while tail and not tail[-1].strip():
        tail.pop()
    return "\n".join(head + [""] + render(rows) + ([""] + tail if tail else [])) + "\n"


def claim_rows(text: str, where: str, errs: list[str]) -> list[tuple[str, str, str]]:
    return [(k, s, n) for _, (k, s, n) in dr.table_rows(numbered(text), dr.CLAIM_HEAD, dr.CLAIM_COLS, where, errs) or []]


def compare(text: str, cand: list[dict], where: str, basis_errors=None) -> list[str]:
    """The failures of a record that has decision tables: the expansion's errors, and every
    difference between its '## 紀錄對應' section and the expansion."""
    rows, errs = expand(text, cand, where, basis_errors)
    have = claim_rows(text, where, [])
    if have != rows:
        a, b = dict((k, (s, n)) for k, s, n in have), dict((k, (s, n)) for k, s, n in rows)
        diff = [k for k in sorted(set(a) | set(b), key=order) if a.get(k) != b.get(k)]
        what = (f"{len(diff)} keys differ, first {diff[0]}: written {a.get(diff[0])}, expanded {b.get(diff[0])}"
                if diff else "the same rows in another order (the expansion is in address order)")
        errs.append(f"{where}: '## {dr.CLAIM_HEAD}' is not the expansion of the decision tables ({what}); "
                    f"run 'unit.py expand'")
    return errs


def derive(rows: list[tuple[str, str, str]], cand: list[dict], basis: dict[str, str]) -> tuple[list[tuple], list[tuple]]:
    """Decision tables that expand into the per-key rows: every group whose members are all in the
    rows becomes a decision with the commonest (writing, note) of its members, the members written
    otherwise and every row without such a group go to the individual decisions. basis: key -> the
    basis cell to give a decision (its first member's). Returns (decisions, individual rows)."""
    written = {k: (s, n) for k, s, n in rows}
    groups = collections.defaultdict(list)
    for r in cand:
        g = group_of(r)
        if g is not None:
            groups[g].append(r["key"])
    dec, used = [], set()
    for g, ks in sorted(groups.items()):
        if not all(k in written for k in ks):
            continue
        top = collections.Counter(written[k] for k in ks).most_common(1)[0][0]
        same = sorted((k for k in ks if written[k] == top), key=order)
        dec.append((g[0], f"{g[1]:#x}", str(len(ks)), top[0], basis[same[0]], top[1]))
        used.update(same)
    one = [(k, s, n) for k, s, n in rows if k not in used]
    return dec, one


def render_tables(dec: list[tuple], one: list[tuple]) -> str:
    out = [f"## {DECISION_HEAD}", "", "| " + " | ".join(DECISION_COLS) + " |", "|" + " --- |" * len(DECISION_COLS)]
    out += ["| " + " | ".join(cell(c) for c in d) + " |" for d in dec]
    out += ["", f"## {SINGLE_HEAD}", "", "| " + " | ".join(SINGLE_COLS) + " |", "| --- | --- | --- |"]
    out += ["| " + " | ".join(cell(c) for c in o) + " |" for o in one]
    return "\n".join(out) + "\n"


def destination(note: str) -> tuple[bool, str] | None:
    """(proposed as new, unit) that the note of a released row names: '→ <unit>' or
    '→ new:<unit>' at its start; None when it names none."""
    m = DESTINATION.match(note.strip())
    return (bool(m.group(1)), m.group(2)) if m else None
