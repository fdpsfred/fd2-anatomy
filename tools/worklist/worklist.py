"""Evidence worklists for the judges, one per processing unit, and the leaf-to-root order of the units.

    python tools/worklist/worklist.py [--out DIR] [--group F,F,...]... [--func F]...

Collects afresh (tools/frame/ into DIR/frame/, tools/evidence/ into DIR/evidence/, each with its own
fresh universe), requires both to pass their own checks and to have enumerated the same universe,
then forms the processing units, orders them from the leaves of the call graph to the root and
writes one worklist per unit: every universe key of the unit with its instruction text, the frame
offset evidence of tools/frame/, the use-site evidence of the immediates and the address-source
evidence of tools/evidence/ (DIR/units/<unit>.tsv), plus the unit's context (DIR/units/<unit>.txt).
Exit 1 when any check fails. The columns are in tools/worklist/_index.md, the rules and the
checks in tools/worklist/rules.md.

Nothing here classifies a key. The worklist only lists keys and joins the evidence; the order and
the units only schedule the reading.

Checks:
  1. tools/frame/ and tools/evidence/ pass their own checks and enumerated the same universe;
  2. the game functions are the same on every side, every key belongs to one of them, and so does
     every --func name;
  3. the evidence joins the keys one to one: every S: key and stack D: key has the frame row of
     each of its operands and every frame row belongs to a key; every I: key has one imm.tsv row,
     every M: key and non-stack D: key one addr.tsv row, and no evidence row is left over;
  4. every indirect call's candidates are exactly the fixed-up code addresses tools/frame/ counted;
  5. every game function is in one unit; every forced group (fragment and entrants, ANI decoding,
     --group) lies in one unit; a unit of several functions is held together by forced groups and
     cycles of the call graph (it cannot be split); every ordering edge between two units goes
     from a later unit to an earlier one at a lower level;
  6. every unit's worklist holds exactly the keys of its members, once each, in universe order.
"""
from __future__ import annotations

import argparse
import collections
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("universe", "frame", "evidence"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import evidence  # noqa: E402
import frame  # noqa: E402
import universe  # noqa: E402

WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "worklist"

# The ANI decoding group: the dispatcher keeps the stream cursor in ESI
# and every handler it calls through its table reads and advances the same ESI, so the dispatcher
# and the candidates of its indirect calls are one unit.
ANI_DISPATCHER = "fd2_ani_decoder_decode_frame_bytes"

COLS = ("key", "kind", "func", "instr",
        # tools/frame/frame.tsv
        "frame", "note", "ghidra", "cause", "other_walks",
        # tools/evidence/imm.tsv
        "value", "imm_size", "fact", "fixup", "op", "subject", "how", "check", "released", "group",
        # tools/evidence/addr.tsv
        "via", "acc_size", "form", "g", "a", "idx", "stk", "c", "terms", "addr", "labels", "inner",
        "dynamic", "item",
        "text")
FRAME_JOIN = ("frame", "note", "ghidra", "cause", "other_walks")
IMM_JOIN = {"value": "value", "imm_size": "size", "fact": "fact", "fixup": "fixup", "op": "op",
            "subject": "subject", "how": "how", "check": "check", "released": "released", "group": "group"}
ADDR_JOIN = {"via": "via", "acc_size": "size", "form": "form", "g": "g", "a": "a", "idx": "idx",
             "stk": "stk", "c": "c", "terms": "terms", "addr": "addr", "labels": "labels", "inner": "inner",
             "dynamic": "dynamic", "item": "item"}
UNIT_COLS = ("n", "unit", "level", "members", "reasons", "deps")
EDGE_COLS = ("caller", "callee", "kind", "instr")


# ---------------------------------------------------------------------------------------------
# collection

@dataclass
class Inputs:
    keys: list                    # universe.Key in universe order
    raw: list[dict]               # the universe's raw.tsv rows
    funcs: dict[str, str]         # game function -> entry
    ev_funcs: set[str]            # game functions tools/evidence/ saw
    frame_rows: list[dict]        # frame.tsv rows as dicts
    frep: object                  # frame.Report (fragments, entered)
    ff: dict[str, list[dict]]     # tools/frame/ facts
    eres: object                  # evidence.Result (imm, addr, links)
    fails: list[str] = field(default_factory=list)


def collect_fresh(out: Path) -> tuple[list[str], list[str], str]:
    """Empties out and collects tools/frame/ into out/frame and tools/evidence/ into out/evidence,
    each enumerating its own universe. Returns their universe check failures and the evidence
    script's summary line. out must be inside workspace/."""
    out = out.resolve()
    if not out.is_relative_to(WORKSPACE):
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out}")
    shutil.rmtree(out, ignore_errors=True)
    ffails = frame.collect_fresh(out / "frame")
    efails, summary = evidence.collect_fresh(out / "evidence")
    return ffails, efails, summary


