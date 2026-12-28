"""Coverage check: do Ghidra's functions cover all game code of FD2.LE?

    python tools/coverage/coverage.py [--out DIR]

Runs CoverageFacts.java in the live Ghidra (FD2.LE open, Ghidra MCP on 127.0.0.1:8089) into an
emptied output directory (default workspace/coverage/), checks the facts and writes report.txt.
Exit 1 when any check fails.

A game function is one whose name starts with "fd2_", or "main" (the naming rule of CLAUDE.md;
the same set as tools/universe/). Definitions and the meaning of each check are in
tools/coverage/rules.md.

Checks (closed facts; a failure means some game code may lie outside the functions):
  1. the LE object table has an executable object, and each executable object is exactly one
     Ghidra memory block (same start, same size);
  2. no instruction lies outside the code objects and every function body lies inside them;
  3. game function bodies hold instructions only (no data, no undefined byte);
  4. every flow leaving a game function, and every flow entering one from elsewhere, lands on an
     instruction start inside a function;
  5. every computed jump in a game function has a known destination;
  6. no reference or fixup held by a game function points at code-object bytes outside every
     function body, unless it points at defined data; no flow reference from outside the
     functions enters a game function anywhere but an instruction start;
  7. every fixup pointing into a game function points at an instruction start.

Everything else the judge has to look at is listed, not decided: the ranges outside every
function body (whether any of them is game code is the judge's decision), data inside non-game
function bodies, computed calls of game functions with no known destination, fixups to
instructions or undefined bytes outside every function, non-flow references into game functions
other than their entry, references of game functions that no fixup backs, flows from game
functions into non-game code other than a call to an entry, and fixups to game code that are not
function entries.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "tools" / "coverage" / "CoverageFacts.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "coverage"
GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"
FACT_FILES = ("objects", "functions", "runs", "units", "flows", "refs", "fixups", "elsewhere")
NOT_IN_FUNCTION_CODE = ("INSN", "INSN_MID", "UNDEF")  # unit kinds that may be uncovered code


def is_game(name: str) -> bool:
    return name.startswith("fd2_") or name == "main"


# ---------------------------------------------------------------------------------------------
# Ghidra

def post_script(args: str, program: str = PROGRAM, timeout: int = 900) -> dict:
    """Raw JSON response of running CoverageFacts.java with args on program.

    The program goes in the query string: the server ignores a "program" key in the JSON body
    and would silently run against whatever program is current.
    """
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("coverage"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def collect_fresh(out_dir: Path) -> str:
    """Empties out_dir, then fills it with the fact files from Ghidra and returns the script's
    console output. out_dir must be inside workspace/, so a mistyped --out cannot delete anything
    else. Raises when the script did not run on FD2.LE, did not complete, or left a file out."""
    out_dir = out_dir.resolve()
    if WORKSPACE not in out_dir.parents:
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out_dir}")
    shutil.rmtree(out_dir, ignore_errors=True)
    resp = post_script(out_dir.as_posix())
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == PROGRAM):
        raise RuntimeError(f"script did not run on {PROGRAM}: {console[:400]}")
    if not resp.get("success") or not re.search(r"^functions=\d+ runs=\d+", console, re.M):
        raise RuntimeError(f"fact script did not complete: {console[-1500:]}")
    for name in FACT_FILES:
        if not (out_dir / f"{name}.tsv").is_file():
            raise RuntimeError(f"fact script wrote no {name}.tsv: {console[-1500:]}")
    return console


def read_tsv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def read_facts(d: Path) -> dict[str, list[dict]]:
    return {name: read_tsv(d / f"{name}.tsv") for name in FACT_FILES}


# ---------------------------------------------------------------------------------------------
# checks

@dataclass
class Report:
    fails: list[str] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)

    def out(self, s: str = "") -> None:
        self.lines.append(s)


def h(s: str) -> int:
    return int(s, 16)


def run_units(run: dict, units: list[dict]) -> list[dict]:
    s, e = h(run["start"]), h(run["end"])
    return [u for u in units if u["owner"] == "-" and s <= h(u["start"]) <= e]


def in_run(addr: str, run: dict) -> bool:
    return h(run["start"]) <= h(addr) <= h(run["end"])


def check(f: dict[str, list[dict]]) -> Report:
    rep = Report()
    fails = rep.fails
    funcs = {r["name"] for r in f["functions"]}
    game = {n for n in funcs if is_game(n)}

    # 1. code objects
    exec_objs = [o for o in f["objects"] if o["exec"] == "1"]
    if not exec_objs:
        fails.append("1. the LE object table has no executable object")
    for o in exec_objs:
        if o["block"] == "-" or h(o["block_start"]) != h(o["base"]) \
                or h(o["block_size"]) != h(o["vsize"]):
            fails.append(f"1. executable object {o['obj']} (base {o['base']} size {o['vsize']}) is "
                         f"not exactly the block {o['block']} ({o['block_start']} size "
                         f"{o['block_size']})")

    # 2. nothing outside the code objects
    for r in f["elsewhere"]:
        fails.append(f"2. instruction outside the code objects: {r['block']} {r['addr']} {r['text']}")
    for r in f["functions"]:
        if r["in_code"] != "1":
            fails.append(f"2. function body outside the code objects: {r['name']} {r['entry']}")

    # 3. game bodies are instructions only
    for u in f["units"]:
        for owner in {u["owner"], u["owner_end"]}:
            if owner in game:
                fails.append(f"3. {u['kind']} {u['start']} len {u['len']} inside game function "
                             f"{owner}: {u['label']} {u['bytes']}")

    # 4. / 5. flows
    for r in f["flows"]:
        src_game, dst_game = r["func"] in game, r["tfunc"] in game
        if r["target"] == "-":
            if src_game and r["kind"] == "JUMP":
                fails.append(f"5. computed jump with no known destination in {r['func']} "
                             f"{r['instr']}: {r['text']}")
            continue
        if (src_game or dst_game) and (r["tunit"] != "INSN" or r["tfunc"] == "-"):
            fails.append(f"4. {r['kind']} {r['func']} {r['instr']} {r['text']} -> {r['target']} "
                         f"lands on {r['tunit']} in {r['tfunc']}")

    # 6. references
    for r in f["refs"]:
        if r["func"] in game and r["tfunc"] == "-" and r["tunit"] in NOT_IN_FUNCTION_CODE:
            fails.append(f"6. {r['func']} {r['instr']} {r['text']} refers to {r['target']} "
                         f"({r['tunit']}) outside every function")
        if r["flow"] == "1" and r["tfunc"] in game and r["tunit"] != "INSN":
            fails.append(f"6. flow reference from {r['instr']} {r['text']} into {r['tfunc']} lands "
                         f"on {r['tunit']} {r['target']}")
    for r in f["fixups"]:
        if r["func"] in game and r["tfunc"] == "-" and r["tunit"] in NOT_IN_FUNCTION_CODE:
            fails.append(f"6. fixup {r['site']} in {r['func']} ({r['text']}) points at "
                         f"{r['target']} ({r['tunit']}) outside every function")
        # 7. fixups into game functions
        if r["tfunc"] in game and r["tunit"] != "INSN":
            fails.append(f"7. fixup {r['site']} ({r['text']}) points into {r['tfunc']} at "
                         f"{r['target']}, a {r['tunit']}")

    report_facts(rep, f, game)
    return rep


# ---------------------------------------------------------------------------------------------
# report

def report_facts(rep: Report, f: dict[str, list[dict]], game: set[str]) -> None:
    out = rep.out
    code = [o for o in f["objects"] if o["exec"] == "1"]
    out("code objects: " + ", ".join(f"object {o['obj']} = {o['block']} {o['base']}+{o['vsize']}"
                                     for o in code))
    nins = sum(int(r["insns"]) for r in f["functions"])
    gins = sum(int(r["insns"]) for r in f["functions"] if r["name"] in game)
    out(f"functions {len(f['functions'])} ({len(game)} game), instructions in function bodies "
        f"{nins} ({gins} in game functions)")
    kinds = collections.Counter()
    for u in f["units"]:
        where = "outside functions" if u["owner"] == "-" else "inside non-game functions"
        kinds[(where, u["kind"])] += 1
        kinds[(where, u["kind"] + " bytes")] += int(u["len"])
    out("code units that are not instructions inside a function:")
    for (where, k), v in sorted(kinds.items()):
        out(f"  {where:26s} {k:12s} {v}")

    out()
    out("== ranges outside every function body (judge: is any of it game code?) ==")
    for i, run in enumerate(f["runs"], 1):
        out(f"#{i} {run['start']}..{run['end']} ({run['len']} bytes) after {run['prev']}, "
            f"before {run['next']}")
        for u in run_units(run, f["units"]):
            text = "" if u["text"] == "-" else f" {u['text'][:48]}"
            out(f"    {u['kind']:5s} {u['start']} len {u['len']} {u['dtype']} {u['label']} "
                f"{u['bytes']}{text}")
        for r in f["flows"]:
            if r["target"] != "-" and in_run(r["target"], run):
                out(f"    <- flow {r['kind']} {r['func']} {r['instr']} {r['text']}")
        for r in f["refs"]:
            if in_run(r["target"], run):
                out(f"    <- ref {r['reftype']} from {r['func']} {r['instr']} {r['text'][:48]} "
                    f"-> {r['target']}")
        for r in f["fixups"]:
            if in_run(r["target"], run):
                out(f"    <- fixup {r['site']} in {r['func']} {r['text'][:48]} -> {r['target']}")

    out()
    out("== data and undefined bytes inside non-game function bodies ==")
    inbody = collections.Counter()
    for u in f["units"]:
        if u["owner"] != "-":
            inbody[(u["owner"], u["kind"])] += 1
    for (fn, k), v in sorted(inbody.items()):
        out(f"  {fn} {k} {v}")

    out()
    out("== computed calls of game functions with no known destination ==")
    for r in f["flows"]:
        if r["target"] == "-" and r["func"] in game:
            out(f"  {r['func']} {r['instr']} {r['text']}")

    out()
    out("== fixups pointing at instructions or undefined bytes outside every function body ==")
    out("   (fixups pointing at defined data there are only counted in the summary below)")
    for r in f["fixups"]:
        if r["tfunc"] == "-" and r["tunit"] in NOT_IN_FUNCTION_CODE:
            out(f"  {r['site']} in {r['func']} {r['text'][:48]} -> {r['target']} {r['tunit']}")

    out()
    out("== non-flow references into game functions other than their entry ==")
    for r in f["refs"]:
        if r["flow"] == "0" and r["tfunc"] in game and r["tentry"] == "0":
            out(f"  {r['func']} {r['instr']} {r['text']} -> {r['target']} in {r['tfunc']} "
                f"({r['tunit']}, {r['reftype']})")

    out()
    out("== references of game functions into the code objects that no fixup backs ==")
    out("   (no fixup inside the source instruction stores the target; what the reference means is")
    out("    the judge's decision)")
    for r in f["refs"]:
        if r["func"] in game and r["fixup"] == "0":
            out(f"  {r['func']} {r['instr']} {r['text']} -> {r['target']} in {r['tfunc']} "
                f"({r['tunit']}, {r['reftype']}, fixups in instruction {r['unit_fixups']})")

    out()
    out("== flows from game functions into non-game code other than a call to an entry ==")
    for r in f["flows"]:
        if r["func"] in game and r["target"] != "-" and r["tfunc"] not in game \
                and not (r["kind"] == "CALL" and r["tentry"] == "1"):
            out(f"  {r['kind']} {r['func']} {r['instr']} {r['text']} -> {r['target']} "
                f"{r['tfunc']} entry={r['tentry']}")

    out()
    out("== fixups pointing into game functions other than their entry ==")
    for r in f["fixups"]:
        if r["tfunc"] in game and r["tentry"] == "0":
            out(f"  {r['site']} in {r['func']} {r['text'][:48]} -> {r['target']} in {r['tfunc']}")

    out()
    out("flows leaving game functions (kind, target owner, at entry):")
    flows = collections.Counter()
    for r in f["flows"]:
        if r["func"] in game:
            owner = "none" if r["tfunc"] == "-" else ("game" if r["tfunc"] in game else "non-game")
            flows[(r["kind"], owner, r["tentry"])] += 1
    for (k, owner, entry), v in sorted(flows.items()):
        out(f"  {v:6d}  {k:4s} {owner:8s} entry={entry}")
    fix = collections.Counter()
    for r in f["fixups"]:
        owner = "none" if r["tfunc"] == "-" else ("game" if r["tfunc"] in game else "non-game")
        fix[(owner, r["tentry"], r["tunit"])] += 1
    out("fixups pointing into the code objects (target owner, at entry, target unit):")
    for (owner, entry, unit), v in sorted(fix.items()):
        out(f"  {v:6d}  {owner:8s} entry={entry} {unit}")

    out()
    if rep.fails:
        out(f"FAILED: {len(rep.fails)}")
        for x in rep.fails:
            out("  " + x)
    else:
        out("all checks passed")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK, help="output directory (emptied first)")
    a = ap.parse_args(argv)
    out = a.out.resolve()
    collect_fresh(out)
    rep = check(read_facts(out))
    text = "\n".join(rep.lines) + "\n"
    (out / "report.txt").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    print(f"wrote {out / 'report.txt'}")
    return 1 if rep.fails else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
