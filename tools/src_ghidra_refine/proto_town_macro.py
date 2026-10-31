#!/usr/bin/env python3
"""proto_town_macro.py -- PROTOTYPE (src-ghidra-refine 22): fixed-seed, state-blind town-menu
macro for a story chapter, as a proto_keyinj_run.py --stream schedule.

The macro never looks at the game. It only models what the keys it sends do, from the input
contract in src/:

  load      title -> LOAD -> town-save slot (esc*6 down enter down*slot enter, as
            src-ghidra-refine 11), then a rest on the town location menu.
  location  fd2_chapter_transition_menu (src/field/chtrans.c): Left = cursor+1, Right =
            cursor-1, both wrapping over 0..4; Enter opens the location under the cursor;
            Esc and every other key are ignored there. 0 tavern (typeB), 1 weapons
            (main, state 1), 2 exit, 3 items (main, state 3), 4 church (typeC). The
            chapter's metadata hotkey (+2 scancode) sets the cursor to 5 when the cursor
            equals metadata +1; Enter on 5 opens the mystery shop (main, state 5). The
            cursor keeps its value when a location returns.
  service   fd2_chapter_intro_menu_input_loop (src/ui_menu/chintro.c): the 4-way menu of
            the location starts at 0 on every entry; Left/Right move it with wrap, Enter
            commits, Esc leaves the location. Shops: 0 buy, 1 sell, 2 equip, 3 give.
            Church: 0 status, 1 give, 2 revive, 3 promote. Tavern: 0 status, 1 save,
            2 load, 3 begin battle.
  action    walk the location cursor to a location (Left only), Enter, Right*j to a service,
            Enter, then L random keys inside the service, then Esc*M back to the location
            menu, then a rest there. Each round visits every (location, service) pair once
            in a seed-shuffled order (tavern: status and save only; the mystery shop only
            when the chapter has a hotkey); the seed also draws the random keys.

Safety by construction: the exit (2) is never committed, so the town is never left. The
random keys never contain Esc, so they can never leave the location (only Esc cancels its
4-way loop) and never reach the location menu. In shops and the church every 4-way option is
safe, so the random set is up/down/left/right/enter. In the tavern only status and save are
chosen and the random set is up/down/enter: without Left/Right a service that returns early
leaves the 4-way cursor where it was, so load and begin battle are never committed.
Every service backs out on Esc (cancel in every select loop, -1 from the yes/no typewriter,
any key on an acknowledge wait), so Esc*M with M above the deepest nesting ends on the
location menu; spare Esc are read and ignored there.

Rests are only on the location menu: it is the one wait in town that does not draw random
numbers (every service wait goes through fd2_wait_input_with_chapter_dialog_blink /
fd2_wait_for_input_dialog_with_blink / the typewriter, which draw on elapsed time). Macro keys
use the --gap delay (run with --gap 1), so each key is queued right after the previous read.
The two blink waits restart their countdown on every call (one call per key), so a key queued
a tick after the previous read never lets them draw. The yes/no typewriter
(fd2_text_dialog_typewriter_loop, src/dialog/dialog.c) is one call that stays open across
Left/Right/Up/Down and steps its portrait-blink pace on BIOS ticks, so ticks accumulate over the
keys it swallows and a long run of them makes the draw count depend on per-key processing time
(six arrows in a sell confirm drew once more on the rebuild than on the original).
Hence a random run of non-Enter keys is cut at MAX_RUN by a forced Enter.

Story chapters (data_fd2_chapter_per_chapter_category_table == 0), the town-save slot and the
metadata hotkey are read from the real files at run time (FD2.LE via the globals.h address
comments, tests/saves/town/*.sav via each slot's chapter byte).

Usage:
  python tools/src_ghidra_refine/proto_town_macro.py --chapter 1 --seed 1 --rounds 1 \
      --len 30 --esc 8 --out workspace/src_ghidra_refine/ng/tm_c1_s1.sched
  python tools/src_ghidra_refine/proto_town_macro.py --list
"""
import argparse
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_play"))
import gen_battle_saves as gbs       # noqa: E402  (town_index, chapter_category_table)
from expect import LEImage           # noqa: E402
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import proto_keyinj_run as kr        # noqa: E402  (parse_sched)

