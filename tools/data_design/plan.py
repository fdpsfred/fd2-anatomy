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
            if not SEED.match(s):
                raise SystemExit(f"{path}: unit {u}: bad seed {s!r}")
        fu = [int(x) for x in r["followups"].split(",") if x]
        out.append({"n": len(out) + 1, "unit": u, "seeds": seeds, "followups": fu, "note": r["note"]})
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


def ghidra_rows(f: dr.Facts, res: dr.Result, u: dict, keys: set[str]) -> list[dict]:
    rs = ranges_of(u)

    def inside(a: str) -> bool:
        if "::" in a:
            return False
        v = int(a, 16)
        return any(lo <= v < hi for lo, hi in rs)
    rows = []
    for d in res.dests:
        if d["destination"] == "closed fact fix_off32_" or not inside(d["addr"]):
            continue
        rows.append({"kind": d["kind"], "addr": d["addr"], "label": d["label"], "place": d["place"],
                     "detail": f"destination now: {d['destination']}"})
    for d in res.defects:
        k = d["defect"].split(":", 1)[1]
        mid = d["defect"].startswith("mid:")
        if (not mid and k in keys) or (mid and inside(d["defect"].split(":")[1])):
            rows.append({"kind": "defect", "addr": "", "label": d["defect"], "place": d["func"], "detail": d["detail"]})
    return rows


def struct_fields(recs: dict[str, dict], keys: list[str], types: list[str]) -> list[dict]:
    rows = []
    for t in types:
        pat = re.compile(r"`?" + re.escape(t) + r"`?[^+\n]{0,12}\+\s*0x([0-9A-Fa-f]+)")
        agg = collections.defaultdict(lambda: {"count": 0, "classes": collections.Counter(), "keys": []})
        for k in keys:
            for m in pat.finditer(recs[k]["target"]):
                a = agg[int(m.group(1), 16)]
                a["count"] += 1
                a["classes"][recs[k]["class"]] += 1
                if len(a["keys"]) < 8:
                    a["keys"].append(k)
                break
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
    f = dr.load(out / "facts", dr.collect_fresh(out / "facts"))
    res = dr.data_rollcall(f, dr.RECORDS, reviewed=False)
    recs = res.rres.recs
    fu_rows = {int(r["n"]): r for r in R.universe.read_tsv(FOLLOWUPS)}
    mine = {n for n, r in fu_rows.items() if "32" in r["tickets"].split(",")}
    assigned = set()
    found = {}
    for u in units:
        found[u["unit"]] = candidates(f, recs, u)
    listed = collections.defaultdict(list)
    for name, c in found.items():
        for k in c:
            listed[k].append(name)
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
        R.write_tsv(ghidra_rows(f, res, u, set(keys)), GH_COLS, d / "ghidra.tsv")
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
                       "ghidra": sum(1 for _ in R.universe.read_tsv(d / "ghidra.tsv")),
                       "followups": len(u["followups"])}
    unassigned = sorted(mine - assigned)
    pick = [u for u in units if not only or u["unit"] in only]
    data = {"total": len(units), "dir": (out / "units").relative_to(REPO).as_posix(), "done": done,
            "units": [{k: u[k] for k in ("n", "unit", "seeds", "counts", "note")} for u in pick]}
    js = ("export const meta = { name: 'data-design-plan', description: "
          "'Units of the stage-2 data-object design (written by tools/data_design/plan.py)' }\n"
          f"return {json.dumps(data, ensure_ascii=False)}\n")
    (out / "units.wf.js").write_text(js, encoding="utf-8", newline="\n")
    return {**data, "unassigned_followups": unassigned, "units_all": units}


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
    print(f"wrote {(a.out.resolve() / 'units.wf.js')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
