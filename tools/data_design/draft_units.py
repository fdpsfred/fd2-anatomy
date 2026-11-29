"""Draft of the unit list of the data-object design: where every record and Ghidra item still to be
designed falls, by closed facts only.

    python tools/data_design/draft_units.py --units UNITS.tsv [--out DIR]

Run with Ghidra open (FD2.LE, Ghidra MCP on 127.0.0.1:8089). UNITS.tsv is the unit list as it
stands (tools/data_design/plan.py); the draft proposes the units to append to it. A seed only says
where a unit's candidates lie; which object a record belongs to stays the designer's decision, and
the orchestrator adjusts and merges the draft before appending it (new units go at the end). The
rules (ticket 32):

  struct      every struct or union of the src/ headers that no unit seeds: struct:<type>
  data        every memory block without instructions is cut, by address, into runs of whole src/
              globals: range:<lo>-<hi> plus name:<global> of each global in the run. A run grows
              while its required candidates stay within MAX_REQUIRED and its open Ghidra items
              within MAX_GHIDRA (plan.py); a global that is over a limit alone is cut at the labels
              of Ghidra behind it. The addresses before the first and after the last src/ global of
              the block are cut the same way at the labels of Ghidra. Addresses a unit already has
              in a range are left out. What stays over a limit lies at one address and is marked.
  unowned     the blocks holding instructions, the addresses below the image, the gaps between and
              after the blocks, and every overlay block: one _unowned_* unit each
  param       an immediate used as a parameter belongs to the callee. A callee with PARAM_OWN or
              more candidates is a unit (param:<callee>#<k> of every position); with more than
              MAX_REQUIRED, one unit per position; the smaller callees are merged by the .c file
              defining them, the callees src/ does not define into one unit
  rest        every .c file of src/: rest:<path>, the required records of its functions that
              nothing else lists

A proposed name that a unit of UNITS.tsv already has gets the first free suffix _2, _3, ... (a
params_<file> unit of an earlier draft, when callees of that file have candidates again).
A unit other than a struct's that would have no required candidate and no Ghidra item is not
proposed (empty.tsv lists them); a struct without candidates still has its layout and field names
to design. Written into the emptied DIR (default workspace/data_design/draft/, inside workspace/):

  draft_units.tsv       unit seeds followups note -- the rows to append; note holds the counts
  empty.tsv             unit seeds -- the proposals left out as empty
  value_candidates.tsv  value count positions writings top_positions top_targets -- every value
                        that VALUE_COUNT or more named_const immediates still to be claimed have, at
                        VALUE_POSITIONS or more uses: what the judge of the base vocabulary reads
                        to decide the value: units (the script proposes none); writings and
                        top_targets count the stage-1 targets (plan.py's neutral_target)
  values/<value>.tsv    key func subject target note -- every such record of a listed value
  plan/                 plan.py on the unit list with the draft appended (its key lists are the
                        ones next to UNITS.tsv)

Nothing here judges, claims or designs anything.
"""
from __future__ import annotations

import argparse
import bisect
import collections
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
GA = PL.GA
WORK = U.WORK / "draft"
PARAM_OWN = 40          # candidates from which a callee's parameters are a unit of their own
VALUE_COUNT = 30        # value_candidates.tsv: at least this many immediates of the value ...
VALUE_POSITIONS = 3     # ... at this many uses or more
EMPTY_COLS = ("unit", "seeds")
VALUE_COLS = ("value", "count", "positions", "writings", "top_positions", "top_targets")
VALUE_REC_COLS = ("key", "func", "subject", "target", "note")
PARAM_USE = re.compile(r"^param:([A-Za-z_]\w*)#(\d+)$")


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")


