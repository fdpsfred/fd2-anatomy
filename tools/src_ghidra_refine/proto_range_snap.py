#!/usr/bin/env python3
"""proto_range_snap.py -- PROTOTYPE (src-ghidra-refine 23): take one original-FD2.EXE
snapshot per battle-start save in a given screen state and read back the facts that show
whether the snapshot really is in that state, so timing counts are never taken on a
snapshot that silently sits somewhere else (e.g. the title screen).

States (key schedules, --stream, fixed 20000 cycles, turbo):
  idle   load the save and wait                    ("+60 esc*6 +36 up +18 enter +600 g")
  range  load, Esc (next unit), Enter (show range) ("... +300 esc +100 enter +600 g")
The load prefix is the one tickets 18/20 used for tests/saves/battle/chNN.sav
(NN = chapter number CH01..CH30; --ch and the per-chapter "ch" field use it too).

Per chapter: proto_keyinj_run.py -> last readable snapshot -> proto_snapmap.py
(<out>/<state>_chNN.ram/.layout.json, usable by proto_speed_emu.java), then from the RAM:
chapter id, play-active flag, keys read, BIOS tick (0x46C), battle tile map pointer, map
size, and how many map cells carry a movement-range marker (cell byte +3 != 0xFF; the
cell layout is the one src/save/save.c fd2_battle_reset_tile_transient_state resets).
Global addresses come from the src/include/ declarations at run time. Reports facts only.

Output: workspace/src_ghidra_refine/t23/<state>_sweep.json (+ the .ram/.layout.json pairs)
Usage:  python tools/src_ghidra_refine/proto_range_snap.py --state range [--ch 1-30] [--par 5]
"""
import argparse
import json
import re
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools" / "src_ghidra_refine"
sys.path.insert(0, str(TOOLS))
import proto_keyinj_run as kr   # noqa: E402  (guest_ram, PROGRESS)

OUT = ROOT / "workspace" / "src_ghidra_refine" / "t23"
STALL = ROOT / "workspace" / "src_ghidra_refine" / "stall"
EXE = shared_cache.game_dir() / "FD2.EXE"
INCLUDE = ROOT / "src" / "include"


def header_text():
    """Text of every src/include/*.h; the subsystem headers hold the global declarations."""
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(INCLUDE.glob("*.h")))
LOAD = "+60 esc*6 +36 up +18 enter"
SCHED = {"idle": LOAD + " +600 g",
         "range": LOAD + " +300 esc +100 enter +600 g"}


def gaddr(sym):
    m = re.search(r"\b%s\b[^\n]*?/\*\s*(0x[0-9A-Fa-f]+)" % re.escape(sym),
                  header_text())
    if not m:
        raise SystemExit("address of %s not in src/include/" % sym)
    return int(m.group(1), 16)


SYMS = {k: gaddr(k) for k in (
    "data_fd2_chapter_current_chapter_id", "data_fd2_ui_play_active_flag",
    "data_fd2_battle_tile_map_ptr", "data_fd2_battle_scene_tile_gfx_ptr")}


def last_snapshot(tag):
    snaps = sorted((STALL / tag / "snap").glob("*.sav"))
    for s in reversed(snaps):
        try:
            zipfile.ZipFile(s).read("Memory")
            return s
        except Exception:       # DOSBox-X still writing it when the run was killed
            continue
    raise SystemExit("%s: no readable snapshot" % tag)


def one(state, ch, flat):
    tag = "t23_%s_ch%02d" % (state, ch)
    sav = ROOT / "tests" / "saves" / "battle" / ("ch%02d.sav" % ch)
    r = subprocess.run([sys.executable, str(TOOLS / "proto_keyinj_run.py"), "--guest", "orig",
                        "--sav", str(sav), "--tag", tag, "--cycles", "fixed 20000", "--turbo",
                        "--stream", "--sched", SCHED[state], "--run", "25"],
                       capture_output=True, text=True)
    if r.returncode:
        return {"ch": ch, "error": r.stderr[-400:]}
    snap = last_snapshot(tag)
    pre = OUT / ("%s_ch%02d" % (state, ch))
    r = subprocess.run([sys.executable, str(TOOLS / "proto_snapmap.py"), str(EXE), str(flat),
                        str(snap), str(pre)], capture_output=True, text=True)
    if r.returncode:
        return {"ch": ch, "error": r.stderr[-400:]}
    lay = json.load(open(str(pre) + ".layout.json"))
    ram = open(str(pre) + ".ram", "rb").read()

    def rt(va):
        o = [o for o in lay["objects"] if o["static_base"] <= va < o["static_base"] + o["size"]][0]
        return o["runtime_base"] + va - o["static_base"]

    def u32(off):
        return int.from_bytes(ram[off:off + 4], "little")

    tm = u32(rt(SYMS["data_fd2_battle_tile_map_ptr"]))
    row = {"ch": ch, "snap": snap.name,
           "chapter_id": u32(rt(SYMS["data_fd2_chapter_current_chapter_id"])),
           "play_active": ram[rt(SYMS["data_fd2_ui_play_active_flag"])],
           "keys_read": int.from_bytes(ram[kr.PROGRESS:kr.PROGRESS + 2], "little"),
           "bios_tick": u32(0x46C),
           "tile_map_ptr": hex(tm),
           "tile_gfx_ptr": hex(u32(rt(SYMS["data_fd2_battle_scene_tile_gfx_ptr"])))}
    if 0x1000 <= tm < len(ram) - 4:
        w, h = (int.from_bytes(ram[tm + k:tm + k + 2], "little") for k in (0, 2))
        cells = [ram[tm + 4 + i * 4 + 3] for i in range(w * h)]
        row.update(map_w=w, map_h=h, marked=sum(1 for c in cells if c != 0xFF))
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", choices=sorted(SCHED), required=True)
    ap.add_argument("--ch", default="1-30", help="chapter number range")
    ap.add_argument("--par", type=int, default=5)
    a = ap.parse_args()
    lo, hi = (int(x) for x in a.ch.split("-")) if "-" in a.ch else (int(a.ch),) * 2
    OUT.mkdir(parents=True, exist_ok=True)
    flat = OUT / "orig_flat.bin"
    if not flat.exists():
        subprocess.run([sys.executable, str(TOOLS / "proto_le_flatten.py"), str(EXE), str(flat)],
                       check=True, capture_output=True)
    chs = list(range(lo, hi + 1))
    with ThreadPoolExecutor(a.par) as ex:
        rows = list(ex.map(lambda c: one(a.state, c, flat), chs))
    for i, r in enumerate(rows, 1):
        print("%d/%d %s" % (i, len(rows), json.dumps(r)))
    json.dump(rows, open(OUT / ("%s_sweep.json" % a.state), "w"), indent=1)


if __name__ == "__main__":
    main()
