#!/usr/bin/env python3
"""cases.py -- the whole-game differential case set: run cases, keep their block lists, and pick
the shortest set of cases that enters every function of a change.

A case is a save and a key schedule (tests/wgd/cases.tsv); the save is a real save or one derived
from it at run time (deadsave.py). `run` builds the production rebuild from the current src/
(tools/fd2_build/build_fd2.py --map), runs every case on it and compares it with the original
(wgd.py). The original's side is its saved result (origcache.py), run and saved when the cache
has none or it is out of date; --both runs the original too, for diagnosis (its snapshots) and
for checking the cache.

With --cov the rebuild's side is the block-coverage build of the current src/ (blockcov.py)
instead: each run is compared with the original and its hit bitmap read (blocks.json), and the
case's result is written to this checkout's results directory, workspace/wgd/block_results/: a
block list <case>.txt (per game function whose entry block ran, its code_compare fingerprint in
this build and the places in its block walk of the blocks that ran; and the case's length, the
BIOS ticks the original took to read every key) for a case whose original run read every key and
whose coverage run read them all too and agrees with it at every checkpoint; a run that does
not qualify leaves no result (the committed list stays: which functions a case enters does not
change). A case's later result replaces its earlier one. --changes COMPARE.json (a
code_compare result whose newer build is the current src/) then reports, per changed function,
whether this run's cases ran its changed blocks (blockcov.changed_report), to
workspace/wgd/changed_blocks.json.

The committed block lists, tests/wgd/blocks/<case>.txt, take results only through `merge-lists` (the
merge queue and the milestones): it writes the block lists of a results directory into this checkout's lists,
touching no other case, then consumes the results. A
worktree hands its results directory over and commits no result to the lists. `rename` renames a
function in them.

`select` reads the committed block lists and picks the set of cases that together enter every
given function at the least total length (an exact weighted set cover, scipy.optimize.milp).
Whether a case enters a function does not depend on the fingerprints: every rewrite must behave
as the original, so the functions a case enters do not change. Functions no case enters are
listed apart: whole-game differential does not reach them. --changes COMPARE.json adds the game
functions the code_compare result marks affected; --run then runs the chosen cases with --cov,
and with --changes reports the changed blocks (also when no case was chosen). --fixed FUNCTION...
(the functions a behavior fix corrects) adds those functions to the targets and, for each of them,
the FIXED_CASES shortest cases that enter it; every case entering it runs at the next milestone. The block details
of a function are usable only while its fingerprint is that of the current build
(block_details).

Usage:
  python tools/wgd/cases.py list
  python tools/wgd/cases.py run [CASE ...] [--all] [--cov [--changes COMPARE.json]] [--jobs 4]
                                [--both]
  python tools/wgd/cases.py select [FUNCTION ...] [--file NAMES.txt] [--changes COMPARE.json]
                                   [--fixed FUNCTION ...] [--run] [--jobs 4] [--both]
  python tools/wgd/cases.py merge-lists [RESULTS_DIR]
  python tools/wgd/cases.py rename OLD NEW
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import json
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "tools" / "fd2_build"))
import blockcov  # noqa: E402
import build_fd2  # noqa: E402
import deadsave  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import origcache  # noqa: E402
import wgd  # noqa: E402

REPO = HERE.parents[1]
TABLE = REPO / "tests" / "wgd" / "cases.tsv"
BLOCKS = REPO / "tests" / "wgd" / "blocks"
RESULTS = "block_results"       # under wgd.WORK: this checkout's results of --cov runs
CHANGED = "changed_blocks.json"
LIST_SUFFIX = ".txt"


@dataclass(frozen=True)
class Case:
    name: str
    sav: Path                       # the real save (the source of a derived one)
    sched: Path
    dead: deadsave.Dead | None = None   # a derived save made at run time (deadsave.py)

    def save_cell(self) -> str:
        return self.dead.cell() if self.dead else self.sav.relative_to(REPO).as_posix()

    def save_for_run(self, work: Path | None = None) -> Path:
        """The FD2.SAV the case runs on: the real save, or the derived save written now to
        <work>/<case>/derived.sav (never kept in the repo)."""
        if self.dead is None:
            return self.sav
        return deadsave.write(self.dead, (work or wgd.WORK) / self.name / "derived.sav")


def read_cases(path: Path = TABLE) -> dict:
    """name -> Case, in table order (columns case, save, schedule; paths relative to the repo; a
    save cell PATH#dead=SLOT:M,... names a derived save, deadsave.py)."""
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.reader((ln for ln in f if not ln.startswith("#")), delimiter="\t"):
            if not row:
                continue
            if len(row) != 3 or row[0] in out:
                raise ValueError("%s: bad or repeated row %r" % (path, row))
            dead = deadsave.parse(row[1])
            out[row[0]] = Case(row[0], dead.path if dead else REPO / row[1], REPO / row[2], dead)
    return out


# --- block lists -----------------------------------------------------------------------------

@dataclass(frozen=True)
class BlockList:
    ticks: int                  # the case's length (the original's BIOS ticks to read every key)
    keys: int
    schedule: str               # digest of the schedule's key stream (wgd.digest)
    functions: dict             # entered game function -> (fingerprint, frozenset of ordinals)

    def entered(self) -> frozenset:
        return frozenset(self.functions)


def ordinal_text(ordinals) -> str:
    """Sorted ordinals as runs: 0-3,5,8-9."""
    out, xs = [], sorted(set(ordinals))
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
            j += 1
        out.append(str(xs[i]) if i == j else "%d-%d" % (xs[i], xs[j]))
        i = j + 1
    return ",".join(out)


def parse_ordinals(text: str) -> frozenset:
    """The ordinals of ordinal_text's writing; any other writing (unsorted, overlapping or
    adjacent runs, a run of one written a-a, a dangling '-') is refused."""
    out = set()
    for part in text.split(","):
        lo, dash, hi = part.partition("-")
        if not lo.isdigit() or (dash and not hi.isdigit()):
            raise ValueError("bad ordinal run %r" % part)
        lo, hi = int(lo), int(hi) if dash else int(lo)
        if lo > hi:
            raise ValueError("bad ordinal run %r" % part)
        out.update(range(lo, hi + 1))
    if ordinal_text(out) != text:
        raise ValueError("ordinals %r are not written as sorted, separate runs" % text)
    return frozenset(out)


def block_list_lines(blocks: dict, info: dict) -> list[str]:
    """One line per game function whose entry block ran (blocks.json `blocks` of a run of the
    block-coverage build described by `info`): name, fingerprint, the ordinals in its block walk
    (blockcov.json functions[fn]) of the blocks that ran, its shared blocks included."""
    hits = set(blocks["hits"])
    out = []
    for fn in sorted(blocks["functions"]):
        starts = info["functions"][fn]
        ords = [i for i, a in enumerate(starts) if a in hits]
        if not ords or ords[0] != 0:
            raise ValueError("%s is listed as entered but its entry block did not run" % fn)
        out.append("%s %s %s" % (fn, info["fingerprints"][fn], ordinal_text(ords)))
    return out


def schedule_digest(sched_path: Path) -> tuple[str, int]:
    """(digest of the schedule's key stream, its keys): what a block list records of it."""
    sched = keyinj.parse(sched_path.read_text(encoding="utf-8"))
    return wgd.digest(sched.payload()), len(sched.keys)


def write_block_list(case: Case, blocks: dict, info: dict, ticks: int, keys: int,
                     directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (case.name + LIST_SUFFIX)
    head = ["# %s: blocks the block-coverage build ran (tools/wgd/cases.py run --cov); per entered "
            "function: fingerprint, ordinals in its block walk" % case.name,
            "# schedule %s keys %d" % (schedule_digest(case.sched)[0], keys),
            "# ticks %d" % ticks]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(head + block_list_lines(blocks, info)) + "\n")
    return path


def default_results_dir() -> Path:
    """This checkout's results directory (under wgd.WORK, read at call time)."""
    return wgd.WORK / RESULTS


def write_result(case: Case, blocks: dict, info: dict, ticks: int, keys: int,
                 directory: Path | None = None) -> Path:
    """The case's block list as its result, replacing its earlier result."""
    return write_block_list(case, blocks, info, ticks, keys,
                            directory or default_results_dir())


def merge_results(results: Path, lists: Path, table: dict) -> list[str]:
    """Write a results directory into the block lists `lists` (the merge queue's step): every
    block list of `results` replaces its case's list; no other case is touched. Every result is
    checked first (a case of `table`; a block list that reads, of the case's schedule now), and
    nothing is written or consumed when one fails. The merged results are then deleted.
    -> the cases written."""
    if not results.is_dir():
        return []
    found = {}
    for p in sorted(results.iterdir()):
        name = p.stem
        if p.suffix != LIST_SUFFIX or not p.is_file():
            raise ValueError("%s is no block list" % p)
        if name not in table:
            raise ValueError("%s: no case %s in the case table" % (p, name))
        lst = read_block_list(p)
        want = schedule_digest(table[name].sched)
        if (lst.schedule, lst.keys) != want:
            raise ValueError("%s: schedule %s keys %d is not that of case %s now (%s keys %d)"
                             % ((p, lst.schedule, lst.keys, name) + want))
        found[name] = p
    lists.mkdir(parents=True, exist_ok=True)
    for name, p in found.items():
        tmp = lists / (name + LIST_SUFFIX + ".tmp")
        tmp.write_bytes(p.read_bytes())
        tmp.replace(lists / (name + LIST_SUFFIX))
    for p in found.values():
        p.unlink()
    return sorted(found)


def read_block_lists(directory: Path = BLOCKS) -> dict:
    """case -> BlockList."""
    return {p.stem: read_block_list(p) for p in sorted(directory.glob("*" + LIST_SUFFIX))}


def read_block_list(p: Path) -> BlockList:
    """One block list; anything not in write_block_list's format is refused."""
    ticks = keys = schedule = None
    funcs = {}
    for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("# ticks "):
            parts = line.split()
            if len(parts) != 3 or not parts[2].isdigit():
                raise ValueError("%s:%d: bad ticks line %r" % (p, n, line))
            ticks = int(parts[2])
        elif line.startswith("# schedule "):
            parts = line.split()
            if len(parts) != 5 or parts[3] != "keys" or not parts[4].isdigit():
                raise ValueError("%s:%d: bad schedule line %r" % (p, n, line))
            schedule, keys = parts[2], int(parts[4])
        elif line and not line.startswith("#"):
            parts = line.split()
            if len(parts) != 3 or parts[0] in funcs or len(parts[1]) != 64:
                raise ValueError("%s:%d: bad line %r" % (p, n, line))
            ords = parse_ordinals(parts[2])
            if 0 not in ords:
                raise ValueError("%s:%d: %s without its entry block" % (p, n, parts[0]))
            funcs[parts[0]] = (parts[1], ords)
    if ticks is None or ticks <= 0 or keys is None:
        raise ValueError("%s has no positive '# ticks' line or no '# schedule' line" % p)
    return BlockList(ticks, keys, schedule, funcs)


def rename_in_block_lists(old: str, new: str, directory: Path = BLOCKS) -> list[str]:
    """Rename a function in every block list that has it (the rename transcription's step: the
    lists are keyed by name, and a rename with the same code runs no case that would rewrite
    them); its fingerprint and ordinals stay. -> the cases whose list changed. A list that
    already has `new` is refused, and then nothing is written."""
    todo = []
    for name, lst in read_block_lists(directory).items():
        if old in lst.functions:
            if new in lst.functions:
                raise ValueError("block list %s has both %s and %s" % (name, old, new))
            todo.append(name)
    for name in todo:
        p = directory / (name + LIST_SUFFIX)
        lines = p.read_text(encoding="utf-8").splitlines()
        head = [ln for ln in lines if not ln or ln.startswith("#")]
        body = [(new + ln[len(old):]) if ln.split()[0] == old else ln
                for ln in lines if ln and not ln.startswith("#")]
        tmp = p.with_name(p.name + ".tmp")
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(head + sorted(body)) + "\n")
        tmp.replace(p)
    return todo


