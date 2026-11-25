#!/usr/bin/env python3
"""townmenu.py -- town-menu macro for a story chapter: load the chapter's town-save slot, then walk
every (place, service) pair of the town once in a seed-shuffled order with random keys inside each
service, resting on the town's place menu between them. Open loop like macro.py: the macro never
looks at the game, it only models what its own keys do, and the original and the rebuild run the
very same schedule. It makes the shop, inn, status, save, revive and promotion functions enter
whole-game differential.

The input rules it models (src/field/chtrans.c, src/ui_menu/chintro.c):

  place menu   fd2_chapter_transition_menu: Left = cursor + 1, Right = cursor - 1, both wrapping
               over 0..4; Enter opens the place under the cursor; Esc and the other keys sent here
               are ignored. 0 tavern (fd2_run_chapter_intro_menu_typeB), 1 weapon shop, 2 exit,
               3 item shop (fd2_run_chapter_intro_menu_main), 4 church
               (fd2_run_chapter_intro_menu_typeC). The chapter's intro metadata entry (+1 cursor,
               +2 scan code) is a hotkey: that scan code read while the cursor equals +1 sets the
               cursor to 5, and Enter on 5 opens the mystery shop (menu_main). The cursor keeps its
               value when a place returns. The hotkey test comes after the arrows and before the
               Enter test, so a hotkey with the scan code of Esc or Enter would turn those keys
               into the hotkey; such a chapter is refused.
  service menu fd2_chapter_intro_menu_input_loop: the place's four-way menu starts at 0 on every
               entry into the place, Left / Right move it with wrap, Enter commits, Esc leaves the
               place. Shops: 0 buy, 1 sell, 2 equip, 3 give. Church: 0 status, 1 give, 2 revive,
               3 promote. Tavern: 0 status, 1 save, 2 load, 3 begin battle.

  schedule     load the town slot (town.load), then one ACTION per (place, service) pair, then a
               rest and one Esc:
  ACTION :=    +R left*n [sc_HOTKEY] enter right*j enter KEY*30 esc*8
               rest R ticks on the place menu (a checkpoint), Left until the cursor is on the
               place (from 5, one Left wraps it to 0 first), the hotkey for the mystery shop,
               Enter, Right*j to the service, Enter, 30 random keys, Esc*8 back to the place menu.

Each pair is visited once (tavern: status and save only; the mystery shop only when the chapter
has a hotkey), in an order the seed shuffles; the seed also draws the random keys. Why the macro
never leaves the town and always ends on the place menu: the exit (2) is never committed; the
random keys hold no Esc, and only Esc leaves a place's four-way loop, so they never reach the place
menu; every shop and church service is safe, so their random keys are Up / Down / Left / Right /
Enter; the tavern's are Up / Down / Enter, so with no Left / Right a service that returns early
leaves the four-way cursor on status or save and load / begin battle are never committed; every
service backs out on Esc (each select loop cancels, the yes/no typewriter returns -1, a
message closes on any key), so Esc*8 ends on the place menu and the spare Esc are ignored there.

Rests are only on the place menu, the one wait in town that draws no random numbers; every
service wait does (rebuild_info/verification.md). The yes/no typewriter
(fd2_text_dialog_typewriter_loop) stays open across arrows and paces its blink on BIOS ticks
across them, so a long run of keys it swallows makes the number of draws depend on per-key
processing time; a run of non-Enter random keys is therefore cut at MAX_RUN by a forced Enter.

Story chapters (category 0 in data_fd2_chapter_per_chapter_category_table), each chapter's town
slot and its hotkey are read at run time from FD2.LE (via the src/include/ address comments) and the
town saves (each slot's own chapter byte).

Usage:
  python tools/wgd/townmenu.py list
  python tools/wgd/townmenu.py write [--chapter N ...] [--seed 1]    tests/wgd/town_menu/chNN.sched
"""
from __future__ import annotations

import argparse
import random
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
import gen_battle_saves as gbs  # noqa: E402  (category table, src/include/, FD2.LE)
from expect import LEImage  # noqa: E402
import keyinj  # noqa: E402
import macro  # noqa: E402
import town  # noqa: E402

OUT_DIR = REPO / "tests" / "wgd" / "town_menu"
SEED = 1
LENGTH = 30                     # random keys inside a service
ESC = 8                         # Esc presses back to the place menu
MAX_RUN = 2                     # longest run of non-Enter random keys
TAVERN, WEAPONS, EXIT, ITEMS, CHURCH, MYSTERY = 0, 1, 2, 3, 4, 5
PLACES = 5                      # the place-menu cursor wraps over 0..4
NAMES = {TAVERN: "tavern", WEAPONS: "weapon shop", ITEMS: "item shop", CHURCH: "church",
         MYSTERY: "mystery shop"}
SERVICES = 4                    # four-way service menu
TAVERN_SERVICES = (0, 1)        # status, save
FULL = ("up", "down", "left", "right", "enter")
TAVERN_KEYS = ("up", "down", "enter")
# scan codes of the keys the macro sends on the place menu that the hotkey test could swallow
# (Esc 0x01, Enter 0x1C; the arrows are tested before the hotkey). Public PC/AT scan codes.
PLACE_MENU_SCANS = (0x01, 0x1C)
METADATA = re.compile(r"\bchapter_intro_metadata_entry\s+data_fd2_chapter_intro_metadata_table\[\s*(\d+)\s*\]"
                      r"[^\n]*?/\*\s*(0x[0-9A-Fa-f]+)")
