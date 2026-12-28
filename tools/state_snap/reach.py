#!/usr/bin/env python3
"""reach.py -- which timing-sensitive and calculation functions the two battle snapshots of
tools/emu/battlesnap.py (idle, range) call, measured on the original; the rest need a state
snapshot taken to order (state_snap.py).

Every function a judge's record (rebuild_info/records/functions/) calls timing-sensitive or a
calculation function is tracked (tools/timing, fingerprint seq) while the original runs, from each
of its battle snapshots (every chapter, both states), the per-tick work of the loop the game rests
in (REACH), and every count spec of tests/timing that starts from battle snapshots only. A function counts as entered when CallCount.java logs a call of it (a
returned one, or one still open when the driver stopped): the per-function instruction counts are
not used, since they credit each instruction to the nearest entry below it and Watcom functions
jump into epilogues shared with other functions. Then NoCallers.java tells which of them the
original's reference graph can never reach.

Output in workspace/state_snap/reach/: found.json (source -> function -> snapshots), the
no_callers.tsv of NoCallers.java, reach.json and reach.tsv (one row per function).

Usage:
  python tools/state_snap/reach.py [--chapters 1-30]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "emu"))
sys.path.insert(0, str(REPO / "tools" / "timing"))
import emu as E  # noqa: E402
import frames as FR  # noqa: E402
import timing as T  # noqa: E402

ORIG = "orig"
WORK = REPO / "workspace" / "state_snap"


# The game rests in a different loop in each battle snapshot (its call chain, frames.py): the
# drivers below are each loop's per-tick work, read off the original's asm.
#   idle: fd2_game_main_loop > fd2_wait_for_input_with_idle (0x11AA8). Each pass calls
#     fd2_update_palette_cycle_anim, and on a new BIOS tick fd2_composite_battle_frame(0); it
#     compares the tick with a global the snapshot's last pass stored, so a call of the loop itself
#     would usually skip the frame: the two calls are driven instead.
#   range: fd2_player_action_menu_loop > fd2_wait_input_with_status_panel_repaint(char_idx)
#     (0x18B84). Its last tick lives in ESI, which a driver call enters as 0, so the first pass
#     repaints the whole frame (tile map, cursor, characters, status panel, terrain panel, copy to
#     the screen); the keyboard check reads the BIOS buffer (0x10620, no INT), which is empty, so
#     the loop then spins on fd2_update_palette_cycle_anim until the step limit. char_idx is the
#     argument the snapshot's own call passed.
REACH = {
    "idle": ("fd2_wait_for_input_with_idle",
             "call fd2_update_palette_cycle_anim\ncall fd2_composite_battle_frame 0\n"
             "maxsteps 20000000\n"),
    "range": ("fd2_wait_input_with_status_panel_repaint",
              "call fd2_wait_input_with_status_panel_repaint "
              "frame:fd2_wait_input_with_status_panel_repaint:0\nmaxsteps 1500000\n"),
}


def with_tracks(text: str, targets: list) -> str:
    """A timing spec's block with every target function tracked (fingerprint: seq) that it does
    not already track, stub or mark."""
    m = re.search(r"^```timing\n(.*?)^```", text, re.S | re.M)
    taken = set()
    for raw in m.group(1).splitlines():
        f = raw.split("#", 1)[0].split()
        if len(f) >= 2 and f[0] in ("track", "marker", "stub"):
            taken.add(f[1])
    extra = "".join("track %s seq\n" % fn for fn in targets if fn not in taken)
    return "```timing\n%s%s```\n" % (m.group(1), extra)


def reach_spec(state: str, chs: list, targets: list):
    text = "```timing\nsnapshots %s %s\n%s```\n" % (
        state, ",".join(map(str, chs)), REACH[state][1])
    return T.parse_spec(with_tracks(text, targets), "reach " + state)


def existing_specs() -> list:
    """The count specs of tests/timing that start from the battle snapshots only (a spec on a
    state snapshot taken to order is no evidence of what the battle snapshots call)."""
    out = []
    for p in sorted((REPO / "tests" / "timing").glob("*.md")):
        if p.name == "_index.md":
            continue
        spec = T.parse_spec(p.read_text(encoding="utf-8"), str(p))
        if all(state in T.STATES for state, _ in spec.snapshots):
            out.append(p)
    return out


def judged() -> dict:
    """function -> set of kinds ('timing', 'calc', 'asm') from the judges' function records
    (rebuild_info/records/functions/): the section's first item reads '是'."""
    out = {}
    sections = {"時序敏感": "timing", "計算類函式": "calc", "手寫組語函式": "asm"}
    for p in sorted((REPO / "rebuild_info" / "records" / "functions").glob("*.md")):
        if p.name == "_index.md":
            continue
        t = p.read_text(encoding="utf-8")
        kinds = set()
        for title, kind in sections.items():
            m = re.search(r"^## %s\n+- (.)" % title, t, re.M)
            if m is None:
                raise ValueError("%s: no %s section" % (p, title))
            if m.group(1) == "是":
                kinds.add(kind)
        out[p.stem] = kinds
    return out


