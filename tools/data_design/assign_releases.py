"""Key lists from the destinations the committed records give their released keys.

    python tools/data_design/assign_releases.py --units UNITS.tsv [--write] [--out DIR]

A designer that releases a key ('-' in '## 紀錄對應') begins the row's note with where it belongs:
'→ <unit>', a unit of the list, or '→ new:<name>', a unit proposed to the orchestrator (ticket 32).
This script reads the records committed in HEAD and turns those destinations into the key lists
data_unit_keys/<unit>.tsv next to UNITS.tsv (tools/data_design/plan.py reads them: the key becomes a
candidate of that unit, and consistency.py checks that it ends up claimed there). It copies what
the judges wrote; it assigns nothing by itself:

- a key released on to another unit by its destination follows the chain to the last destination;
- '→ new:<name>' counts as '→ <name>' once the orchestrator has added <name> to UNITS.tsv; until
  then it is a proposal (proposals.tsv: name, the count and the keys);
- a release without a destination (a record older than the rule), one naming a unit that is not
  in the list without 'new:', a key whose releases end at two different units or in a circle, and
  a key already in the list of a unit that did not release it are reported and left alone.

Without --write nothing is changed. With --write the missing entries are appended to the key lists
(columns key from note; from is the releasing record), and an entry of a unit that released the key
on is moved. Written into the emptied DIR (default workspace/data_design/releases/):

  assign.tsv     key released_by destination status note
  proposals.tsv  name count keys

Exit 1 while any release is not in the key list of its destination: a proposal, a missing or
unknown destination, a conflict, and, without --write, every entry still to add. A malformed
'## 紀錄對應' table stops the script.
"""
from __future__ import annotations

import argparse
import collections
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import decisions as DEC  # noqa: E402
import plan as PL  # noqa: E402
import unit as U  # noqa: E402

dr = U.dr
R = dr.rollcall
WORK = U.WORK / "releases"
ASSIGN_COLS = ("key", "released_by", "destination", "status", "note")
PROPOSAL_COLS = ("name", "count", "keys")


def unit_of(file: str) -> str:
    return file[len("data/"):-len(".md")]


def final_destinations(claims: list, units: set[str]) -> dict[str, dict]:
    """key -> {status, destination, released_by, note}: where the releases of the key end.
    status: assign (a unit of the list), proposal (a new: name not in the list yet), or a problem:
    no destination, two destinations, circle."""
    per = collections.defaultdict(dict)                 # key -> releasing unit -> (destination, note)
    for c in claims:
        if c.src == dr.RELEASE:
            d = DEC.destination(c.note)
            # 'new:' stays in the name until the unit is in the list: '→ <unit>' of no unit is a mistake
            per[c.key][unit_of(c.file)] = (None if d is None else d[1] if not d[0] or d[1] in units else "new:" + d[1],
                                           c.note)
    out = {}
    for k, rel in per.items():
        missing = sorted(u for u, (d, _) in rel.items() if d is None)
        if missing:
            out[k] = {"status": "no destination", "destination": "", "released_by": ",".join(missing),
                      "note": rel[missing[0]][1]}
            continue
        ends = sorted({(d, u) for u, (d, _) in rel.items() if d not in rel})
        dests = sorted({d for d, _ in ends})
        if not dests:
            out[k] = {"status": "circle", "destination": "", "released_by": ",".join(sorted(rel)), "note": ""}
        elif len(dests) > 1:
            out[k] = {"status": "two destinations", "destination": ",".join(dests),
                      "released_by": ",".join(u for _, u in ends), "note": ""}
        else:
            d, by = ends[0]
            status = "assign" if d in units else "proposal" if d.startswith("new:") else "unknown unit"
            out[k] = {"status": status, "destination": d[4:] if status == "proposal" else d, "released_by": by,
                      "note": rel[by][1], "_releasers": set(rel)}
    return out


def read_lists(d: Path) -> dict[str, list[dict]]:
    out = {}
    for p in sorted(d.glob("*.tsv")) if d.is_dir() else []:
        head, rows = R.read_tsv_exact(p)
        if tuple(head) != PL.KEY_COLS:
            raise SystemExit(f"{p}: columns {head}, not {list(PL.KEY_COLS)}")
        out[p.stem] = [{c: r[c] for c in PL.KEY_COLS} for r in rows]
    return out


def assign(units_file: Path, out: Path, write: bool, repo: Path = U.REPO) -> dict:
    out = dr.de.inside_workspace(out)
    units = {u["unit"] for u in PL.read_units(units_file)}
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    bad: list[str] = []
    claims = dr.read_claims(U.records_copy("_releases", out, repo), bad)
    if bad:
        raise SystemExit("malformed '## 紀錄對應' tables (their releases cannot be read):\n" + "\n".join(bad))
    final = final_destinations(claims, units)
    keys_dir = units_file.parent / PL.KEYS_DIR
    lists = read_lists(keys_dir)
    where = {r["key"]: u for u, rows in lists.items() for r in rows}
    rows, changed = [], set()
    for k in sorted(final, key=DEC.order):
        x = final[k]
        row = {"key": k, "released_by": x["released_by"], "destination": x["destination"], "status": x["status"],
               "note": x["note"]}
        if x["status"] == "assign":
            have = where.get(k)
            if have == x["destination"]:
                row["status"] = "listed"
            elif have is not None and have not in x["_releasers"]:
                row["status"] = f"conflict: in the key list of {have}, which did not release it"
            else:
                row["status"] = "added" if write else "to add"
                if write:
                    if have is not None:                 # the unit holding it released it on
                        lists[have] = [r for r in lists[have] if r["key"] != k]
                        changed.add(have)
                    lists.setdefault(x["destination"], []).append(
                        {"key": k, "from": f"data/{x['released_by']}.md", "note": x["note"]})
                    changed.add(x["destination"])
        rows.append(row)
    if write:
        keys_dir.mkdir(exist_ok=True)
        for u in sorted(changed):
            R.write_tsv(lists[u], PL.KEY_COLS, keys_dir / f"{u}.tsv")
    R.write_tsv(rows, ASSIGN_COLS, out / "assign.tsv")
    prop = collections.defaultdict(list)
    for r in rows:
        if r["status"] == "proposal":
            prop[r["destination"]].append(r["key"])
    R.write_tsv([{"name": n, "count": str(len(ks)), "keys": ",".join(ks)} for n, ks in sorted(prop.items())],
                PROPOSAL_COLS, out / "proposals.tsv")
    return {"rows": rows, "status": collections.Counter(r["status"].split(":")[0] for r in rows),
            "proposals": {n: len(ks) for n, ks in prop.items()}}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--units", type=Path, required=True, help="the orchestrator's unit list")
    ap.add_argument("--write", action="store_true", help="append the missing entries to the key lists")
    ap.add_argument("--out", type=Path, default=WORK)
    a = ap.parse_args(argv)
    d = assign(a.units.resolve(), a.out, a.write)
    print(f"released keys {len(d['rows'])}: " + (", ".join(f"{k} {v}" for k, v in sorted(d["status"].items())) or "-"))
    for n, c in sorted(d["proposals"].items()):
        print(f"  proposed unit {n}: {c} keys (add it to the unit list, or have the releasing unit revised)")
    print(f"wrote {a.out.resolve() / 'assign.tsv'}")
    open_ = [r for r in d["rows"] if r["status"] not in ("listed", "added")]
    return 1 if open_ else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
