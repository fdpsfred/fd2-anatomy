"""Cross-unit consistency of the committed data-object designs, layer 1: the vocabulary index and
its suspects (evidence only), and the roll-call of released keys.

    python tools/data_design/consistency.py --units UNITS.tsv [--plan DIR] [--out DIR]

Run at the end of every batch of tools/data_design/design.wf.js, after plan.py (whose candidate
lists tell which uncommitted unit a released key waits for), with Ghidra open (the facts give each
key's value and use). Reads the data records committed in HEAD (rebuild_info/records/data/), the
headers of src/, the unit list and its key lists (data_unit_keys/<unit>.tsv next to it, see
plan.py), and the judged groups (consistency_judged.tsv next to it: columns group kind verdict
note, written by the orchestrator from the layer-2 judges' answers; verdict consistent, revise or
resolved, and only consistent and resolved groups drop out). Writes into the emptied output
directory (default workspace/data_design/consistency/, inside workspace/):

  index.tsv     unit key func class value subject src note -- every claim and release of the
                committed records; value is the immediate (I: keys), subject its uses
  suspects.tsv  group kind detail units keys -- what a judge has to look at; groups already in
                consistency_judged.tsv are left out (a group whose members changed has a new id):
                  value_names   one value at one use (a parameter of a function, a field, a
                                global) written in more than one way
                  name_values   one bare identifier written for different values
                  enum_twice    an enum constant name defined in more than one enum (src_conventions:
                                a name belongs to one enum)
  groups.wf.js  the suspects as the data of tools/data_design/consistency.wf.js (layer 2)
  releases.tsv  key func class released_by note destination status -- the roll-call of released
                keys ('-' rows): claimed (by the unit its key list assigns, or by any unit when no
                list assigns it), pending (a candidate or key-list entry of a unit not committed
                yet), or FAIL: claimed by another unit than the one its key list assigns, or with
                no destination at all
  naming.tsv    file line kind name rule -- header identifiers whose form breaks
                rebuild_info/src_conventions.md (closed rules: constants in upper snake case,
                struct fields and type names in lower snake case, no '_t' type suffix)

Exit 1 when a release fails, a naming rule is broken or a suspect group is not judged yet; the
batch is closed when this exits 0. Nothing here judges whether two writings mean the same thing.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan as PL  # noqa: E402
import unit as U  # noqa: E402

dr = U.dr
R = dr.rollcall
REPO = U.REPO
WORK = U.WORK / "consistency"
JUDGED = "consistency_judged.tsv"
JUDGED_COLS = ("group", "kind", "verdict", "note")
VERDICTS = ("consistent", "revise", "resolved")
INDEX_COLS = ("unit", "key", "func", "class", "value", "subject", "src", "note")
SUSPECT_COLS = ("group", "kind", "detail", "units", "keys")
RELEASE_COLS = ("key", "func", "class", "released_by", "note", "destination", "status")
NAMING_COLS = ("file", "line", "kind", "name", "rule")
CONST_NAME = re.compile(r"^[A-Z][A-Z0-9_]*$")
LOWER_NAME = re.compile(r"^[a-z][a-z0-9_]*$")


def use_subjects(subject: str) -> list[str]:
    """The uses of an immediate that name where its value goes: a parameter, a field, a global."""
    return [p for p in subject.split("|") if p.startswith(("param:", "m:f:", "m:g:"))]


def index_rows(claims: list, recs: dict, fx) -> list[dict]:
    rows = []
    for c in claims:
        r = recs.get(c.key)
        imm = fx.imm.get(c.key, {})
        rows.append({"unit": c.file[len("data/"):-len(".md")], "key": c.key, "func": r["_func"] if r else "",
                     "class": r["class"] if r else "", "value": imm.get("value", ""),
                     "subject": "|".join(use_subjects(imm.get("subject", ""))), "src": " ".join(c.src.split()),
                     "note": c.note})
    return rows


def group_id(kind: str, what: str, keys: list[str]) -> str:
    h = hashlib.sha1(("\n".join([kind, what] + sorted(keys))).encode("utf-8")).hexdigest()[:12]
    return f"{kind}-{h}"


def suspects(index: list[dict], enums: dict[str, list[str]]) -> list[dict]:
    out = []
    claimed = [r for r in index if r["src"] != dr.RELEASE and r["class"] == "named_const" and r["value"]]
    by_use = collections.defaultdict(list)
    for r in claimed:
        for s in r["subject"].split("|") if r["subject"] else []:
            by_use[(s, int(r["value"], 16))].append(r)
    for (s, v), rs in sorted(by_use.items()):
        if len({r["src"] for r in rs}) > 1:
            keys = sorted({r["key"] for r in rs})
            ways = collections.Counter(r["src"] for r in rs)
            out.append({"group": group_id("value_names", f"{s}={v:#x}", keys), "kind": "value_names",
                        "detail": f"{s} value {v:#x} written " + "; ".join(f"{w} ({n})" for w, n in ways.most_common()),
                        "units": ",".join(sorted({r["unit"] for r in rs})), "keys": ",".join(keys)})
    by_name = collections.defaultdict(list)
    for r in claimed:
        if CONST_NAME.match(r["src"]):
            by_name[r["src"]].append(r)
    for name, rs in sorted(by_name.items()):
        vals = sorted({int(r["value"], 16) for r in rs})
        if len(vals) > 1:
            keys = sorted({r["key"] for r in rs})
            out.append({"group": group_id("name_values", name, keys), "kind": "name_values",
                        "detail": f"{name} written for values {', '.join(f'{v:#x}' for v in vals)}",
                        "units": ",".join(sorted({r["unit"] for r in rs})), "keys": ",".join(keys)})
    for name, where in sorted(enums.items()):
        if len(where) > 1:
            # the id names the enums, not their lines: an edit above them does not make a new group
            enums_of = [re.sub(r":\d+ ", " ", w) for w in where]
            out.append({"group": group_id("enum_twice", name, enums_of), "kind": "enum_twice",
                        "detail": f"{name} is a constant of {len(where)} enums: {'; '.join(where)}",
                        "units": "", "keys": ""})
    return out


def strip_c(t: str) -> str:
    t = re.sub(r"/\*.*?\*/", lambda m: " " + "\n" * m.group(0).count("\n"), t, flags=re.S)
    t = re.sub(r"//[^\n]*", "", t)
    return re.sub(r'"(?:\\.|[^"\\\n])*"', '""', t)


def top_level_parts(body: str) -> list[tuple[int, str]]:
    """(offset, text) of each part of an enum body split at the commas outside parentheses (a
    member's value may call a function-like macro, whose arguments are not members)."""
    out, depth, start = [], 0, 0
    for i, ch in enumerate(body):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            out.append((start, body[start:i]))
            start = i + 1
    out.append((start, body[start:]))
    return out


def header_names(src: Path) -> tuple[dict[str, list[str]], list[dict]]:
    """enum constant -> the enums defining it ('file:line enum'), and the naming breaks of the
    headers' enum constants, struct fields, and struct, union, enum and typedef names."""
    enums: dict[str, list[str]] = collections.defaultdict(list)
    naming = []
    for h in sorted((src / "include").glob("*.h")):
        rel = h.relative_to(REPO).as_posix() if h.is_relative_to(REPO) else h.as_posix()
        t = strip_c(h.read_text(encoding="utf-8", errors="replace"))
        line_of = lambda pos: t.count("\n", 0, pos) + 1  # noqa: E731
        for m in re.finditer(r"\benum\s*(\w*)\s*\{([^}]*)\}\s*(\w*)", t):
            ename = m.group(1) or m.group(3) or "(anonymous)"
            for start, part in top_level_parts(m.group(2)):
                cm = re.match(r"\s*([A-Za-z_]\w*)", part)
                if not cm:
                    continue
                name = cm.group(1)
                pos = m.start(2) + start + cm.start(1)
                enums[name].append(f"{rel}:{line_of(pos)} enum {ename}")
                if not CONST_NAME.match(name):
                    naming.append({"file": rel, "line": str(line_of(pos)), "kind": "enum constant", "name": name,
                                   "rule": "constants are upper snake case"})
        for m in re.finditer(r"\b(struct|union)\s*(\w*)\s*\{((?:[^{}]|\{[^{}]*\})*)\}\s*(\w*)", t):
            for tn in (m.group(2), m.group(4)):
                if tn and (not LOWER_NAME.match(tn) or tn.endswith("_t")):
                    naming.append({"file": rel, "line": str(line_of(m.start())), "kind": m.group(1) + " name",
                                   "name": tn, "rule": "type names are lower snake case without _t"})
            body = m.group(3)
            for fm in re.finditer(r"([A-Za-z_]\w*)\s*(?:\[[^\]]*\])*\s*(?::\s*\d+\s*)?;", body):
                name = fm.group(1)
                if not LOWER_NAME.match(name):
                    naming.append({"file": rel, "line": str(line_of(m.start(3) + fm.start(1))), "kind": "field",
                                   "name": name, "rule": "struct fields are lower snake case"})
        for m in re.finditer(r"\btypedef\b[^;{]*?\b(\w+)\s*;", t):
            tn = m.group(1)
            if tn in ("ASSERT_OFFSET", "ASSERT_SIZE") or tn.startswith("assert_"):
                continue
            if not LOWER_NAME.match(tn) or tn.endswith("_t"):
                naming.append({"file": rel, "line": str(line_of(m.start(1))), "kind": "typedef", "name": tn,
                               "rule": "type names are lower snake case without _t"})
    return dict(enums), naming


def releases(claims: list, recs: dict, owner: dict, key_lists: dict[str, dict[str, str]],
             waiting: dict[str, set[str]], done: set[str]) -> list[dict]:
    """The roll-call of released keys. owner: key -> its claim; waiting: key -> uncommitted units
    listing it as a candidate."""
    assigned = {k: u for u, ks in key_lists.items() for k in ks}
    rows = []
    for c in claims:
        if c.src != dr.RELEASE:
            continue
        r = recs.get(c.key, {})
        row = {"key": c.key, "func": r.get("_func", ""), "class": r.get("class", ""),
               "released_by": c.file[len("data/"):-len(".md")], "note": c.note}
        own = owner.get(c.key)
        want = assigned.get(c.key)
        if own is not None:
            got = own.file[len("data/"):-len(".md")]
            row["destination"] = got
            row["status"] = "claimed" if want in (None, got) else f"FAIL claimed by {got}, its key list assigns {want}"
        elif want is not None:
            row["destination"] = want
            row["status"] = "pending" if want not in done else f"FAIL {want} is committed without claiming it"
        elif waiting.get(c.key):
            row["destination"] = ",".join(sorted(waiting[c.key]))
            row["status"] = "pending"
        else:
            row["destination"] = ""
            row["status"] = "FAIL no unit claims it, lists it or has it in a key list"
        rows.append(row)
    return rows


def read_judged(units_file: Path) -> set[str]:
    """The groups that need no more judging: verdict consistent (the writings all hold) or resolved
    (a revision was judged and committed, or the judge's objection was answered in the unit's
    record). A group with verdict revise stays a suspect until it is resolved or its members
    change."""
    p = units_file.parent / JUDGED
    if not p.is_file():
        return set()
    head, rows = R.read_tsv_exact(p)
    if tuple(head) != JUDGED_COLS:
        raise SystemExit(f"{p}: columns {head}, not {list(JUDGED_COLS)}")
    for r in rows:
        if r["verdict"] not in VERDICTS:
            raise SystemExit(f"{p}: group {r['group']}: verdict {r['verdict']!r} not in {list(VERDICTS)}")
        if not r["note"]:
            raise SystemExit(f"{p}: group {r['group']}: no note")
    return {r["group"] for r in rows if r["verdict"] in ("consistent", "resolved")}


def run(units_file: Path, plan_dir: Path, out: Path, f=None, repo: Path = REPO) -> dict:
    out = dr.de.inside_workspace(out)
    units = PL.read_units(units_file)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    rec = U.records_copy("_consistency", out, repo)            # HEAD's records only (no such unit file)
    if f is None:
        f = U.facts_for(out / "facts")
    res = dr.data_rollcall(f, rec, reviewed=False)
    recs = res.rres.recs
    claims = dr.read_claims(rec, [])
    key_lists = PL.read_key_lists(units_file, units, recs)
    done = set(U.committed(repo))
    waiting = collections.defaultdict(set)
    for u in units:
        p = plan_dir / "units" / u["unit"] / "records.tsv"
        if u["unit"] not in done and p.is_file():
            for r in R.universe.read_tsv(p):
                waiting[r["key"]].add(u["unit"])
    index = index_rows(claims, recs, f.fx)
    R.write_tsv(index, INDEX_COLS, out / "index.tsv")
    enums, naming = header_names(repo / "src")
    judged = read_judged(units_file)
    sus = [s for s in suspects(index, enums) if s["group"] not in judged]
    R.write_tsv(sus, SUSPECT_COLS, out / "suspects.tsv")
    rel = releases(claims, recs, res.claims, key_lists, waiting, done)
    R.write_tsv(rel, RELEASE_COLS, out / "releases.tsv")
    R.write_tsv(naming, NAMING_COLS, out / "naming.tsv")
    groups = [{**s, "units": [x for x in s["units"].split(",") if x], "keys": [x for x in s["keys"].split(",") if x]}
              for s in sus]
    js = ("export const meta = { name: 'data-design-consistency-groups', description: "
          "'Suspect groups of the cross-unit consistency check (written by tools/data_design/consistency.py)' }\n"
          f"return {json.dumps({'index': (out / 'index.tsv').relative_to(REPO).as_posix() if out.is_relative_to(REPO) else out.as_posix(), 'groups': groups}, ensure_ascii=False)}\n")
    (out / "groups.wf.js").write_text(js, encoding="utf-8", newline="\n")
    fails = [r for r in rel if r["status"].startswith("FAIL")]
    return {"claims": len(index), "suspects": len(sus), "release_fail": len(fails),
            "pending": sum(1 for r in rel if r["status"] == "pending"), "naming": len(naming),
            "kinds": collections.Counter(s["kind"] for s in sus)}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--units", type=Path, required=True, help="the orchestrator's unit list")
    ap.add_argument("--plan", type=Path, default=U.PLAN, help="plan.py's output directory")
    ap.add_argument("--out", type=Path, default=WORK)
    a = ap.parse_args(argv)
    s = run(a.units.resolve(), a.plan.resolve(), a.out)
    print(f"claims and releases {s['claims']}; suspect groups to judge {s['suspects']} "
          f"({', '.join(f'{k} {v}' for k, v in sorted(s['kinds'].items())) or '-'}); releases pending {s['pending']}, "
          f"failing {s['release_fail']}; naming breaks {s['naming']}")
    print(f"wrote {a.out.resolve()}")
    return 1 if s["suspects"] or s["release_fail"] or s["naming"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
