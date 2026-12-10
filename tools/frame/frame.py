"""Frame offsets of every stack operand of the universe, independent of Ghidra's stack references.

    python tools/frame/frame.py [--out DIR]

Enumerates the universe afresh (tools/universe/, into DIR/universe/), runs FrameFacts.java in the
live Ghidra (FD2.LE open, Ghidra MCP on 127.0.0.1:8089) into the emptied output directory
(default workspace/frame/), compares the independent ESP tracking with Ghidra operand by operand,
writes frame.tsv (the evidence per stack operand) and report.txt. Exit 1 when any check fails.
Rules and the meaning of each check are in tools/frame/_index.md.

Checks (instruction facts only, no classification):
  1. the universe passes its own checks, and FrameFacts saw exactly its stack operands;
  2. no walk has an issue (ESP conflict at a merge, unknown purge, unresolved indirect jump,
     ESP unknown at a RET, no instruction) and every stack operand is reached by its host's walk;
  3. every RET reached by a walk has ESP 0, except in a fragment: a function no call and no
     fixup targets, whose own walk reaches RETs with one ESP r != 0, entered by other walks only with ESP -r;
     a target inside a function body entered by walks with different ESP reaches no RET;
  4. every stack operand where the independent offset and Ghidra's stored stack reference differ
     or one is missing has a cause, and the cause is checked against the facts (CAUSES below);
  5. where both CallDepthChangeInfo and the independent ESP are known they are equal.
"""
from __future__ import annotations

import argparse
import collections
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

SCRIPT = REPO / "tools" / "frame" / "FrameFacts.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "frame"
GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"
FACT_FILES = ("walk", "ghidra", "purges", "calls", "exits", "funcs", "overrides", "fixup_purge", "tables")

# cause of a row where the two sides differ, in the order they are tried
CAUSES = {
    "indexed-guess": "indexed operand: Ghidra's offset is the independent one plus a whole multiple "
                     "of the scale (Ghidra folded a guessed index into the reference)",
    "lea": "address-only operand (LEA): Ghidra keeps no stack reference on it, also after the rerun",
    "indexed": "operand with an index register unknown at this point: no stack reference, also "
               "after the rerun",
    "after-indirect-call": "after an indirect call: CallDepthChangeInfo's depth is unknown here and "
                           "the rerun creates no stack reference",
    "stale": "stored stack reference missing: Ghidra's stack analysis rerun on the current state "
             "creates exactly the independent offset",
    "ebp-not-stack": "EBP-based operand where EBP holds no stack address (EBP was reloaded after "
                     "MOV EBP,ESP): neither side has an offset",
}


# ---------------------------------------------------------------------------------------------
# Ghidra

def post_script(args: str, program: str = PROGRAM, timeout: int = 1800) -> dict:
    """Raw JSON response of running FrameFacts.java with args on program (the program goes in the
    query string: the server ignores a "program" key in the JSON body)."""
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("frame"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def collect_fresh(out_dir: Path) -> list[str]:
    """Empties out_dir, enumerates the universe into out_dir/universe, runs FrameFacts.java into
    out_dir and returns the universe check failures. out_dir must be inside workspace/."""
    out_dir = out_dir.resolve()
    if not out_dir.is_relative_to(WORKSPACE):
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out_dir}")
    shutil.rmtree(out_dir, ignore_errors=True)
    udir = out_dir / "universe"
    universe.enumerate_fresh(udir)
    urep = universe.check(universe.read_tsv(udir / "raw.tsv"), universe.read_tsv(udir / "operands.tsv"))
    resp = post_script(f"{out_dir.as_posix()} {(udir / 'raw.tsv').as_posix()}")
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == PROGRAM):
        raise RuntimeError(f"script did not run on {PROGRAM}: {console[:400]}")
    if not resp.get("success") or not re.search(r"^funcs=\d+ walk_rows=\d+", console, re.M):
        raise RuntimeError(f"fact script did not complete: {console[-1500:]}")
    for name in FACT_FILES:
        if not (out_dir / f"{name}.tsv").is_file():
            raise RuntimeError(f"fact script wrote no {name}.tsv: {console[-1500:]}")
    return urep.fails


