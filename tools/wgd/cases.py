#!/usr/bin/env python3
"""cases.py -- the whole-game differential case set: run cases, keep their coverage lists, and pick
the shortest set of cases that enters every function of a change.

A case is a save and a key schedule (tests/wgd/cases.tsv); the save is a real save or one derived
from it at run time (deadsave.py). `run` builds the rebuild from the
current src/ (tools/fd2_build/build_fd2.py --map), runs every case on the rebuild and compares it
with the original (wgd.py). The original's side is its saved result (origcache.py), run and saved
when the cache has none or it is out of date; --both runs the original too, for diagnosis (its
snapshots) and for checking the cache. With --cov it also builds the coverage build (covbuild.py),
runs every case on it, compares that run with the original too, and writes the case's coverage
list, tests/wgd/coverage/<case>.txt: the game functions the coverage build entered, and the
case's length, the BIOS ticks the original took to read every key. A coverage list is written
only for a case whose original run read every key and whose coverage run agrees with it at every
checkpoint.

`select` reads the coverage lists and picks the set of cases that together enter every given
function at the least total length (an exact weighted set cover, scipy.optimize.milp). Functions
no case enters are listed apart: whole-game differential does not reach them.

Usage:
  python tools/wgd/cases.py list
  python tools/wgd/cases.py run [CASE ...] [--all] [--cov] [--jobs 4] [--both]
  python tools/wgd/cases.py select FUNCTION ... [--file NAMES.txt] [--run] [--jobs 4] [--both]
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
import build_fd2  # noqa: E402
import covbuild  # noqa: E402
import deadsave  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import origcache  # noqa: E402
import wgd  # noqa: E402

REPO = HERE.parents[1]
TABLE = REPO / "tests" / "wgd" / "cases.tsv"
COVERAGE = REPO / "tests" / "wgd" / "coverage"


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


# --- coverage lists --------------------------------------------------------------------------

def write_coverage(case: Case, functions: list[str], ticks: int, keys: int,
                   directory: Path = COVERAGE) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (case.name + ".txt")
    sched = keyinj.parse(case.sched.read_text(encoding="utf-8"))
    head = ["# %s: game functions the coverage build entered (tools/wgd/cases.py run --cov)"
            % case.name,
            "# schedule %s keys %d" % (wgd.digest(sched.payload()), keys),
            "# ticks %d" % ticks]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(head + sorted(functions)) + "\n")
    return path


def read_coverage(directory: Path = COVERAGE) -> dict:
    """case -> (ticks, frozenset of functions)."""
    out = {}
    for p in sorted(directory.glob("*.txt")):
        ticks, funcs = None, set()
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("# ticks "):
                ticks = int(line.split()[2])
            elif line and not line.startswith("#"):
                funcs.add(line.strip())
        if ticks is None or ticks <= 0:
            raise ValueError("%s has no positive '# ticks' line" % p)
        out[p.stem] = (ticks, frozenset(funcs))
    return out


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


# --- running ---------------------------------------------------------------------------------

def build_rebuild() -> tuple[Path, Path]:
    """The production rebuild of the current src/ with its map."""
    if build_fd2.build(build_fd2.EXE_DIR, with_map=True):
        raise SystemExit("build_fd2 failed")
    out = build_fd2.EXE_DIR / "out"
    return out / "FD2.EXE", out / "fd2.map"


def run_cases(cases: list[Case], cov: bool, jobs: int, cycles: str = wgd.DEFAULT_CYCLES,
              coverage_dir: Path = COVERAGE, both: bool = False, rebuild=None,
              namespace: str = origcache.NAMESPACE) -> list[dict]:
    """Run every case on the rebuild (and the coverage build with cov) and compare it with the
    original, keep the snapshots the comparisons keep, and with cov write the coverage lists.
    The original's side comes from the original-result cache (origcache.py), run and saved when
    the cache has none; with `both` it is run afresh and the cache is not touched. `rebuild`:
    (FD2.EXE, map) of a rebuild already built, else the current src/ is built."""
    exe, mp = rebuild or build_rebuild()
    sides = [("rebuild", exe, mp)]
    if cov:
        if covbuild.build():
            raise SystemExit("coverage build failed")
        sides.append(("cov", covbuild.EXE, covbuild.MAP))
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
            row["coverage_written"] = False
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
            ok = row["cov"]["agree"] and orig["ended"] == "done" and row["ticks"]
            if ok:
                data = json.loads((wgd.WORK / c.name / "cov" / "coverage.json").read_text(
                    encoding="utf-8"))
                if data["keys_read"] != orig["keys"]:
                    ok = False
                else:
                    write_coverage(c, data["functions"], row["ticks"], orig["keys"],
                                   coverage_dir)
                    row["functions"] = len(data["functions"])
            row["coverage_written"] = bool(ok)
        summary.append(row)
    (wgd.WORK / "cases_summary.json").write_text(json.dumps(summary, indent=1),
                                                 encoding="utf-8")
    for row in summary:
        print("%-20s original %-8s ticks %-7s %s" % (
            row["case"], row.get("original", "-"), row["ticks"], "  ".join(
            "%s %s %d/%d" % (t, "agree" if row[t]["agree"] else "DIFFER", row[t]["judged"],
                             row[t]["checkpoints"]) for t, _, _ in sides)
            + ("  coverage %s" % row.get("functions", "NOT WRITTEN") if cov else "")))
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="the cases and whether each has a coverage list")
    p = sub.add_parser("run", help="run cases on the original and the rebuild, then compare")
    p.add_argument("case", nargs="*")
    p.add_argument("--all", action="store_true")
    p.add_argument("--cov", action="store_true", help="also the coverage build; write coverage")
    p.add_argument("--jobs", type=int, default=4, help="DOSBox-X runs at the same time")
    p.add_argument("--cycles", default=wgd.DEFAULT_CYCLES)
    both_help = ("run the original too instead of taking its cached result (diagnosis, keeps "
                 "its snapshots; the cache is not touched)")
    p.add_argument("--both", action="store_true", help=both_help)
    p = sub.add_parser("select", help="the shortest set of cases entering every function given")
    p.add_argument("function", nargs="*")
    p.add_argument("--file", type=Path, help="function names, one per line")
    p.add_argument("--run", action="store_true", help="then run the chosen cases")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--both", action="store_true", help=both_help)
    args = ap.parse_args(argv)

    cases = read_cases()
    if args.cmd == "list":
        cov = read_coverage()
        for c in cases.values():
            print("%-20s %-36s %-36s %s" % (
                c.name, c.save_cell(), c.sched.relative_to(REPO).as_posix(),
                "ticks %d, %d functions" % (cov[c.name][0], len(cov[c.name][1]))
                if c.name in cov else "no coverage list"))
        return 0
    if args.cmd == "run":
        if args.all == bool(args.case):
            ap.error("give case names or --all")
        unknown = [n for n in args.case if n not in cases]
        if unknown:
            ap.error("unknown cases: %s" % ", ".join(unknown))
        chosen = list(cases.values()) if args.all else [cases[n] for n in args.case]
        summary = run_cases(chosen, args.cov, args.jobs, args.cycles, both=args.both)
        bad = [r for r in summary if not all(r[t]["agree"] for t in ("rebuild", "cov") if t in r)]
        return 1 if bad else 0
    names = list(args.function)
    if args.file:
        names += [ln.strip() for ln in args.file.read_text(encoding="utf-8").splitlines()
                  if ln.strip() and not ln.startswith("#")]
    if not names:
        ap.error("give function names or --file")
    cov = {c: v for c, v in read_coverage().items() if c in cases}
    missing = [n for n in cases if n not in cov]
    if missing:
        print("cases without a coverage list (not considered): %s" % ", ".join(missing))
    chosen, uncovered = select(names, cov)
    print("cases (%d, %d ticks): %s" % (len(chosen), sum(cov[c][0] for c in chosen),
                                         " ".join(chosen) or "-"))
    print("entered by no case (%d): %s" % (len(uncovered), " ".join(uncovered) or "-"))
    if args.run and chosen:
        summary = run_cases([cases[c] for c in chosen], False, args.jobs, both=args.both)
        return 1 if any(not r["rebuild"]["agree"] for r in summary) else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
