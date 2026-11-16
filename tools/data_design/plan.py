"""Plan one run of the data-object design workflow: each unit's candidate evidence and the order.

    python tools/data_design/plan.py --units UNITS.tsv [--only U1,U2] [--out DIR]

Run before every launch (and every relaunch) of tools/data_design/design.wf.js, with Ghidra open
(FD2.LE, Ghidra MCP on 127.0.0.1:8089). A unit is one data object (a struct type, a global or a
table, a group of constants) or a batch of scattered Ghidra labels; the orchestrator lists the units
in UNITS.tsv (columns `unit seeds followups note`, see _index.md). Seeds say where a unit's evidence
lies; they are facts to search by, never a decision:

  struct:<type>        records whose target names <type> in backticks; immediates whose use is a
                       field of <type> as the decompiler types it (m:f:<type>.)
  name:<identifier>    records whose target names it in backticks; immediates used on the global of
                       that name (m:g:<name>)
  range:<lo>-<hi>      the addresses lo..hi-1 (8 hex digits): records of the keys accessing them
                       (tools/data_evidence/ access.tsv) and the Ghidra labels, unnamed addresses,
                       unsupported references and data-definition defects there
  param:<func>#<k>     immediates whose use is parameter k (from 0) of <func>

Into the emptied output directory (default workspace/data_design/plan/, inside workspace/):

  facts/                        the data roll-call's facts, collected afresh (tools/data_rollcall/)
  units/<unit>/records.tsv      the candidate classification records:
                                key func class required target note basis why also
                                required  yes for the vocabulary classes (every key of them must
                                          end up claimed by one data object), no for the others
                                why       which seeds found it; also: the other units listing it
  units/<unit>/ghidra.tsv       kind addr label place detail -- labels (not fix_off32_ closed facts),
                                unnamed DAT_ addresses, unsupported references and defects in the
                                unit's ranges or on its candidate keys
  units/<unit>/fields.tsv       for struct seeds: offset count classes keys -- the offsets written
                                as "<type> +0x.." in the candidate targets (a reading aid)
  units/<unit>/followups.tsv    n text -- the stage-1 follow-ups the orchestrator assigned
  units.wf.js                   the workflow data: {total, dir, done, units}

A committed unit (trailer Data-Object) that is not in UNITS.tsv stops the plan. Every follow-up of
ticket 32 in .scratch/.../phase1_followups.tsv that no unit lists is printed (the orchestrator
assigns each one). Nothing here judges, claims or designs anything.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unit as U  # noqa: E402

dr = U.dr
R = dr.rollcall
REPO = U.REPO
WORK = U.WORK / "plan"
FOLLOWUPS = REPO / ".scratch" / "src-ghidra-refine-run" / "phase1_followups.tsv"
UNIT_COLS = ("unit", "seeds", "followups", "note")
SEED = re.compile(r"^(struct|name):([A-Za-z_]\w*)$|^range:([0-9a-f]{8})-([0-9a-f]{8})$|^param:([A-Za-z_]\w*)#(\d+)$")
# candidate classes: the vocabulary classes and the classes whose target names a data object
CANDIDATE = dr.VOCAB_CLASSES + ("array_elem", "block_range", "local_array_elem", "stride_part")
REC_COLS = ("key", "func", "class", "required", "target", "note", "basis", "why", "also")
GH_COLS = ("kind", "addr", "label", "place", "detail")
FIELD_COLS = ("offset", "count", "classes", "keys")
KEYS_DIR = "data_unit_keys"
KEY_COLS = ("key", "from", "note")
UNCOVERED_REC_COLS = ("key", "func", "class", "target", "subject")
UNCOVERED_GH_COLS = ("kind", "addr", "label", "place", "detail")
REVIEW_PASSED = re.compile(r"^審核結果：通過\s*$", re.M)
OPEN_ITEMS = "open_items.tsv"
OPEN_COLS = ("kind", "addr", "label")


def read_units(path: Path) -> list[dict]:
    head, rows = R.read_tsv_exact(path)
    if tuple(head) != UNIT_COLS:
        raise SystemExit(f"{path}: columns {head}, not {list(UNIT_COLS)}")
    out, seen = [], set()
    for r in rows:
        u = r["unit"]
        if not U.UNIT_NAME.match(u) or u in seen:
            raise SystemExit(f"{path}: bad or repeated unit {u!r}")
        seen.add(u)
        seeds = [s for s in r["seeds"].split(",") if s]
        for s in seeds:
            m = SEED.match(s)
            if not m:
                raise SystemExit(f"{path}: unit {u}: bad seed {s!r}")
            if m.group(3) and int(m.group(3), 16) >= int(m.group(4), 16):
                raise SystemExit(f"{path}: unit {u}: empty range {s!r} (the end is exclusive)")
        fu = []
        for x in r["followups"].split(","):
            if x:
                if not x.isdigit():
                    raise SystemExit(f"{path}: unit {u}: follow-up {x!r} is not a number")
                fu.append(int(x))
        out.append({"n": len(out) + 1, "unit": u, "seeds": seeds, "followups": fu, "note": r["note"]})
    return out


def read_key_lists(units_file: Path, units: list[dict], recs: dict[str, dict]) -> dict[str, dict[str, str]]:
    """unit -> {key: where it came from}: the orchestrator's key lists data_unit_keys/<unit>.tsv
    next to the unit list (columns key from note: a key released by a committed record, or one a
    follow-up names, assigned to this unit). A list for no unit, an unknown key or a key in two
    lists stops the plan."""
    d = units_file.parent / KEYS_DIR
    names = {u["unit"] for u in units}
    out: dict[str, dict[str, str]] = {}
    owner: dict[str, str] = {}
    for p in sorted(d.glob("*.tsv")) if d.is_dir() else []:
        u = p.stem
        if u not in names:
            raise SystemExit(f"{p}: {u} is not a unit of {units_file}")
        head, rows = R.read_tsv_exact(p)
        if tuple(head) != KEY_COLS:
            raise SystemExit(f"{p}: columns {head}, not {list(KEY_COLS)}")
        out[u] = {}
        for r in rows:
            k = r["key"]
            if k not in recs:
                raise SystemExit(f"{p}: {k} is not the key of a classification record")
            if k in owner:
                raise SystemExit(f"{p}: {k} is also listed for {owner[k]}")
            if not r["from"]:
                raise SystemExit(f"{p}: {k} has no 'from'")
            owner[k] = u
            out[u][k] = r["from"]
    return out


def backticked(text: str) -> set[str]:
    return R.target_identifiers(text)


def candidates(f: dr.Facts, recs: dict[str, dict], u: dict) -> dict[str, set[str]]:
    """key -> the seeds that found it."""
    by_addr = collections.defaultdict(set)
    for x in f.dres.access:
        if x["key"] and "::" not in x["addr"]:
            by_addr[int(x["addr"], 16)].add(x["key"])
    out: dict[str, set[str]] = collections.defaultdict(set)
    for s in u["seeds"]:
        m = SEED.match(s)
        kind = s.split(":")[0]
        if kind in ("struct", "name"):
            ident = m.group(2)
            sub = f"m:f:{ident}." if kind == "struct" else f"m:g:{ident}"
            for k, r in recs.items():
                if r["class"] not in CANDIDATE:
                    continue
                subj = f.fx.imm.get(k, {}).get("subject", "")
                hit = ident in backticked(r["target"]) or any(
                    p == sub or p.startswith(sub + ("" if kind == "struct" else "+")) for p in subj.split("|"))
                if hit:
                    out[k].add(s)
        elif kind == "range":
            lo, hi = int(m.group(3), 16), int(m.group(4), 16)
            for a in range(lo, hi):
                for k in by_addr.get(a, ()):
                    if k in recs and recs[k]["class"] in CANDIDATE:
                        out[k].add(s)
        else:
            want = f"param:{m.group(5)}#{m.group(6)}"
            for k, r in recs.items():
                if r["class"] in CANDIDATE and want in f.fx.imm.get(k, {}).get("subject", "").split("|"):
                    out[k].add(s)
    return out


def ranges_of(u: dict) -> list[tuple[int, int]]:
    out = []
    for s in u["seeds"]:
        m = SEED.match(s)
        if m.group(3):
            out.append((int(m.group(3), 16), int(m.group(4), 16)))
    return out


def ghidra_items(res: dr.Result) -> list[dict]:
    """Every Ghidra item of the data roll-call but the fix_off32_ closed facts, as ghidra.tsv rows,
    with where it lies: 'at' (an address in the default space, None in an overlay) and 'key' (the
    classification key of a defect that is not a mid-item label)."""
    out = []
    for d in res.dests:
        if d["destination"] == "closed fact fix_off32_":
            continue
        out.append({"kind": d["kind"], "addr": d["addr"], "label": d["label"], "place": d["place"],
                    "detail": f"destination now: {d['destination']}", "_open": d["destination"] == "none",
                    "_at": None if "::" in d["addr"] else int(d["addr"], 16), "_key": None})
    for d in res.defects:
        m = dr.DEFECT.match(d["defect"])
        if not m:
            raise SystemExit(f"defect {d['defect']!r} has no known form")
        at = m.group(3)                                # a mid-item label: [overlay::]address
        out.append({"kind": "defect", "addr": "", "label": d["defect"], "place": d["func"], "detail": d["detail"],
                    "_open": not d["exception"], "_at": None if at is None or "::" in at else int(at, 16),
                    "_key": m.group(2)})
    return out


def ghidra_rows(items: list[dict], u: dict, keys: set[str]) -> list[dict]:
    """The items in the unit's ranges, and the defects on its candidate keys."""
    rs = ranges_of(u)
    return [x for x in items
            if (x["_at"] is not None and any(lo <= x["_at"] < hi for lo, hi in rs)) or (x["_key"] in keys)]