def block_details(lst: BlockList, fingerprints: dict) -> dict:
    """{entered function: the ordinals of its blocks that ran, or None when the record is out of
    date (its fingerprint is not the one in `fingerprints`, the current build's: its ordinals
    may then name other blocks)}."""
    return {fn: ords if fingerprints.get(fn) == fp else None
            for fn, (fp, ords) in lst.functions.items()}


# --- selection -------------------------------------------------------------------------------

def select(targets, coverage: dict) -> tuple[list[str], list[str]]:
    """(cases of least total ticks that together enter every coverable target, sorted; targets
    no case enters, sorted)."""
    targets = sorted(set(targets))
    uncovered = [t for t in targets if not any(t in f for _, f in coverage.values())]
    need = [t for t in targets if t not in uncovered]
    if not need:
        return [], uncovered
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    names = sorted(c for c, (_, f) in coverage.items() if f.intersection(need))
    cost = np.array([coverage[c][0] for c in names], dtype=float)
    a = np.array([[1.0 if t in coverage[c][1] else 0.0 for c in names] for t in need])
    res = milp(cost, constraints=LinearConstraint(a, lb=1, ub=np.inf),
               integrality=np.ones(len(names)), bounds=Bounds(0, 1))
    if not res.success:
        raise RuntimeError("set cover not solved: %s" % res.message)
    chosen = sorted(c for c, x in zip(names, res.x) if x > 0.5)
    missed = [t for t in need if not any(t in coverage[c][1] for c in chosen)]
    if missed:
        raise RuntimeError("solver result leaves %s uncovered" % missed)
    return chosen, uncovered


