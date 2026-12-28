"""Evidence for the immediates and the address sources of the universe.

    python tools/evidence/evidence.py [--out DIR]

Enumerates the universe afresh (tools/universe/, into DIR/universe/), runs EvidenceFacts.java in
the live Ghidra (FD2.LE open, Ghidra MCP on 127.0.0.1:8089) into the emptied output directory
(default workspace/evidence/), joins the facts to the universe keys, checks them and writes the
evidence files and report.txt. Exit 1 when any check fails. The output columns are listed in
tools/evidence/_index.md; the rules and the meaning of each column are in tools/evidence/fields.md.

Nothing here classifies a key. The only categories recorded are the closed instruction-encoding
facts of an immediate (fixup, stack adjustment, __CHK frame size, RET n). Everything else is
evidence for the judge: use sites and subjects of the other immediates, address forms, the label
and neighbours of a direct address. Groups and value lists only order the reading.

Checks:
  1. the universe passes its own checks;
  2. the facts and the universe match one to one: every IMM row of raw.tsv has one imm_raw row
     with the same value, size, mnemonic and function, and every non-stack LOAD / STORE / ABSR /
     ABSW / DISP row one addr_raw row of the same kind, size, function and (for a direct
     address) address, all derived again by EvidenceFacts.java from the instruction; every
     non-stack M: / D: key gets an addr.tsv row;
  3. the closed facts: at most one per immediate; an immediate with a fact has no use site, one
     without has one (possibly "unmatched"); every fixup immediate fills its instruction's last 4
     bytes with a fixup storing its value; every CALL __CHK follows a PUSH imm marked
     fact_chk_stack and every fact_chk_stack PUSH precedes one; no decompilation failed;
  4. every LE fixup inside a game instruction is accounted for: it is the fixup of a fact_fixup
     immediate of that instruction, or its stored dword is an address-operand constant of it;
  5. every address form parses, the ABSR / ABSW form is its own address, and every G / A term of a
     form has its description in the terms column.
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "universe"))
import universe  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

SCRIPT = REPO / "tools" / "evidence" / "EvidenceFacts.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "evidence"
GHIDRA = universe.GHIDRA
PROGRAM = universe.PROGRAM
FACT_FILES = ("imm_raw", "edges", "addr_raw", "funcs", "chk", "fixups")
FACTS = ("fact_fixup", "fact_stack_adj", "fact_chk_stack", "fact_ret_n")
ADDR_KINDS = ("LOAD", "STORE", "ABSR", "ABSW", "DISP")
DIR = {"LOAD": "R", "STORE": "W", "ABSR": "R", "ABSW": "W"}

# use-site op -> family; the family and the subject form the reading-order group
FAMILY = {
    "arg": "value", "cmp": "value", "store": "value", "ret": "value", "local": "value",
    "and": "mask", "or": "mask", "xor": "mask",
    "add": "arith", "sub": "arith", "mul": "arith", "div": "arith", "shift": "arith", "ptr": "arith",
}
# subjects with no identity of their own: they never link two subjects (tools/evidence/fields.md)
GENERIC_PREFIX = ("?", "const", "stack", "ret:?ind", "param:?ind", "expr:", "m:stack", "m:b:expr:",
                  "m:b:?", "ptr:b:?", "ptr:b:expr:", "ptr:stack", "m:b:ptr:stack", "at-",
                  "abs:", "overwritten", "path-end")
LINK_DEPTH = 4

TERM = re.compile(r"(?:(-?\d+)\*)?([GAOJ]:[^ ]+|STK)")


# ---------------------------------------------------------------------------------------------
# Ghidra

def post_script(args: str, program: str = PROGRAM, timeout: int = 1800) -> dict:
    """Raw JSON response of running EvidenceFacts.java with args on program (the program goes in
    the query string: the server ignores a "program" key in the JSON body)."""
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("evidence"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def collect_fresh(out_dir: Path) -> tuple[list[str], str]:
    """Empties out_dir, enumerates the universe into out_dir/universe, runs EvidenceFacts.java
    into out_dir; returns the universe check failures and the script's summary line. out_dir must
    be inside workspace/."""
    out_dir = out_dir.resolve()
    if not out_dir.is_relative_to(WORKSPACE):
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out_dir}")
    shutil.rmtree(out_dir, ignore_errors=True)
    udir = out_dir / "universe"
    universe.enumerate_fresh(udir)
    urep = universe.check(universe.read_tsv(udir / "raw.tsv"), universe.read_tsv(udir / "operands.tsv"))
    universe.write_universe(urep.keys, udir / "universe.tsv")
    resp = post_script(f"{out_dir.as_posix()} {(udir / 'raw.tsv').as_posix()}")
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == PROGRAM):
        raise RuntimeError(f"script did not run on {PROGRAM}: {console[:400]}")
    done = re.search(r"^(funcs=\d+ imm=\d+ addr=\d+ decompile_failed=\d+)", console, re.M)
    if not resp.get("success") or not done:
        raise RuntimeError(f"fact script did not complete: {console[-1500:]}")
    for name in FACT_FILES:
        if not (out_dir / f"{name}.tsv").is_file():
            raise RuntimeError(f"fact script wrote no {name}.tsv: {console[-1500:]}")
    return urep.fails, done.group(1)


read_tsv = universe.read_tsv


def read_facts(d: Path) -> dict[str, list[dict]]:
    f = {name: read_tsv(d / f"{name}.tsv") for name in FACT_FILES}
    f["raw"] = read_tsv(d / "universe" / "raw.tsv")
    return f


# ---------------------------------------------------------------------------------------------
# address forms

def parse_form(form: str) -> tuple[dict[str, int], int] | None:
    """(terms -> coefficient, constant) of a linear form; None for TOP / UNREACHED. Raises on a
    form that does not parse."""
    if form in ("TOP", "UNREACHED"):
        return None
    if re.fullmatch(r"A:[0-9a-f]{8}", form):
        return {form: 1}, 0
    parts = form.split(" + ")
    terms: dict[str, int] = {}
    for p in parts[:-1]:
        m = TERM.fullmatch(p)
        if not m or m.group(2) in terms:
            raise ValueError(f"bad term {p!r} in {form!r}")
        terms[m.group(2)] = int(m.group(1) or 1)
    c = parts[-1]
    if not re.fullmatch(r"-?0x[0-9a-f]+", c):
        raise ValueError(f"bad constant {c!r} in {form!r}")
    return terms, (-int(c[3:], 16) if c.startswith("-") else int(c, 16))


def decompose(form: str) -> dict[str, str]:
    """The parts of one form as evidence columns: the G terms (directly read 4-byte globals), the
    A terms (static addresses), the other terms (opaque values and induction terms, with their
    coefficients), whether ESP is involved, and the constant."""
    p = parse_form(form)
    if p is None:
        return {"g": "", "a": "", "idx": "", "stk": "", "c": ""}
    terms, c = p
    fmt = lambda ks: " ".join(f"{terms[k]}*{k}" for k in ks)  # noqa: E731
    return {
        "g": fmt(k for k in terms if k.startswith("G:")),
        "a": fmt(k for k in terms if k.startswith("A:")),
        "idx": fmt(k for k in terms if k[0] in "OJ"),
        "stk": "1" if "STK" in terms else "0",
        "c": f"-0x{-c:x}" if c < 0 else f"0x{c:x}",
    }


# ---------------------------------------------------------------------------------------------
# joining and checks

@dataclass
class Result:
    fails: list[str] = field(default_factory=list)
    imm: list[dict] = field(default_factory=list)      # imm.tsv rows
    addr: list[dict] = field(default_factory=list)     # addr.tsv rows
    groups: list[dict] = field(default_factory=list)   # groups.tsv rows
    links: list[dict] = field(default_factory=list)    # links.tsv rows
    lines: list[str] = field(default_factory=list)

    def out(self, s: str = "") -> None:
        self.lines.append(s)


IMM_COLS = ("key", "func", "instr", "mnem", "value", "size", "fact", "fixup", "op", "subject", "how",
            "check", "released", "group", "text")
ADDR_COLS = ("key", "func", "instr", "via", "size", "form", "g", "a", "idx", "stk", "c", "terms", "addr",
             "labels", "inner", "dynamic", "item", "text")
GROUP_COLS = ("group", "family", "subject", "count", "funcs", "values_seen")
LINK_COLS = ("subject", "reaches", "depth", "path")


def generic(s: str) -> bool:
    return s == "" or s.startswith(GENERIC_PREFIX)


def parts(subject: str) -> list[str]:
    return [s for s in subject.split("|") if s]


def addr_operand_consts(raw: list[dict]) -> dict[str, set[int]]:
    """instr -> every constant in its address operands (LOAD / STORE pointer leaves, direct
    addresses, LEA scalars), as unsigned 32-bit values."""
    m: dict[str, set[int]] = collections.defaultdict(set)
    for r in raw:
        if r["kind"] in ("LOAD", "STORE", "ABSR", "ABSW", "DISP", "SLOAD", "SSTORE") and r["consts"]:
            for c in r["consts"].split(","):
                m[r["instr"]].add(int(c, 16) & 0xffffffff)
    return m


def join(f: dict[str, list[dict]], universe_fails: list[str] | None = None,
         summary: str = "") -> Result:
    res = Result()
    fails = res.fails
    for x in universe_fails or []:
        fails.append(f"1. universe: {x}")
    raw = f["raw"]
    keys = universe.build_keys(raw, [])

    # 2. immediates, one to one
    want_imm = [r for r in raw if r["kind"] == "IMM"]
    got_imm = {(r["instr"], r["opidx"]): r for r in f["imm_raw"]}
    if len(got_imm) != len(f["imm_raw"]):
        fails.append("2. imm_raw.tsv has two rows for one operand")
    seen = set()
    for r in want_imm:
        k = (r["instr"], r["ord"])
        g = got_imm.get(k)
        if g is None:
            fails.append(f"2. I:{k[0]}:{k[1]} has no imm_raw row")
            continue
        seen.add(k)
        mine = (int(g["value"], 16), g["size"], g["mnem"], g["func"])
        theirs = (int(r["consts"], 16), r["size"], r["mnem"], r["func"])
        if mine != theirs:
            fails.append(f"2. I:{k[0]}:{k[1]} value / size / mnemonic / function {mine} vs universe {theirs}")
    for k in sorted(set(got_imm) - seen):
        fails.append(f"2. imm_raw row {k} is not an immediate of the universe")

    # 3. closed facts and use sites
    fix_sites = collections.defaultdict(list)
    for x in f["fixups"]:
        fix_sites[x["instr"]].append(x)
    for g in f["imm_raw"]:
        facts = [x for x in g["fact"].split(",") if x]
        k = f"I:{g['instr']}:{g['opidx']}"
        if any(x not in FACTS for x in facts) or len(facts) > 1:
            fails.append(f"3. {k} facts {g['fact']!r}: at most one of {FACTS}")
        if facts and (g["op"] or g["subject"] or g["how"]):
            fails.append(f"3. {k} has the fact {g['fact']} and a use site {g['op']} {g['subject']}")
        if not facts and not g["op"]:
            fails.append(f"3. {k} has neither a fact nor a use site")
        if g["how"] == "no-decompile":
            fails.append(f"3. {k}: its function did not decompile")
        if "fact_fixup" in facts:
            ok = [x for x in fix_sites[g["instr"]] if int(x["pos"]) + 4 == int(x["length"])
                  and int(x["stored"], 16) == int(g["value"], 16)]
            if not ok or not g["fixup"]:
                fails.append(f"3. {k} fact_fixup without a fixup storing {g['value']} in the last 4 bytes")
        elif g["fixup"]:
            fails.append(f"3. {k} has a fixup target but no fact_fixup")
    if not re.search(r"decompile_failed=0$", summary or "decompile_failed=0"):
        fails.append(f"3. decompilation failed: {summary}")
    push_chk = {g["instr"] for g in f["imm_raw"] if g["fact"] == "fact_chk_stack"}
    prev = {c["prev_instr"] for c in f["chk"]}
    for c in f["chk"]:
        if c["prev_instr"] not in push_chk:
            fails.append(f"3. CALL __CHK at {c['instr']} does not follow a fact_chk_stack PUSH "
                         f"({c['prev_instr']} {c['prev_text']})")
    for i in sorted(push_chk - prev):
        fails.append(f"3. fact_chk_stack PUSH at {i} precedes no CALL __CHK")

    # 4. every fixup in a game instruction is accounted for
    fixup_imm = {(g["instr"], int(g["value"], 16)) for g in f["imm_raw"] if g["fact"] == "fact_fixup"}
    consts = addr_operand_consts(raw)
    acc = collections.Counter()
    for x in f["fixups"]:
        v = int(x["stored"], 16)
        if int(x["pos"]) + 4 == int(x["length"]) and (x["instr"], v) in fixup_imm:
            acc["immediate (fact_fixup)"] += 1
        elif v in consts.get(x["instr"], ()):
            acc["address operand constant"] += 1
        else:
            fails.append(f"4. fixup at {x['instr']}+{x['pos']} storing {x['stored']} is neither a "
                         f"fact_fixup immediate nor an address-operand constant: {x['text']}")

    # 2. / 5. address rows, one to one, then per key
    want_addr = [r for r in raw if r["kind"] in ADDR_KINDS and r["is_stack"] == "0"]
    got_addr = {(r["kind"], r["instr"], r["ord"]): r for r in f["addr_raw"]}
    if len(got_addr) != len(f["addr_raw"]):
        fails.append("2. addr_raw.tsv has two rows for one fact")
    per_key: dict[str, list[tuple[dict, dict]]] = collections.defaultdict(list)
    seen = set()
    for r in want_addr:
        k = (r["kind"], r["instr"], r["ord"])
        g = got_addr.get(k)
        if g is None:
            fails.append(f"2. {k} has no addr_raw row")
            continue
        seen.add(k)
        if g["size"] != r["size"] or g["func"] != r["func"]:
            fails.append(f"2. {k} size / function {g['size']} {g['func']} vs universe {r['size']} {r['func']}")
        if r["kind"] in ("ABSR", "ABSW") and (g["addr"] != r["consts"].zfill(8) or g["form"] != "A:" + g["addr"]):
            fails.append(f"5. {k} direct address {g['addr']} / form {g['form']} vs universe {r['consts']}")
        try:
            p = parse_form(g["form"])
        except ValueError as e:
            fails.append(f"5. {k}: {e}")
            p = None
        if p is not None:
            want_terms = sorted(t for t in p[0] if t[0] in "GA")
            got_terms = sorted(x.split("=")[0] for x in g["terms"].split()) if g["terms"] else []
            if r["kind"] not in ("ABSR", "ABSW") and want_terms != got_terms:
                fails.append(f"5. {k} terms {got_terms} vs the form's {want_terms}")
        key = (f"D:{r['instr']}:{r['ord']}" if r["kind"] == "DISP"
               else f"M:{r['instr']}:{DIR[r['kind']]}")
        per_key[key].append((r, g))
    for k in sorted(set(got_addr) - seen):
        fails.append(f"2. addr_raw row {k} is not a non-stack access of the universe")
    for k in keys.values():
        if k.kind in ("memory", "lea-displacement") and k.key not in per_key:
            fails.append(f"2. {k.key} has no address evidence")

    # rows
    res.imm = imm_rows(f["imm_raw"], keys, res)
    res.addr = addr_rows(per_key, keys)
    res.links = link_rows(f["edges"], res.imm)
    report(res, f, acc, summary)
    res.out()
    if fails:
        res.out(f"FAILED: {len(fails)}")
        for x in fails:
            res.out("  " + x)
    else:
        res.out("all checks passed")
    return res


def imm_rows(imm_raw: list[dict], keys: dict, res: Result) -> list[dict]:
    """imm.tsv rows in universe order, each with the number of its reading-order group."""
    members = collections.defaultdict(list)
    for g in imm_raw:
        if not g["fact"] and g["op"] in FAMILY:
            members[(FAMILY[g["op"]], g["subject"])].append(g)
    order = sorted(members, key=lambda k: (-len(members[k]), k))
    gid = {k: i + 1 for i, k in enumerate(order)}
    for k in order:
        g = members[k]
        vals = collections.Counter(x["value"] for x in g)
        res.groups.append({"group": str(gid[k]), "family": k[0], "subject": k[1], "count": str(len(g)),
                           "funcs": str(len({x["func"] for x in g})),
                           "values_seen": " ".join(f"{v}x{n}" for v, n in vals.most_common())})
    by = {(g["instr"], g["opidx"]): g for g in imm_raw}
    rows = []
    for k in keys.values():
        if k.kind != "immediate":
            continue
        g = by.get((k.instr, k.key.split(":")[2]))
        if g is None:
            continue
        grp = gid.get((FAMILY.get(g["op"], ""), g["subject"]), "") if not g["fact"] else ""
        chk, _, rel = g["check"].partition(" released=")
        rows.append({"key": k.key, "func": g["func"], "instr": g["instr"], "mnem": g["mnem"],
                     "value": g["value"], "size": g["size"], "fact": g["fact"], "fixup": g["fixup"],
                     "op": g["op"], "subject": g["subject"], "how": g["how"], "check": chk,
                     "released": rel, "group": str(grp), "text": g["text"]})
    return rows


def uniq(xs) -> list[str]:
    out: list[str] = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def addr_rows(per_key: dict[str, list[tuple[dict, dict]]], keys: dict) -> list[dict]:
    rows = []
    for k in keys.values():
        if k.key not in per_key:
            continue
        src = per_key[k.key]
        kinds = {r["kind"] for r, _ in src}
        via = ("lea" if kinds == {"DISP"} else "direct" if kinds <= {"ABSR", "ABSW"}
               else "register" if kinds <= {"LOAD", "STORE"} else "mixed")
        forms = uniq(g["form"] for _, g in src)
        one = {"g": "", "a": "", "idx": "", "stk": "", "c": ""}
        if len(forms) == 1:
            with contextlib.suppress(ValueError):   # a form that does not parse fails check 5
                one = decompose(forms[0])
        rows.append({"key": k.key, "func": k.func, "instr": k.instr, "via": via,
                     "size": " | ".join(uniq(g["size"] for _, g in src)), "form": " | ".join(forms), **one,
                     "terms": " | ".join(uniq(g["terms"] for _, g in src if g["terms"])),
                     "addr": " | ".join(uniq(g["addr"] for _, g in src if g["addr"])),
                     "labels": " | ".join(uniq(g["labels"] for _, g in src if g["kind"] in ("ABSR", "ABSW"))),
                     "inner": " | ".join(uniq(g["inner"] for _, g in src if g["inner"])),
                     "dynamic": " | ".join(uniq(g["dynamic"] for _, g in src if g["dynamic"])),
                     "item": " | ".join(uniq(g["item"] for _, g in src if g["item"])),
                     "text": k.text})
    return rows


def link_rows(edges: list[dict], imm: list[dict]) -> list[dict]:
    """Directed value-flow paths (at most LINK_DEPTH edges) from the use-site subjects of the
    immediates to memory subjects (a global, or a field of a typed struct pointer). Parameters
    go forward to where they are stored, compared or passed on; a return value goes back to where
    it came from; a compare links both ways. Subjects with no identity are never crossed. Each
    reached subject gets its shortest path, every hop with the instruction it was seen at."""
    nxt: dict[str, dict[str, tuple[str, str]]] = collections.defaultdict(dict)

    def add(a: str, b: str, kind: str, instr: str) -> None:
        if a == b or generic(a) or generic(b):
            return
        old = nxt[a].get(b)
        if old is None or (instr, kind) < (old[1], old[0]):
            nxt[a][b] = (kind, instr)

    for e in edges:
        for fr in parts(e["from"]):
            for to in parts(e["to"]):
                if e["kind"] in ("store", "arg"):
                    add(fr, to, e["kind"], e["instr"])
                elif e["kind"] == "cmp":
                    add(fr, to, "cmp", e["instr"])
                    add(to, fr, "cmp", e["instr"])
                elif e["kind"] == "ret":
                    add(to, fr, "ret", e["instr"])
    starts = sorted({p for r in imm if r["group"] for p in parts(r["subject"])
                     if not generic(p) and not is_memory(p)})
    rows = []
    for s in starts:
        best: dict[str, list[str]] = {s: []}
        frontier = [s]
        for depth in range(1, LINK_DEPTH + 1):
            new = []
            for a in frontier:
                for b in sorted(nxt.get(a, {})):
                    if b in best:
                        continue
                    kind, instr = nxt[a][b]
                    best[b] = best[a] + [f"-{kind}@{instr}-> {b}"]
                    new.append(b)
                    if is_memory(b):
                        rows.append({"subject": s, "reaches": b, "depth": str(depth),
                                     "path": s + " " + " ".join(best[b])})
            frontier = new
    return rows


def is_memory(s: str) -> bool:
    return s.startswith(("m:g:", "m:f:"))


# ---------------------------------------------------------------------------------------------
# report

def report(res: Result, f: dict, fixup_acc: collections.Counter, summary: str) -> None:
    out = res.out
    imm = res.imm
    out(f"script: {summary}")
    out(f"immediates {len(imm)}")
    out("closed facts (by instruction encoding; recorded by script):")
    for k, v in collections.Counter(r["fact"] for r in imm if r["fact"]).most_common():
        out(f"  {v:6d}  {k}")
    other = [r for r in imm if not r["fact"]]
    out(f"other immediates (each decided by a judge) {len(other)}; use site found by:")
    for k, v in collections.Counter(r["how"].split(":")[0] for r in other).most_common():
        out(f"  {v:6d}  {k}")
    out("  use-site op:")
    for k, v in collections.Counter(r["op"] for r in other).most_common():
        out(f"  {v:6d}  {k}")
    out("  decompiler cross-check of PUSH arguments:")
    for k, v in collections.Counter(r["check"] for r in other if r["check"]).most_common():
        out(f"  {v:6d}  {k}")
    um = [r for r in other if r["op"] == "unmatched"]
    out(f"  no use site ({len(um)}; the judge reads the asm), by mnemonic: "
        + ", ".join(f"{k} {v}" for k, v in collections.Counter(r["mnem"] for r in um).most_common()))
    beyond = [r for r in other if r["released"].endswith(" beyond")]
    out(f"  PUSH arguments not among the dwords their consuming call releases, by the "
        f"instruction facts (callee RET n + ADD ESP right after; the slot comes from Ghidra's "
        f"parameter count) ({len(beyond)}):")
    for r in beyond:
        out(f"    {r['key']} {r['subject']} released={r['released']}: {r['text']}")
    branch = sum(1 for r in other if "-branch" in r["how"])
    out(f"  PUSH arguments found past a conditional jump (only the fall-through path is counted): {branch}")
    diff = [r for r in other if r["check"] in ("different", "no-call-op", "no-slot")]
    out(f"  PUSH arguments the decompiler places differently ({len(diff)}):")
    for r in diff:
        out(f"    {r['key']} {r['subject']} {r['check']}: {r['text']}")
    vga = sum(1 for r in other if 0xA0000 <= int(r["value"], 16) <= 0xAFFFF)
    out(f"  rough count, value in 0xA0000-0xAFFFF (a value range only, not a kind): {vga}")
    out(f"  after MOV reg,imm the register appears in a memory operand: unscaled (op memaddr) "
        f"{sum(1 for r in other if r['op'] == 'memaddr')}, only scaled (op memindex) "
        f"{sum(1 for r in other if r['op'] == 'memindex')}")
    dead = collections.Counter(r["subject"] for r in other if r["op"] == "dead")
    out(f"  never read (op dead) {sum(dead.values())}: "
        + ", ".join(f"{k} {v}" for k, v in sorted(dead.items())))

    out()
    g = res.groups
    out(f"reading-order groups (family, subject; not a decision unit) {len(g)}")
    sizes = sorted((int(x["count"]) for x in g), reverse=True)
    total, acc, marks = sum(sizes), 0, {}
    for i, n in enumerate(sizes, 1):
        acc += n
        for pct in (50, 80, 90, 95):
            if pct not in marks and acc * 100 >= pct * total:
                marks[pct] = i
    out(f"  immediates in groups {total}; groups covering 50/80/90/95%: "
        + " / ".join(str(marks.get(p, "-")) for p in (50, 80, 90, 95)))
    out(f"  by family: " + ", ".join(f"{k} {v}" for k, v in
                                       sorted(collections.Counter(x["family"] for x in g).items())))
    out(f"value-flow links (evidence, paths not verified against the asm): {len(res.links)} paths "
        f"from {len({x['subject'] for x in res.links})} subjects, by depth "
        + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(x["depth"] for x in res.links).items())))

    out()
    a = res.addr
    out(f"address evidence: keys {len(a)}")
    for k, v in sorted(collections.Counter((x["key"][0], x["via"]) for x in a).items()):
        out(f"  {v:6d}  {k[0]}: {k[1]}")
    reg = [x for x in a if x["via"] in ("register", "lea")]
    out("  register / LEA forms: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(
        "TOP" if x["form"] == "TOP" else "UNREACHED" if x["form"] == "UNREACHED"
        else "several forms" if " | " in x["form"]
        else ("G" if x["g"] else "") + ("A" if x["a"] else "") + ("i" if x["idx"] else "")
        + ("S" if x["stk"] == "1" else "") or "constant"
        for x in reg).items())) + "  (G global value, A static address, i opaque / induction term, S ESP)")
    d = [x for x in a if x["via"] == "direct"]
    out(f"  direct: no label at the address {sum(1 for x in d if not x['labels'])}, another symbol "
        f"inside the accessed bytes {sum(1 for x in d if x['inner'])}, inside a defined data item "
        f"that starts elsewhere {sum(1 for x in d if any(not re.search(r'[+]0x0/', i) for i in x['item'].split(' | ') if i))}, "
        f"a dynamic symbol (made up by Ghidra, not a label) at or inside the accessed bytes "
        f"{sum(1 for x in d if x['dynamic'])}")
    fr = f["funcs"]
    out(f"  functions {len(fr)}; entered from outside the body at {sum(int(r['ext_entries']) for r in fr)} "
        f"instructions in {sum(1 for r in fr if r['ext_entries'] != '0')} functions; "
        f"unreached instructions {sum(int(r['instrs']) - int(r['reached']) for r in fr)}")
    out()
    out(f"LE fixups inside game instructions {len(f['fixups'])}: "
        + ", ".join(f"{k} {v}" for k, v in fixup_acc.most_common()))
    out(f"CALL __CHK in game functions {len(f['chk'])}")


# ---------------------------------------------------------------------------------------------
# output

def write_rows(rows: list[dict], cols: tuple[str, ...], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fo:
        fo.write("\t".join(cols) + "\n")
        for r in rows:
            fo.write("\t".join(r[c] for c in cols) + "\n")


def write_all(res: Result, out: Path) -> None:
    write_rows(res.imm, IMM_COLS, out / "imm.tsv")
    write_rows(res.addr, ADDR_COLS, out / "addr.tsv")
    write_rows(res.groups, GROUP_COLS, out / "groups.tsv")
    write_rows(res.links, LINK_COLS, out / "links.tsv")
    (out / "report.txt").write_text("\n".join(res.lines) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK, help="output directory (emptied first)")
    a = ap.parse_args(argv)
    out = a.out.resolve()
    ufails, summary = collect_fresh(out)
    res = join(read_facts(out), ufails, summary)
    write_all(res, out)
    sys.stdout.write("\n".join(res.lines) + "\n")
    print(f"wrote {out}/imm.tsv addr.tsv groups.tsv links.tsv report.txt")
    return 1 if res.fails else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