def cut_out(lo: int, hi: int, taken: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """[lo, hi) without the taken intervals, as ascending intervals."""
    out, a = [], lo
    for tl, th in sorted(taken):
        if th <= a or tl >= hi:
            continue
        if tl > a:
            out.append((a, tl))
        a = max(a, th)
    if a < hi:
        out.append((a, hi))
    return out


class Weights:
    """What a range of the default space would bring to a unit: the required records still to be
    claimed that access it or name one of its src/ globals, and the open Ghidra items in it."""

    def __init__(self, f, recs: dict, todo: set[str], access: "PL.Access", open_items: list[dict]):
        self.access, self.todo = access, todo
        self.by_name = collections.defaultdict(set)      # identifier -> the keys a name: seed finds
        for k in todo:
            for ident in PL.backticked(PL.neutral_target(recs[k])):
                self.by_name[ident].add(k)
            for part in f.fx.imm.get(k, {}).get("subject", "").split("|"):
                if part.startswith("m:g:"):
                    self.by_name[part[4:].split("+", 1)[0]].add(k)
        self.items = sorted((a, i) for i, x in enumerate(open_items) for sp, a in x["_at"] if sp == "")

    def keys(self, lo: int, hi: int, names: list[str]) -> set[str]:
        ks = self.access.keys_in("", lo, hi) & self.todo
        for n in names:
            ks |= self.by_name.get(n, set())
        return ks

    def ghidra(self, lo: int, hi: int) -> set[int]:
        return {i for _, i in self.items[bisect.bisect_left(self.items, (lo, -1)):bisect.bisect_left(self.items, (hi, -1))]}


def runs(atoms: list[tuple[int, int, list[str]]], w: Weights) -> list[tuple[int, int, list[str]]]:
    """Greedy runs of consecutive atoms (lo, hi, names): a run is closed before the atom that would
    take it over MAX_REQUIRED records or MAX_GHIDRA items. An atom that is over a limit alone is a
    run of its own."""
    out = []
    cur = None
    for lo, hi, names in atoms:
        ks, gs = w.keys(lo, hi, names), w.ghidra(lo, hi)
        if cur and (len(cur[3] | ks) > PL.MAX_REQUIRED or len(cur[4] | gs) > PL.MAX_GHIDRA):
            out.append(tuple(cur[:3]))
            cur = None
        if cur is None:
            cur = [lo, hi, list(names), set(ks), set(gs)]
        else:
            cur[1] = hi
            cur[2].extend(names)
            cur[3] |= ks
            cur[4] |= gs
    if cur:
        out.append(tuple(cur[:3]))
    return out


def over(w: Weights, lo: int, hi: int, names: list[str]) -> bool:
    return len(w.keys(lo, hi, names)) > PL.MAX_REQUIRED or len(w.ghidra(lo, hi)) > PL.MAX_GHIDRA


def atoms_at(starts: list[tuple[int, list[str]]], lo: int, hi: int) -> list[tuple[int, int, list[str]]]:
    """The atoms of [lo, hi): one from each start (address, names) to the next; the bytes before the
    first start are an atom of their own."""
    pts = sorted((a, n) for a, n in starts if lo <= a < hi)
    merged: list[tuple[int, list[str]]] = []
    for a, n in pts:
        if merged and merged[-1][0] == a:
            merged[-1][1].extend(n)
        else:
            merged.append((a, list(n)))
    if not merged or merged[0][0] > lo:
        merged.insert(0, (lo, []))
    return [(a, merged[i + 1][0] if i + 1 < len(merged) else hi, n) for i, (a, n) in enumerate(merged)]


def data_units(f, src, existing: list[dict], w: Weights) -> list[dict]:
    """The data rule and the unowned rule."""
    blocks = [(r["name"], *PL.split_addr(r["start"]), PL.split_addr(r["end"])[1] + 1) for r in f.df["blocks"]]
    plain = sorted((lo, hi, name) for name, sp, lo, hi in blocks if sp == "")
    held = PL.code_blocks(f)
    code = {name for lo, hi, name in plain if (lo, hi) in held}
    taken = [(lo, hi) for u in existing for sp, lo, hi in PL.ranges_of(u) if sp == ""]
    seeded = {s.split(":", 1)[1] for u in existing for s in u["seeds"] if s.startswith("name:")}
    defined = {n for n, gs in src.types.globals.items() if any(not g.extern for g in gs)}
    addr_of: dict[str, int] = {}
    label_at = collections.defaultdict(list)
    for r in f.df["labels"]:
        if "::" not in r["addr"]:
            a = int(r["addr"], 16)
            label_at[a].append(r["name"])
            if r["name"] in defined:
                addr_of.setdefault(r["name"], a)
    item_len = {int(i["addr"], 16): int(i["len"]) for i in f.dres.items if i["len"] and "::" not in i["addr"]}
    out = []

    def unit(name: str, lo: int, hi: int, names: list[str], what: str) -> None:
        seeds = [f"range:{lo:08x}-{hi:08x}"] + [f"name:{n}" for n in names if n not in seeded]
        out.append({"unit": name, "seeds": seeds, "what": what})
    for lo, hi, name in plain:
        if name in code:
            for a, b in cut_out(lo, hi, taken):
                unit(f"_unowned_{slug(name)}" + (f"_{a:08x}" if (a, b) != (lo, hi) else ""), a, b, [],
                     f"程式碼物件 {name} 內的標籤與引用")
            continue
        globs = sorted((a, n) for n, a in addr_of.items() if lo <= a < hi)
        if globs:
            last = globs[-1][0]
            zones = [(lo, globs[0][0], False), (globs[0][0], last + max(1, item_len.get(last, 1)), True),
                     (last + max(1, item_len.get(last, 1)), hi, False)]
        else:
            zones = [(lo, hi, False)]
        for zl, zh, middle in zones:
            for a, b in cut_out(zl, zh, taken):
                if middle:
                    atoms = []
                    for al, ah, names in atoms_at([(x, [n]) for x, n in globs], a, b):
                        if over(w, al, ah, names):
                            # a src/ global with too much behind it: cut at the labels of Ghidra
                            inner = [(al, names)] + [(x, []) for x in label_at if al < x < ah]
                            atoms.extend(atoms_at(inner, al, ah))
                        else:
                            atoms.append((al, ah, names))
                else:
                    atoms = atoms_at([(x, []) for x in label_at if a <= x < b], a, b)
                for rl, rh, names in runs(atoms, w):
                    what = (f"資料區 {name}：src/ 全域 {len(names)} 個（{names[0]} … {names[-1]}）" if names
                            else f"資料區 {name}：沒有 src/ 全域起點的位址段")
                    unit(f"{slug(name)}_{rl:08x}", rl, rh, names, what)
    # below the image, between and after the blocks
    edge = 0
    gaps = []
    for lo, hi, _ in plain:
        if lo > edge:
            gaps.append((edge, lo))
        edge = max(edge, hi)
    if edge < 0xFFFFFFFF:
        gaps.append((edge, 0xFFFFFFFF))
    if any(a == 0xFFFFFFFF for a, _ in w.items):
        raise SystemExit("a Ghidra item at ffffffff: no range: seed can hold it")
    below = [g for g in gaps if g[0] == 0 and plain]
    pieces = [(x, y) for a, b in below for x, y in cut_out(a, b, taken)]
    if pieces:
        out.append({"unit": "_unowned_below_image", "seeds": [f"range:{a:08x}-{b:08x}" for a, b in pieces],
                    "what": "映像以下的位址上的標籤與引用"})
    rest = [(x, y) for a, b in gaps if (a, b) not in below for x, y in cut_out(a, b, taken)]
    if rest:
        out.append({"unit": "_unowned_outside", "seeds": [f"range:{a:08x}-{b:08x}" for a, b in rest],
                    "what": "所有記憶體區塊以外的位址上的標籤與引用"})
    for name, sp, lo, hi in blocks:
        if sp:
            held_sp = [(a, b) for u in existing for s, a, b in PL.ranges_of(u) if s == sp]
            for a, b in cut_out(lo, hi, held_sp):
                out.append({"unit": f"_unowned_{slug(name)}" + (f"_{a:08x}" if (a, b) != (lo, hi) else ""),
                            "seeds": [f"range:{sp}::{a:08x}-{b:08x}"],
                            "what": f"overlay 空間 {name} 的標籤"})
    return out


def param_units(f, recs: dict, todo: set[str], existing: list[dict], files: dict[str, str]) -> list[dict]:
    """The param rule."""
    have = {s for u in existing for s in u["seeds"] if s.startswith("param:")}
    per = collections.defaultdict(lambda: collections.defaultdict(set))     # callee -> position -> keys
    for k in todo:
        for part in f.fx.imm.get(k, {}).get("subject", "").split("|"):
            m = PARAM_USE.match(part)
            if m and part not in have:
                per[m.group(1)][int(m.group(2))].add(k)
    out = []
    merged = collections.defaultdict(list)
    for callee in sorted(per):
        pos = per[callee]
        n = len(set().union(*pos.values()))
        seeds = [f"param:{callee}#{k}" for k in sorted(pos)]
        if n > PL.MAX_REQUIRED:
            for k in sorted(pos):
                out.append({"unit": f"param_{callee}_{k}", "seeds": [f"param:{callee}#{k}"],
                            "what": f"傳給 {callee} 第 {k + 1} 個參數的常數"})
        elif n >= PARAM_OWN:
            out.append({"unit": f"param_{callee}", "seeds": seeds, "what": f"傳給 {callee} 各參數的常數"})
        else:
            merged[files.get(callee, "")].extend(seeds)
    for path in sorted(merged):
        if path:
            out.append({"unit": f"params_{slug(path[:-2])}", "seeds": merged[path],
                        "what": f"傳給 src/{path} 中候選不到 {PARAM_OWN} 筆的函式的參數常數"})
        else:
            out.append({"unit": "params_library", "seeds": merged[path],
                        "what": f"傳給 src/ 沒有定義的函式（函式庫）而候選不到 {PARAM_OWN} 筆的參數常數"})
    return out


def value_candidates(f, recs: dict, todo: set[str], out: Path) -> list[dict]:
    """value_candidates.tsv's rows, and out/<value>.tsv with every record of each listed value."""
    out.mkdir(parents=True, exist_ok=True)
    per = collections.defaultdict(list)
    for k in todo:
        r = f.fx.imm.get(k)
        if r and r["value"] and recs[k]["class"] == "named_const":
            per[int(r["value"], 16)].append(k)
    rows = []
    for v, ks in sorted(per.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        pos = collections.Counter(f.fx.imm[k]["subject"] or "(none)" for k in ks)
        ways = collections.Counter(" ".join(PL.neutral_target(recs[k]).split()) for k in ks)
        if len(ks) >= VALUE_COUNT and len(pos) >= VALUE_POSITIONS:
            rows.append({"value": f"{v:#x}", "count": str(len(ks)), "positions": str(len(pos)),
                         "writings": str(len(ways)),
                         "top_positions": " ;; ".join(f"{n}x {p}" for p, n in pos.most_common(5)),
                         "top_targets": " ;; ".join(f"{n}x {t}" for t, n in ways.most_common(3))})
            R.write_tsv([{"key": k, "func": recs[k]["_func"], "subject": f.fx.imm[k]["subject"],
                          "target": recs[k]["target"], "note": recs[k]["note"]} for k in sorted(ks, key=lambda k: (k[2:10], k))],
                        VALUE_REC_COLS, out / f"{v:#x}.tsv")
    return rows


def name_proposals(proposals: list[dict], names: set[str]) -> None:
    """A proposal whose name a unit of the list (names) already has -- a merged params_<file> unit
    of an earlier draft, when callees of the same file have candidates again -- is renamed with the
    first suffix _2, _3, ... that neither the list nor another proposal has. Two proposals of the
    same name, or a malformed name, are an error of this script."""
    proposed = set()
    for p in proposals:
        if p["unit"] in proposed or not U.UNIT_NAME.match(p["unit"]):
            raise SystemExit(f"draft unit name {p['unit']!r} is proposed twice or malformed")
        proposed.add(p["unit"])
    seen = set(names) | proposed
    for p in proposals:
        if p["unit"] in names:
            n = 2
            while f"{p['unit']}_{n}" in seen:
                n += 1
            p["unit"] = f"{p['unit']}_{n}"
            seen.add(p["unit"])


def draft(units_file: Path, out: Path) -> dict:
    out = dr.de.inside_workspace(out)
    existing = PL.read_units(units_file)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    f = U.facts_for(out / "facts")
    res = dr.data_rollcall(f, U.records_copy("_draft", out), reviewed=False)
    recs = res.rres.recs
    src = GA.parse_src()
    files = PL.function_files()
    access = PL.Access(f)
    items = PL.ghidra_items(res, access)
    open_items = [x for x in items if x["_open"]]
    todo = {k for k, r in recs.items() if r["class"] in dr.VOCAB_CLASSES and k not in res.claims}
    w = Weights(f, recs, todo, access, open_items)
    names = {u["unit"] for u in existing}
    seeded = {s for u in existing for s in u["seeds"]}

    proposals = []
    for n, ts in sorted(src.types.types.items()):
        if ts[0].kind in ("struct", "union") and f"struct:{n}" not in seeded:
            proposals.append({"unit": n, "seeds": [f"struct:{n}"], "what": f"{ts[0].kind} {n}（{ts[0].path}）"})
    proposals += data_units(f, src, existing, w)
    proposals += param_units(f, recs, todo, existing, files)
    for path in sorted(set(files.values())):
        if f"rest:{path}" not in seeded:
            proposals.append({"unit": f"rest_{slug(path[:-2])}", "seeds": [f"rest:{path}"],
                              "what": f"src/{path} 的函式中沒有其他單位列為候選的紀錄"})
    name_proposals(proposals, names)

    # the sizes, by the planner's own search over the unit list with the proposals appended
    units = existing + [{"n": len(existing) + i + 1, "unit": p["unit"], "seeds": p["seeds"], "followups": [],
                         "note": p["what"]} for i, p in enumerate(proposals)]
    key_lists = PL.read_key_lists(units_file, existing, recs)
    found = PL.find_candidates(f, recs, units, key_lists, res.claims, access,
                               PL.released_pairs(U.records_copy("_draft", out)))
    rows, empty = [], []
    for u in units[len(existing):]:
        keys = set(found[u["unit"]])
        req = sum(1 for k in keys if recs[k]["class"] in dr.VOCAB_CLASSES)
        gh = sum(1 for x in PL.ghidra_rows(items, u, keys) if x["_open"])
        if not req and not gh and not any(s.startswith("struct:") for s in u["seeds"]):
            empty.append({"unit": u["unit"], "seeds": ",".join(u["seeds"])})
            continue
        over = "；超過上限" if req > PL.MAX_REQUIRED or gh > PL.MAX_GHIDRA else ""
        rows.append({"unit": u["unit"], "seeds": ",".join(u["seeds"]), "followups": "",
                     "note": f"{u['note']}；必要候選 {req} 筆、未歸宿的 Ghidra 項目 {gh} 個{over}"})
    R.write_tsv(rows, PL.UNIT_COLS, out / "draft_units.tsv")
    R.write_tsv(empty, EMPTY_COLS, out / "empty.tsv")
    values = value_candidates(f, recs, todo, out / "values")
    R.write_tsv(values, VALUE_COLS, out / "value_candidates.tsv")

    # the plan of the unit list with the draft appended: what stays uncovered
    combined = out / "units_with_draft.tsv"
    head, old = R.read_tsv_exact(units_file)
    R.write_tsv([{c: r[c] for c in PL.UNIT_COLS} for r in old] + rows, PL.UNIT_COLS, combined)
    d = PL.plan(combined, out / "plan", keys_dir=units_file.parent / PL.KEYS_DIR)
    return {"rows": rows, "empty": empty, "values": values, "plan": d}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--units", type=Path, required=True, help="the unit list as it stands (unit seeds followups note)")
    ap.add_argument("--out", type=Path, default=WORK)
    a = ap.parse_args(argv)
    d = draft(a.units.resolve(), a.out)
    kinds = collections.Counter(re.split(r"(?<=.)_", r["unit"], maxsplit=1)[0] for r in d["rows"])
    c = d["plan"]["uncovered"]
    over = [r["unit"] for r in d["rows"] if r["note"].endswith("超過上限")]
    print(f"draft units {len(d['rows'])} ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}); "
          f"left out as empty {len(d['empty'])}; over a limit {len(over)}: {', '.join(over) or '-'}")
    print(f"values for the base-vocabulary judge {len(d['values'])} (value_candidates.tsv)")
    print(f"with the draft appended, not covered by any unit: required records {c['records']}, open Ghidra items "
          f"{c['ghidra']}, uint32 globals {c['uint32']}")
    print(f"wrote {a.out.resolve() / 'draft_units.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
