#!/usr/bin/env python3
"""newgame.py -- the CH01 new-game schedule: skip the title intro, rest on the title main menu,
pick START, page through the prologue with exactly K Enters, then rest on the battlefield. Open
loop like town.py; the original and the rebuild run the same schedule.

The path (src/life/main.c fd2_main_menu_dispatcher, menu choice 0):

  +60 esc*6     skip the intro; the title main menu ignores Esc
  +R enter      rest on the title main menu (a checkpoint), Enter = START (the cursor starts
                there)
  +18 enter*K   page through the prologue (chapter 1's init handler and its dialogs)
  +R g          rest at the battlefield's first idle wait (a checkpoint); G does nothing there

The title main menu waits on INT 16h and draws no random numbers, so it can carry a rest; the
prologue's dialogs draw random numbers while they wait, so nothing between START and the
battlefield does (rebuild_info/verification.md). The new game takes nothing from FD2.SAV, but the
title main menu reads it to decide how many options it shows, so the case runs on a fixed real
save and the title screen sees the same file every time.

K is decided once by whoever writes tests/wgd/ch01_new_game.sched: `probe` runs one side with
one Enter every town.PROBE_GAP ticks after START and reports the arrival, the number of keys read
at the first snapshot past the prefix that shows the battlefield input wait (town.arrival: the
replay harness's at_battlefield test). The play-active flag is 1 on the title screen and 0 during
the prologue, and the prologue allocates the battle array before the battlefield, so neither
test alone marks the arrival. `write --enters K` writes the schedule.

Usage:
  python tools/wgd/newgame.py probe [--exe E --map M] [--enters 160]
  python tools/wgd/newgame.py write --enters K          tests/wgd/ch01_new_game.sched
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import keyinj  # noqa: E402
import macro  # noqa: E402
import town  # noqa: E402
import wgd  # noqa: E402

CASE = "ch01_new_game"
SAVE = REPO / "tests" / "saves" / "battle" / "ch01.sav"
SCHED = REPO / "tests" / "wgd" / (CASE + ".sched")


def prefix(quiet: int = macro.QUIET) -> list[str]:
    """Every key up to and including START."""
    return ["+60", "esc*6", "+%d" % quiet, "enter"]


def prefix_len() -> int:
    return len(keyinj.parse("gap=1 rest=1 " + " ".join(prefix())).keys)


def generate(enters: int, quiet: int = macro.QUIET) -> str:
    if enters < 1:
        raise ValueError("K must be at least 1")
    return "\n".join([
        "# CH01 new game: title main menu, START, %d Enters through the prologue, battlefield "
        "(tools/wgd/newgame.py)" % enters,
        "gap=1 rest=%d" % quiet, " ".join(prefix(quiet)),
        "+%d enter*%d" % (town.STEP, enters), "+%d g" % quiet]) + "\n"


def generate_probe(enters: int = town.PROBE_ENTERS) -> str:
    """The prefix, then `enters` Enters one PROBE_GAP apart; the rest threshold lies above
    PROBE_GAP, so only the title main menu and the end are checkpoints."""
    return "\n".join([
        "# CH01 new-game probe (tools/wgd/newgame.py)",
        "gap=%d rest=%d" % (town.PROBE_GAP, macro.QUIET), " ".join(prefix()),
        "+%d enter*%d" % (town.PROBE_GAP, enters)]) + "\n"


def enters_of(text: str) -> int:
    """K of a schedule written by generate(): the keys after the prefix, less the closing G."""
    return len(keyinj.parse(text).keys) - prefix_len() - 1


def probe(enters: int, cycles: str, exe: Path | None = None,
          map_path: Path | None = None) -> int:
    """Run one side once, print town.report_probe's table, then the arrival and K."""
    tag = "orig" if exe is None else "rebuild"
    case = "newgame_probe"
    sched = wgd.WORK / case / ("probe_%s.sched" % tag)
    sched.parent.mkdir(parents=True, exist_ok=True)
    sched.write_text(generate_probe(enters), encoding="utf-8")
    wgd.run_side(case, tag, SAVE, sched, exe or wgd.dosrun.ORIGINAL_EXE, map_path, cycles, True,
                 timeout=town.PROBE_TIMEOUT_BASE + enters * town.PROBE_TIMEOUT_PER_ENTER)
    meta = json.loads((wgd.WORK / case / tag / "run.json").read_text(encoding="utf-8"))
    n = prefix_len()
    k = town.report_probe(meta, n, n + enters)
    if k is None:
        print("CH01 new game: no arrival within %d Enters" % enters)
        return 1
    print("CH01 new game: arrival at %d keys read, %d keys before the Enters: K = %d" % (
        k, n, k - n))
    return 0


def write(enters: int) -> None:
    with open(SCHED, "w", encoding="utf-8", newline="\n") as f:
        f.write(generate(enters))
    print("wrote %s" % SCHED.relative_to(REPO))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("write", help="write tests/wgd/ch01_new_game.sched")
    p.add_argument("--enters", type=int, required=True)
    p = sub.add_parser("probe", help="run one side once and report the arrival")
    p.add_argument("--exe", type=Path)
    p.add_argument("--map", type=Path)
    p.add_argument("--enters", type=int, default=town.PROBE_ENTERS)
    p.add_argument("--cycles", default=wgd.DEFAULT_CYCLES)
    args = ap.parse_args(argv)
    if args.cmd == "write":
        if args.enters < 1:
            ap.error("--enters takes at least 1")
        write(args.enters)
        return 0
    if (args.exe is None) != (args.map is None):
        ap.error("--exe and --map go together")
    return probe(args.enters, args.cycles, args.exe, args.map)


if __name__ == "__main__":
    sys.exit(main())
