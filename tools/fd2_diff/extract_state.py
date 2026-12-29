#!/usr/bin/env python3
"""extract_state.py -- read FD2 state globals out of a DOSBox-X save-state of
the UNMODIFIED original ~FD2.EXE, in the same 16-int32 layout as the replay
harness capture.c ST dump, for the original-vs-rebuild state differential.

How it works: the original runs under DOS4GW (paged, relocated). We locate the
DGROUP data segment inside the save-state 'Memory' component by a read-only
CONST string signature -> that yields DGROUP's physical base for THIS run (a
runtime value, derived per-run, never hardcoded). Each scalar global is then
read at base + its link-time vaddr.

The capture.c header order is the contract (HDR_GLOBALS); each global's
link-time vaddr, width and signedness come from its declaration in
src/include/ (the address comment and the declared type), read at import.
"""
import argparse
import re
import struct
import zipfile
from pathlib import Path

# DGROUP CONST anchor: read-only bytes at link vaddr 0x50004, so they appear
# verbatim in the running original's RAM; their physical offset fixes DGROUP.
DG_ANCHOR = b" Out of Memory !!!\n\x00rb\x00FD2.SAV"
DG_ANCHOR_VADDR = 0x50004
DG_LO, DG_HI = 0x50000, 0x60000          # DGROUP vaddr span; >=0x60000 = FAR_DATA

# capture.c ST header order: the data_fd2_ globals without the prefix; None is the reserved slot.
HDR_GLOBALS = [
    "chapter_current_chapter_id", "battle_end_code", "battle_turn_counter",
    "battle_runtime_char_count", "shared_party_total_gold",
    "battle_cursor_world_x", "battle_cursor_world_y", "battle_cursor_screen_x",
    "battle_cursor_screen_y", "battle_view_window_origin_x", "battle_view_window_origin_y",
    "shared_rng_seed",                                    # FAR_DATA: not read (base not located)
    "battle_ai_best_physical_score", "battle_ai_best_spell_score", "battle_ai_best_item_score",
    None,
]
INT_TYPES = {"int8": (1, True), "uint8": (1, False), "int16": (2, True), "uint16": (2, False),
             "int32": (4, True), "uint32": (4, False)}
INCLUDE = Path(__file__).resolve().parents[2] / "src" / "include"


def header_text():
    """Text of every src/include/*.h; the subsystem headers hold the global declarations."""
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(INCLUDE.glob("*.h")))


def header_layout(text=None):
    """[(name, vaddr, size, signed)] in capture.c order, from the src/include/ declarations."""
    text = header_text() if text is None else text
    out = []
    for name in HDR_GLOBALS:
        if name is None:
            out.append(("reserved", None, 0, False))
            continue
        m = re.search(r"\bextern\s+(\w+)\s+data_fd2_%s\s*;[^\n]*?/\*\s*(0x[0-9A-Fa-f]+)"
                      % re.escape(name), text)
        if not m or m.group(1) not in INT_TYPES:
            raise SystemExit("declaration of data_fd2_%s (integer type, address comment) not "
                             "found in src/include/" % name)
        size, signed = INT_TYPES[m.group(1)]
        out.append((name, int(m.group(2), 16), size, signed))
    return out


HDR = header_layout()


def find_dgroup_base(mem):
    i = mem.find(DG_ANCHOR)
    if i < 0:
        raise SystemExit("DGROUP CONST anchor not found -- original not loaded?")
    if mem.find(DG_ANCHOR, i + 1) >= 0:
        raise SystemExit("DGROUP CONST anchor not unique -- ambiguous base")
    return i - DG_ANCHOR_VADDR            # phys = base + vaddr


def read_global(mem, base, vaddr, size, signed):
    off = base + vaddr
    raw = mem[off:off + size]
    if len(raw) < size:
        return None
    return int.from_bytes(raw, "little", signed=signed)


def extract(sav_path):
    mem = zipfile.ZipFile(sav_path).read("Memory")
    dbase = find_dgroup_base(mem)
    vals = []
    for name, vaddr, size, signed in HDR:
        if vaddr is None:
            vals.append(("reserved", 0))
        elif not (DG_LO <= vaddr < DG_HI):
            vals.append((name, None))     # FAR_DATA etc. -- base not located yet
        else:
            vals.append((name, read_global(mem, dbase, vaddr, size, signed)))
    return dbase, vals