def load(out: Path, ffails: list[str], efails: list[str], summary: str) -> Inputs:
    """Runs the checks of tools/frame/ and tools/evidence/ on what collect_fresh wrote, writes
    their evidence files next to their facts and returns everything the worklists need."""
    ff = frame.read_facts(out / "frame")
    frep = frame.check(ff, ffails)
    frame.write_frame(frep.rows, out / "frame" / "frame.tsv")
    (out / "frame" / "report.txt").write_text("\n".join(frep.lines) + "\n", encoding="utf-8", newline="\n")
    ef = evidence.read_facts(out / "evidence")
    eres = evidence.join(ef, efails, summary)
    evidence.write_all(eres, out / "evidence")
    fails = [f"1. tools/frame/: {x}" for x in frep.fails] + [f"1. tools/evidence/: {x}" for x in eres.fails]
    if (out / "frame" / "universe" / "raw.tsv").read_bytes() != (out / "evidence" / "universe" / "raw.tsv").read_bytes():
        fails.append("1. tools/frame/ and tools/evidence/ enumerated different universes (Ghidra changed between them)")
    raw = ef["raw"]
    keys = list(universe.build_keys(raw, []).values())
    return Inputs(keys=keys, raw=raw, funcs={r["func"]: r["entry"] for r in ff["funcs"]},
                  ev_funcs={r["func"] for r in ef["funcs"]},
                  frame_rows=[dict(zip(frame.FRAME_COLS, r)) for r in frep.rows], frep=frep, ff=ff,
                  eres=eres, fails=fails)


# ---------------------------------------------------------------------------------------------
# ordering edges and units

@dataclass
class Unit:
    name: str                     # the member with the lowest entry
    members: list[str]            # by entry
    reasons: list[str]
    level: int = 0
    n: int = 0
    deps: set[str] = field(default_factory=set)       # units it waits for
    users: set[str] = field(default_factory=set)      # units waiting for it


@dataclass
class Plan:
    units: list[Unit]                                  # in processing order
    unit_of: dict[str, str]                            # function -> unit name
    edges: list[dict]                                  # caller callee kind instr
    candidates: dict[str, list[dict]]                  # indirect CALL instr -> fixup_purge rows
    forced: list[tuple[str, list[str]]]                # (reason, functions)
    fails: list[str] = field(default_factory=list)

    def unit(self, name: str) -> Unit:
        return next(u for u in self.units if u.name == name)


class Partition:
    """Union-find over names; the representative of a set is its member with the lowest key."""

    def __init__(self, names, key) -> None:
        self.parent = {n: n for n in names}
        self.key = key

    def find(self, x: str) -> str:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if self.key(rb) < self.key(ra):
                ra, rb = rb, ra
            self.parent[rb] = ra


def game_tables(ff: dict[str, list[dict]], funcs: dict[str, str]) -> dict[str, dict]:
    """Indirect CALL instr -> its tables.tsv row, for the calls inside game function bodies (a walk
    that jumps into CRT code also reaches the CRT's own indirect calls)."""
    return {t["instr"]: t for t in ff["tables"] if t["host"] in funcs}