read_tsv = universe.read_tsv


def is_game(name: str) -> bool:
    """A game function: name starts with "fd2_", or "main" (the same set as tools/universe/)."""
    return name.startswith("fd2_") or name == "main"


def mid_targets(exits: list[dict]) -> dict[str, list[dict]]:
    """Exit edges landing inside a function body (not at its entry), grouped by target."""
    mid = collections.defaultdict(list)
    for r in exits:
        if r["to_is_entry"] == "0":
            mid[r["to"]].append(r)
    return mid


def read_facts(d: Path) -> dict[str, list[dict]]:
    f = {name: read_tsv(d / f"{name}.tsv") for name in FACT_FILES}
    f["raw"] = read_tsv(d / "universe" / "raw.tsv")
    return f


# ---------------------------------------------------------------------------------------------
# comparison

@dataclass
class Report:
    rows: list[list[str]] = field(default_factory=list)   # frame.tsv rows
    fails: list[str] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)
    # fragment -> its own RET ESP, and function -> {(walker, ESP)} of the walks entering its entry
    fragments: dict[str, int] = field(default_factory=dict)
    entered: dict[str, set] = field(default_factory=dict)

    def out(self, s: str = "") -> None:
        self.lines.append(s)


FRAME_COLS = ("host", "instr", "opidx", "rw", "frame", "note", "ghidra", "rerun", "cd_depth", "esp",
              "status", "cause", "other_walks", "text")


def stack_operands(raw: list[dict]) -> set[tuple[str, str]]:
    """(instr, opidx) of every stack operand of the universe: SLOAD / SSTORE and stack DISP rows."""
    return {(r["instr"], r["ord"]) for r in raw
            if r["kind"] in ("SLOAD", "SSTORE") or (r["kind"] == "DISP" and r["is_stack"] == "1")}


def scale_of(text: str) -> int:
    m = re.search(r"\*0x([0-9a-f]+)", text)
    return int(m.group(1), 16) if m else 1


def ebp_based(text: str) -> bool:
    m = re.search(r"\[([^\]]*)\]", text)
    return bool(m) and "EBP" in m.group(1) and "ESP" not in m.group(1)


def entrant_esp(exit_row: dict, fragments: dict[str, int]) -> int | str:
    """ESP of an exit edge as the real entrants see it: a fragment's own walk starts at ESP 0, but
    every entrant enters it at minus its RET ESP."""
    e = exit_row["esp"]
    return "?" if e == "?" else int(e) - fragments.get(exit_row["walker"], 0)


def status_of(frame: str, ghidra: str) -> str:
    if "," in ghidra:
        return "ghidra-multiple"
    if frame == "?":
        return "indep-unknown" if ghidra else "both-missing"
    if ghidra == "":
        return "ghidra-none"
    return "match" if int(ghidra) == int(frame) else "mismatch"


def cause_of(st: str, g: dict, w: dict) -> str:
    """The cause of a non-match row whose facts hold, "" when none does."""
    note = w["note"].split(",") if w["note"] else []
    frame, rerun = w["offset"], g["rerun"]
    if st == "mismatch":
        d = int(g["stkref"]) - int(frame)
        if "idx" in note and d % scale_of(g["text"]) == 0 and rerun == g["stkref"]:
            return "indexed-guess"
    elif st == "ghidra-none" and rerun == "":
        if g["rw"] == "LEA":
            return "lea"
        if "idx" in note:
            return "indexed"
        if "ind" in note and g["cd_depth"] == "?":
            return "after-indirect-call"
    elif st == "ghidra-none" and rerun == frame and g["rw"] != "LEA" and not note:
        return "stale"
    elif st == "both-missing" and rerun == "" and ebp_based(g["text"]) and w["ebp"] == "?" \
            and w["esp"] != "?":
        return "ebp-not-stack"
    return ""


