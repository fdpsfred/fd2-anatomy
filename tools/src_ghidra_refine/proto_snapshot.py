#!/usr/bin/env python3
"""proto_snapshot.py -- PROTOTYPE (src-ghidra-refine 05): load a battle-start save in
the original FD2.EXE or in the rebuild, and take DOSBox-X full-machine snapshots, by
reusing tools/fd2_diff/run_original.py unchanged (same keys / timing as
verify_battle_saves.py). The rebuild run only swaps FD2.EXE in the staged game dir.

Output: workspace/src_ghidra_refine/snap/<side>_<tag>/snap/NNN.sav

Usage: python tools/src_ghidra_refine/proto_snapshot.py orig|rebuild <save.sav> <tag>
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_diff"))
import run_original as ro  # noqa: E402

REBUILD_EXE = ROOT / "workspace" / "src_ghidra_refine" / "build" / "out" / "FD2.EXE"

side, sav, tag = sys.argv[1], sys.argv[2], sys.argv[3]
assert side in ("orig", "rebuild")
ro.RUN_BASE = ROOT / "workspace" / "src_ghidra_refine" / "snap"
_stage = ro.stage


def stage(run_dir, s):
    game = _stage(run_dir, s)
    if side == "rebuild":
        shutil.copyfile(REBUILD_EXE, game / "FD2.EXE")
    return game


ro.stage = stage
# Open-loop autotype is timing-fragile: the attract's wall-clock length varies with emulation
# speed (cycles=max), so a fixed Enter may land on the title menu and pick START. For the
# rebuild the attract is skipped with Esc instead (any key skips it; the menu loop ignores
# Esc), then Up wraps from START to the 3rd entry (the menu wraps). The original keeps the
# key list verify_battle_saves.py uses.
keys = ["enter", "down", "down", "enter"] if side == "orig" else ["esc"] * 6 + ["up", "enter"]
sys.argv = [sys.argv[0], "--sav", sav, "--out", "%s_%s" % (side, tag),
            "--keys"] + keys + [
            "--wait", "8" if side == "rebuild" else "15", "--pace", "3", "--interval", "3",
            "--run", "50" if side == "rebuild" else "45"]
sys.exit(ro.main())
