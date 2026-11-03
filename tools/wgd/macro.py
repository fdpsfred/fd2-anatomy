#!/usr/bin/env python3
"""macro.py -- fixed-seed random battle menu macro: a key schedule (keyinj.py grammar) that loads a
battle-start save and then plays random actions without ever looking at the game state (open
loop). The original and the rebuild run the very same schedule.

Each action follows the battle input rules of src/ui_menu/menu.c:

  battle idle wait (fd2_game_main_loop): Esc pans the cursor to the next player unit that has not
      acted; Enter on a unit opens its action menu, on a tile with no unit the field command menu;
      G does nothing
  four-corner menus (fd2_settings_menu_input_step): Up / Left / Right / Down pick item 0 / 1 / 2 /
      3, Enter confirms, Esc cancels
  move and target selection: arrows move the cursor, Enter confirms

  ACTION := esc enter ARROW*0..4 enter CORNER enter [UPDOWN*0..2 enter] ARROW*0..2 enter
            g*G esc esc
  CORNER := up (attack, weight 5) | left (magic, 2) | right (item, 1) | down (item 3, 2)

The UPDOWN run picks a spell or an item and only follows the magic and item corners. A turn ends
by itself once every player unit has acted; the G run pages through the dialogs of the enemy
phase. Every action is followed by a rest of `quiet` ticks before the next one: the checkpoint
(keyinj.py). A wrong guess (an illegal tile, no target) is just more input both sides get.

Usage:
  python tools/wgd/macro.py --seed 1 [--keys 2000 | --actions 30] [-o FILE]
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keyinj  # noqa: E402

GAP = 1             # logical stream: each key goes in the tick after the previous one was read
# rest after an action, also the checkpoint threshold: long enough for two snapshots under turbo
# (rebuild_info/verification.md, the length of a rest window)
QUIET = 500
G_RUN = 40          # G keys after an action
# load the battle-start save at the title (Esc skips the intro wherever it is read, Up wraps the
# title cursor to the third entry, Enter loads FD2.SAV); the first action then rests at the first battle idle wait
LOAD = ["+60", "esc*6", "+36", "up", "+18", "enter"]
LOAD_KEYS = len(keyinj.parse("gap=1 rest=1 " + " ".join(LOAD)).keys)


def _arrows(rng: random.Random, lo: int, hi: int) -> list[str]:
    return [rng.choice(["up", "down", "left", "right"]) for _ in range(rng.randint(lo, hi))]


def action(rng: random.Random, g_run: int = G_RUN) -> list[str]:
    keys = ["esc", "enter"] + _arrows(rng, 0, 4) + ["enter"]
    corner = rng.choices(["up", "left", "right", "down"], weights=[5, 2, 1, 2])[0]
    keys += [corner, "enter"]
    if corner in ("left", "right"):
        keys += [rng.choice(["up", "down"]) for _ in range(rng.randint(0, 2))] + ["enter"]
    keys += _arrows(rng, 0, 2) + ["enter"]
    return keys + ["g"] * g_run + ["esc", "esc"]


def compact(keys: list[str]) -> str:
    """Key names as schedule text, runs of three or more written NAME*K."""
    out, i = [], 0
    while i < len(keys):
        j = i
        while j < len(keys) and keys[j] == keys[i]:
            j += 1
        out += ["%s*%d" % (keys[i], j - i)] if j - i >= 3 else keys[i:j]
        i = j
    return " ".join(out)


def generate(seed: int, keys: int | None = None, actions: int | None = None,
             g_run: int = G_RUN, quiet: int = QUIET) -> str:
    """Schedule text. Actions are added until there are `actions` of them, or until the schedule
    holds at least `keys` keys; one closing G follows the last rest."""
    if (keys is None) == (actions is None):
        raise ValueError("give exactly one of keys, actions")
    rng = random.Random(seed)
    lines = ["# random battle menu macro (tools/wgd/macro.py --seed %d %s)" % (
                 seed, "--keys %d" % keys if keys is not None else "--actions %d" % actions),
             "gap=%d rest=%d" % (GAP, quiet), " ".join(LOAD)]
    n_keys, n_act = LOAD_KEYS, 0
    while (n_act < actions) if actions is not None else (n_keys < keys):
        act = action(rng, g_run)
        lines.append("+%d %s" % (quiet, compact(act)))
        n_keys += len(act)
        n_act += 1
    lines.append("+%d g" % quiet)
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seed", type=int, required=True)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--keys", type=int, help="stop adding actions once this many keys")
    group.add_argument("--actions", type=int, help="exactly this many actions")
    ap.add_argument("-o", "--output", help="write here instead of stdout")
    args = ap.parse_args(argv)
    text = generate(args.seed, keys=args.keys, actions=args.actions)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