def check(f: dict[str, list[dict]], universe_fails: list[str] | None = None) -> Report:
    rep = Report()
    fails = rep.fails
    for x in universe_fails or []:
        fails.append(f"1. universe: {x}")

    # 1. the same stack operands on both sides
    want = stack_operands(f["raw"])
    got = {(r["instr"], r["opidx"]) for r in f["ghidra"]}
    for k in sorted(want - got):
        fails.append(f"1. stack operand {k} missing from ghidra.tsv")
    for k in sorted(got - want):
        fails.append(f"1. ghidra.tsv lists {k}, not a stack operand of the universe")

    # 2. walks
    funcs = {r["func"]: r for r in f["funcs"]}
    for r in f["funcs"]:
        if r["issues"]:
            fails.append(f"2. walk of {r['func']}: {r['issues']}")
    walks = collections.defaultdict(list)
    for r in f["walk"]:
        walks[(r["instr"], r["opidx"])].append(r)

    # 3. RET ESP and fragments
    # a call can reach a function directly (calls.tsv) or through a fixed-up code address
    called = {r["target"] for r in f["calls"] if r["target"] != "-"} | {r["target"] for r in f["fixup_purge"]}
    entered = collections.defaultdict(set)              # host -> {(walker, esp)}
    for r in f["exits"]:
        if r["to_is_entry"] == "1":
            entered[r["to_host"]].add((r["walker"], r["esp"]))
    fragments = {}
    for fn, r in funcs.items():
        vals = {x.split("=")[1] for x in r["rets"].split(",") if x}
        if vals <= {"0"}:
            continue
        ret = next(iter(vals)) if len(vals) == 1 else None
        ok = (ret is not None and ret != "?" and r["entry"] not in called and entered[fn]
              and all(e == str(-int(ret)) for _, e in entered[fn]))
        if ok:
            fragments[fn] = int(ret)
        else:
            fails.append(f"3. {fn}: RET ESP {sorted(vals)} but it is not a consistent fragment "
                         f"(called={r['entry'] in called}, entered by {sorted(entered[fn])})")

    # 3. a mid-body target entered with different ESP (seen from the real entrants: a fragment's
    # walk is shifted by its own RET ESP) must reach no RET
    mid = mid_targets(f["exits"])
    for t, v in sorted(mid.items()):
        esps = {entrant_esp(r, fragments) for r in v}
        if len(esps) > 1 and any(r["to_purge"] != "no RET" for r in v):
            fails.append(f"3. {t} in {v[0]['to_host']} is entered with ESP {sorted(esps, key=str)} "
                         f"and reaches a RET ({v[0]['to_purge']})")

    # 4. / 5. operand by operand
    for g in f["ghidra"]:
        k = (g["instr"], g["opidx"])
        if k not in want:
            continue  # already reported by check 1
        own = [w for w in walks.get(k, []) if w["walker"] == g["host"]]
        other = sorted({f"{w['walker']}={w['offset']}" for w in walks.get(k, []) if w["walker"] != g["host"]})
        if len(own) != 1:
            fails.append(f"2. stack operand {k} reached {len(own)} times by its host's walk")
            continue
        w = own[0]
        st = status_of(w["offset"], g["stkref"])
        cause = "" if st == "match" else cause_of(st, g, w)
        if st != "match" and not cause:
            fails.append(f"4. {g['host']} {g['instr']} op{g['opidx']} {st} without a cause: frame "
                         f"{w['offset']} ({w['note']}) ghidra {g['stkref'] or '-'} rerun "
                         f"{g['rerun'] or '-'} cd {g['cd_depth']}: {g['text']}")
        if g["cd_depth"] != "?" and w["esp"] != "?" and int(g["cd_depth"]) != int(w["esp"]):
            fails.append(f"5. {g['host']} {g['instr']} CallDepthChangeInfo depth {g['cd_depth']} but "
                         f"independent ESP {w['esp']}: {g['text']}")
        rep.rows.append([g["host"], g["instr"], g["opidx"], g["rw"], w["offset"], w["note"], g["stkref"],
                         g["rerun"], g["cd_depth"], w["esp"], st, cause, ",".join(other), g["text"]])
    rep.rows.sort(key=lambda r: (r[1], int(r[2])))
    rep.fragments, rep.entered = fragments, dict(entered)
    report_facts(rep, f, fragments, entered)
    rep.out()
    if rep.fails:
        rep.out(f"FAILED: {len(rep.fails)}")
        for x in rep.fails:
            rep.out("  " + x)
    else:
        rep.out("all checks passed")
    return rep


