#!/usr/bin/env python3
"""proto_wgd_macro.py -- PROTOTYPE (src-ghidra-refine 04): fixed-seed structured random battle
macro, emitted as a proto_keyinj_run.py schedule that BOTH the original and the rebuild run.

The macro never looks at game state (open loop); both sides get the same keys at the same
BIOS tick, so a wrong guess (illegal tile, no target) is just more identical input. Each
action is built from the battle input contract read from src/ui_menu/menu.c:

  idle wait (fd2_game_main_loop): Esc = pan to the next unacted player unit, Enter on a
      unit = its action loop, Enter on an empty tile = field command menu, G = no-op
  four-corner menus (fd2_settings_menu_input_step): Up/Left/Right/Down pick 0/1/2/3,
      Enter confirms, Esc cancels
  move / target (fd2_wait_for_action_target_input): arrows move, Enter confirms

ACTION := esc enter ARROWS(move) enter CORNER enter [SUBPICK enter] ARROWS(target) enter
          G*g esc esc  +QUIET
CORNER is weighted toward attack; SUBPICK (spell / item list) is a few Up/Down.
A turn ends by itself once every player unit has acted; the G run pushes enemy-phase
dialogs. After each action a QUIET gap gives a checkpoint keyed by keys-sent.

Usage:
  python tools/src_ghidra_refine/proto_wgd_macro.py --seed 1 --actions 30 > x.sched
"""
import argparse
import random

LOAD = "+60 esc*6 +36 up +18 enter +300"       # proto 13: load the battle save


def arrows(rng, lo, hi):
    out = []
    for _ in range(rng.randint(lo, hi)):
        out.append(rng.choice(["up", "down", "left", "right"]))
    return out


def action(rng, g, quiet):
    k = ["esc", "enter"] + arrows(rng, 0, 4) + ["enter"]
    corner = rng.choices(["up", "left", "right", "down"], weights=[5, 2, 1, 2])[0]
    k += [corner, "enter"]
    if corner in ("left", "right"):
        k += [rng.choice(["up", "down"]) for _ in range(rng.randint(0, 2))] + ["enter"]
    k += arrows(rng, 0, 2) + ["enter"]
    k += ["g"] * g + ["esc", "esc"]
    return " ".join(k) + " +%d" % quiet


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--actions", type=int, default=30)
    ap.add_argument("--g", type=int, default=40, help="G keys after each action")
    ap.add_argument("--quiet", type=int, default=200, help="ticks of rest after an action")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    parts = [LOAD] + [action(rng, args.g, args.quiet) for _ in range(args.actions)] + ["g"]
    print(" ".join(parts))


if __name__ == "__main__":
    main()