def indirect_candidates(ff: dict[str, list[dict]], funcs: dict[str, str]) -> dict[str, list[dict]]:
    """Indirect CALL instr of a game function -> every fixup storing a code address inside the
    call's candidate run (tools/frame/ tables.tsv first..last)."""
    out = {}
    for t in game_tables(ff, funcs).values():
        a, b = int(t["first"], 16), int(t["last"], 16)
        out[t["instr"]] = sorted((x for x in ff["fixup_purge"] if a <= int(x["site"], 16) <= b),
                                 key=lambda x: x["site"])
    return out


def ordering_edges(ff: dict[str, list[dict]], funcs: dict[str, str],
                   cands: dict[str, list[dict]]) -> list[dict]:
    """caller -> callee edges between game functions: a direct CALL (the function whose body holds
    it is the caller), every candidate of an indirect CALL, and a jump or fall-through into another function's entry.
    A jump into the middle of another function (a shared tail) is no call and orders nothing by
    itself, but the CALLs the walk reaches in that body are the walker's calls too: the walker waits
    for their callees (entered-call, entered-indirect)."""
    by_entry = {e: f for f, e in funcs.items()}
    seen, edges = set(), []

    def add(caller: str, callee: str, kind: str, instr: str) -> None:
        if caller in funcs and callee in funcs and (caller, callee, kind, instr) not in seen:
            seen.add((caller, callee, kind, instr))
            edges.append({"caller": caller, "callee": callee, "kind": kind, "instr": instr})

    for r in ff["calls"]:
        if r["kind"] == "direct" and r["target"] in by_entry:
            add(r["host"], by_entry[r["target"]], "call", r["instr"])
    tables = game_tables(ff, funcs)
    for instr, cs in cands.items():
        for x in cs:
            if x["tentry"] == "1":
                add(tables[instr]["host"], x["tfunc"], "indirect", instr)
    for r in ff["calls"]:
        if r["walker"] == r["host"]:
            continue
        if r["kind"] == "direct" and r["target"] in by_entry:
            add(r["walker"], by_entry[r["target"]], "entered-call", r["instr"])
        elif r["kind"] == "indirect" and r["instr"] in cands:
            for x in cands[r["instr"]]:
                if x["tentry"] == "1":
                    add(r["walker"], x["tfunc"], "entered-indirect", r["instr"])
    for r in ff["exits"]:
        if r["to_is_entry"] == "1" and r["to_host"] != r["walker"]:
            add(r["walker"], r["to_host"], "flow-to-entry", r["from"])
    edges.sort(key=lambda e: (funcs[e["caller"]], e["instr"], funcs[e["callee"]], e["kind"]))
    return edges


def forced_groups(inp: Inputs, cands: dict[str, list[dict]], extra: list[list[str]]) -> tuple[list, list[str]]:
    """(reason, functions) of every group that must be one unit, and the failures of naming one."""
    fails, groups = [], []
    for frag in sorted(inp.frep.fragments, key=lambda f: inp.funcs[f]):
        groups.append((f"fragment:{frag}", [frag] + sorted({w for w, _ in inp.frep.entered[frag]})))
    tables = game_tables(inp.ff, inp.funcs)
    if ANI_DISPATCHER not in inp.funcs:
        fails.append(f"5. the ANI dispatcher {ANI_DISPATCHER} is not a game function")
    else:
        handlers = sorted({x["tfunc"] for i, cs in cands.items() if tables[i]["host"] == ANI_DISPATCHER
                           for x in cs if x["tentry"] == "1"})
        if not handlers:
            fails.append(f"5. the ANI dispatcher {ANI_DISPATCHER} makes no indirect call")
        groups.append(("ani", [ANI_DISPATCHER] + handlers))
    for g in extra:
        groups.append(("group:" + ",".join(g), list(g)))
    for reason, fs in groups:
        for f in fs:
            if f not in inp.funcs:
                fails.append(f"5. {reason}: {f} is not a game function")
    return [(r, [f for f in fs if f in inp.funcs]) for r, fs in groups], fails


