#!/usr/bin/env python3
"""town.py -- town-to-battle schedules (CH02..CH30): load a chapter's town-save slot at the title,
walk the town or battle-chapter menus and the deployment screen with exact keys, page through
the chapter's opening with exactly K Enters, then rest on the battlefield. Open loop like
macro.py; the original and the rebuild run the same schedule.

The path (src/field/chtrans.c fd2_chapter_transition_menu, src/ui_menu/promote.c
fd2_run_recruitment_or_branch_screen):

  +60 esc*6 +36 down +18 enter +18 down*S enter
          skip the title, Down = load a town slot, slot S (the town save's slot that holds the
          chapter, read from each slot's own chapter byte)
  story chapter (category 0):   +R left +18 left +18 enter +18 enter
          rest on the town map's place menu (a checkpoint), Left twice to the exit, Enter, and
          Enter = Yes on "set out?"
  battle chapter (category != 0):   +18 esc
          Esc cancels "save to a slot?"
  deployment screen (when it appears):  +R right*J
          rest on the screen (a checkpoint) and move the cursor J members right, so that the run
          of members the Enters select holds the chapter's required members
  enter*K   select members (if there is a deployment screen) and page through the opening
  +R g      rest at the battlefield's first idle wait (a checkpoint); G does nothing there

Only waits that draw no random numbers carry a rest: the place menu, the deployment screen and
the battlefield idle wait; the yes/no dialogs and the opening's dialogs draw random numbers while
they wait (rebuild_info/verification.md). The category comes from the original binary's
data_fd2_chapter_per_chapter_category_table. Whether a deployment screen appears, J and K are
decided per chapter by whoever writes tests/wgd/town.tsv: `info` prints the facts for the first
two, `probe` runs the original once with one Enter every PROBE_GAP ticks and reports the arrival,
the number of keys read when the battlefield input wait is first seen (play-active flag 1 and
a runtime_char block allocated, the replay harness's at_battlefield test in
tests/play/replay.c), from which K is read off. The deployment screen points the runtime_char
pointer at the roster buffer too, but the chapter dispatchers keep the play-active flag 0 from
the town menus until the battlefield input wait (replay.c), so it does not count; neither does
the title screen, where the flag is 1, since only snapshots past the prefix are looked at.

Usage:
  python tools/wgd/town.py info [--chapter N ...]
  python tools/wgd/town.py probe --chapter N [--deploy yes|no --right J] [--enters 160]
  python tools/wgd/town.py write [--chapter N ...]          tests/wgd/town/chNN.sched
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
import gen_battle_saves as gbs  # noqa: E402  (town-save index, slot roster, category table)
import keyinj  # noqa: E402
import macro  # noqa: E402
import snapshot as S  # noqa: E402
import wgd  # noqa: E402

TABLE = REPO / "tests" / "wgd" / "town.tsv"
OUT_DIR = REPO / "tests" / "wgd" / "town"
STEP = 18                   # delay of the menu keys between the rests (about one second)
PROBE_GAP = 150             # probe: one Enter every 150 ticks, long past every dialog's typing
PROBE_ENTERS = 160
# probe wall-clock limit in seconds: a base allowance plus 3 s per 150-tick Enter under turbo
PROBE_TIMEOUT_BASE, PROBE_TIMEOUT_PER_ENTER = 300, 3


@dataclass(frozen=True)
class Row:
    """One chapter of town.tsv: the judge's decisions."""
    deploy: bool            # a deployment screen appears
    right: int              # Right presses on the deployment screen
    enters: int             # K


@dataclass(frozen=True)
class Plan:
    chapter: int            # chapter number (GLOSSARY.md); chapter_id = chapter - 1
    town: Path              # the town save
    slot: int               # its slot holding the chapter
    story: bool             # category 0: a town map with a place menu
    row: Row


def chapters() -> range:
    """Chapter numbers a town save leads to: 2 .. the length of the per-chapter category table
    (CH01 starts from the title's new game)."""
    return range(2, len(gbs.chapter_category_table()) + 1)


def town_slot(chapter: int) -> tuple[Path, int]:
    """(town save, slot) holding chapter number `chapter`, from each slot's chapter byte."""
    idx = gbs.town_index()
    if chapter - 1 not in idx:
        raise ValueError("no town save holds CH%02d" % chapter)
    return idx[chapter - 1]


def is_story(chapter: int, categories=None) -> bool:
    """Category 0 in the per-chapter category table (indexed by chapter_id)."""
    table = categories if categories is not None else gbs.chapter_category_table()
    return table[chapter - 1] == 0


