"""Plan one run of the data-object design workflow: each unit's candidate evidence and the order.

    python tools/data_design/plan.py --units UNITS.tsv [--only U1,U2] [--out DIR]

Run before every launch (and every relaunch) of tools/data_design/design.wf.js, with Ghidra open
(FD2.LE, Ghidra MCP on 127.0.0.1:8089). A unit is one data object (a struct type, a global or a
table, a group of constants) or a batch of scattered Ghidra labels; the orchestrator lists the units
in UNITS.tsv (columns `unit seeds followups note`). Seeds say where a unit's evidence
lies; they are facts to search by, never a decision:

  struct:<type>        records whose stage-1 target names <type> in backticks; immediates whose use
                       is a field of <type> as the decompiler types it (m:f:<type>.)
  name:<identifier>    records whose stage-1 target names it in backticks; immediates used on the
                       global of that name (m:g:<name>)
  range:<lo>-<hi>      the addresses lo..hi-1 (8 hex digits; range:<space>::<lo>-<hi> in an overlay
                       space): records of the keys accessing them (tools/data_evidence/ access.tsv)
                       and the Ghidra labels, unnamed addresses, unsupported references and
                       data-definition defects there (a defect of an access lies where it accesses)
  param:<func>#<k>     immediates whose use is parameter k (from 0) of <func>
  value:0x<hex>        immediates of that value
  rest:<path>          <path> is a .c file relative to src/: the required records of the functions
                       defined there that no other seed or key list of any unit lists

A stage-1 target is the neutral target the stage-1 judge wrote: of a transcribed record, the one its
note keeps behind 【中性寫法】 (tools/data_design/transcribe.py), since the transcribed target is the
src/ writing a unit decided.

A record another unit's committed design claims is no candidate of a unit (a released one is).
A record a committed design released stays in that unit's own candidate list, but the unit no
longer covers it: until another unit lists it, it is a rest: candidate or uncovered.

Into the emptied output directory (default workspace/data_design/plan/, inside workspace/):

  facts/                        the data roll-call's facts (tools/data_rollcall/), from unit.py's cache while
                                Ghidra's state is unchanged; data_evidence/ holds the data evidence
  units/<unit>/records.tsv      the candidate classification records:
                                key func class required target note basis why also value subject
                                required  yes for the vocabulary classes (every key of them must
                                          end up claimed by one data object), no for the others
                                why       which seeds found it; also: the other units listing it
                                value, subject  of an immediate: its value and its use (imm.tsv)
  units/<unit>/groups.tsv       position value count targets keys -- the required immediates of the
                                unit that have a use, grouped by (use, value): the groups a
                                '## 決定' row of the record decides (targets: every stage-1 target
                                text of the group with its count)
  units/<unit>/ghidra.tsv       kind addr label place detail -- labels (not fix_off32_ closed facts),
                                unnamed DAT_ addresses, unsupported references and defects in the
                                unit's ranges or on its candidate keys
  units/<unit>/fields.tsv       for struct seeds: offset count classes keys -- the offsets written
                                as "<type> +0x.." in the candidates' stage-1 targets (a reading aid)
  units/<unit>/followups.tsv    n text -- the stage-1 follow-ups the orchestrator assigned
  units.wf.js                   the workflow data: {total, dir, done, done_commits, units}
  units.tsv                     n unit committed -- every unit of the list (unit.py checks the
                                destinations of released keys against it)
  followup_suggestions.tsv      n units why text -- for every follow-up of ticket 32 that no unit
                                lists: the units whose ranges hold an address its text names or
                                whose name: seed is a data_fd2_ name it names (a suggestion only)
  uncovered_records.tsv         vocabulary-class records no committed record claims and no unit lists
  uncovered_ghidra.tsv          Ghidra items without a place that no unit covers
  uncovered_uint32.tsv          uint32 globals without a decided type that no unit covers
  open_items.tsv                kind addr label -- every Ghidra item without a place now (unit.py's
                                final check reports any other one as made by the apply)

A committed unit (trailer Data-Object) that is not in UNITS.tsv stops the plan, unless a later
commit deleted its record. Every follow-up of
ticket 32 in .scratch/.../phase1_followups.tsv that no unit lists is printed (the orchestrator
assigns each one). Nothing here judges, claims or designs anything.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "ghidra_align"))
import ghidra_align as GA  # noqa: E402
import transcribe as T  # noqa: E402
import unit as U  # noqa: E402

dr = U.dr
R = dr.rollcall
REPO = U.REPO
WORK = U.WORK / "plan"
FOLLOWUPS = REPO / ".scratch" / "src-ghidra-refine-run" / "phase1_followups.tsv"
UNIT_COLS = ("unit", "seeds", "followups", "note")
SEED = re.compile(r"^(?P<kind>struct|name):(?P<ident>[A-Za-z_]\w*)$"
                  r"|^(?P<range>range):(?:(?P<space>[A-Za-z_.][\w.]*)::)?(?P<lo>[0-9a-f]{8})-(?P<hi>[0-9a-f]{8})$"
                  r"|^(?P<param>param):(?P<func>[A-Za-z_]\w*)#(?P<k>\d+)$"
                  r"|^(?P<val>value):0x(?P<value>[0-9a-f]+)$"
                  r"|^(?P<rest>rest):(?P<path>[\w./-]+\.c)$")
# the sizes above which a unit is too much for one designer (ticket 32): plan.py prints such units
MAX_REQUIRED = 600
MAX_GHIDRA = 150
# candidate classes: the vocabulary classes and the classes whose target names a data object
CANDIDATE = dr.VOCAB_CLASSES + ("array_elem", "block_range", "local_array_elem", "stride_part")
REC_COLS = ("key", "func", "class", "required", "target", "note", "basis", "why", "also", "value", "subject")
GROUP_COLS = ("position", "value", "count", "targets", "keys")
SUGGEST_COLS = ("n", "units", "why", "text")
GH_COLS = ("kind", "addr", "label", "place", "detail")
FIELD_COLS = ("offset", "count", "classes", "keys")
KEYS_DIR = "data_unit_keys"
KEY_COLS = ("key", "from", "note")
UNCOVERED_REC_COLS = ("key", "func", "class", "target", "subject")
UNCOVERED_GH_COLS = ("kind", "addr", "label", "place", "detail")
REVIEW_PASSED = re.compile(r"^審核結果：通過\s*$", re.M)
OPEN_ITEMS = "open_items.tsv"
OPEN_COLS = ("kind", "addr", "label")
UNITS_FILE = "units.tsv"
UNITS_COLS = ("n", "unit", "committed")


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
            if m.group("range") and int(m.group("lo"), 16) >= int(m.group("hi"), 16):
                raise SystemExit(f"{path}: unit {u}: empty range {s!r} (the end is exclusive)")
            if m.group("rest") and (".." in m.group("path").split("/") or m.group("path").startswith("/")):
                raise SystemExit(f"{path}: unit {u}: {s!r} is not a path inside src/")
        fu = []
        for x in r["followups"].split(","):
            if x:
                if not x.isdigit():
                    raise SystemExit(f"{path}: unit {u}: follow-up {x!r} is not a number")
                fu.append(int(x))
        out.append({"n": len(out) + 1, "unit": u, "seeds": seeds, "followups": fu, "note": r["note"]})
    return out


def read_key_lists(units_file: Path, units: list[dict], recs: dict[str, dict],
                   keys_dir: Path | None = None) -> dict[str, dict[str, str]]:
    """unit -> {key: where it came from}: the key lists data_unit_keys/<unit>.tsv next to the unit
    list (keys_dir: another directory holding them; columns key from note: a key released by a
    committed record, or one a follow-up names, assigned to this unit). A list for no unit, an
    unknown key or a key in two lists stops the plan."""
    d = keys_dir or units_file.parent / KEYS_DIR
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


def neutral_target(r: dict) -> str:
    """The stage-1 (neutral) target of a classification record: what the transcription
    (tools/data_design/transcribe.py) kept at the end of the note behind its marker, or the target
    of a record not transcribed. The seeds and the reading aids search the stage-1 targets: a
    transcribed target is the src/ writing a unit decided (`ITEM_EFFECT_HEAL`, `inventory_slot.flags`),
    which no longer names the object the stage-1 judge saw."""
    note = r["note"]
    i = note.find(T.NEUTRAL)
    return note[i + len(T.NEUTRAL):] if i >= 0 else r["target"]


def seed_kind(s: str) -> str:
    return s.split(":", 1)[0]


def function_files() -> dict[str, str]:
    """game function -> the .c file defining it, relative to src/ (tools/ghidra_align/'s parse of
    src/). A function defined in several files stops the plan: rest: could not place its records."""
    out = {}
    for name, ds in GA.parse_src().defs.items():
        paths = sorted({Path(d.path).as_posix().split("src/", 1)[-1] for d in ds})
        if len(paths) != 1:
            raise SystemExit(f"{name} is defined in {paths}: no single file for a rest: seed")
        out[name] = paths[0]
    return out


class Access:
    """The addresses the keys access (tools/data_evidence/ access.tsv), by address space, sorted."""

    def __init__(self, f: "dr.Facts"):
        per = collections.defaultdict(set)
        self.of_key: dict[str, set[tuple[str, int]]] = collections.defaultdict(set)
        for x in f.dres.access:
            if not x["key"]:
                continue
            at = split_addr(x["addr"])
            per[at[0]].add((at[1], x["key"]))
            if x["via"] == "direct":
                self.of_key[x["key"]].add(at)
        self.per = {sp: sorted(v) for sp, v in per.items()}

    def keys_in(self, space: str, lo: int, hi: int) -> set[str]:
        v = self.per.get(space, [])
        return {k for _, k in v[bisect.bisect_left(v, (lo, "")):bisect.bisect_left(v, (hi, ""))]}


def split_addr(a: str) -> tuple[str, int]:
    """(space, address) of an address cell; '' is the default space."""
    sp, _, x = a.rpartition("::")
    return sp, int(x, 16)


def not_mine(k: str, unit: str, claims: dict) -> bool:
    """The key is claimed by the committed record of another unit."""
    c = claims.get(k)
    return c is not None and c.file != f"data/{unit}.md"


def candidates(f: "dr.Facts", recs: dict[str, dict], u: dict, claims: dict | None = None,
               access: Access | None = None) -> dict[str, set[str]]:
    """key -> the seeds that found it (every seed but rest:, which needs every unit's candidates:
    rest_candidates). claims: the committed claims (key -> claim); a key another unit claims is no
    candidate."""
    claims = claims or {}
    access = access or Access(f)
    name = u.get("unit", "")
    out: dict[str, set[str]] = collections.defaultdict(set)

    def cand(k: str) -> bool:
        return k in recs and recs[k]["class"] in CANDIDATE and not not_mine(k, name, claims)
    for s in u["seeds"]:
        m = SEED.match(s)
        kind = seed_kind(s)
        if kind in ("struct", "name"):
            ident = m.group("ident")
            sub = f"m:f:{ident}." if kind == "struct" else f"m:g:{ident}"
            for k, r in recs.items():
                if not cand(k):
                    continue
                subj = f.fx.imm.get(k, {}).get("subject", "")
                hit = ident in backticked(neutral_target(r)) or any(
                    p == sub or p.startswith(sub + ("" if kind == "struct" else "+")) for p in subj.split("|"))
                if hit:
                    out[k].add(s)
        elif kind == "range":
            for k in access.keys_in(m.group("space") or "", int(m.group("lo"), 16), int(m.group("hi"), 16)):
                if cand(k):
                    out[k].add(s)
        elif kind == "param":
            want = f"param:{m.group('func')}#{m.group('k')}"
            for k in recs:
                if cand(k) and want in f.fx.imm.get(k, {}).get("subject", "").split("|"):
                    out[k].add(s)
        elif kind == "value":
            want = int(m.group("value"), 16)
            for k in recs:
                v = f.fx.imm.get(k, {}).get("value", "")
                if v and int(v, 16) == want and cand(k):
                    out[k].add(s)
    return out


def holders(found: dict[str, dict[str, set[str]]], released: set[tuple[str, str]]) -> dict[str, list[str]]:
    """key -> the units listing it as a candidate that have not released it: a key a committed
    record released ('-') still is a candidate of that unit (its record lists it), but that unit no
    longer covers it."""
    out = collections.defaultdict(list)
    for name, c in found.items():
        for k in c:
            if (name, k) not in released:
                out[k].append(name)
    return out


def rest_candidates(recs: dict[str, dict], units: list[dict], found: dict[str, dict[str, set[str]]],
                    claims: dict, files: dict[str, str], released: set[tuple[str, str]] = frozenset()) -> None:
    """Adds the candidates of the rest: seeds to found: the required records of the functions
    defined in the seed's file that no other seed or key list of any unit lists (a unit that
    released the key does not count) and no other unit's committed record claims. A file no game
    function is defined in, or one two units name, stops the plan."""
    owner: dict[str, str] = {}
    known = set(files.values())
    for u in units:
        for s in u["seeds"]:
            if seed_kind(s) == "rest":
                path = SEED.match(s).group("path")
                if path not in known:
                    raise SystemExit(f"unit {u['unit']}: {s}: no game function is defined in src/{path}")
                if path in owner:
                    raise SystemExit(f"unit {u['unit']}: {s}: also a seed of {owner[path]}")
                owner[path] = u["unit"]
    listed = set(holders(found, released))
    for k, r in recs.items():
        path = files.get(r["_func"])
        if path in owner and r["class"] in dr.VOCAB_CLASSES and k not in listed \
                and not not_mine(k, owner[path], claims):
            found[owner[path]][k].add(f"rest:{path}")


def ranges_of(u: dict) -> list[tuple[str, int, int]]:
    """(space, lo, hi) of every range: seed ('' is the default space)."""
    out = []
    for s in u["seeds"]:
        m = SEED.match(s)
        if m.group("range"):
            out.append((m.group("space") or "", int(m.group("lo"), 16), int(m.group("hi"), 16)))
    return out


def ghidra_items(res: "dr.Result", access: Access | None = None) -> list[dict]:
    """Every Ghidra item of the data roll-call but the fix_off32_ closed facts, as ghidra.tsv rows,
    with where it lies: '_at', the (space, address) places of the item -- its own address, the
    address of a mid-item label, or every address a defective access reads or writes (access: the
    accesses of the keys; without it such a defect has no place) -- and '_key', the classification
    key of a defect of an access."""
    out = []
    for d in res.dests:
        if d["destination"] == "closed fact fix_off32_":
            continue
        out.append({"kind": d["kind"], "addr": d["addr"], "label": d["label"], "place": d["place"],
                    "detail": f"destination now: {d['destination']}", "_open": d["destination"] == "none",
                    "_at": [split_addr(d["addr"])], "_key": None})
    for d in res.defects:
        m = dr.DEFECT.match(d["defect"])
        if not m:
            raise SystemExit(f"defect {d['defect']!r} has no known form")
        key = m.group(2)
        if m.group(3):
            at = [split_addr(m.group(3))]                  # a mid-item label: [overlay::]address
        else:
            at = sorted(access.of_key.get(key, ())) if access else []
        out.append({"kind": "defect", "addr": "", "label": d["defect"], "place": d["func"], "detail": d["detail"],
                    "_open": not d["exception"], "_at": at, "_key": key})
    return out


def ghidra_rows(items: list[dict], u: dict, keys: set[str]) -> list[dict]:
    """The items in the unit's ranges, and the defects on its candidate keys."""
    rs = ranges_of(u)
    return [x for x in items
            if any(sp == s and lo <= a < hi for s, a in x["_at"] for sp, lo, hi in rs) or (x["_key"] in keys)]