def entered(out_dir: Path) -> dict:
    """function -> [snapshot] from CallCount outputs: a tracked function is entered when it has a
    C line (a call that returned) or an O line (a call still open when the driver stopped)."""
    got = {}
    for p in sorted(out_dir.glob("*.orig.tsv")):
        snap = p.name.split(".")[0]
        for line in p.read_text(encoding="utf-8").splitlines():
            f = line.split("\t")
            fn = f[3] if f[0] == "C" else f[2] if f[0] == "O" else None
            if fn and snap not in got.setdefault(fn, []):
                got[fn].append(snap)
    return got


def reach(chs: list, out_dir: Path = WORK / "reach") -> dict:
    """Run the per-tick drivers on the original's battle snapshots, and every count spec
    existing_specs() gives on the original, each tracking every timing-sensitive and calculation function;
    -> {source: {function: [snapshots it was entered in]}}."""
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = sorted(fn for fn, k in judged().items() if k & {"timing", "calc"})
    found = {}
    # the original's battle snapshots of every chapter used here (the given ones and those of the
    # specs), from the shared cache: nothing is assumed to be in this checkout's workspace
    need = set(chs)
    for p in existing_specs():
        need |= {ch for _, ch in T.parse_spec(p.read_text(encoding="utf-8"), str(p)).snapshots}
    failed = T.snap(sorted(need), [ORIG])
    if failed:
        raise RuntimeError("original battle snapshots failed: %s" % failed)
    sides = {ORIG: T.stored_side(ORIG, T.SNAP, "timing.py snap")}
    syms = T.side_symbols(sides, out_dir)
    for state, (loop_fn, _) in REACH.items():
        spec = reach_spec(state, chs, targets)
        for _, ch in spec.snapshots:            # the loop the drivers stand for is the one run
            sn = T.Snap(ORIG, state, ch, sides[ORIG][0], syms[ORIG])
            if loop_fn not in FR.on_stack(sn.frames()):
                raise RuntimeError("%s: %s is not on the call chain (%s)" % (
                    T.snap_name(state, ch), loop_fn, " > ".join(FR.on_stack(sn.frames()))))
        T.count(spec, [ORIG], out_dir / ("frame_" + state))
        found["frame:" + state] = entered(out_dir / ("frame_" + state))
    for p in existing_specs():
        spec = T.parse_spec(with_tracks(p.read_text(encoding="utf-8"), targets), str(p))
        T.count(spec, [ORIG], out_dir / ("spec_" + p.stem))
        found["spec:" + p.stem] = entered(out_dir / ("spec_" + p.stem))
    (out_dir / "found.json").write_text(json.dumps(found, indent=1), encoding="utf-8")
    return found


def no_callers(targets: list, out: Path) -> dict:
    """function -> {entry, refs, reachable, callers, raw} from NoCallers.java on the original."""
    out = out.resolve()         # Ghidra writes the file, from its own working directory
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    console = E.post_script(HERE / "NoCallers.java", "%s %s" % (out.as_posix(), ",".join(targets)))
    if "NoCallers names=" not in console:
        raise RuntimeError("NoCallers.java did not complete: %s" % console[-800:])
    res = {}
    for line in out.read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0] != "N" or len(f) != 7:
            raise ValueError("bad NoCallers line %r" % line)
        res[f[1]] = {"entry": f[2], "refs": int(f[3]), "reachable": f[4] == "1",
                     "callers": [] if f[5] == "-" else f[5].split(","),
                     "raw": [] if f[6] == "-" else f[6].split(",")}
    return res


def reach_table(found: dict, kinds: dict, graph: dict) -> list:
    """One row per timing-sensitive or calculation function: its kinds, the sources that entered
    it (frame:idle / frame:range with the number of snapshots, spec:NAME) and whether the
    reference graph proves it unreachable (no path from a root and no raw pointer to it)."""
    rows = []
    for fn in sorted(f for f, k in kinds.items() if k & {"timing", "calc"}):
        srcs = ["%s(%d)" % (s, len(d[fn])) for s, d in found.items() if fn in d]
        g = graph[fn]
        rows.append({"function": fn, "kinds": sorted(kinds[fn]), "entered": srcs,
                     "unreachable": not g["reachable"] and not g["raw"],
                     "callers": g["callers"], "raw": g["raw"]})
    return rows


def print_reach(rows: list, out: Path) -> None:
    lines = ["function\tkinds\tentered_by\tunreachable\tcallers"]
    for r in rows:
        lines.append("\t".join([r["function"], ",".join(r["kinds"]), " ".join(r["entered"]) or "-",
                                "yes" if r["unreachable"] else "no",
                                ",".join(r["callers"]) or "-"]))
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for kind in ("timing", "calc"):
        sub = [r for r in rows if kind in r["kinds"]]
        miss = [r for r in sub if not r["entered"]]
        print("%s: %d functions, %d entered by the battle snapshots, %d not (%d of them "
              "unreachable in the original)" % (kind, len(sub), len(sub) - len(miss), len(miss),
                                                sum(r["unreachable"] for r in miss)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--chapters", default="1-30")
    a = ap.parse_args(argv)
    out = WORK / "reach"
    found = reach(E.chapters(a.chapters), out)
    kinds = judged()
    targets = sorted(f for f, k in kinds.items() if k & {"timing", "calc"})
    rows = reach_table(found, kinds, no_callers(targets, out / "no_callers.tsv"))
    (out / "reach.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print_reach(rows, out / "reach.tsv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