def load(slot: int) -> list[str]:
    """Skip the title intro, Down = load a town slot, Enter, Down*slot, Enter: the town save's
    slot is read and the game goes to the chapter's place menu (story) or its save prompt
    (battle)."""
    keys = ["+60", "esc*6", "+36", "down", "+%d" % STEP, "enter", "+%d" % STEP]
    return keys + (["down*%d" % slot] if slot else []) + ["enter"]


def prefix(plan: Plan, quiet: int = macro.QUIET) -> list[str]:
    """Every key up to and including the deployment screen's Right run."""
    row = plan.row
    if row.right and not row.deploy:
        raise ValueError("CH%02d: Right presses without a deployment screen" % plan.chapter)
    keys = load(plan.slot)
    if plan.story:
        keys += ["+%d" % quiet, "left", "+%d" % STEP, "left", "+%d" % STEP, "enter",
                 "+%d" % STEP, "enter"]
    else:
        keys += ["+%d" % STEP, "esc"]
    if row.deploy and row.right:
        keys += ["+%d" % quiet, "right*%d" % row.right]
    return keys


def prefix_len(plan: Plan) -> int:
    return len(keyinj.parse("gap=1 rest=1 " + " ".join(prefix(plan))).keys)


def generate(plan: Plan, quiet: int = macro.QUIET) -> str:
    row = plan.row
    if row.enters < 1:
        raise ValueError("CH%02d: K must be at least 1" % plan.chapter)
    keys = prefix(plan, quiet)
    # the first Enter rests on the deployment screen unless the Right run already did
    first = "+%d" % (quiet if row.deploy and not row.right else STEP)
    lines = ["# CH%02d town to battle: %s, slot %d, %s chapter, %s, %d Enters "
             "(tools/wgd/town.py)" % (
                 plan.chapter, plan.town.name, plan.slot, "story" if plan.story else "battle",
                 ("deployment screen, Right*%d" % row.right) if row.deploy
                 else "no deployment screen", row.enters),
             "gap=1 rest=%d" % quiet, " ".join(keys),
             "%s enter*%d" % (first, row.enters), "+%d g" % quiet]
    return "\n".join(lines) + "\n"


def generate_probe(plan: Plan, enters: int = PROBE_ENTERS) -> str:
    """The prefix, then `enters` Enters one PROBE_GAP apart. The rest threshold lies above
    PROBE_GAP, so only the prefix's own rests and the end are checkpoints."""
    return "\n".join([
        "# CH%02d town-to-battle probe (tools/wgd/town.py)" % plan.chapter,
        "gap=%d rest=%d" % (PROBE_GAP, macro.QUIET), " ".join(prefix(plan)),
        "+%d enter*%d" % (PROBE_GAP, enters)]) + "\n"


def read_table(path: Path = TABLE) -> dict:
    """chapter -> Row from town.tsv (columns chapter, deploy yes|no, right, enters, note)."""
    valid = chapters()
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for cells in csv.reader((ln for ln in f if not ln.startswith("#")), delimiter="\t"):
            if not cells:
                continue
            if (len(cells) != 5 or int(cells[0]) not in valid or int(cells[0]) in out
                    or cells[1] not in ("yes", "no") or int(cells[2]) < 0 or int(cells[3]) < 1
                    or (cells[1] == "no" and int(cells[2]))):
                raise ValueError("%s: bad or repeated row %r" % (path, cells))
            out[int(cells[0])] = Row(cells[1] == "yes", int(cells[2]), int(cells[3]))
    return out


def plan_for(chapter: int, row: Row, categories=None) -> Plan:
    town, slot = town_slot(chapter)
    return Plan(chapter, town, slot, is_story(chapter, categories), row)


def sched_path(chapter: int) -> Path:
    return OUT_DIR / ("ch%02d.sched" % chapter)


def write(only=None) -> None:
    table = read_table()
    categories = gbs.chapter_category_table()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for ch, row in sorted(table.items()):
        if only and ch not in only:
            continue
        with open(sched_path(ch), "w", encoding="utf-8", newline="\n") as f:
            f.write(generate(plan_for(ch, row, categories)))
        print("wrote %s" % sched_path(ch).relative_to(REPO))