def sccs(nodes: list[str], succ: dict[str, set[str]]) -> list[list[str]]:
    """Strongly connected components (Tarjan, iterative), nodes visited in the given order."""
    index, low, on, stack, out = {}, {}, set(), [], []
    counter = 0
    for root in nodes:
        if root in index:
            continue
        work = [(root, iter(sorted(succ.get(root, ()))))]
        index[root] = low[root] = counter
        counter += 1
        stack.append(root)
        on.add(root)
        while work:
            v, it = work[-1]
            w = next(it, None)
            if w is not None:
                if w not in index:
                    index[w] = low[w] = counter
                    counter += 1
                    stack.append(w)
                    on.add(w)
                    work.append((w, iter(sorted(succ.get(w, ())))))
                elif w in on:
                    low[v] = min(low[v], index[w])
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                comp = []
                while True:
                    w = stack.pop()
                    on.discard(w)
                    comp.append(w)
                    if w == v:
                        break
                out.append(comp)
    return out


def plan(inp: Inputs, extra: list[list[str]] | None = None) -> Plan:
    funcs = inp.funcs
    cands = indirect_candidates(inp.ff, funcs)
    edges = ordering_edges(inp.ff, funcs, cands)
    forced, fails = forced_groups(inp, cands, extra or [])

    # union the forced groups, then merge every cycle of the unit graph
    part = Partition(funcs, lambda f: funcs[f])
    find, union = part.find, part.union

    for _, fs in forced:
        for f in fs[1:]:
            union(fs[0], f)
    succ = collections.defaultdict(set)
    for e in edges:
        a, b = find(e["caller"]), find(e["callee"])
        if a != b:
            succ[a].add(b)
    roots = sorted({find(f) for f in funcs}, key=lambda f: funcs[f])
    cycles = []
    for comp in sccs(roots, succ):
        if len(comp) > 1:
            cycles.append(comp)
            for x in comp[1:]:
                union(comp[0], x)
    cyclic = {find(c[0]) for c in cycles}
    self_loops = {e["caller"] for e in edges if e["caller"] == e["callee"]}

    members = collections.defaultdict(list)
    for f in sorted(funcs, key=lambda f: funcs[f]):
        members[find(f)].append(f)
    units: dict[str, Unit] = {}
    for root, ms in members.items():
        reasons = [r for r, fs in forced if fs and find(fs[0]) == root]
        if root in cyclic:
            reasons.append("cycle")
        reasons += [f"self-call:{m}" for m in ms if m in self_loops]
        units[root] = Unit(ms[0], ms, reasons)
    for e in edges:
        a, b = units[find(e["caller"])], units[find(e["callee"])]
        if a is not b:
            a.deps.add(b.name)
            b.users.add(a.name)
    by_name = {u.name: u for u in units.values()}

    # levels: 0 for a unit waiting for nothing, else one more than its deepest dependency
    level: dict[str, int] = {}
    for start in sorted(by_name, key=lambda n: funcs[n]):
        if start in level:
            continue
        stack, gray = [start], {start}
        while stack:
            x = stack[-1]
            todo = [d for d in sorted(by_name[x].deps) if d not in level]
            back = [d for d in todo if d in gray]
            if back:
                fails.append(f"5. units still form a cycle: {x} -> {back}")
                for d in back:
                    level[d] = 0
                continue
            if todo:
                stack.append(todo[0])
                gray.add(todo[0])
                continue
            level[x] = 1 + max((level[d] for d in by_name[x].deps), default=-1)
            stack.pop()
            gray.discard(x)
    ordered = sorted(by_name.values(), key=lambda u: (level[u.name], funcs[u.name]))
    for i, u in enumerate(ordered, 1):
        u.level, u.n = level[u.name], i
    unit_of = {f: units[find(f)].name for f in funcs}
    return Plan(ordered, unit_of, edges, cands, forced, fails)


# ---------------------------------------------------------------------------------------------
# worklists

def stack_operands_of(raw: list[dict]) -> dict[str, list[str]]:
    """S: key and stack D: key -> the operand indexes it covers."""
    ops = collections.defaultdict(list)
    for r in raw:
        if r["kind"] in ("SLOAD", "SSTORE"):
            k = f"S:{r['instr']}:{universe.DIR[r['kind']]}"
        elif r["kind"] == "DISP" and r["is_stack"] == "1":
            k = f"D:{r['instr']}:{r['ord']}"
        else:
            continue
        if r["ord"] not in ops[k]:
            ops[k].append(r["ord"])
    return ops


