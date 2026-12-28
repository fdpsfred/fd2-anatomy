#!/usr/bin/env python3
"""golden_cov.py -- which game functions each golden scenario enters, and which golden scenarios
to run for a change.

A golden list, tests/play/functions/<scenario>.txt, names the game functions (fd2_*, main, from
a src/ module of the replay build) that the coverage replay build (build_replay.py --cov: -ep and
the __PRO of tools/fd2_diff/make_pro_obj.py) entered while running the scenario. Function level
only: golden only picks the scenarios to run; whether changed blocks ran is the whole-game
differential's question (tools/wgd/), and it covers every function golden enters.

COV.BIN (tests/play/replay.c dump_cov) is the runtime address of REF and then the __PRO bitmap:
bit i is set when a function was entered whose return address from __PRO, entry + PRO_RET, lies
in [4i, 4i + 3]. The link map FD2RP.MAP gives every code symbol's address; REF's runtime address
gives the load offset. Every set bit must map to exactly one function entry.

A list records the scenario's digest (its script, jump_chapter and starting save's bytes; not its
description). A list whose digest is not the scenario's now, or a golden scenario with no list,
is unknown: `select` then always runs that scenario.

Writing: run_all.py --cov writes the list of every scenario that passed (golden and oracle) to
this checkout's results directory, workspace/fd2_play/golden_results/; `merge` (the merge queue
after it ran golden, and the milestone after a whole --cov run) writes a results directory into
the committed lists, touching no other scenario, then consumes the results. A worktree commits
no list. The lists are keyed by function name: a rename (same code, so no golden run rewrites
the list) is carried into them by `rename`, and `select --changes` also looks a target up by the
old name of a renamed pair of that result.

Usage:
  python tools/fd2_play/golden_cov.py map RUN_DIR [RUN_DIR ...]
  python tools/fd2_play/golden_cov.py select [FUNCTION ...] [--file NAMES.txt]
                                             [--changes COMPARE.json] [--json OUT.json]
  python tools/fd2_play/golden_cov.py merge [RESULTS_DIR]
  python tools/fd2_play/golden_cov.py rename OLD NEW
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "code_compare"))
sys.path.insert(0, str(REPO / "tools" / "fd2_diff"))
import code_compare as CC  # noqa: E402  (LE image and map reader)
import make_pro_obj  # noqa: E402  (the __PRO bitmap size)

SRC = REPO / "src"
PLAY = REPO / "tests" / "play"
SCEN_DIR = PLAY / "scenarios"
GOLDEN_DIR = PLAY / "golden"
LISTS = PLAY / "functions"
RESULTS = REPO / "workspace" / "fd2_play" / "golden_results"
REPLAY_OUT = REPO / "workspace" / "fd2_play" / "exe" / "out"
RUN_BASE = REPO / "workspace" / "fd2_play" / "run"      # run_play.py's run directories
SUFFIX = ".txt"

REF = "fd2_advance_rng_state"   # tests/play/replay.c dump_cov: its runtime address leads COV.BIN
PRO_RET = 8                     # make_pro_obj: return address = entry + 8 (push ebp; mov ebp,esp;
                                # call __PRO)
GRAIN = 4                       # make_pro_obj: bit index = return address >> 2
COV_MARK = "fd2cov_bitmap"      # make_pro_obj's bitmap symbol: only the coverage build has it


class GoldenError(Exception):
    pass


# --- scenarios ---------------------------------------------------------------------------------

def blessed_scenarios() -> list[str]:
    """Scenarios with a golden (tests/play/golden/<name>/), sorted."""
    return [p.stem for p in sorted(SCEN_DIR.glob("*.json")) if (GOLDEN_DIR / p.stem).is_dir()]


def scenario_digest(name: str) -> str:
    """sha256 of what the run depends on: the script, jump_chapter and the starting save's bytes."""
    s = json.loads((SCEN_DIR / (name + ".json")).read_text(encoding="utf-8"))
    sav = s.get("sav")
    if sav:
        p = Path(sav) if Path(sav).is_absolute() else REPO / sav
        sav = hashlib.sha256(p.read_bytes()).hexdigest()
    key = {"script": s["script"], "jump_chapter": s.get("jump_chapter"), "sav": sav}
    return hashlib.sha256(json.dumps(key, sort_keys=True).encode("utf-8")).hexdigest()


# --- COV.BIN -> functions -----------------------------------------------------------------------

def replay_build(out: Path = REPLAY_OUT) -> CC.Build:
    """The coverage replay build in `out` (FD2RP.EXE, FD2RP.MAP); refused when it is not one."""
    B = CC.Build(out / "FD2RP.EXE", out / "FD2RP.MAP", "replay coverage build")
    if COV_MARK not in B.addr or REF not in B.functions:
        raise GoldenError("%s is no coverage replay build (no %s or %s in its map)"
                          % (out, COV_MARK, REF))
    return B


def game_functions(B: CC.Build) -> set:
    """The build's game functions: fd2_* and main whose module is a src/ file (the harness of
    tests/play is not game code)."""
    return {n for n in B.functions
            if CC.AA.is_game_function(n)
            and B.module_of.get(n) and (SRC / B.module_of[n]).is_file()}