def group_rows(rows: list[dict]) -> list[dict]:
    """The required immediates with a use among a unit's candidate rows, grouped by (use, value):
    closed facts only. Each group is what one '## 決定' row of the record decides."""
    groups = collections.defaultdict(list)
    for r in rows:
        if r["required"] == "yes" and r["subject"] and r["value"]:
            groups[(r["subject"], int(r["value"], 16))].append(r)
    out = []
    for (subj, val), rs in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        ways = collections.Counter(" ".join(neutral_target(r).split()) for r in rs)
        out.append({"position": subj, "value": f"{val:#x}", "count": str(len(rs)),
                    "targets": " ;; ".join(f"{n}x {w}" for w, n in ways.most_common()),
                    "keys": ",".join(sorted((r["key"] for r in rs), key=lambda k: (k[2:10], k)))})
    return out


def code_blocks(f: "dr.Facts") -> list[tuple[int, int]]:
    """[lo, hi) of the default-space memory blocks that hold instructions."""
    order = f.fx.order
    out = []
    for b in f.df["blocks"]:
        sp, lo = split_addr(b["start"])
        hi = split_addr(b["end"])[1] + 1
        if not sp and bisect.bisect_left(order, lo) < bisect.bisect_left(order, hi):
            out.append((lo, hi))
    return out