def struct_fields(recs: dict[str, dict], keys: list[str], types: list[str]) -> list[dict]:
    rows = []
    for t in types:
        pat = re.compile(r"(?<![\w])`?" + re.escape(t) + r"\b`?[^+\n]{0,12}\+\s*0x([0-9A-Fa-f]+)")
        agg = collections.defaultdict(lambda: {"count": 0, "classes": collections.Counter(), "keys": []})
        for k in keys:
            for off in sorted({int(m.group(1), 16) for m in pat.finditer(recs[k]["target"])}):
                a = agg[off]
                a["count"] += 1
                a["classes"][recs[k]["class"]] += 1
                if len(a["keys"]) < 8:
                    a["keys"].append(k)
        for off in sorted(agg):
            a = agg[off]
            rows.append({"offset": f"{t}+0x{off:02x}", "count": str(a["count"]),
                         "classes": ",".join(f"{c}:{n}" for c, n in a["classes"].most_common()),
                         "keys": ",".join(a["keys"])})
    return rows


def plan(units_file: Path, out: Path, only: list[str] | None = None) -> dict:
    out = dr.de.inside_workspace(out)
    units = read_units(units_file)
    names = {u["unit"] for u in units}
    for o in only or []:
        if o not in names:
            raise SystemExit(f"--only: {o} is not a unit of {units_file}")
    done = U.committed_units(REPO)
    stray = [d for d in done if d not in names]
    if stray:
        raise SystemExit(f"committed units that are not in {units_file}: {stray}")
    shutil.rmtree(out, ignore_errors=True)
    f = U.facts_for(out / "facts")
    # the committed records only (as unit.py checks): half-written designs of other units take no part
    res = dr.data_rollcall(f, U.records_copy("_plan", out), reviewed=False)
    dr.write_all(res, f, out / "facts")               # the data evidence the judges read (facts/data_evidence/)
    recs = res.rres.recs
    key_lists = read_key_lists(units_file, units, recs)
    fu_rows = {int(r["n"]): r for r in R.universe.read_tsv(FOLLOWUPS)}
    mine = {n for n, r in fu_rows.items() if "32" in r["tickets"].split(",")}
    assigned = set()
    found = {}
    for u in units:
        found[u["unit"]] = candidates(f, recs, u)
        for k, src in key_lists.get(u["unit"], {}).items():
            found[u["unit"]][k].add(f"keys:{src}")
    listed = collections.defaultdict(list)
    for name, c in found.items():
        for k in c:
            listed[k].append(name)
    items = ghidra_items(res)
    covered_items = set()
    for u in units:
        d = out / "units" / u["unit"]
        d.mkdir(parents=True)
        c = found[u["unit"]]
        keys = sorted(c, key=lambda k: (recs[k]["_func"], k))
        rows = [{"key": k, "func": recs[k]["_func"], "class": recs[k]["class"],
                 "required": "yes" if recs[k]["class"] in dr.VOCAB_CLASSES else "no",
                 "target": recs[k]["target"], "note": recs[k]["note"], "basis": recs[k]["basis"],
                 "why": ",".join(sorted(c[k])), "also": ",".join(x for x in listed[k] if x != u["unit"])}
                for k in keys]
        R.write_tsv(rows, REC_COLS, d / "records.tsv")
        gh = ghidra_rows(items, u, set(keys))
        covered_items.update(id(x) for x in gh)
        R.write_tsv(gh, GH_COLS, d / "ghidra.tsv")
        types = [s.split(":", 1)[1] for s in u["seeds"] if s.startswith("struct:")]
        if types:
            R.write_tsv(struct_fields(recs, keys, types), FIELD_COLS, d / "fields.tsv")
        for n in u["followups"]:
            if n not in fu_rows:
                raise SystemExit(f"unit {u['unit']}: follow-up {n} is not in {FOLLOWUPS}")
            if n not in mine:
                raise SystemExit(f"unit {u['unit']}: follow-up {n} is not one of ticket 32")
            assigned.add(n)
        R.write_tsv([{"n": str(n), "text": fu_rows[n]["text"]} for n in u["followups"]], ("n", "text"),
                    d / "followups.tsv")
        u["counts"] = {"records": len(rows), "required": sum(1 for r in rows if r["required"] == "yes"),
                       "ghidra": len(gh), "followups": len(u["followups"])}
        u["stage"] = stage_of(u["unit"])
    unassigned = sorted(mine - assigned)
    # what no unit covers yet: the orchestrator gives each a unit (or a key list)
    unc_rec = [{"key": k, "func": r["_func"], "class": r["class"], "target": r["target"],
                "subject": f.fx.imm.get(k, {}).get("subject", "")}
               for k, r in sorted(recs.items(), key=lambda kv: (kv[1]["_func"], kv[0]))
               if r["class"] in dr.VOCAB_CLASSES and k not in res.claims and k not in listed]
    R.write_tsv(unc_rec, UNCOVERED_REC_COLS, out / "uncovered_records.tsv")
    unc_gh = [x for x in items if x["_open"] and id(x) not in covered_items]
    R.write_tsv(unc_gh, UNCOVERED_GH_COLS, out / "uncovered_ghidra.tsv")
    # every item without a place now: unit.py's final check fails on any other (an apply made it)
    R.write_tsv([x for x in items if x["_open"]], OPEN_COLS, out / OPEN_ITEMS)
    names = {s.split(":", 1)[1] for u in units for s in u["seeds"] if s.startswith("name:")}
    spans = [r for u in units for r in ranges_of(u)]
    typed = set(res.gtypes)
    unc_g = [{"name": n, "addr": a} for n, a in dr.uint32_base()
             if a not in typed and n not in names and not any(lo <= int(a, 16) < hi for lo, hi in spans)]
    R.write_tsv(unc_g, ("name", "addr"), out / "uncovered_uint32.tsv")
    pick = [u for u in units if not only or u["unit"] in only]
    data = {"total": len(units), "dir": (out / "units").relative_to(REPO).as_posix(), "done": done,
            "done_commits": U.committed(),
            "units": [{k: u[k] for k in ("n", "unit", "seeds", "counts", "note", "stage")} for u in pick]}
    js = ("export const meta = { name: 'data-design-plan', description: "
          "'Units of the stage-2 data-object design (written by tools/data_design/plan.py)' }\n"
          f"return {json.dumps(data, ensure_ascii=False)}\n")
    (out / "units.wf.js").write_text(js, encoding="utf-8", newline="\n")
    return {**data, "unassigned_followups": unassigned, "units_all": units,
            "uncovered": {"records": len(unc_rec), "ghidra": len(unc_gh), "uint32": len(unc_g)}}