def select_from_lists(targets, lists: dict) -> tuple[list[str], list[str]]:
    """select on block lists (case -> BlockList): whether a case entered a function, whatever
    its fingerprints."""
    return select(targets, {c: (v.ticks, v.entered()) for c, v in lists.items()})


def entering(functions, lists: dict) -> list[str]:
    """Every case (sorted) whose block list enters any of `functions`, whatever its
    fingerprints."""
    functions = frozenset(functions)
    return sorted(c for c, v in lists.items() if v.entered() & functions)


# A behavior fix runs more than a shortest set before it is submitted: for each function it corrects,
# this many of the shortest cases entering it. Every case entering it runs at the next milestone
# (`run --all`), which is where a fault only the other cases show is caught.
FIXED_CASES = 12


def shortest_entering(function: str, lists: dict, limit: int = FIXED_CASES) -> list[str]:
    """The `limit` shortest cases (by ticks, then by name) whose block list enters `function`."""
    return sorted(sorted(entering([function], lists), key=lambda c: (lists[c].ticks, c))[:limit])


def affected_functions(compare: dict) -> list[str]:
    """The game functions a code_compare result marks affected: their code differs, only the
    newer build has them, or they refer to a differing data segment."""
    return sorted(n for n in blockcov.CC.affected_functions(compare)
                  if blockcov.is_game_function(n))