def join_rows(inp: Inputs, fails: list[str]) -> dict[str, dict]:
    """key -> worklist row, in universe order; check 3."""
    frame_by = {(r["instr"], r["opidx"]): r for r in inp.frame_rows}
    imm_by = collections.defaultdict(list)
    for r in inp.eres.imm:
        imm_by[r["key"]].append(r)
    addr_by = collections.defaultdict(list)
    for r in inp.eres.addr:
        addr_by[r["key"]].append(r)
    sops = stack_operands_of(inp.raw)
    used_frame, rows = set(), {}
    keyset = {k.key for k in inp.keys}
    for k in inp.keys:
        row = {c: "" for c in COLS}
        row.update(key=k.key, kind=k.kind, func=k.func, instr=k.instr, text=k.text)
        if k.kind in ("stack", "stack lea-displacement"):
            frs = []
            for op in sops.get(k.key, []):
                fr = frame_by.get((k.instr, op))
                if fr is None:
                    fails.append(f"3. {k.key} operand {op} has no frame row")
                else:
                    frs.append(fr)
                    used_frame.add((k.instr, op))
            if not sops.get(k.key):
                fails.append(f"3. {k.key} covers no stack operand")
            for c in FRAME_JOIN:
                row[c] = " | ".join(fr[c] for fr in frs)
        elif k.kind == "immediate":
            got = imm_by.get(k.key, [])
            if len(got) != 1:
                fails.append(f"3. {k.key} has {len(got)} imm.tsv rows")
            if got:
                row.update({c: got[0][s] for c, s in IMM_JOIN.items()})
        else:
            got = addr_by.get(k.key, [])
            if len(got) != 1:
                fails.append(f"3. {k.key} has {len(got)} addr.tsv rows")
            if got:
                row.update({c: got[0][s] for c, s in ADDR_JOIN.items()})
        rows[k.key] = row
    for r in inp.frame_rows:
        if (r["instr"], r["opidx"]) not in used_frame:
            fails.append(f"3. frame row {r['instr']} op{r['opidx']} belongs to no key")
    for name, by in (("imm.tsv", imm_by), ("addr.tsv", addr_by)):
        for k in sorted(set(by) - keyset):
            fails.append(f"3. {name} row {k} is not a key of the universe")
    return rows


@dataclass
class Result:
    plan: Plan
    rows: dict[str, dict]                              # key -> worklist row
    by_unit: dict[str, list[dict]]                     # unit -> rows
    fails: list[str] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)

    def out(self, s: str = "") -> None:
        self.lines.append(s)


def check_plan(inp: Inputs, pl: Plan) -> list[str]:
    """Checks 4 and 5 on a plan."""
    fails = []
    # 4. indirect candidates as tools/frame/ counted them
    for t in game_tables(inp.ff, inp.funcs).values():
        got = len(pl.candidates.get(t["instr"], []))
        if got != int(t["targets"]):
            fails.append(f"4. indirect call {t['instr']}: {got} candidates, tools/frame/ counted {t['targets']}")
    # 5. every function in one unit, forced groups whole
    seen = collections.Counter(f for u in pl.units for f in u.members)
    for f in sorted(set(inp.funcs) | set(seen)):
        if seen[f] != 1 or f not in inp.funcs:
            fails.append(f"5. {f} is in {seen[f]} units" + ("" if f in inp.funcs else ", not a game function"))
    unit_by_name = {u.name: u for u in pl.units}
    home = {f: u.name for u in pl.units for f in u.members}
    for reason, fs in pl.forced:
        if len({home.get(f) for f in fs}) > 1:
            fails.append(f"5. {reason} is split over units {sorted({str(home.get(f)) for f in fs})}")
    # 5. a unit of several functions is held together by forced groups and cycles: collapse the
    # forced groups inside it, and the call graph restricted to it must be strongly connected
    for u in pl.units:
        if len(u.members) == 1:
            continue
        ms = set(u.members)
        part = Partition(ms, lambda f: inp.funcs.get(f, f))
        for _, fs in pl.forced:
            inside = [f for f in fs if f in ms]
            for f in inside[1:]:
                part.union(inside[0], f)
        top = part.find
        succ = collections.defaultdict(set)
        for e in pl.edges:
            if e["caller"] in ms and e["callee"] in ms and top(e["caller"]) != top(e["callee"]):
                succ[top(e["caller"])].add(top(e["callee"]))
        nodes = sorted({top(m) for m in ms})
        comps = sccs(nodes, succ)
        if len(comps) != 1:
            fails.append(f"5. unit {u.name} falls apart into {len(comps)} parts: "
                         + " / ".join(",".join(sorted(c)) for c in comps))
    # 5. every ordering edge between two units runs from a later unit to an earlier one
    for e in pl.edges:
        a, b = unit_by_name.get(home.get(e["caller"])), unit_by_name.get(home.get(e["callee"]))
        if a is None or b is None:
            continue   # reported above
        if a is not b and not (a.n > b.n and a.level > b.level):
            fails.append(f"5. {e['kind']} {e['instr']} {e['caller']} -> {e['callee']}: unit {a.name} "
                         f"(n {a.n}, level {a.level}) is not after unit {b.name} (n {b.n}, level {b.level})")
    if sorted(u.n for u in pl.units) != list(range(1, len(pl.units) + 1)):
        fails.append("5. the units are not numbered 1..N")
    return fails


