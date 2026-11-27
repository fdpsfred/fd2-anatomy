#!/usr/bin/env python3
"""extract_state.py -- read FD2 state globals out of a DOSBox-X save-state of
the UNMODIFIED original ~FD2.EXE, in the same 16-int32 layout as the replay
harness capture.c ST dump, for the original-vs-rebuild state differential.

How it works: the original runs under DOS4GW (paged, relocated). We locate the
DGROUP data segment inside the save-state 'Memory' component by a read-only
CONST string signature -> that yields DGROUP's physical base for THIS run (a
runtime value, derived per-run, never hardcoded). Each scalar global is then
read at base + its link-time vaddr.

The symbol vaddrs below are link-time constants of FD2.LE taken from Ghidra
(mcp ghidra list_globals); the capture.c header order is the contract. To
regenerate a vaddr: list_globals name_substring=<symbol tail>.
"""
import argparse
import struct
import zipfile
from pathlib import Path

# DGROUP CONST anchor: read-only bytes at link vaddr 0x50004, so they appear
# verbatim in the running original's RAM; their physical offset fixes DGROUP.
DG_ANCHOR = b" Out of Memory !!!\n\x00rb\x00FD2.SAV"
DG_ANCHOR_VADDR = 0x50004
DG_LO, DG_HI = 0x50000, 0x60000          # DGROUP vaddr span; >=0x60000 = FAR_DATA

# capture.c ST header order: (name, vaddr, size, signed). vaddrs from Ghidra.
HDR = [
    ("chapter_current_chapter_id",      0x53c03, 4, False),
    ("chapter_event_or_battle_end_code",0x53ecc, 4, False),
    ("battle_turn_counter",             0x53bef, 4, False),
    ("battle_party_member_count",       0x53beb, 4, False),
    ("shared_party_total_gold",         0x53bf3, 4, True),
    ("battle_cursor_world_x",           0x53ab1, 4, False),
    ("battle_cursor_world_y",           0x53ab5, 4, False),
    ("battle_cursor_screen_x",          0x53ab9, 4, True),
    ("battle_cursor_screen_y",          0x53abd, 4, True),
    ("battle_view_window_origin_x",     0x53aa9, 4, False),
    ("battle_view_window_origin_y",     0x53aad, 4, False),
    ("shared_rng_seed",                 0x627b8, 2, False),   # FAR_DATA segment
    ("battle_ai_best_physical_score",   0x53c4f, 4, False),
    ("battle_ai_best_spell_score",      0x53c23, 4, False),
    ("battle_ai_best_item_score",       0x53c33, 4, False),
    ("reserved",                        None,    0, False),
]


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


INCLUDE = Path(__file__).resolve().parents[2] / "src" / "include"


def header_text():
    """Text of every src/include/*.h; the subsystem headers hold the global declarations."""
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(INCLUDE.glob("*.h")))


# --- heap blocks ---------------------------------------------------------
# The battle load (fd2_load_save_and_init_engine) restores state into malloc'd
# heap blocks reached through DGROUP pointer globals. The original runs flat
# without paging, so a heap pointer value is a physical address; the 'Memory'
# component prepends a fixed header, whose length is the page offset of the
# DGROUP physical base (DGROUP is loaded page-aligned). The block set and
# lengths mirror tests/play/replay.c DUMPMEM so MEM.BIN compares 1:1.
PTR_GLOBALS = {
    "TILEEVT": "data_fd2_tile_event_data_table_ptr",
    "ROSTER": "data_fd2_shared_menu_party_roster_buffer_ptr",
    "RUNCHAR": "data_fd2_battle_runtime_char_array_ptr",
    "CONSUMED": "data_fd2_field_map_tile_event_consumed_flags_ptr",
    "TILEMAP": "data_fd2_battle_tile_map_ptr",
    "COUNT": "data_fd2_battle_runtime_char_count",
}
RUNTIME_CHAR_SIZE = 0x50


def global_vaddrs(names):
    """Link vaddr of each global, from its address comment in its src/include/ declaration."""
    import re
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