# --- running ---------------------------------------------------------------------------------

def build_rebuild() -> tuple[Path, Path]:
    """The production rebuild of the current src/ with its map."""
    if build_fd2.build(build_fd2.EXE_DIR, with_map=True):
        raise SystemExit("build_fd2 failed")
    out = build_fd2.EXE_DIR / "out"
    return out / "FD2.EXE", out / "fd2.map"


def cov_side(case: str, tag: str, sav: Path, sched: Path, exe: Path, mp: Path, cycles: str,
             info: dict) -> dict:
    """One run of the block-coverage build, its bitmap read into blocks.json before anything
    prunes the run's last snapshot."""
    meta = wgd.run_side(case, tag, sav, sched, exe, mp, cycles, True)
    meta["blocks"] = blockcov.read_run(wgd.WORK / case / tag, info)
    return meta


def run_cases(cases: list[Case], cov: bool, jobs: int, cycles: str = wgd.DEFAULT_CYCLES,
              results_dir: Path | None = None, both: bool = False, rebuild=None,
              namespace: str = origcache.NAMESPACE, changes: dict | None = None) -> list[dict]:
    """Run every case on the production rebuild, or with cov on the block-coverage build, and
    compare it with the original, keep the snapshots the comparisons keep, and with cov write
    the block list of each case that qualifies to `results_dir` (default: this checkout's
    results directory) and, given `changes` (a code_compare result, compare.json), the report of
    the changed blocks (workspace/wgd/changed_blocks.json), also for no case at all. The
    original's side comes from the original-result cache (origcache.py), run and saved when the
    cache has none; with `both` it is run afresh and the cache is not touched. `rebuild`:
    (FD2.EXE, map) of a production rebuild already built, else the current src/ is built (not
    used with cov: blockcov.build builds the current src/)."""
    info = changed = None
    if cov and rebuild is not None:     # checked before any build
        raise ValueError("with cov the block-coverage build of the current src/ runs, not `rebuild`")
    if cov:
        if blockcov.build():
            raise SystemExit("block-coverage build failed")
        info = blockcov.load_info()
        if changes is not None:     # before the runs: a result of another build fails at once
            changed = blockcov.changed_blocks(changes, info,
                                              blockcov.CC.Build(blockcov.REF_EXE, blockcov.REF_MAP))
        if cases:
            blockcov.reference_bases()  # once, before the runs (one process fills the cache)
        sides = [("cov", blockcov.EXE, blockcov.MAP)]
    else:
        if changes is not None:
            raise ValueError("changes need the block-coverage build (cov)")
        exe, mp = rebuild or build_rebuild()
        sides = [("rebuild", exe, mp)]
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        jobs_ = {}
        for c in cases:
            sav = c.save_for_run()
            if both:
                jobs_[(c.name, "orig")] = pool.submit(
                    lambda *a: (wgd.run_side(*a), "run"), c.name, "orig", sav, c.sched,
                    dosrun.ORIGINAL_EXE, None, cycles, True)
            else:
                jobs_[(c.name, "orig")] = pool.submit(
                    origcache.original, c.name, sav, c.sched, cycles, True, None, namespace)
            for tag, e, m in sides:
                if cov:
                    jobs_[(c.name, tag)] = pool.submit(cov_side, c.name, tag, sav, c.sched,
                                                       e, m, cycles, info)
                else:
                    jobs_[(c.name, tag)] = pool.submit(wgd.run_side, c.name, tag, sav, c.sched,
                                                       e, m, cycles, True)
        meta, errors = {}, {}
        for key, j in jobs_.items():
            try:
                meta[key] = j.result()
            except Exception:       # one run failing must not stop the others
                errors[key] = traceback.format_exc(limit=3)
    summary = []
    for c in cases:
        row = {"case": c.name}
        failed = {tag: e for (name, tag), e in errors.items() if name == c.name}
        if failed:
            row["error"] = failed
            for tag, _, _ in sides:
                row[tag] = {"agree": False, "judged": 0, "checkpoints": 0,
                            "first_inconsistency": "run failed"}
            row["ticks"] = None
            if cov:
                row["result"] = None
            summary.append(row)
            continue
        results = []
        for tag, _, _ in sides:
            code = wgd.compare(c.name, "orig", tag, prune=False)
            res = json.loads((wgd.WORK / c.name / ("compare_orig_%s.json" % tag)).read_text(
                encoding="utf-8"))
            results.append(res)
            row[tag] = {"agree": code == 0, "judged": res["judged"],
                        "checkpoints": res["checkpoints"],
                        "first_inconsistency": res["first_inconsistency"]}
        wgd.prune_snapshots(c.name, results)
        orig, row["original"] = meta[(c.name, "orig")]
        row["ticks"] = orig.get("done_tick")
        if cov:
            blocks = meta[(c.name, "cov")]["blocks"]
            row["blocks"], row["functions"] = blocks["blocks"], len(blocks["functions"])
            ok = (row["cov"]["agree"] and orig["ended"] == "done" and row["ticks"]
                  and blocks["keys_read"] == orig["keys"])
            if ok:
                write_result(c, blocks, info, row["ticks"], orig["keys"], results_dir)
            row["result"] = "list" if ok else None
        summary.append(row)
    rep = None
    if changed is not None:
        # every run whose bitmap was read: the blocks it ran did run, whatever the comparison
        hits = {c.name: meta[(c.name, "cov")]["blocks"]["hits"] for c in cases
                if (c.name, "cov") in meta}
        rep = blockcov.changed_report(changed, info, hits)
        rep["cases"] = sorted(hits)
        rep["failed_cases"] = sorted(c.name for c in cases if c.name not in hits)
        (wgd.WORK / CHANGED).write_text(json.dumps(rep, indent=1), encoding="utf-8")
    (wgd.WORK / "cases_summary.json").write_text(json.dumps(summary, indent=1),
                                                 encoding="utf-8")
    for row in summary:
        print("%-20s original %-8s ticks %-7s %s" % (
            row["case"], row.get("original", "-"), row["ticks"], "  ".join(
            "%s %s %d/%d" % (t, "agree" if row[t]["agree"] else "DIFFER", row[t]["judged"],
                             row[t]["checkpoints"]) for t, _, _ in sides)
            + ("  blocks %s functions %s result %s" % (
                row.get("blocks", "-"), row.get("functions", "-"),
                "block list" if row["result"] == "list" else "NONE (does not qualify)")
               if cov else "")))
    if rep is not None:
        print("changed blocks (cases %s%s):" % (
            " ".join(rep["cases"]) or "-",
            "; runs failed: " + " ".join(rep["failed_cases"]) if rep["failed_cases"] else ""))
        for line in blockcov.report_lines(rep):
            print("  " + line)
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="the cases and whether each has a block list")
    p = sub.add_parser("run", help="run cases on the rebuild and compare them with the original")
    p.add_argument("case", nargs="*")
    p.add_argument("--all", action="store_true")
    p.add_argument("--cov", action="store_true",
                   help="run the block-coverage build; write the block lists to the results "
                        "directory")
    p.add_argument("--changes", type=Path, metavar="COMPARE.json",
                   help="with --cov: report whether the changed blocks of this code_compare "
                        "result ran")
    p.add_argument("--jobs", type=int, default=4, help="DOSBox-X runs at the same time")
    p.add_argument("--cycles", default=wgd.DEFAULT_CYCLES)
    both_help = ("run the original too instead of taking its cached result (diagnosis, keeps "
                 "its snapshots; the cache is not touched)")
    p.add_argument("--both", action="store_true", help=both_help)
    p = sub.add_parser("select", help="the shortest set of cases entering every function given")
    p.add_argument("function", nargs="*")
    p.add_argument("--file", type=Path, help="function names, one per line")
    p.add_argument("--changes", type=Path, metavar="COMPARE.json",
                   help="add the game functions this code_compare result marks affected; with "
                        "--run, report whether their changed blocks ran")
    p.add_argument("--fixed", nargs="+", default=[], metavar="FUNCTION",
                   help="the functions a behavior fix corrects: besides the shortest set, the %d "
                        "shortest cases entering each of them (all of them run at the next "
                        "milestone)" % FIXED_CASES)
    p.add_argument("--run", action="store_true",
                   help="then run the chosen cases on the block-coverage build (--cov)")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--both", action="store_true", help=both_help)
    p = sub.add_parser("merge-lists", help="write a results directory into tests/wgd/blocks/ "
                                           "(the merge queue)")
    p.add_argument("results", type=Path, nargs="?",
                   help="a results directory (default: this checkout's)")
    p = sub.add_parser("rename", help="rename a function in tests/wgd/blocks/ (a rename with the "
                                      "same code)")
    p.add_argument("old")
    p.add_argument("new")
    args = ap.parse_args(argv)

    if args.cmd == "rename":
        written = rename_in_block_lists(args.old, args.new)
        print("block lists renamed: %s" % (" ".join(written) or "-"))
        return 0
    cases = read_cases()
    if args.cmd == "list":
        lists = read_block_lists()
        for c in cases.values():
            print("%-20s %-36s %-36s %s" % (
                c.name, c.save_cell(), c.sched.relative_to(REPO).as_posix(),
                "ticks %d, %d functions" % (lists[c.name].ticks, len(lists[c.name].functions))
                if c.name in lists else "no block list"))
        return 0
    if args.cmd == "run":
        if args.all == bool(args.case):
            ap.error("give case names or --all")
        if args.changes and not args.cov:
            ap.error("--changes needs --cov")
        unknown = [n for n in args.case if n not in cases]
        if unknown:
            ap.error("unknown cases: %s" % ", ".join(unknown))
        chosen = list(cases.values()) if args.all else [cases[n] for n in args.case]
        changes = (json.loads(args.changes.read_text(encoding="utf-8"))
                   if args.changes else None)
        summary = run_cases(chosen, args.cov, args.jobs, args.cycles, both=args.both,
                            changes=changes)
        bad = [r for r in summary if not all(r[t]["agree"] for t in ("rebuild", "cov") if t in r)]
        return 1 if bad else 0
    if args.cmd == "merge-lists":
        written = merge_results(args.results or default_results_dir(), BLOCKS, cases)
        print("block lists written: %s" % (" ".join(written) or "-"))
        return 0
    names = list(args.function) + list(args.fixed)
    if args.file:
        names += [ln.strip() for ln in args.file.read_text(encoding="utf-8").splitlines()
                  if ln.strip() and not ln.startswith("#")]
    changes = json.loads(args.changes.read_text(encoding="utf-8")) if args.changes else None
    if changes is not None:
        names += affected_functions(changes)
    if not names and changes is None:
        ap.error("give function names, --file or --changes")
    lists = {c: v for c, v in read_block_lists().items() if c in cases}
    missing = [n for n in cases if n not in lists]
    if missing:
        print("cases without a block list (not considered): %s" % ", ".join(missing))
    chosen, uncovered = select_from_lists(names, lists)
    for fn in args.fixed:
        chosen = sorted(set(chosen) | set(shortest_entering(fn, lists)))
    print("cases (%d, %d ticks): %s" % (len(chosen), sum(lists[c].ticks for c in chosen),
                                         " ".join(chosen) or "-"))
    print("entered by no case (%d): %s" % (len(uncovered), " ".join(uncovered) or "-"))
    if args.run and (chosen or changes is not None):
        summary = run_cases([cases[c] for c in chosen], True, args.jobs, both=args.both,
                            changes=changes)
        return 1 if any(not r["cov"]["agree"] for r in summary) else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