def check_lists(inp: Inputs, pl: Plan, by_unit: dict[str, list[dict]], only: set[str] | None = None) -> list[str]:
    """Check 6: the worklists of the units (all, or only those named) hold every key of their
    units exactly once, in universe order."""
    fails = []
    unit_by_name = {u.name: u for u in pl.units}
    names = only if only is not None else set(unit_by_name)
    for name in sorted(set(by_unit) - set(unit_by_name)):
        fails.append(f"6. {len(by_unit[name])} keys are listed under {name}, not a unit")
    order = {k.key: i for i, k in enumerate(inp.keys)}
    for name in sorted(names):
        ms = set(unit_by_name[name].members)
        want = [k.key for k in inp.keys if k.func in ms]
        got = [r["key"] for r in by_unit.get(name, [])]
        if got != want:
            extra = sorted(set(got) - set(want), key=lambda k: order.get(k, -1))[:5]
            missing = sorted(set(want) - set(got), key=lambda k: order[k])[:5]
            dup = [k for k, v in collections.Counter(got).items() if v > 1][:5]
            fails.append(f"6. unit {name}: {len(got)} rows for {len(want)} keys (missing {missing}, "
                         f"not its own {extra}, twice {dup}" + (", out of order" if sorted(got, key=lambda k: order.get(k, -1)) != got else "") + ")")
    return fails


def build(inp: Inputs, extra: list[list[str]] | None = None, only: list[str] | None = None) -> Result:
    """Joins, plans and checks; only = the --func names (checked to be game functions)."""
    fails = list(inp.fails)
    # 2. the same game functions everywhere
    if set(inp.funcs) != inp.ev_funcs:
        fails.append(f"2. tools/frame/ and tools/evidence/ saw different game functions: "
                     f"{sorted(set(inp.funcs) ^ inp.ev_funcs)}")
    for k in inp.keys:
        if k.func not in inp.funcs:
            fails.append(f"2. {k.key} belongs to {k.func}, not a walked game function")
    for f in only or []:
        if f not in inp.funcs:
            fails.append(f"2. --func {f} is not a game function")
    rows = join_rows(inp, fails)
    pl = plan(inp, extra)
    fails += pl.fails + check_plan(inp, pl)
    by_unit = collections.defaultdict(list)
    for r in rows.values():
        by_unit[pl.unit_of.get(r["func"], "?")].append(r)
    fails += check_lists(inp, pl, by_unit)
    res = Result(pl, rows, dict(by_unit), fails)
    report(res, inp)
    return res


# ---------------------------------------------------------------------------------------------
# context and report

