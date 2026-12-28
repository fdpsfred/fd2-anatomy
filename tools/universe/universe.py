"""Universe of the instruction-level classification: every key a judge has to decide.

    python tools/universe/universe.py [--out DIR]

Runs EnumerateUniverse.java in the live Ghidra (FD2.LE open, Ghidra MCP on 127.0.0.1:8089) into
an emptied output directory (default workspace/universe/), derives the keys, checks them against
the operand census, writes universe.tsv and prints the report. Exit 1 when any check fails.

Keys (one per decision; rules in tools/universe/rules.md):
  M:<instr>:<R|W>   non-stack memory access (LOAD/STORE with no stack base, or a direct address)
  S:<instr>:<R|W>   explicit stack memory operand
  I:<instr>:<op>    immediate operand, or the address in a LEA operand that uses no register
  D:<instr>:<op>    constant added to registers in an address operand that accesses no memory (LEA); the stack ones
                    (base ESP, or EBP in an EBP-frame function) are reported as their own kind

Checks (instruction facts only, no classification):
  1. no key is produced by two different functions;
  2. every operand that carries a scalar or an address is covered by a key (its own I/D key, the
     M/S key of the access it owns together with a LOAD/STORE row owned by it, or the M key of
     the ABSR/ABSW row of its address), or is a
     flow target (Ghidra operand type CODE);
  3. every stack LOAD/STORE is owned by an operand that has the S row of that direction, or is
     owned by no operand in an instruction that itself writes ESP (implicit PUSH/POP/CALL/RET/PUSHAD/POPAD);
  4. every S row owns a stack LOAD/STORE of its direction and agrees with the census (a stack
     operand owning that direction); every owned LOAD/STORE has the stack base of its operand;
  5. the direction of every S operand equals Ghidra's operand reference type;
  6. an EBP-based address operand is a stack operand exactly when its function has a FRAME row
     (an instruction copying ESP into EBP).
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
SCRIPT = REPO / "tools" / "universe" / "EnumerateUniverse.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "universe"
GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"

DIR = {"LOAD": "R", "STORE": "W", "ABSR": "R", "ABSW": "W", "SLOAD": "R", "SSTORE": "W"}
REFTYPE = {"R": "READ", "W": "WRITE", "RW": "READ_WRITE"}
KINDS = ("memory", "stack", "immediate", "lea-displacement", "stack lea-displacement")


# ---------------------------------------------------------------------------------------------
# Ghidra

def post_enumerator(args: str, program: str = PROGRAM, timeout: int = 900) -> dict:
    """Raw JSON response of running EnumerateUniverse.java with args on program.

    The program goes in the query string: the server ignores a "program" key in the JSON body
    and would silently run against whatever program is current.
    """
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("universe"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def run_enumerator(out_dir: Path) -> str:
    """Runs EnumerateUniverse.java on FD2.LE and returns its console output. Raises when the
    script did not run on FD2.LE or did not complete."""
    resp = post_enumerator(out_dir.as_posix())
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == PROGRAM):
        raise RuntimeError(f"script did not run on {PROGRAM}: {console[:400]}")
    if not resp.get("success") or not re.search(r"^funcs=\d+ instrs=\d+", console, re.M):
        raise RuntimeError(f"enumerator did not complete: {console[-1500:]}")
    return console


def enumerate_fresh(out_dir: Path) -> str:
    """Empties out_dir, then fills it with raw.tsv and operands.tsv from Ghidra. out_dir must be
    inside workspace/, so a mistyped --out cannot delete anything else."""
    out_dir = out_dir.resolve()
    if WORKSPACE not in out_dir.parents:
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out_dir}")
    shutil.rmtree(out_dir, ignore_errors=True)
    console = run_enumerator(out_dir)
    for name in ("raw.tsv", "operands.tsv"):
        if not (out_dir / name).is_file():
            raise RuntimeError(f"enumerator wrote no {name}: {console[-1500:]}")
    return console


def read_tsv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


# ---------------------------------------------------------------------------------------------
# keys

@dataclass
class Key:
    key: str
    kind: str          # one of KINDS
    func: str
    entry: str
    instr: str
    text: str


def key_of(r: dict) -> tuple[str, str] | None:
    """(key, kind) of one raw row, None for rows that make no key (stack LOAD/STORE, FRAME)."""
    k = r["kind"]
    if k in ("LOAD", "STORE", "ABSR", "ABSW") and r["is_stack"] == "0":
        return f"M:{r['instr']}:{DIR[k]}", "memory"
    if k in ("SLOAD", "SSTORE"):
        return f"S:{r['instr']}:{DIR[k]}", "stack"
    if k == "IMM":
        return f"I:{r['instr']}:{r['ord']}", "immediate"
    if k == "DISP":
        return f"D:{r['instr']}:{r['ord']}", ("stack lea-displacement" if r["is_stack"] == "1"
                                               else "lea-displacement")
    return None


def build_keys(raw: list[dict], fails: list[str]) -> dict[str, Key]:
    """Keys in raw-row order. Check 1: a key produced by two functions is a failure."""
    keys: dict[str, Key] = {}
    for r in raw:
        kk = key_of(r)
        if kk is None:
            continue
        k, kind = kk
        old = keys.get(k)
        if old is None:
            keys[k] = Key(k, kind, r["func"], r["entry"], r["instr"], r["text"])
        elif old.func != r["func"]:
            fails.append(f"1. {k} produced by {old.func} and {r['func']}")
    return keys


# ---------------------------------------------------------------------------------------------
# checks

@dataclass
class Report:
    keys: dict[str, Key]
    fails: list[str] = field(default_factory=list)
    coverage: collections.Counter = field(default_factory=collections.Counter)
    implicit: collections.Counter = field(default_factory=collections.Counter)
    unowned_mem: collections.Counter = field(default_factory=collections.Counter)
    reftypes: collections.Counter = field(default_factory=collections.Counter)

    def counts(self) -> dict[str, int]:
        c = collections.Counter(k.kind for k in self.keys.values())
        return {kind: c[kind] for kind in KINDS}


def check(raw: list[dict], ops: list[dict]) -> Report:
    fails: list[str] = []
    rep = Report(build_keys(raw, fails), fails)
    keys = rep.keys

    # 2. census coverage; a direct address is covered by the ABSR/ABSW row of that address
    absaddr = {(r["instr"], r["consts"]) for r in raw if r["kind"] in ("ABSR", "ABSW")}
    owned_rows = {(r["instr"], r["owner"], DIR[r["kind"]]) for r in raw
                  if r["kind"] in ("LOAD", "STORE") and r["owner"] != "-1"}
    for o in ops:
        objs = o["objs"].split()
        if not any(x[:2] in ("S:", "A:") for x in objs):
            continue
        ins, op = o["instr"], o["opidx"]
        stack = o["stack"] == "1"
        if f"I:{ins}:{op}" in keys:
            how = "immediate"
        elif f"D:{ins}:{op}" in keys:
            how = "stack lea-displacement" if stack else "lea-displacement"
        elif o["mem"]:
            p = "S" if stack else "M"
            missing = [f"{p}:{ins}:{d}" for d in o["mem"]
                       if f"{p}:{ins}:{d}" not in keys or (ins, op, d) not in owned_rows]
            how = "stack" if stack else "memory"
            if missing:
                fails.append(f"2. {ins} op{op} owns {o['mem']} but its LOAD/STORE row or key "
                             f"{missing} is missing: {o['text']}")
        elif any((ins, x[2:]) in absaddr for x in objs if x.startswith("A:")):
            how = "memory (direct address)"
        elif "CODE" in {t.strip() for t in o["optype"].split("|")}:
            how = "flow target (not a key)"
        else:
            how = "uncovered"
            fails.append(f"2. {ins} op{op} carries {o['objs']} but no key covers it: {o['text']}")
        rep.coverage[how] += 1

    # 3. every stack LOAD/STORE is owned by an operand with an S row, or is implicit;
    # 4. every S row owns a LOAD/STORE of its direction and agrees with the census
    census = {(o["instr"], o["opidx"]): o for o in ops}
    wesp = {o["instr"]: o["wesp"] == "1" for o in ops}
    s_rows = {(r["instr"], r["ord"], DIR[r["kind"]]) for r in raw if r["kind"] in ("SLOAD", "SSTORE")}
    owned = set()
    for r in raw:
        if r["kind"] not in ("LOAD", "STORE"):
            continue
        d, own = DIR[r["kind"]], r["owner"]
        if own != "-1":
            owned.add((r["instr"], own, d))
            o = census.get((r["instr"], own))
            if o is None or o["stack"] != r["is_stack"]:
                fails.append(f"4. {r['instr']} {r['kind']} owned by op{own}: stack base of the "
                             f"p-code ({r['is_stack']}) and of the operand disagree: {r['text']}")
        if r["is_stack"] != "1":
            if own == "-1":
                rep.unowned_mem[(r["mnem"], d)] += 1
            continue
        if own == "-1":
            if wesp.get(r["instr"]):
                rep.implicit[(r["mnem"], d)] += 1
            else:
                fails.append(f"3. {r['instr']} stack {r['kind']} belongs to no operand and the "
                             f"instruction does not write ESP: {r['text']}")
        elif (r["instr"], own, d) not in s_rows:
            fails.append(f"3. {r['instr']} stack {r['kind']} of op{own} has no S row: {r['text']}")
    for ins, op, d in sorted(s_rows - owned):
        fails.append(f"4. S:{ins}:{d} (op{op}) owns no stack LOAD/STORE of that direction")
    for ins, op, d in sorted(s_rows):
        o = census.get((ins, op))
        if o is None or o["stack"] != "1" or d not in o["mem"]:
            fails.append(f"4. S:{ins}:{d} op{op} disagrees with the census")

    # 6. EBP counts as a stack base exactly in the functions with a FRAME row
    frame_funcs = {r["func"] for r in raw if r["kind"] == "FRAME"}
    for o in ops:
        regs = {x[2:] for x in o["objs"].split() if x.startswith("R:")}
        if "EBP" not in regs or "ESP" in regs or "SP" in regs or "DYN" not in o["optype"]:
            continue
        want = "1" if o["func"] in frame_funcs else "0"
        if o["stack"] != want:
            has = "has" if want == "1" else "has no"
            fails.append(f"6. {o['instr']} op{o['opidx']} EBP operand stack={o['stack']} but the "
                         f"function {has} FRAME row: {o['text']}")

    # 5. direction vs Ghidra reference type, every stack operand that owns memory
    for o in ops:
        if o["stack"] != "1" or not o["mem"]:
            continue
        rep.reftypes[(o["mem"], o["reftype"])] += 1
        if o["reftype"] != REFTYPE[o["mem"]]:
            fails.append(f"5. {o['instr']} op{o['opidx']} direction {o['mem']} but Ghidra "
                         f"reference type {o['reftype']}: {o['text']}")
    return rep


# ---------------------------------------------------------------------------------------------
# output

def write_universe(keys: dict[str, Key], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("key\tkind\tfunc\tentry\tinstr\ttext\n")
        for k in keys.values():
            f.write(f"{k.key}\t{k.kind}\t{k.func}\t{k.entry}\t{k.instr}\t{k.text}\n")


def print_report(rep: Report, ops: list[dict]) -> None:
    funcs = {o["func"] for o in ops}
    print(f"functions {len(funcs)}  instructions {len({o['instr'] for o in ops})}  "
          f"census operands {len(ops)}")
    c = rep.counts()
    print("universe: " + "  ".join(f"{k} {v}" for k, v in c.items())
          + f"  total {sum(c.values())}")
    print("operands carrying a scalar or an address, by coverage:")
    for k, v in rep.coverage.most_common():
        print(f"  {v:7d}  {k}")
    print("stack LOAD/STORE with no S key, in instructions that write ESP (mnemonic, direction):")
    for k, v in rep.implicit.most_common():
        print(f"  {v:7d}  {k}")
    print("non-stack LOAD/STORE owned by no operand (still M keys) (mnemonic, direction):")
    for k, v in rep.unowned_mem.most_common():
        print(f"  {v:7d}  {k}")
    print("stack operands: direction vs Ghidra reference type:")
    for k, v in sorted(rep.reftypes.items()):
        print(f"  {v:7d}  {k}")
    if rep.fails:
        print(f"FAILED: {len(rep.fails)}")
        for f in rep.fails[:50]:
            print("  " + f)
    else:
        print("all checks passed")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK, help="output directory (emptied first)")
    a = ap.parse_args(argv)
    out = a.out.resolve()
    enumerate_fresh(out)
    raw, ops = read_tsv(out / "raw.tsv"), read_tsv(out / "operands.tsv")
    rep = check(raw, ops)
    write_universe(rep.keys, out / "universe.tsv")
    print_report(rep, ops)
    print(f"wrote {out / 'universe.tsv'}")
    return 1 if rep.fails else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