def info(only=None) -> None:
    """Per chapter: the town save and slot, category, party size and the deployment grid (the
    grid lists roster members 1.. by position; member 0 is not on it)."""
    categories = gbs.chapter_category_table()
    for ch in only or chapters():
        town, slot = town_slot(ch)
        roster = gbs.slot_roster(town, slot)
        print("CH%02d  %s slot %d  category %d (%s)  party %d  grid %s" % (
            ch, town.name, slot, categories[ch - 1],
            "story" if categories[ch - 1] == 0 else "battle",
            len(roster), " ".join("%d:%02X" % (i, c) for i, c in enumerate(roster[1:]))))


def decoded(e: dict) -> bool:
    """A snapshot entry of run.json with a decoded state, not a second copy of the same moment."""
    return not ("error" in e or "state_error" in e or e.get("duplicate"))


def arrival(snapshots: list[dict], after: int):
    """Keys read at the first snapshot past the first `after` keys that shows the battlefield
    input wait: play-active flag 1 and a runtime_char block allocated (tests/play/replay.c
    at_battlefield)."""
    for e in snapshots:
        if decoded(e) and e["keys_read"] > after and e[S.ACTIVE] == 1 and e[S.RUNCHAR_ALLOC] > 0:
            return e["keys_read"]
    return None


def report_probe(meta: dict, prefix_keys: int, total_keys: int):
    """Print how a probe run ended, then per keys-read group the chapter, play-active flag,
    runtime_char allocation, battle party count and seed; return the arrival (see arrival)."""
    snaps = meta["snapshots"]
    print("run ended %s, %d snapshots, %d unreadable, keys read %s of %d" % (
        meta["ended"], len(snaps), sum(1 for e in snaps if "error" in e or "state_error" in e),
        max((e["keys_read"] for e in snaps if "error" not in e), default=None), total_keys))
    seen = {}
    for e in snaps:
        if not decoded(e):
            continue
        state = (e[S.CHAPTER], e[S.ACTIVE], e[S.RUNCHAR_ALLOC], e[S.COUNT], e[S.SEED])
        group = seen.setdefault(e["keys_read"], [])
        if state not in group:
            group.append(state)
    for k in sorted(seen):
        print("read=%4d  %s" % (k, "  ".join(
            "ch %d act %d runchar_alloc 0x%X units %d seed %04x" % s for s in seen[k])))
    return arrival(snaps, prefix_keys)


def probe(plan: Plan, enters: int, cycles: str) -> int:
    """Run the original once, print report_probe's table, then the arrival and K."""
    case = "town_probe_ch%02d" % plan.chapter
    sched = wgd.WORK / case / "probe.sched"
    sched.parent.mkdir(parents=True, exist_ok=True)
    sched.write_text(generate_probe(plan, enters), encoding="utf-8")
    wgd.run_side(case, "orig", plan.town, sched, wgd.dosrun.ORIGINAL_EXE, None, cycles, True,
                 timeout=PROBE_TIMEOUT_BASE + enters * PROBE_TIMEOUT_PER_ENTER)
    meta = json.loads((wgd.WORK / case / "orig" / "run.json").read_text(encoding="utf-8"))
    n = prefix_len(plan)
    k = report_probe(meta, n, n + enters)
    if k is None:
        print("CH%02d: no arrival within %d Enters" % (plan.chapter, enters))
        return 1
    print("CH%02d: arrival at %d keys read, %d keys before the Enters: K = %d" % (
        plan.chapter, k, n, k - n))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("info", help="town save, slot, category and deployment grid per chapter")
    p.add_argument("--chapter", type=int, action="append")
    p = sub.add_parser("write", help="write tests/wgd/town/chNN.sched from town.tsv")
    p.add_argument("--chapter", type=int, action="append")
    p = sub.add_parser("probe", help="run the original once and report the arrival")
    p.add_argument("--chapter", type=int, required=True)
    p.add_argument("--deploy", choices=["yes", "no"], default="no")
    p.add_argument("--right", type=int, default=0)
    p.add_argument("--enters", type=int, default=PROBE_ENTERS)
    p.add_argument("--cycles", default=wgd.DEFAULT_CYCLES)
    args = ap.parse_args(argv)
    if args.cmd == "info":
        info(args.chapter)
        return 0
    if args.cmd == "write":
        write(args.chapter)
        return 0
    if args.chapter not in chapters():
        ap.error("--chapter takes %d..%d" % (chapters()[0], chapters()[-1]))
    if args.right and args.deploy == "no":
        ap.error("--right needs --deploy yes")
    plan = plan_for(args.chapter, Row(args.deploy == "yes", args.right, 1))
    return probe(plan, args.enters, args.cycles)


if __name__ == "__main__":
    sys.exit(main())