def context(res: Result, inp: Inputs, u: Unit, total: int) -> str:
    pl, funcs = res.plan, inp.funcs
    ms = set(u.members)
    rows = res.by_unit.get(u.name, [])
    lines = [f"unit {u.name}: {u.n}/{total}, level {u.level}",
             f"reasons: {', '.join(u.reasons) or '-'}",
             "members (entry, keys by kind):"]
    kc = collections.Counter((r["func"], r["kind"]) for r in rows)
    for m in u.members:
        lines.append(f"  {funcs[m]} {m}: " + ", ".join(f"{k} {kc[(m, k)]}" for k in universe.KINDS if kc[(m, k)]))
    lines.append("")
    lines.append("waits for (callee units, the edges into them):")
    for e in pl.edges:
        if e["caller"] in ms and e["callee"] not in ms:
            lines.append(f"  {e['instr']} {e['kind']} {e['caller']} -> {e['callee']} (unit {pl.unit_of[e['callee']]})")
    lines.append("edges inside the unit:")
    for e in pl.edges:
        if e["caller"] in ms and e["callee"] in ms:
            lines.append(f"  {e['instr']} {e['kind']} {e['caller']} -> {e['callee']}")
    lines.append("waited for by (caller units, the edges from them):")
    for e in pl.edges:
        if e["callee"] in ms and e["caller"] not in ms:
            lines.append(f"  {e['instr']} {e['kind']} {e['caller']} (unit {pl.unit_of[e['caller']]}) -> {e['callee']}")
    lines.append("")
    hosts = game_tables(inp.ff, inp.funcs)
    lines.append("indirect calls made by members (candidates from the fixups of the call's run):")
    for instr, cs in sorted(pl.candidates.items()):
        if hosts[instr]["host"] in ms:
            lines.append(f"  {instr} {hosts[instr]['text']} table {hosts[instr]['table']} run "
                         f"{hosts[instr]['first']}..{hosts[instr]['last']}: "
                         + ", ".join(f"{x['site']}={x['tfunc']}" for x in cs))
    lines.append("indirect calls whose candidates include a member:")
    for instr, cs in sorted(pl.candidates.items()):
        hit = [x for x in cs if x["tfunc"] in ms]
        if hit:
            lines.append(f"  {instr} in {hosts[instr]['host']}: " + ", ".join(f"{x['site']}={x['tfunc']}" for x in hit))
    lines.append("")
    lines.append("fragments entered with a live frame (offsets in frame are from the fragment's own entry; "
                 "other_walks gives each entrant's offset):")
    for f in u.members:
        if f in inp.frep.fragments:
            lines.append(f"  {f}: own RET ESP {inp.frep.fragments[f]}; entered by "
                         + ", ".join(f"{w} at ESP {e}" for w, e in sorted(inp.frep.entered[f])))
    lines.append("edges leaving a member's body (from tools/frame/ exits.tsv):")
    for r in inp.ff["exits"]:
        if r["walker"] in ms:
            lines.append(f"  {r['walker']} {r['from']} -> {r['to']} ({r['to_host']}"
                         f"{' entry' if r['to_is_entry'] == '1' else ''}) ESP {r['esp']}: {r['text']}")
    lines.append("edges from other functions into a member's body:")
    for r in inp.ff["exits"]:
        if r["to_host"] in ms and r["walker"] not in ms:
            lines.append(f"  {r['walker']} (unit {pl.unit_of.get(r['walker'], '?')}) {r['from']} -> {r['to']}"
                         f"{' entry' if r['to_is_entry'] == '1' else ''} ESP {r['esp']}: {r['text']}")
    lines.append("")
    subjects = {p for r in rows if r["subject"] for p in evidence.parts(r["subject"])}
    lines.append("extended paths from the subjects of the unit's immediates (tools/evidence/ links.tsv; "
                 "unverified, check every hop in the asm):")
    for x in inp.eres.links:
        if x["subject"] in subjects:
            lines.append(f"  {x['path']}")
    return "\n".join(lines) + "\n"


