#!/usr/bin/env python3
"""field_survey.py -- count where given fields differ between the original and the rebuild over
the whole case set, grouped by situation, for the judge. Counts only; judges nothing.

Reads workspace/wgd/<case>/<a>/checkpoints.json and <b>/checkpoints.json of every case of
tests/wgd/cases.tsv (left by cases.py run). Unlike wgd.py compare it does not stop at a case's
first inconsistency: every checkpoint settled on both sides is looked at. A group is
(field, case kind, the value of each --by field in the original's state); per group it counts the
checkpoints judged, those where the field differs, those of them an exception record
(rebuild_info/records/exceptions/) covers, and lists the chapters and the first examples.
Checkpoints where another compared field differs (not excepted), and those one side never reached
or could not decode, are listed apart: those are inconsistencies of their own.

Usage:
  python tools/wgd/field_survey.py [--fields F ...] [--by F ...] [--a orig] [--b rebuild]
Default fields: snapshot.VIEW; default --by: play-active flag, RUNCHAR_ALLOC.
Output: workspace/wgd/field_survey/groups.tsv, groups.md, other.tsv; a summary on stdout.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases  # noqa: E402
import snapshot as S  # noqa: E402
import wgd  # noqa: E402

OUT = wgd.WORK / "field_survey"
EXAMPLES = 3

# case kind from the case name (tests/wgd/_index.md): end_turn and macro_N start from a battle
# save, town from a town slot to the battle, town_menu stays in town, new_game starts at boot
KINDS = [("battle", re.compile(r"^ch\d\d_(end_turn|macro_\d)$")),
         ("town_menu", re.compile(r"^ch\d\d_town_menu$")),
         ("town", re.compile(r"^ch\d\d_town$")),
         ("new_game", re.compile(r"^ch\d\d_new_game$"))]


def kind_of(case: str) -> str:
    for kind, pat in KINDS:
        if pat.match(case):
            return kind
    raise ValueError("case %s is of no known kind" % case)


def short(name: str) -> str:
    return name.replace("data_fd2_", "")


def survey(names: list[str], fields: list[str], by: list[str], a_tag: str, b_tag: str,
           exceptions: list[tuple], work: Path = wgd.WORK) -> dict:
    groups, other, missing = {}, [], []
    totals = {"checkpoints": 0, "judged": 0}
    for case in names:
        dirs = [work / case / t / "checkpoints.json" for t in (a_tag, b_tag)]
        if not all(p.exists() for p in dirs):
            missing.append(case)
            continue
        ca, cb = (json.loads(p.read_text(encoding="utf-8"))["checkpoints"] for p in dirs)
        kind = kind_of(case)
        for k in sorted(set(ca) | set(cb), key=int):
            totals["checkpoints"] += 1
            x, y = ca.get(k, {"status": "missing"}), cb.get(k, {"status": "missing"})
            if {"missing", "undecoded"} & {x["status"], y["status"]}:
                # an inconsistency of its own, as wgd.compare counts it
                other.append((case, int(k), ["checkpoint not available: %s %s, %s %s" % (
                    a_tag, x["status"], b_tag, y["status"])]))
                continue
            if x["status"] != "settled" or y["status"] != "settled":
                continue
            totals["judged"] += 1
            sa, sb = wgd.from_json(x["state"]), wgd.from_json(y["state"])
            excepted = wgd.excepted_fields(sa, sb, exceptions, case)
            rest = [d for d in wgd.field_diff(sa, sb, excepted)
                    if d.split(" ", 1)[0] not in fields]
            if rest:
                other.append((case, int(k), rest))
            for f in fields:
                key = (f, kind) + tuple(sa[g] for g in by)
                g = groups.setdefault(key, {"judged": 0, "differ": 0, "excepted": 0,
                                            "chapters": {}, "examples": []})
                g["judged"] += 1
                if sa[f] == sb[f]:
                    continue
                g["differ"] += 1
                if wgd.whole(excepted.get(f, [])):
                    g["excepted"] += 1
                    continue
                ch = sa[S.CHAPTER]
                g["chapters"][ch] = g["chapters"].get(ch, 0) + 1
                if len(g["examples"]) < EXAMPLES:
                    g["examples"].append("%s k=%s %d/%d" % (case, k, sa[f], sb[f]))
    return {"groups": groups, "other": other, "missing": missing, "totals": totals}


def write(result: dict, fields: list[str], by: list[str], out: Path = OUT) -> list:
    """Write the tables; -> the groups where the field differs and no exception covers it."""
    out.mkdir(parents=True, exist_ok=True)
    head = ["field", "kind"] + [short(g) for g in by] + ["judged", "differ", "excepted",
                                                         "open", "chapters", "examples"]
    rows = []
    for key in sorted(result["groups"], key=lambda k: (fields.index(k[0]),) + tuple(
            str(v) for v in k[1:])):
        g = result["groups"][key]
        if not g["differ"]:
            continue
        chapters = " ".join("%d:%d" % kv for kv in sorted(g["chapters"].items()))
        rows.append([short(key[0])] + [str(v) for v in key[1:]] + [
            str(g["judged"]), str(g["differ"]), str(g["excepted"]),
            str(g["differ"] - g["excepted"]), chapters, "; ".join(g["examples"])])
    (out / "groups.tsv").write_text("\n".join("\t".join(r) for r in [head] + rows) + "\n",
                                    encoding="utf-8")
    md = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    md += ["| " + " | ".join(r) + " |" for r in rows]
    (out / "groups.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out / "other.tsv").write_text("".join("%s\t%d\t%s\n" % (c, k, " ; ".join(d))
                                           for c, k, d in result["other"]), encoding="utf-8")
    return [r for r in rows if r[head.index("open")] != "0"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--fields", nargs="+", default=S.VIEW)
    ap.add_argument("--by", nargs="+", default=[S.ACTIVE, S.RUNCHAR_ALLOC])
    ap.add_argument("--a", default="orig")
    ap.add_argument("--b", default="rebuild")
    args = ap.parse_args(argv)
    known = S.SCALARS + S.DERIVED
    bad = [f for f in args.fields + args.by if f not in known]
    if bad:
        ap.error("not a scalar or derived field: %s" % ", ".join(bad))
    names = list(cases.read_cases())
    result = survey(names, args.fields, args.by, args.a, args.b, wgd.load_exceptions())
    open_rows = write(result, args.fields, args.by)
    t = result["totals"]
    print("%d cases (%d without both runs: %s), %d checkpoints, %d judged on both sides" % (
        len(names), len(result["missing"]), " ".join(result["missing"]) or "-",
        t["checkpoints"], t["judged"]))
    groups = [k for k, g in result["groups"].items() if g["differ"]]
    print("%d groups where a field differs, %d of them not covered by an exception" % (
        len(groups), len(open_rows)))
    print("%d checkpoints where another field differs (other.tsv)" % len(result["other"]))
    print("tables in %s" % OUT)
    return 1 if open_rows or result["other"] or result["missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