def followup_suggestions(units: list[dict], unassigned: list[int], fu_rows: dict[int, dict],
                         labels: list[dict], code: list[tuple[int, int]] = ()) -> list[dict]:
    """For every unassigned follow-up: the units whose default-space ranges hold an address its
    text names (0x followed by 4 to 8 hex digits) or the address of a data_fd2_ name it names, or
    whose name: seed is that name. Addresses in the blocks holding instructions (code) are the asm
    a follow-up cites, not data, and suggest nothing. A suggestion; the orchestrator assigns."""
    addr_of: dict[str, int] = {}
    for r in labels:
        if "::" not in r["addr"]:
            addr_of.setdefault(r["name"], int(r["addr"], 16))
    out = []
    for n in unassigned:
        text = fu_rows[n]["text"]
        hits = collections.defaultdict(set)
        addrs = {(f"0x{x.lower()}", int(x, 16)) for x in re.findall(r"\b0[xX]([0-9A-Fa-f]{4,8})\b", text)}
        addrs = {(w, a) for w, a in addrs if not any(lo <= a < hi for lo, hi in code)}
        names = set(re.findall(r"\bdata_fd2_\w+", text))
        addrs |= {(nm, addr_of[nm]) for nm in names if nm in addr_of}
        for u in units:
            for what, a in addrs:
                if any(sp == "" and lo <= a < hi for sp, lo, hi in ranges_of(u)):
                    hits[u["unit"]].add(what)
            for nm in names:
                if f"name:{nm}" in u["seeds"]:
                    hits[u["unit"]].add(nm)
        out.append({"n": str(n), "units": ",".join(sorted(hits)),
                    "why": "; ".join(f"{u}: {', '.join(sorted(w))}" for u, w in sorted(hits.items())), "text": text})
    return out


