#!/usr/bin/env python3
"""proto_func_io_cases.py -- PROTOTYPE (src-ghidra-refine 20): build the cases file for
proto_func_io_diff.java from REAL inputs, so the same bytes can be fed to the original and to
each rebuild variant:

  * the tile / RLE blit calls one frame of the original made (proto_speed_emu.java per-call
    log with every argument as a value, "v" kinds): every distinct source pointer becomes one
    case; the bytes behind it (and the remap table) are copied out of the ORIGINAL snapshot's
    RAM, the destination is redirected to a zeroed scratch region at --scratch;
  * every RLE stream is also run in the two other palette modes the function has (a value
    <= 0xFF = silhouette, > 0xFF = translucent; the values used are --sil / --tint);
  * fd2_save_compute_checksum on the real save file (fd2_game_files/FD2.SAV, its whole length);
  * fd2_apply_palette_remap_run on real bytes (the first passthrough tile's source bytes) with
    the remap table the frame used.
Input copies are written under workspace/src_ghidra_refine/asmalign/io/. Which argument is a
pointer and how many bytes to copy are decided here per function (see COPY); the source
pointers themselves come from the log, nothing is hardcoded about the game.

Usage: python tools/src_ghidra_refine/proto_func_io_cases.py <orig snap prefix> <calls log>
       [--scratch D00000] [--sil 45] [--tint 312]
"""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

ROOT = Path(__file__).resolve().parents[2]
IO = ROOT / "workspace" / "src_ghidra_refine" / "asmalign" / "io"
RAM_SIZE = 16 << 20
COPY = 0x10000            # bytes copied behind every source pointer (covers the overrunning
                          # streams: the remap blit's counter can wrap past one tile)
TABLE = 0x100             # a remap table
DST_LEN = 0x1C8 * 0x100   # destination region hashed (stride x 256 rows, past any overrun)
RLE_GLOBALS = "data_fd2_graphics_rle_blit_cur_width:2;data_fd2_graphics_rle_blit_remaining_rows:2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefix")
    ap.add_argument("calls")
    ap.add_argument("--scratch", default="D00000")
    ap.add_argument("--sil", default="45")
    ap.add_argument("--tint", default="312")
    a = ap.parse_args()
    ram = open(a.prefix + ".ram", "rb").read()
    IO.mkdir(parents=True, exist_ok=True)
    scratch = int(a.scratch, 16)
    zero = IO / "zero_dst.bin"
    zero.write_bytes(bytes(DST_LEN))

    def copy(addr, n):
        p = IO / ("m%08x_%x.bin" % (addr, n))
        if addr < RAM_SIZE:
            p.write_bytes(ram[addr:min(addr + n, RAM_SIZE)])
            return "%x:%s" % (addr, p)
        return None       # beyond guest RAM: every executable reads the emulator's zeros

    calls = {}
    for line in open(a.calls):
        if line.startswith("#"):
            continue
        fn, seq, frame, fp, ins, rep = line.rstrip("\n").split("\t")
        calls.setdefault(fn, []).append([int(x, 16) for x in fp.split(",")])
    cases = []
    dst = "%x:%s" % (scratch, zero)
    out = "%x:%x" % (scratch, DST_LEN)
    seen = set()
    first_tile = None
    for src, _, stride in calls.get("fd2_tile_blit_24x24_passthrough", []):
        if src in seen:
            continue
        seen.add(src)
        first_tile = first_tile if first_tile is not None or src >= RAM_SIZE else src
        cps = [c for c in (copy(src, COPY), dst) if c]
        cases.append(("pass_%x" % src, "fd2_tile_blit_24x24_passthrough",
                      "%x,%x,%x" % (src, scratch, stride), ";".join(cps), out, ""))
    seen = set()
    for src, _, stride, table in calls.get("fd2_tile_blit_24x24_remap", []):
        if (src, table) in seen:
            continue
        seen.add((src, table))
        cps = [c for c in (copy(src, COPY), copy(table, TABLE), dst) if c]
        cases.append(("remap_%x" % src, "fd2_tile_blit_24x24_remap",
                      "%x,%x,%x,%x" % (src, scratch, stride, table), ";".join(cps), out, ""))
    seen = set()
    for src, x, y, _, stride, op in calls.get("fd2_rle_blit_sprite", []):
        if src in seen:
            continue
        seen.add(src)
        cps = [c for c in (copy(src, COPY), dst) if c]
        for tag, mode in (("pass", op), ("sil", int(a.sil, 16)), ("tint", int(a.tint, 16))):
            cases.append(("rle_%x_%s" % (src, tag), "fd2_rle_blit_sprite",
                          "%x,%x,%x,%x,%x,%x" % (src, x, y, scratch, stride, mode),
                          ";".join(cps), out, RLE_GLOBALS))
    sav = (shared_cache.game_dir() / "FD2.SAV").read_bytes()
    sp = IO / "fd2_sav.bin"
    sp.write_bytes(sav)
    cases.append(("checksum_fd2sav", "fd2_save_compute_checksum", "%x,%x" % (scratch, len(sav)),
                  "%x:%s" % (scratch, sp), "%x:%x" % (scratch, len(sav)), ""))
    tables = sorted({t for *_, t in calls.get("fd2_tile_blit_24x24_remap", [])})
    if tables and first_tile is not None:
        cps = ";".join(c for c in (copy(first_tile, COPY), copy(tables[0], TABLE)) if c)
        n = 0x400
        cases.append(("palremap", "fd2_apply_palette_remap_run", "%x,%x,%x" % (tables[0], n, first_tile),
                      cps, "%x:%x" % (first_tile, n), ""))
    path = IO / "cases.tsv"
    with open(path, "w") as f:
        f.write("# name\tfunction\targs\tcopies\toutputs\tglobals\n")
        for c in cases:
            f.write("\t".join(c) + "\n")
    print("%d cases -> %s" % (len(cases), path))


if __name__ == "__main__":
    main()
