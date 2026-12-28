#!/usr/bin/env python3
"""endturn.py -- 'end turn only' battle schedules: load a battle-start save, then at every turn
end the player phase without acting and page through the enemy phase, for a given number of
turns. Open loop like macro.py; the original and the rebuild run the same schedule.

A turn (the battle input rules of src/ui_menu/menu.c and src/ui_menu/cursor.c):

  +QUIET  rest at the first idle wait of the turn (the checkpoint)
  V*(h-1) H*(w-1)   cursor to a map corner: the cursor stops at the map edge, so h-1 / w-1
                    presses reach it from anywhere on a w x h map
  enter   on a tile with no unit: the field command menu
  down enter enter  its item 3 (end turn), confirm Yes
  g*G_RUN           page through the dialogs of the enemy phase (G does nothing at an idle wait)

V / H are up or down / left or right by the corner. Which corner, and how many turns, are
decided per chapter by whoever writes tests/wgd/end_turn.tsv (on a corner a unit stands on,
Enter opens that unit's menu or status screen instead); `probe` runs the original once and
reports every checkpoint so that the decision can be read off. The map size comes from
FDFIELD.DAT entry chapter_id * 3 + 0 (resource_info/fdfield.md: byte 0 width, byte 2 height).

Usage:
  python tools/wgd/endturn.py write [--chapter N ...]          tests/wgd/end_turn/chNN.sched
  python tools/wgd/endturn.py probe --chapter N --corner nw --turns 20
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import macro  # noqa: E402
import snapshot as S  # noqa: E402
import wgd  # noqa: E402

REPO = HERE.parents[1]
FDFIELD = shared_cache.game_dir() / "FDFIELD.DAT"
TABLE = REPO / "tests" / "wgd" / "end_turn.tsv"
OUT_DIR = REPO / "tests" / "wgd" / "end_turn"
SAVES = REPO / "tests" / "saves" / "battle"
G_RUN = 60
CORNERS = {"nw": ("up", "left"), "ne": ("up", "right"), "sw": ("down", "left"),
           "se": ("down", "right")}


def map_size(chapter: int, fdfield: bytes | None = None) -> tuple[int, int]:
    """(width, height) of chapter NN's battle map (chapter number, 1-based)."""
    entry = S.fdfield_entry(fdfield if fdfield is not None else FDFIELD.read_bytes(),
                            (chapter - 1) * 3)
    if len(entry) < 4:
        raise ValueError("FDFIELD.DAT has no battle map for CH%02d" % chapter)
    return entry[0], entry[2]


def generate(chapter: int, corner: str, turns: int, quiet: int = macro.QUIET,
             fdfield: bytes | None = None) -> str:
    if corner not in CORNERS:
        raise ValueError("corner must be one of %s" % ", ".join(CORNERS))
    w, h = map_size(chapter, fdfield)
    v, hz = CORNERS[corner]
    turn = "+%d %s*%d %s*%d enter down enter enter g*%d" % (quiet, v, h - 1, hz, w - 1, G_RUN)
    lines = ["# CH%02d end turn only, %d turns, cursor to the %s corner of the %dx%d map "
             "(tools/wgd/endturn.py)" % (chapter, turns, corner, w, h),
             "gap=%d rest=%d" % (macro.GAP, quiet), " ".join(macro.LOAD)]
    lines += [turn] * turns
    lines.append("+%d g" % quiet)
    return "\n".join(lines) + "\n"


def read_table(path: Path = TABLE) -> dict:
    """chapter -> (corner, turns) from end_turn.tsv (columns chapter, corner, turns, note)."""
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.reader((ln for ln in f if not ln.startswith("#")), delimiter="\t"):
            if not row:
                continue
            if len(row) != 4 or int(row[0]) in out or row[1] not in CORNERS or int(row[2]) < 1:
                raise ValueError("%s: bad or repeated row %r" % (path, row))
            out[int(row[0])] = (row[1], int(row[2]))
    return out


def sched_path(chapter: int) -> Path:
    return OUT_DIR / ("ch%02d.sched" % chapter)


def write(chapters=None) -> None:
    table = read_table()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for ch, (corner, turns) in sorted(table.items()):
        if chapters and ch not in chapters:
            continue
        with open(sched_path(ch), "w", encoding="utf-8", newline="\n") as f:
            f.write(generate(ch, corner, turns))
        print("wrote %s" % sched_path(ch).relative_to(REPO))


def probe(chapter: int, corner: str, turns: int, cycles: str) -> None:
    """Run the original once and print, per checkpoint, the turn, play-active flag, chapter, end
    code and RNG seed of its settled state (or its status)."""
    case = "endturn_probe_ch%02d" % chapter
    sched = wgd.WORK / case / "probe.sched"
    sched.parent.mkdir(parents=True, exist_ok=True)
    sched.write_text(generate(chapter, corner, turns), encoding="utf-8")
    wgd.run_side(case, "orig", SAVES / ("ch%02d.sav" % chapter), sched,
                 wgd.dosrun.ORIGINAL_EXE, None, cycles, True)
    cps = json.loads((wgd.WORK / case / "orig" / "checkpoints.json").read_text(
        encoding="utf-8"))["checkpoints"]
    for k in sorted(cps, key=int):
        c = cps[k]
        if "state" not in c:
            print("k=%5s  %s" % (k, c["status"]))
            continue
        st = c["state"]
        print("k=%5s  %-9s turn %3d active %d chapter %2d end %3d seed %04x units %d" % (
            k, c["status"], st[S.TURN], st[S.ACTIVE], st[S.CHAPTER], st[S.END], st[S.SEED],
            st[S.COUNT]))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("write", help="write tests/wgd/end_turn/chNN.sched from end_turn.tsv")
    p.add_argument("--chapter", type=int, action="append")
    p = sub.add_parser("probe", help="run the original once and report the checkpoints")
    p.add_argument("--chapter", type=int, required=True)
    p.add_argument("--corner", required=True, choices=sorted(CORNERS))
    p.add_argument("--turns", type=int, required=True)
    p.add_argument("--cycles", default=wgd.DEFAULT_CYCLES)
    args = ap.parse_args(argv)
    if args.cmd == "write":
        write(args.chapter)
    else:
        probe(args.chapter, args.corner, args.turns, args.cycles)
    return 0


if __name__ == "__main__":
    sys.exit(main())