def struct_fields(recs: dict[str, dict], keys: list[str], types: list[str]) -> list[dict]:
    rows = []
    for t in types:
        pat = re.compile(r"(?<![\w])`?" + re.escape(t) + r"\b`?[^+\n]{0,12}\+\s*0x([0-9A-Fa-f]+)")
        agg = collections.defaultdict(lambda: {"count": 0, "classes": collections.Counter(), "keys": []})
        for k in keys:
            for off in sorted({int(m.group(1), 16) for m in pat.finditer(neutral_target(recs[k]))}):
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


def find_candidates(f: "dr.Facts", recs: dict[str, dict], units: list[dict], key_lists: dict[str, dict[str, str]],
                    claims: dict, access: Access, released: set[tuple[str, str]] = frozenset()
                    ) -> dict[str, dict[str, set[str]]]:
    """unit -> {key: the seeds and key lists that found it}, for every unit of the list.
    released: the (unit, key) pairs the committed records released."""
    found = {}
    for u in units:
        found[u["unit"]] = candidates(f, recs, u, claims, access)
        for k, src in key_lists.get(u["unit"], {}).items():
            found[u["unit"]][k].add(f"keys:{src}")
    if any(seed_kind(s) == "rest" for u in units for s in u["seeds"]):
        rest_candidates(recs, units, found, claims, function_files(), released)
    return found