# --- heap blocks ---------------------------------------------------------
# The battle load (fd2_load_save_and_init_engine) restores state into malloc'd
# heap blocks reached through DGROUP pointer globals. The original runs flat
# without paging, so a heap pointer value is a physical address; the 'Memory'
# component prepends a fixed header, whose length is the page offset of the
# DGROUP physical base (DGROUP is loaded page-aligned). The block set and
# lengths mirror tests/play/replay.c DUMPMEM so MEM.BIN compares 1:1.
PTR_GLOBALS = {
    "TILEEVT": "data_fd2_chapter_battle_setup_ptr",
    "ROSTER": "data_fd2_shared_menu_party_roster_buffer_ptr",
    "RUNCHAR": "data_fd2_battle_runtime_char_array_ptr",
    "CONSUMED": "data_fd2_chapter_event_state_ptr",
    "TILEMAP": "data_fd2_battle_tile_map_ptr",
    "COUNT": "data_fd2_battle_runtime_char_count",
}
RUNTIME_CHAR_SIZE = 0x50
# BATTLE_TILE_MAP_DIALOG_ONLY, src/include/battle.h: a value of the TILEMAP pointer that is no
# address (a dialog shown outside a battle); there is no map, as with 0.
TILE_MAP_DIALOG_ONLY = 1


def global_vaddrs(names):
    """Link vaddr of each global, from its address comment in its src/include/ declaration."""
    text = header_text()
    out = {}
    for key, sym in names.items():
        m = re.search(r"\b%s\b[^\n]*?/\*\s*(0x[0-9A-Fa-f]+)" % re.escape(sym), text)
        if not m:
            raise SystemExit("address of %s not found in src/include/" % sym)
        out[key] = int(m.group(1), 16)
    return out


def heap_blocks(mem, dbase):
    """name -> bytes of each battle-state heap block (DUMPMEM layout)."""
    va = global_vaddrs(PTR_GLOBALS)
    hdr = dbase & 0xFFF

    def ptr(key):
        return int.from_bytes(mem[dbase + va[key]:dbase + va[key] + 4], "little")

    def block(p, n):
        return bytes(mem[hdr + p:hdr + p + n]) if p and n else b""

    count = ptr("COUNT")
    tmap = ptr("TILEMAP")
    if tmap == TILE_MAP_DIALOG_ONLY:
        tmap = 0
    map_len = 0
    if tmap:
        m = mem[hdr + tmap:hdr + tmap + 4]
        map_len = 4 + m[0] * m[2] * 4
    return {
        "TILEEVT": block(ptr("TILEEVT"), 0x8A3),
        "ROSTER": block(ptr("ROSTER"), 0xA00),
        "RUNCHAR": block(ptr("RUNCHAR"), count * RUNTIME_CHAR_SIZE),
        "CONSUMED": block(ptr("CONSUMED"), 0x20),
        "TILEMAP": block(tmap, map_len),
    }


def read_mem_bin(path):
    """Parse a replay-harness MEM.BIN into name -> bytes."""
    d = Path(path).read_bytes()
    out, i = {}, 0
    while i + 12 <= len(d):
        name = d[i:i + 8].decode("latin-1").strip()
        n = int.from_bytes(d[i + 8:i + 12], "little")
        out[name] = d[i + 12:i + 12 + n]
        i += 12 + n
    return out


def load_golden_hdr(scenario, idx):
    p = Path(__file__).resolve().parents[2] / "tests/play/golden" / scenario / ("ST%02d.BIN" % idx)
    if not p.is_file():
        return None
    b = p.read_bytes()[:16 * 4]
    return list(struct.unpack("<16i", b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sav", required=True, help="path to DOSBox-X save-state .sav")
    ap.add_argument("--golden", default="", help="scenario name to diff against")
    ap.add_argument("--idx", type=int, default=0, help="golden ST index")
    args = ap.parse_args()

    dbase, vals = extract(args.sav)
    gold = load_golden_hdr(args.golden, args.idx) if args.golden else None
    print("DGROUP phys base: 0x%08x" % dbase)
    print("%-34s %12s %12s %s" % ("global", "original", "rebuild", "match"))
    for i, (name, v) in enumerate(vals):
        g = gold[i] if gold else None
        vs = "n/a" if v is None else str(v)
        gs = "" if g is None else str(g)
        m = "" if g is None or v is None else ("OK" if v == g else "DIFF")
        print("%-34s %12s %12s %s" % (name, vs, gs, m))


if __name__ == "__main__":
    main()
