#!/usr/bin/env python3
"""run_all.py -- run the FD2 playthrough regression suite.

Runs golden scenarios (those with tests/play/golden/<name>/), comparing each run's checkpoint
dumps against its golden (and, for a scenario with an `oracle` block, the damage oracle), and
prints a one-line verdict per scenario plus a summary.

Which scenarios: the ones named (each must have a golden), else the ones golden_cov.py selects
for --for FUNCTION... / --changes COMPARE.json (every scenario that enters one of them, by the
golden lists), else all of them. When a selection picks no scenario nothing is built or run.

--cov: builds the coverage replay build of the current src/ (always, so a list never comes from
an older build) and runs on it; every scenario that passes writes its golden list (the game
functions it entered) to this checkout's results directory, workspace/fd2_play/golden_results/,
for `golden_cov.py merge`; a scenario that does not pass removes its earlier result.

Without --cov it assumes FD2RP.EXE is already built (run build_replay.py first; --build does it).

Usage:
  python tools/fd2_play/run_all.py [SCENARIO ...] [--build | --cov]
  python tools/fd2_play/run_all.py --changes COMPARE.json [--build | --cov]
  python tools/fd2_play/run_all.py --for FUNCTION [FUNCTION ...] [--build | --cov]
Exit: 0 if every scenario run passes (or none was selected), 1 otherwise, 2 on bad arguments.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import golden_cov as G  # noqa: E402

PY = sys.executable


def run(cmd):
    p = subprocess.run([PY] + cmd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def run_one(n, timeout, cov_build):
    """(verdict, failure mode, extra text) of one scenario; with cov_build a passing run writes
    its golden list result."""
    base = str(HERE)
    rrc, rso, _ = run([base + "/run_play.py", "--scenario", n, "--out", n,
                       "--timeout", str(timeout)])
    try:
        mode = json.loads(rso).get("failure_mode")
    except ValueError:
        mode = "no-json"
    if rrc != 0 or mode != "completed":
        return "RUN-FAIL", mode, " (%s)" % mode
    crc, cso, _ = run([base + "/compare.py", "--scenario", n, "--out", n])
    ok = (crc == 0)
    extra = ""
    if crc != 0:
        try:
            bad = [c["file"] for c in json.loads(cso).get("checks", []) if not c["pass"]]
            extra = " <- " + ",".join(bad)
        except ValueError:
            pass
    # Scenarios with an "oracle" block also get a formula-predicted assertion (expect.py): the
    # golden proves the capture is byte-stable, the oracle proves the captured numbers match the
    # game's formula.
    scen = json.loads((G.SCEN_DIR / (n + ".json")).read_text("utf-8"))
    if scen.get("oracle"):
        erc, eso, _ = run([base + "/expect.py", "--scenario", n, "--out", n])
        if erc != 0:
            ok = False
            try:
                ej = json.loads(eso)
                extra += " <- oracle pred=%s act=%s" % (
                    ej.get("predicted_damage"), ej.get("actual_damage"))
            except ValueError:
                extra += " <- oracle FAIL"
        else:
            extra += " [oracle ok]"
    if ok and cov_build is not None:
        fns = G.entered_game_functions(cov_build, G.RUN_BASE / n)
        G.write_result(n, fns)
        extra += " [%d functions listed]" % len(fns)
    return ("PASS" if ok else "DIFF"), mode, extra


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("scenarios", nargs="*", help="golden scenarios to run (default: all)")
    ap.add_argument("--for", dest="functions", nargs="+", default=[],
                    help="run the golden scenarios that enter these functions")
    ap.add_argument("--changes", help="run the golden scenarios that enter the functions this "
                                      "code_compare compare.json marks affected")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--cov", action="store_true",
                    help="build the coverage build and run on it; passing scenarios write "
                         "golden lists")
    ap.add_argument("--timeout", type=int, default=180)
    args = ap.parse_args(argv)

    blessed = G.blessed_scenarios()
    if args.scenarios and (args.functions or args.changes):
        print("[run_all] name scenarios or select them (--for/--changes), not both")
        return 2
    if args.scenarios:
        bad = [n for n in args.scenarios if n not in blessed]
        if bad:
            print("[run_all] no golden scenario %s (golden: %s)" % (", ".join(bad),
                                                                     " ".join(blessed)))
            return 2
        names = sorted(set(args.scenarios))
    elif args.functions or args.changes:
        try:
            targets, renames = G.targets_from_args(args.functions, None, args.changes)
            sel = G.select(targets, renames=renames)
        except (G.GoldenError, OSError, ValueError, KeyError) as e:
            print("[run_all] cannot select: %s" % e)
            return 2
        print("\n".join("[run_all] " + ln for ln in G.report_lines(sel)))
        names = sel.run
        if not names:
            print("[run_all] no golden scenario to run: nothing built or run")
            return 0
    else:
        names = blessed
    if not names:
        print("[run_all] no golden scenarios")
        return 1

    if args.build or args.cov:
        print("[run_all] building FD2RP.EXE%s ..." % (" (coverage build)" if args.cov else ""))
        rc, so, se = run([str(HERE / "build_replay.py"), "--timeout", "300"]
                         + (["--cov"] if args.cov else []))
        if rc != 0:
            print(so[-800:])
            print("[run_all] BUILD FAILED")
            return 1
    cov_build = None
    if args.cov:
        try:
            cov_build = G.replay_build()
        except (G.GoldenError, G.CC.CompareError) as e:
            print("[run_all] %s" % e)
            return 2

    results = []
    for n in names:
        if cov_build is not None:
            stale = G.RESULTS / (n + G.SUFFIX)       # an earlier run's result is not this run's
            if stale.is_file():
                stale.unlink()
        try:
            verdict, mode, extra = run_one(n, args.timeout, cov_build)
        except G.GoldenError as e:
            verdict, mode, extra = "COV-FAIL", None, " <- %s" % e
        results.append((n, verdict, mode))
        print("  %-16s %s%s" % (n, verdict, extra))

    npass = sum(1 for _, v, _ in results if v == "PASS")
    print("\n[run_all] %d/%d passed" % (npass, len(results)))
    return 0 if npass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
