#!/usr/bin/env python3
"""proto_snap_timing.py -- PROTOTYPE (src-ghidra-refine 13): per-snapshot timing and keyboard
facts of a tools/fd2_diff/run_original.py run (autotype-driven original).

For every snapshot:
  lag    emulated time of day minus host time of day, in seconds. DOSBox-X sets the BIOS
         tick (0040:006C) from the host clock at boot and then advances it in emulated
         time; the host time is the snapshot file's mtime (copied ~0.3 s after the slot
         was written, so +-1 s of noise). A falling lag = emulation slower than the host.
  head / tail   BIOS keyboard buffer pointers (0040:001A / 001C). INT 16h reads advance
         head; the game's buffer clear sets tail = head (head stays).
  8042   keyb.buffer of the 'Keyboard' component: the 8042 transmit ring, which keeps every
         scan code DOSBox-X has queued so far (make/break pairs) in order.
Prints a screen thumbnail grid (snap/timing_grid.png) labelled with the wall time.

Usage: python tools/src_ghidra_refine/proto_snap_timing.py workspace/fd2_diff/run/<out> [N]
"""
import datetime
import json
import os
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_diff"))
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import run_original as ro           # noqa: E402
from proto_keyinj_run import guest_ram  # noqa: E402

PIT_HZ = 1193182 / 65536            # BIOS tick rate (public PC/AT timer constant)


def ring(kb):
    """8042 transmit ring (uint16 x 96 at the start of the 'Keyboard' component), trimmed
    of the never-used tail."""
    words = struct.unpack_from("<96H", kb, 0)
    n = len(words)
    while n and words[n - 1] == 0:
        n -= 1
    return " ".join("%02x" % w for w in words[:n])


def main():
    run_dir = Path(sys.argv[1])
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    print("cycles=%s turbo=%s wait=%s pace=%s keys=%s" % (
        run.get("cycles"), run.get("turbo"), run["wait"], run["pace"], " ".join(run["keys"][:12])))
    shown = []
    for s in run["snapshots"][:limit]:
        p = run_dir / "snap" / s["snap"]
        try:
            z = zipfile.ZipFile(p)
            mem = guest_ram(z.read("Memory"))
            kb = z.read("Keyboard")
        except Exception:
            continue
        tick = struct.unpack_from("<I", mem, 0x46C)[0]
        head, tail = struct.unpack_from("<HH", mem, 0x41A)
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(p))
        host = mt.hour * 3600 + mt.minute * 60 + mt.second + mt.microsecond / 1e6
        print("t=%6.1f lag=%+5.1f head=%02x tail=%02x 8042=[%s]" % (
            s["t"], tick / PIT_HZ - host, head, tail, ring(kb)))
        shown.append(s)
    from PIL import Image, ImageDraw
    cols = 6
    rows = (len(shown) + cols - 1) // cols
    grid = Image.new("L", (214 * cols, 145 * max(rows, 1)))
    for k, s in enumerate(shown):
        im = Image.frombytes("L", (320, 200), ro.snapshot_screen(run_dir / "snap" / s["snap"]))
        grid.paste(im.resize((214, 134)), ((k % cols) * 214, (k // cols) * 145))
        ImageDraw.Draw(grid).text(((k % cols) * 214 + 2, (k // cols) * 145 + 134),
                                  "t %.1f" % s["t"], fill=255)
    out = run_dir / "snap" / "timing_grid.png"
    grid.save(out)
    print("grid:", out)


if __name__ == "__main__":
    main()