METADATA_SIZE = re.compile(r"\bASSERT_SIZE\(\s*chapter_intro_metadata_entry\s*,\s*(\d+)\s*\)")


@dataclass(frozen=True)
class Town:
    chapter: int            # chapter number (GLOSSARY.md); chapter_id = chapter - 1
    save: Path              # the town save
    slot: int               # its slot holding the chapter
    hotkey: tuple           # (cursor, scan code) of the mystery-shop hotkey; scan 0 = none


def hotkey(chapter: int) -> tuple[int, int]:
    """(+1 cursor, +2 scan code) of the chapter's intro metadata entry. The table is indexed by
    chapter_id - 1 (fd2_get_chapter_intro_metadata_entry); its entry count and address come from
    its src/include/ declaration, its stride from the ASSERT_SIZE of its entry type."""
    m, s = METADATA.search(gbs.header_text()), METADATA_SIZE.search(gbs.header_text())
    if not m or not s:
        raise SystemExit("data_fd2_chapter_intro_metadata_table or the size of its entry type not "
                         "found in src/include/")
    entries, stride, base = int(m.group(1)), int(s.group(1)), int(m.group(2), 16)
    index = chapter - 2
    if not 0 <= index < entries:
        raise ValueError("CH%02d has no intro metadata entry" % chapter)
    e = LEImage(gbs.FD2_LE).read(base + index * stride, 3)
    return e[1], e[2]


def chapters() -> list[int]:
    """Story chapters a town save leads to (CH01 starts from the title's new game)."""
    idx = gbs.town_index()
    return [i + 1 for i, c in enumerate(gbs.chapter_category_table())
            if c == 0 and i in idx]


def town_for(chapter: int) -> Town:
    if chapter not in chapters():
        raise ValueError("CH%02d is not a story chapter with a town save" % chapter)
    path, slot = town.town_slot(chapter)
    hk = hotkey(chapter)
    if hk[1] and (hk[1] in PLACE_MENU_SCANS or not 0 <= hk[0] < PLACES):
        raise ValueError("CH%02d: hotkey %r breaks the place-menu model" % (chapter, hk))
    return Town(chapter, path, slot, hk)


def pairs(t: Town) -> list[tuple[int, int]]:
    """Every (place, service) the macro visits, in table order before the shuffle."""
    places = [WEAPONS, ITEMS, CHURCH] + ([MYSTERY] if t.hotkey[1] else [])
    return [(TAVERN, s) for s in TAVERN_SERVICES] + [
        (p, s) for p in places for s in range(SERVICES)]


def actions(t: Town, seed: int) -> list[tuple[int, int, list[str]]]:
    """(place, service, keys) of every action; the keys exclude the rest before them."""
    rng = random.Random(seed)
    order = pairs(t)
    rng.shuffle(order)
    cursor = 0
    out = []
    for place, service in order:
        keys = []
        if cursor == MYSTERY:
            keys.append("left")             # 5 + 1 > 4 wraps to 0
            cursor = 0
        target = t.hotkey[0] if place == MYSTERY else place
        keys += ["left"] * ((target - cursor) % PLACES)
        cursor = target
        if place == MYSTERY:
            keys.append("sc_%02x" % t.hotkey[1])
            cursor = MYSTERY
        if cursor == EXIT:
            raise AssertionError("the macro would commit the exit")
        keys.append("enter")
        keys += ["right"] * service + ["enter"]
        alphabet = TAVERN_KEYS if place == TAVERN else FULL
        run = 0
        for _ in range(LENGTH):
            k = "enter" if run >= MAX_RUN else rng.choice(alphabet)
            run = 0 if k == "enter" else run + 1
            keys.append(k)
        keys += ["esc"] * ESC
        out.append((place, service, keys))
    return out


def generate(t: Town, seed: int = SEED, quiet: int = macro.QUIET) -> str:
    lines = ["# CH%02d town-menu macro: %s, slot %d, seed %d, hotkey cursor %d scan %02X "
             "(tools/wgd/townmenu.py)" % (t.chapter, t.save.name, t.slot, seed, *t.hotkey),
             "gap=%d rest=%d" % (macro.GAP, quiet), " ".join(town.load(t.slot))]
    for place, service, keys in actions(t, seed):
        lines.append("+%d %s  # %s, service %d" % (quiet, " ".join(keys), NAMES[place], service))
    lines.append("+%d esc" % quiet)
    return "\n".join(lines) + "\n"


def load_len(t: Town) -> int:
    return len(keyinj.parse("gap=1 rest=1 " + " ".join(town.load(t.slot))).keys)


def sched_path(chapter: int) -> Path:
    return OUT_DIR / ("ch%02d.sched" % chapter)


def write(only=None, seed: int = SEED) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for ch in only or chapters():
        with open(sched_path(ch), "w", encoding="utf-8", newline="\n") as f:
            f.write(generate(town_for(ch), seed))
        print("wrote %s" % sched_path(ch).relative_to(REPO))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="story chapters, their town slot and hotkey")
    p = sub.add_parser("write", help="write tests/wgd/town_menu/chNN.sched")
    p.add_argument("--chapter", type=int, action="append")
    p.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args(argv)
    if args.cmd == "list":
        for ch in chapters():
            t = town_for(ch)
            sched = keyinj.parse(generate(t))
            print("CH%02d  %s slot %d  hotkey cursor %d scan %02X  %d actions  %d keys" % (
                ch, t.save.name, t.slot, *t.hotkey, len(pairs(t)), len(sched.keys)))
        return 0
    write(args.chapter, args.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