def stage_of(unit: str) -> str:
    """Where the unit's record in the working tree stands: reviewed (it carries '審核結果：通過'; the
    workflow sends it straight to the applier), started (a designer wrote part of it; the next one
    continues it) or new."""
    p = dr.RECORDS / "data" / f"{unit}.md"
    if not p.is_file():
        return "new"
    return "reviewed" if REVIEW_PASSED.search(p.read_text(encoding="utf-8")) else "started"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--units", type=Path, required=True, help="the orchestrator's unit list (unit seeds followups note)")
    ap.add_argument("--only", default="", help="comma-separated units to put in units.wf.js (the others are still planned)")
    ap.add_argument("--out", type=Path, default=WORK)
    a = ap.parse_args(argv)
    only = [x for x in a.only.split(",") if x]
    d = plan(a.units.resolve(), a.out, only)
    for u in d["units_all"]:
        c = u["counts"]
        print(f"{u['n']:4} {u['unit']}: records {c['records']} (required {c['required']}), ghidra {c['ghidra']}, "
              f"follow-ups {c['followups']}{'  [committed]' if u['unit'] in d['done'] else ''}")
    if d["unassigned_followups"]:
        print(f"follow-ups of ticket 32 no unit lists ({len(d['unassigned_followups'])}): "
              + ",".join(map(str, d["unassigned_followups"])))
    c = d["uncovered"]
    print(f"not covered by any unit: required records {c['records']} (uncovered_records.tsv), "
          f"open Ghidra items {c['ghidra']} (uncovered_ghidra.tsv), uint32 globals {c['uint32']} (uncovered_uint32.tsv)")
    print(f"wrote {(a.out.resolve() / 'units.wf.js')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