META_STRIDE = 31                     # chapter_intro_metadata_entry (src/table/chtab3.c)
REST = 400                           # ticks of the rest window on the location menu
TAVERN, WEAPONS, EXIT, ITEMS, CHURCH, MYSTERY = 0, 1, 2, 3, 4, 5
FULL = ["up", "down", "left", "right", "enter"]
TAVERN_KEYS = ["up", "down", "enter"]
MAX_RUN = 2                          # longest run of non-Enter random keys (see docstring)


def metadata(chapter):
    """(hotkey state, hotkey scancode) of the chapter's intro metadata entry; the accessor
    fd2_get_chapter_intro_metadata_entry indexes the table by chapter_id - 1."""
    m = re.search(r"data_fd2_chapter_intro_metadata_table\b[^\n]*?/\*\s*(0x[0-9A-Fa-f]+)",
                  gbs.GLOBALS_H.read_text(encoding="utf-8"))
    if not m:
        raise SystemExit("metadata table address not found in globals.h")
    e = LEImage(gbs.FD2_LE).read(int(m.group(1), 16) + (chapter - 1) * META_STRIDE, 3)
    return e[1], e[2]


def build(chapter, seed, rounds, length, esc):
    cat = gbs.chapter_category_table()
    if cat[chapter] != 0:
        raise SystemExit("chapter %d is a battle chapter (category %d): no town" % (chapter, cat[chapter]))
    idx = gbs.town_index()
    if chapter not in idx:
        raise SystemExit("no town save holds chapter %d" % chapter)
    sav, slot = idx[chapter]
    hk_state, hk_scan = metadata(chapter)
    rng = random.Random(seed)
    toks = ["+60", "esc*6", "+36", "down", "+18", "enter", "+18"]
    toks += (["down*%d" % slot] if slot else []) + ["enter"]
    cursor = 0
    plan = []
    combos = [(TAVERN, s) for s in (0, 1)] + [(loc, s) for loc in (
        [WEAPONS, ITEMS, CHURCH] + ([MYSTERY] if hk_scan else [])) for s in range(4)]
    order = []
    for _ in range(rounds):
        r = list(combos)
        rng.shuffle(r)
        order += r
    for loc, service in order:
        keys = []
        if cursor == 5:
            keys += ["left"]                 # Left from 5: 6 > 4 wraps to 0
            cursor = 0
        target = hk_state if loc == MYSTERY else loc
        keys += ["left"] * ((target - cursor) % 5)
        cursor = target
        if loc == MYSTERY:
            keys += ["sc_%02x" % hk_scan]    # cursor == metadata +1: the hotkey sets 5
            cursor = 5
        assert cursor != EXIT
        keys += ["enter"]
        keys += ["right"] * service + ["enter"]
        alphabet = TAVERN_KEYS if loc == TAVERN else FULL
        run = 0
        for _ in range(length):
            k = "enter" if run >= MAX_RUN else rng.choice(alphabet)
            run = 0 if k == "enter" else run + 1
            keys.append(k)
        keys += ["esc"] * esc
        plan.append((loc, service))
        toks += ["+%d" % REST] + keys
    toks += ["+%d" % REST, "esc"]
    return " ".join(toks), sav, slot, plan, (hk_state, hk_scan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true", help="print story chapters and their town save")
    ap.add_argument("--chapter", type=int, help="0-based chapter_id of a story chapter")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--rounds", type=int, default=1,
                    help="each round visits every (location, service) once, seed-shuffled")
    ap.add_argument("--len", type=int, default=30, help="random keys inside each service")
    ap.add_argument("--esc", type=int, default=8)
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.list:
        cat, idx = gbs.chapter_category_table(), gbs.town_index()
        for ch in range(30):
            if cat[ch] == 0:
                where = idx.get(ch)
                print("chapter_id %2d (CH%02d)  %s" % (ch, ch + 1, "%s slot %d" % (
                    where[0].name, where[1]) if where else "no town save"))
        return 0
    sched, sav, slot, plan, hk = build(args.chapter, args.seed, args.rounds, args.len, args.esc)
    print("sav %s slot %d  hotkey state %d scancode %02x" % (sav.relative_to(ROOT), slot, *hk))
    print("plan (location, service): %s" % plan)
    print("keys: %d" % len(kr.parse_sched(sched, 1)))
    if args.out:
        Path(args.out).write_text(sched, encoding="utf-8")
    else:
        print(sched)
    return 0


if __name__ == "__main__":
    sys.exit(main())