# ---------------------------------------------------------------------------------------------
# report

def report_facts(rep: Report, f: dict[str, list[dict]], fragments: dict[str, int],
                 entered: dict[str, set]) -> None:
    out = rep.out
    rows = rep.rows
    out(f"stack operands {len(rows)} in {len({r[0] for r in rows})} functions; "
        f"game functions walked {len(f['funcs'])}")
    st = collections.Counter(r[10] for r in rows)
    out("independent offset vs Ghidra's stored stack reference:")
    for k, v in st.most_common():
        out(f"  {v:6d}  {k}")
    out("causes of the non-match rows:")
    cs = collections.Counter((r[10], r[11]) for r in rows if r[10] != "match")
    for (s, c), v in sorted(cs.items(), key=lambda kv: -kv[1]):
        out(f"  {v:6d}  {s:14s} {c or 'NO CAUSE'}: {CAUSES.get(c, '')}")
    notes = collections.Counter(r[5] for r in rows if r[5])
    out("independent offsets with a note (idx = index register taken as 0, ind = after an indirect "
        "call): " + ", ".join(f"{k} {v}" for k, v in sorted(notes.items())))
    cd = collections.Counter("unknown" if r[8] == "?" else ("equal" if r[9] != "?" and int(r[8]) == int(r[9])
                                                            else "different") for r in rows)
    out("CallDepthChangeInfo depth vs independent ESP: " + ", ".join(f"{k} {v}" for k, v in sorted(cd.items())))
    nonstack = [r for r in f["ghidra"] if r["refs"]]
    out(f"stack operands carrying a non-stack reference: {len(nonstack)}")
    for r in nonstack:
        out(f"  {r['host']} {r['instr']} op{r['opidx']} {r['refs']}: {r['text']}")

    out()
    out("== callees with a nonzero purge (RET n) ==")
    sites = collections.defaultdict(set)
    callers = collections.defaultdict(set)
    for r in f["calls"]:
        if r["purge"] not in ("0", "no RET"):
            sites[(r["callee"], r["purge"])].add(r["instr"])
            callers[(r["callee"], r["purge"])].add(r["walker"])
    for k in sorted(sites):
        out(f"  {k[0]} RET {k[1]}: {len(sites[k])} call instructions, reached by the walks of "
            f"{len(callers[k])} functions (a walk also reaches calls outside its own body)")
    stored = {r["func"]: (r["stored"], r["rerun"]) for r in f["purges"]}
    unk = sorted(fn for fn, (s, _) in stored.items() if s == "?" and is_game(fn))
    out(f"game functions whose stored Ghidra purge is unknown: {len(unk)} {unk}")
    out(f"functions whose purge changes in the rerun: "
        f"{sorted(fn for fn, (s, r) in stored.items() if s != r)}")

    out()
    out("== indirect calls (purge from the fixed-up code addresses of the call's table) ==")
    for r in f["tables"]:
        out(f"  {r['instr']} {r['host']} table {r['table']} candidates {r['first']}..{r['last']} "
            f"({r['targets']}: {r['purges']}) -> purge {r['purge']}: {r['text']}")
    ints = sorted({(r["host"], r["instr"], r["text"]) for r in f["calls"] if r["kind"] == "interrupt"})
    for h, i, t in ints:
        out(f"  software interrupt (pushes no return address, purge 0): {h} {i} {t}")
    fp = collections.Counter((r["purge"] if not r["purge"].startswith("no instruction") else "no instruction",
                              "game" if is_game(r["tfunc"]) else "other")
                             for r in f["fixup_purge"])
    out("all fixup targets that are instructions, by purge and owner: "
        + ", ".join(f"{k} {v}" for k, v in sorted(fp.items())))

    out()
    out("== cases (functions by walker; operands by host) ==")
    case(rep, "EBP frame (MOV EBP,ESP)", {r["func"] for r in f["funcs"] if r["ebp_frame"] == "1"})
    case(rep, "no SUB ESP,imm", {r["func"] for r in f["funcs"] if r["sub_esp"] == "0"})
    for (callee, p), v in callers.items():
        case(rep, f"calls {callee} (RET {p})", v)

    out()
    out("== fragments entered with a live frame (offsets in frame.tsv are from the fragment's own "
        "entry; other_walks gives each entrant's view) ==")
    for fn, ret in sorted(fragments.items()):
        out(f"  {fn}: own RET ESP {ret}; entered by " + ", ".join(f"{w} at {e}" for w, e in sorted(entered[fn])))
    out()
    exits = f["exits"]
    out(f"== edges leaving a walker's body: {len(exits)} (into a function entry "
        f"{sum(r['to_is_entry'] == '1' for r in exits)}, into a function body "
        f"{sum(r['to_is_entry'] == '0' for r in exits)}) ==")
    mid = mid_targets(exits)
    same = sum(len({r["esp"] for r in v}) == 1 for v in mid.values())
    norm = sum(len({entrant_esp(r, fragments) for r in v}) == 1 for v in mid.values())
    out(f"  mid-body targets {len(mid)}, entered with one ESP by every walker: {same}, after "
        f"shifting fragment walks to their entrants' view: {norm}")
    norets = {r["func"] for r in f["funcs"] if not r["rets"]}
    out("  mid-body targets entered by several walks (shared tails and epilogues):")
    for t, v in sorted(mid.items()):
        walkers = {r["walker"] for r in v}
        if len(walkers) > 1:
            out(f"    {t} in {v[0]['to_host']}: {len(v)} edges from {len(walkers)} functions, entrants' ESP "
                f"{sorted({entrant_esp(r, fragments) for r in v}, key=str)}")
    for t, v in sorted(mid.items()):
        if len({r["esp"] for r in v}) > 1:
            out(f"  {t} in {v[0]['to_host']} (purge: {v[0]['to_purge']}) entered with different ESP: "
                + ", ".join(sorted({f"{r['walker']} at {r['esp']}"
                                    + (f" (entrants' view {entrant_esp(r, fragments)})"
                                       if r["walker"] in fragments else "") for r in v})))
    for r in exits:
        out(f"  {r['walker']} {r['from']} -> {r['to']} ({r['to_host']}"
            f"{' entry' if r['to_is_entry'] == '1' else ''}) ESP {r['esp']}: {r['text']}")
    if norets:
        out(f"  walks reaching no RET: {sorted(norets)}")

    out()
    out(f"== flow overrides in game functions: {len(f['overrides'])} (the walk ignores them) ==")
    for r in f["overrides"]:
        out(f"  {r['func']} {r['instr']} {r['override']} (own flow {r['raw_flow']}): {r['text']}")



def case(rep: Report, name: str, fset: set[str]) -> None:
    c = collections.Counter(r[10] for r in rep.rows if r[0] in fset)
    hosts = {r[0] for r in rep.rows if r[0] in fset}
    rep.out(f"  {name}: {len(fset)} functions ({len(hosts)} with stack operands), {sum(c.values())} "
            f"stack operands {dict(sorted(c.items()))}")


def write_frame(rows: list[list[str]], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fo:
        fo.write("\t".join(FRAME_COLS) + "\n")
        for r in rows:
            fo.write("\t".join(r) + "\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK, help="output directory (emptied first)")
    a = ap.parse_args(argv)
    out = a.out.resolve()
    ufails = collect_fresh(out)
    rep = check(read_facts(out), ufails)
    write_frame(rep.rows, out / "frame.tsv")
    text = "\n".join(rep.lines) + "\n"
    (out / "report.txt").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    print(f"wrote {out / 'frame.tsv'} and {out / 'report.txt'}")
    return 1 if rep.fails else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