def entered(B: CC.Build, cov: bytes) -> set:
    """Every function (any module) the COV.BIN bytes `cov` say was entered."""
    want = 4 + make_pro_obj.BITMAP_BYTES
    if len(cov) != want:
        raise GoldenError("COV.BIN is %d bytes, not %d" % (len(cov), want))
    delta = int.from_bytes(cov[:4], "little") - B.functions[REF][0]
    at = {}
    for n, (a, _) in B.functions.items():
        at.setdefault(a, []).append(n)
    out = set()
    for i, byte in enumerate(cov[4:]):
        for k in range(8):
            if not byte >> k & 1:
                continue
            lo = (i * 8 + k) * GRAIN - PRO_RET - delta
            hits = sorted(a for a in range(lo, lo + GRAIN) if a in at)
            if len(hits) != 1:
                raise GoldenError("bitmap bit %d maps to %s function entries"
                                  % (i * 8 + k, len(hits) or "no"))
            out.update(at[hits[0]])
    return out


def entered_game_functions(B: CC.Build, run_dir: Path) -> list[str]:
    p = Path(run_dir) / "COV.BIN"
    if not p.is_file():
        raise GoldenError("%s has no COV.BIN (not a coverage build run?)" % run_dir)
    return sorted(entered(B, p.read_bytes()) & game_functions(B))


# --- lists --------------------------------------------------------------------------------------

@dataclass(frozen=True)
class GoldenList:
    digest: str
    functions: frozenset


def write_list(name: str, functions, directory: Path, digest: str | None = None) -> Path:
    """The list of scenario `name`, recording `digest` (default: the scenario's digest now)."""
    directory.mkdir(parents=True, exist_ok=True)
    p = directory / (name + SUFFIX)
    head = ["# %s: game functions the coverage replay build entered "
            "(tools/fd2_play/run_all.py --cov)" % name,
            "# scenario %s" % (digest or scenario_digest(name))]
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(head + sorted(functions)) + "\n")
    tmp.replace(p)
    return p


def read_list(p: Path) -> GoldenList:
    """One list; anything not in write_list's format is refused."""
    digest, funcs = None, []
    for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("# scenario "):
            parts = line.split()
            if len(parts) != 3 or len(parts[2]) != 64 or digest is not None:
                raise GoldenError("%s:%d: bad scenario line %r" % (p, n, line))
            digest = parts[2]
        elif line and not line.startswith("#"):
            if len(line.split()) != 1 or line in funcs:
                raise GoldenError("%s:%d: bad line %r" % (p, n, line))
            funcs.append(line)
    if digest is None or not funcs:
        raise GoldenError("%s has no '# scenario' line or no function" % p)
    return GoldenList(digest, frozenset(funcs))


def read_lists(directory: Path = LISTS) -> dict:
    """scenario -> GoldenList; a list of a scenario that has no golden is refused."""
    blessed = set(blessed_scenarios())
    out = {}
    for p in sorted(directory.glob("*" + SUFFIX)):
        if p.stem not in blessed:
            raise GoldenError("%s: scenario %s has no golden (delete the list)" % (p, p.stem))
        out[p.stem] = read_list(p)
    return out


def write_result(name: str, functions, directory: Path | None = None) -> Path:
    """The scenario's list as this checkout's result (RESULTS, read at call time), replacing its
    earlier result."""
    return write_list(name, functions, directory or RESULTS)


def merge_results(results: Path, lists: Path) -> list[str]:
    """Write a results directory into the lists (the merge queue's step): each result replaces
    its scenario's list; no other scenario is touched. Every result is checked first (a golden
    scenario, a list that reads, of the scenario as it is now); nothing is written or consumed
    when one fails. The merged results are then deleted. -> the scenarios written."""
    if not results.is_dir():
        return []
    blessed = set(blessed_scenarios())
    found = {}
    for p in sorted(results.iterdir()):
        if p.suffix != SUFFIX or not p.is_file():
            raise GoldenError("%s is no golden list" % p)
        if p.stem not in blessed:
            raise GoldenError("%s: scenario %s has no golden" % (p, p.stem))
        lst = read_list(p)
        if lst.digest != scenario_digest(p.stem):
            raise GoldenError("%s: made from another version of scenario %s" % (p, p.stem))
        found[p.stem] = p
    lists.mkdir(parents=True, exist_ok=True)
    for name, p in found.items():
        tmp = lists / (name + SUFFIX + ".tmp")
        tmp.write_bytes(p.read_bytes())
        tmp.replace(lists / (name + SUFFIX))
    for p in found.values():
        p.unlink()
    return sorted(found)


# --- selection ----------------------------------------------------------------------------------

@dataclass(frozen=True)
class Selection:
    entering: dict      # target -> sorted scenarios whose list has it (targets entered by one)
    not_entered: list   # targets no known list has: no golden run needed for them
    unknown: list       # golden scenarios with no list or a list of another scenario version
    run: list           # scenarios to run: every one entering a target, and every unknown one