def released_pairs(rec_dir: Path) -> set[tuple[str, str]]:
    """(unit, key) of every row the data records of rec_dir release ('-')."""
    return {(c.file[len("data/"):-len(".md")], c.key) for c in dr.read_claims(rec_dir, []) if c.src == dr.RELEASE}


def plan(units_file: Path, out: Path, only: list[str] | None = None, keys_dir: Path | None = None) -> dict:
    """keys_dir: the key lists, when they are not next to units_file (a draft of the unit list)."""
    out = dr.de.inside_workspace(out)
    units = read_units(units_file)
    names = {u["unit"] for u in units}
    for o in only or []:
        if o not in names:
            raise SystemExit(f"--only: {o} is not a unit of {units_file}")
    done = U.committed_units(REPO)
    # a committed unit whose record a later commit deleted is retired with its data object (the
    # code it designed left src/): it is in no unit list any more
    stray = [d for d in done if d not in names and (REPO / "rebuild_info" / "records" / "data" / f"{d}.md").is_file()]
    if stray:
        raise SystemExit(f"committed units that are not in {units_file}: {stray}")
    shutil.rmtree(out, ignore_errors=True)
    f = U.facts_for(out / "facts")
    # the committed records only (as unit.py checks): half-written designs of other units take no part
    rec_copy = U.records_copy("_plan", out)
    res = dr.data_rollcall(f, rec_copy, reviewed=False)
    released = released_pairs(rec_copy)
    dr.write_all(res, f, out / "facts")               # the data evidence the judges read (facts/data_evidence/)
    recs = res.rres.recs
    key_lists = read_key_lists(units_file, units, recs, keys_dir)
    fu_rows = {int(r["n"]): r for r in R.universe.read_tsv(FOLLOWUPS)}
    mine = {n for n, r in fu_rows.items() if "32" in r["tickets"].split(",")}
    assigned = set()
    access = Access(f)
    found = find_candidates(f, recs, units, key_lists, res.claims, access, released)
    listed = collections.defaultdict(list)
    for name, c in found.items():
        for k in c:
            listed[k].append(name)
    held = holders(found, released)
    items = ghidra_items(res, access)
    covered_items = set()
    for u in units:
        d = out / "units" / u["unit"]
        d.mkdir(parents=True)
        c = found[u["unit"]]
        keys = sorted(c, key=lambda k: (recs[k]["_func"], k))
        rows = [{"key": k, "func": recs[k]["_func"], "class": recs[k]["class"],
                 "required": "yes" if recs[k]["class"] in dr.VOCAB_CLASSES else "no",
                 "target": recs[k]["target"], "note": recs[k]["note"], "basis": recs[k]["basis"],
                 "why": ",".join(sorted(c[k])), "also": ",".join(x for x in listed[k] if x != u["unit"]),
                 "value": f.fx.imm.get(k, {}).get("value", ""), "subject": f.fx.imm.get(k, {}).get("subject", "")}
                for k in keys]
        R.write_tsv(rows, REC_COLS, d / "records.tsv")
        R.write_tsv(group_rows(rows), GROUP_COLS, d / "groups.tsv")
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
                       "ghidra": len(gh), "open": sum(1 for x in gh if x["_open"]),
                       "followups": len(u["followups"])}
        u["stage"] = stage_of(u["unit"])
    unassigned = sorted(mine - assigned)
    suggestions = followup_suggestions(units, unassigned, fu_rows, f.df["labels"], code_blocks(f))
    R.write_tsv(suggestions, SUGGEST_COLS, out / "followup_suggestions.tsv")
    R.write_tsv([{"n": str(u["n"]), "unit": u["unit"], "committed": "yes" if u["unit"] in done else "no"}
                 for u in units], UNITS_COLS, out / UNITS_FILE)
    # what no unit covers yet: the orchestrator gives each a unit (or a key list)
    unc_rec = [{"key": k, "func": r["_func"], "class": r["class"], "target": r["target"],
                "subject": f.fx.imm.get(k, {}).get("subject", "")}
               for k, r in sorted(recs.items(), key=lambda kv: (kv[1]["_func"], kv[0]))
               if r["class"] in dr.VOCAB_CLASSES and k not in res.claims and k not in held]
    R.write_tsv(unc_rec, UNCOVERED_REC_COLS, out / "uncovered_records.tsv")
    unc_gh = [x for x in items if x["_open"] and id(x) not in covered_items]
    R.write_tsv(unc_gh, UNCOVERED_GH_COLS, out / "uncovered_ghidra.tsv")
    # every item without a place now: unit.py's final check fails on any other (an apply made it)
    R.write_tsv([x for x in items if x["_open"]], OPEN_COLS, out / OPEN_ITEMS)
    names = {s.split(":", 1)[1] for u in units for s in u["seeds"] if s.startswith("name:")}
    spans = [r for u in units for r in ranges_of(u)]
    typed = set(res.gtypes) | set(res.gmapped)
    unc_g = [{"name": n, "addr": a} for n, a in dr.uint32_base()
             if a not in typed and n not in names
             and not any(sp == "" and lo <= int(a, 16) < hi for sp, lo, hi in spans)]
    R.write_tsv(unc_g, ("name", "addr"), out / "uncovered_uint32.tsv")
    pick = [u for u in units if not only or u["unit"] in only]
    data = {"total": len(units), "dir": (out / "units").relative_to(REPO).as_posix(), "done": done,
            "done_commits": U.committed(),
            "units": [{k: u[k] for k in ("n", "unit", "seeds", "counts", "note", "stage")} for u in pick]}
    js = ("export const meta = { name: 'data-design-plan', description: "
          "'Units of the stage-2 data-object design (written by tools/data_design/plan.py)' }\n"
          f"return {json.dumps(data, ensure_ascii=False)}\n")
    (out / "units.wf.js").write_text(js, encoding="utf-8", newline="\n")
    return {**data, "unassigned_followups": unassigned, "units_all": units, "suggestions": suggestions,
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
    over = []
    for u in d["units_all"]:
        c = u["counts"]
        print(f"{u['n']:4} {u['unit']}: records {c['records']} (required {c['required']}), ghidra {c['ghidra']} "
              f"(without a place {c['open']}), follow-ups {c['followups']}{'  [committed]' if u['unit'] in d['done'] else ''}")
        if u["unit"] not in d["done"] and (c["required"] > MAX_REQUIRED or c["open"] > MAX_GHIDRA):
            over.append(u["unit"])
    if over:
        print(f"units over {MAX_REQUIRED} required records or {MAX_GHIDRA} Ghidra items without a place ({len(over)}; split them, or "
              f"give the reason in the unit's note): " + ", ".join(over))
    if d["unassigned_followups"]:
        sg = d["suggestions"]
        one = sum(1 for s in sg if s["units"] and "," not in s["units"])
        none = sum(1 for s in sg if not s["units"])
        print(f"follow-ups of ticket 32 no unit lists ({len(d['unassigned_followups'])}): "
              + ",".join(map(str, d["unassigned_followups"]))
              + f"\n  suggestions (followup_suggestions.tsv): one unit {one}, several {len(sg) - one - none}, none {none}")
    c = d["uncovered"]
    print(f"not covered by any unit: required records {c['records']} (uncovered_records.tsv), "
          f"open Ghidra items {c['ghidra']} (uncovered_ghidra.tsv), uint32 globals {c['uint32']} (uncovered_uint32.tsv)")
    print(f"wrote {(a.out.resolve() / 'units.wf.js')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
