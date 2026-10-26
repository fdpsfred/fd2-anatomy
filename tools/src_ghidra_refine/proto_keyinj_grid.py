#!/usr/bin/env python3
"""proto_keyinj_grid.py -- PROTOTYPE (src-ghidra-refine 13): thumbnail grid of a
proto_keyinj_run.py run's snapshot screens, one per distinct BIOS tick, labelled with the
tick (emulated time since KEYINJ.COM zeroed it) and the keys sent so far. For reading scene
timing (e.g. where each attract scene starts) by eye; it does not classify anything.

Output: workspace/src_ghidra_refine/stall/<tag>_grid.png
Usage:  python tools/src_ghidra_refine/proto_keyinj_grid.py <tag> [max_cells]
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_diff"))
import run_original as ro           # noqa: E402

BASE = ROOT / "workspace" / "src_ghidra_refine" / "stall"


def main():
    tag = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    t = json.loads((BASE / tag / "timeline.json").read_text(encoding="utf-8"))
    seen, cells = set(), []
    for s in t["snapshots"]:
        if "bios_tick" not in s or s["bios_tick"] in seen:
            continue
        try:
            px = ro.snapshot_screen(BASE / tag / "snap" / s["snap"])
        except Exception:
            continue
        seen.add(s["bios_tick"])
        cells.append((s, px))
        if len(cells) == limit:
            break
    cols = 8
    rows = (len(cells) + cols - 1) // cols
    grid = Image.new("L", (160 * cols, 112 * max(rows, 1)))
    for k, (s, px) in enumerate(cells):
        im = Image.frombytes("L", (320, 200), px).resize((160, 100))
        x, y = (k % cols) * 160, (k // cols) * 112
        grid.paste(im, (x, y))
        ImageDraw.Draw(grid).text((x + 2, y + 100), "tick %d  sent %d" % (
            s["bios_tick"], s.get("sent", -1)), fill=255)
    out = BASE / (tag + "_grid.png")
    grid.save(out)
    print(out, len(cells))


if __name__ == "__main__":
    main()