def select(targets, lists: dict | None = None, renames: dict | None = None) -> Selection:
    """Every golden scenario that enters a target, by the lists (all of them, not a cover: each
    scenario checks its own screens); a target renamed by the change ({new: old}) is looked up
    by both names. Unknown scenarios run whenever there is a target."""
    lists = read_lists() if lists is None else lists
    renames = renames or {}
    targets = sorted(set(targets))
    known, unknown = {}, []
    for s in blessed_scenarios():
        lst = lists.get(s)
        if lst is None or lst.digest != scenario_digest(s):
            unknown.append(s)
        else:
            known[s] = lst.functions
    entering = {t: sorted(s for s, f in known.items() if t in f or renames.get(t) in f)
                for t in targets}
    not_entered = [t for t in targets if not entering[t]]
    entering = {t: v for t, v in entering.items() if v}
    run = sorted(set().union(*entering.values()) | (set(unknown) if targets else set()))
    return Selection(entering, not_entered, unknown, run)


def read_compare(compare_path) -> dict:
    res = json.loads(Path(compare_path).read_text(encoding="utf-8"))
    if not isinstance(res, dict) or "functions" not in res:
        raise GoldenError("%s is not a code_compare result" % compare_path)
    return res


def change_targets(res: dict) -> list[str]:
    """The game functions a code_compare result (compare.json contents) marks affected."""
    return sorted(n for n in CC.affected_functions(res) if CC.AA.is_game_function(n))


def change_renames(res: dict) -> dict:
    """{new name: old name} of the functions a code_compare result pairs as renamed."""
    return {new: old for old, new in res["functions"]["renamed"]}


def targets_from_args(functions, file: str | None, changes: str | None):
    """(targets, renames): the named functions, those of a names file and the affected game
    functions of a compare result; renames are that result's renamed pairs (else {})."""
    out = list(functions)
    if file:
        out += [ln.strip() for ln in Path(file).read_text(encoding="utf-8").splitlines()
                if ln.strip() and not ln.startswith("#")]
    renames = {}
    if changes:
        res = read_compare(changes)
        out += change_targets(res)
        renames = change_renames(res)
    return sorted(set(out)), renames


def rename_in_lists(old: str, new: str, lists: Path = LISTS) -> list[str]:
    """Rename a function in every list that has it (the rename transcription's step: the lists
    are keyed by name, and a rename with the same code makes no golden run that would rewrite
    them). -> the scenarios whose list changed. A list that already has `new` is refused."""
    done = []
    for name, lst in read_lists(lists).items():
        if old not in lst.functions:
            continue
        if new in lst.functions:
            raise GoldenError("%s: list of %s has both %s and %s" % (lists, name, old, new))
        write_list(name, (lst.functions - {old}) | {new}, lists, lst.digest)
        done.append(name)
    return done


def report_lines(sel: Selection) -> list[str]:
    L = []
    for t, v in sel.entering.items():
        L.append("%-56s %s" % (t, " ".join(v)))
    for t in sel.not_entered:
        L.append("%-56s (no golden scenario enters it: no run needed)" % t)
    for s in sel.unknown:
        L.append("unknown scenario (no list or out of date, always run): %s" % s)
    L.append("scenarios to run: %s" % (" ".join(sel.run) if sel.run else "(none)"))
    return L


# --- CLI ----------------------------------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("map", help="entered game functions of coverage replay runs")
    m.add_argument("runs", nargs="+")
    s = sub.add_parser("select", help="golden scenarios to run for functions or a change")
    s.add_argument("functions", nargs="*")
    s.add_argument("--file")
    s.add_argument("--changes", help="a code_compare compare.json")
    s.add_argument("--json", help="also write the selection here")
    g = sub.add_parser("merge", help="write a results directory into tests/play/functions/")
    g.add_argument("results", nargs="?", default=str(RESULTS))
    r = sub.add_parser("rename", help="rename a function in tests/play/functions/")
    r.add_argument("old")
    r.add_argument("new")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "map":
            B = replay_build()
            for r in a.runs:
                fns = entered_game_functions(B, Path(r))
                print("%s: %d game functions entered" % (r, len(fns)))
                for f in fns:
                    print("  " + f)
            return 0
        if a.cmd == "select":
            targets, renames = targets_from_args(a.functions, a.file, a.changes)
            sel = select(targets, renames=renames)
            print("\n".join(report_lines(sel)))
            if a.json:
                Path(a.json).write_text(json.dumps(sel.__dict__, indent=1) + "\n",
                                        encoding="utf-8")
            return 0
        if a.cmd == "rename":
            done = rename_in_lists(a.old, a.new)
            print("renamed %s -> %s in %d golden lists: %s"
                  % (a.old, a.new, len(done), " ".join(done) or "(none)"))
            return 0
        done = merge_results(Path(a.results), LISTS)
        print("merged %d golden lists: %s" % (len(done), " ".join(done) or "(none)"))
        return 0
    except (GoldenError, CC.CompareError, OSError, ValueError) as e:
        print("golden_cov: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