def report(res: Result, inp: Inputs) -> None:
    out, pl = res.out, res.plan
    out(f"game functions {len(inp.funcs)}, keys {len(inp.keys)}, units {len(pl.units)}, "
        f"levels {1 + max((u.level for u in pl.units), default=-1)}")
    kinds = collections.Counter(e["kind"] for e in pl.edges)
    out("ordering edges: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    nc = sum(len(cs) for cs in pl.candidates.values())
    ng = sum(x["tentry"] == "1" and x["tfunc"] in inp.funcs for cs in pl.candidates.values() for x in cs)
    out(f"indirect calls {len(pl.candidates)}, candidates {nc} (game function entries {ng})")
    out("units by size: " + ", ".join(f"{k} functions x{v}" for k, v in
                                      sorted(collections.Counter(len(u.members) for u in pl.units).items())))
    out("units per level: " + ", ".join(f"{k}:{v}" for k, v in
                                        sorted(collections.Counter(u.level for u in pl.units).items())))
    out("")
    out("== units of several functions, or with a reason ==")
    for u in pl.units:
        if len(u.members) > 1 or u.reasons:
            out(f"  {u.n} {u.name} level {u.level} [{', '.join(u.reasons)}]: {', '.join(u.members)}")
    out("")
    shared = collections.defaultdict(set)
    for r in inp.ff["exits"]:
        if r["to_is_entry"] == "0" and r["to_host"] in inp.funcs and r["walker"] != r["to_host"]:
            shared[(r["to"], r["to_host"])].add(r["walker"])
    out("== jumps into the middle of another function (shared tails: listed in the context, order nothing) ==")
    for (t, h), ws in sorted(shared.items()):
        out(f"  {t} in {h} (unit {pl.unit_of[h]}): from {', '.join(sorted(ws))}")
    out("")
    if res.fails:
        out(f"FAILED: {len(res.fails)}")
        for x in res.fails:
            out("  " + x)
    else:
        out("all checks passed")


# ---------------------------------------------------------------------------------------------
# output

def write_tsv(rows: list[dict], cols: tuple[str, ...], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fo:
        fo.write("\t".join(cols) + "\n")
        for r in rows:
            fo.write("\t".join(r[c] for c in cols) + "\n")


def write_all(res: Result, inp: Inputs, out: Path, only: set[str] | None = None) -> list[Path]:
    """units.tsv, edges.tsv, report.txt, and units/<unit>.tsv / .txt for every unit, or (only not
    None) for the units holding a game function of only."""
    pl = res.plan
    write_tsv([{"n": str(u.n), "unit": u.name, "level": str(u.level), "members": ",".join(u.members),
                "reasons": ",".join(u.reasons), "deps": ",".join(sorted(u.deps, key=lambda d: inp.funcs[d]))}
               for u in pl.units], UNIT_COLS, out / "units.tsv")
    write_tsv(pl.edges, EDGE_COLS, out / "edges.tsv")
    (out / "report.txt").write_text("\n".join(res.lines) + "\n", encoding="utf-8", newline="\n")
    ud = out / "units"
    shutil.rmtree(ud, ignore_errors=True)
    ud.mkdir(parents=True)
    wanted = {pl.unit_of[f] for f in only if f in pl.unit_of} if only is not None else {u.name for u in pl.units}
    written = []
    for u in pl.units:
        if u.name not in wanted:
            continue
        write_tsv(res.by_unit.get(u.name, []), COLS, ud / f"{u.name}.tsv")
        (ud / f"{u.name}.txt").write_text(context(res, inp, u, len(pl.units)), encoding="utf-8", newline="\n")
        written.append(ud / f"{u.name}.tsv")
    return written


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK, help="output directory (emptied first)")
    ap.add_argument("--group", action="append", default=[],
                    help="comma-separated game functions to put into one unit (repeatable)")
    ap.add_argument("--func", action="append", default=[],
                    help="write only the worklist of the unit holding this function (repeatable)")
    a = ap.parse_args(argv)
    out = a.out.resolve()
    inp = load(out, *collect_fresh(out))
    groups = [[f for f in g.split(",") if f] for g in a.group]
    res = build(inp, groups, a.func)
    written = write_all(res, inp, out, set(a.func) if a.func else None)
    sys.stdout.write("\n".join(res.lines) + "\n")
    print(f"wrote {out / 'units.tsv'}, edges.tsv, report.txt and {len(written)} worklists in {out / 'units'}")
    return 1 if res.fails else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
