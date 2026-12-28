#!/usr/bin/env python3
"""run_original.py -- run the UNMODIFIED original FD2.EXE on a given FD2.SAV under DOSBox-X
(silent, fixed cycles), feed it a key schedule through the in-guest key injector, and keep every
save-state snapshot for extract_state.py.

Keys go in as a logical key stream on BIOS ticks (tools/wgd/keyinj.S; schedule syntax in
tools/wgd/keyinj.py), never through DOSBox-X autotype, whose host thread races the PIC event
list and types by the host clock. The run itself is tools/wgd/dosrun.py: it stops a while after
every key has been read. Unlike the whole-game differential (tools/wgd/wgd.py), every snapshot is
kept, with its screen, for inspection.

Outputs (workspace/fd2_diff/run/<out>/):
  snap/NNN.sav   save-state snapshots in capture order (ZIP; 'Memory' = RAM)
  snap/NNN.png   the VGA mode-13h screen of each snapshot (grayscale indices)
  run.json       settings, how the run ended, one entry per snapshot (keys read, BIOS tick)

Usage:
  python tools/fd2_diff/run_original.py --sav tests/saves/battle/ch01.sav --out ch01 \
      --sched FILE [--cycles "fixed 20000"] [--no-turbo] [--keep]
Exit code: 0 every key was read, or DOSBox-X ended by itself (run.json "ended" tells which),
2 no snapshot, 3 the run hit the timeout before every key was read (0 with --keep).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "wgd"))
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot  # noqa: E402

RUN_BASE = ROOT / "workspace" / "fd2_diff" / "run"


def run(sav, out, sched_text, cycles="fixed 20000", turbo=True, keep=False, timeout=None):
    """Run and return run.json's content; snapshots stay in the run directory."""
    run_dir = RUN_BASE / out
    meta = dosrun.run(run_dir, dosrun.ORIGINAL_EXE, Path(sav), keyinj.parse(sched_text),
                      cycles=cycles, turbo=turbo, keep=keep, timeout=timeout)
    for s in meta["snapshots"]:
        sp = run_dir / "snap" / s["snap"]
        try:
            snapshot.write_png(snapshot.screen(sp), 320, 200, sp.with_suffix(".png"))
        except Exception as e:          # a snapshot caught mid-write
            s["screen_error"] = str(e)[:80]
    meta["run_dir"] = str(run_dir)
    (run_dir / "run.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sav", required=True, help="FD2.SAV to place in the game dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sched", required=True, type=Path, help="key schedule file")
    ap.add_argument("--cycles", default="fixed 20000", help="[cpu] cycles, must be fixed")
    ap.add_argument("--no-turbo", action="store_true", help="run at normal speed")
    ap.add_argument("--timeout", type=int, help="wall seconds before the run is killed")
    ap.add_argument("--keep", action="store_true",
                    help="if FD2.EXE exits before every key is read, leave DOSBox-X open until "
                         "the timeout (diagnosis)")
    args = ap.parse_args()
    meta = run(args.sav, args.out, args.sched.read_text(encoding="utf-8"), args.cycles,
               not args.no_turbo, args.keep, args.timeout)
    print(json.dumps({"ended": meta["ended"], "snapshots": len(meta["snapshots"]),
                      "run_dir": meta["run_dir"]}))
    if not meta["snapshots"]:
        return 2
    # the keys were never all read: the game hung, or the schedule needs a longer --timeout
    return 3 if meta["ended"] == "timeout" and not args.keep else 0


if __name__ == "__main__":
    sys.exit(main())
