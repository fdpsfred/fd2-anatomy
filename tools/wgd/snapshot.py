"""snapshot.py -- read the game state out of a DOSBox-X save-state, for the original FD2.EXE and
for a rebuild, the same way.

Guest memory: the save-state's 'Memory' component is a header, then the guest RAM
(pages x 4096), one 4-byte MemHandle per page and a 0x40000-byte page-handler index
(DOSBox-X SerializeMemory::getBytes, src/hardware/memory.cpp); the header is whatever is left.
The RAM size is the [dosbox] memsize that dosrun.py writes into every run's configuration.

Where things are: the game runs under DOS/4GW flat and unpaged, so a linear address is a
physical one. Each LE object is found in RAM per run by 64-byte signatures of the object's
initial bytes read from the very EXE that ran (only file-backed, non-repetitive stretches;
stretches the game has changed, or that carry fixups, simply miss); the signatures must vote
for one placement. A symbol is (object, offset): for the original from the link vaddr in its
src/include/ declaration, for a rebuild from its wlink map. Heap blocks are read
through pointer globals; a pointer's value is the block's physical address.
"""
from __future__ import annotations

import re
import struct
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import srcsize  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
INCLUDE = REPO / "src" / "include"
SRC = REPO / "src"
MEMSIZE_MB = 16                 # [dosbox] memsize written by dosrun.py
VRAM_SIZE = 2 << 20             # DOSBox-X default vmemsize (2 MB)

# BIOS data area (public PC BIOS layout) and the injector's words (keyinj.S)
BDA_TICK = 0x46C
BDA_BUF_START, BDA_BUF_END = 0x480, 0x482
BDA_KEYS_READ, BDA_LOG_SEG, BDA_LOG_COUNT, BDA_LAST_READ = 0x4F0, 0x4F2, 0x4F4, 0x4F6

SIG_LEN, SIG_STEP = 64, 0x100


# --- guest memory ----------------------------------------------------------------------------

def guest_ram(sav: Path) -> bytes:
    mem = zipfile.ZipFile(sav).read("Memory")
    ram = MEMSIZE_MB << 20
    header = len(mem) - ram - (ram // 4096) * 4 - 0x40000
    if header < 0:
        raise ValueError("Memory component smaller than %d MB of RAM" % MEMSIZE_MB)
    return mem[header:header + ram]


def bda(ram: bytes) -> dict:
    u16 = lambda a: struct.unpack_from("<H", ram, a)[0]
    return {"tick": struct.unpack_from("<I", ram, BDA_TICK)[0], "keys_read": u16(BDA_KEYS_READ),
            "log_seg": u16(BDA_LOG_SEG), "log_count": u16(BDA_LOG_COUNT),
            "buf_lo": u16(BDA_BUF_START), "buf_hi": u16(BDA_BUF_END),
            "last_read_tick": struct.unpack_from("<I", ram, BDA_LAST_READ)[0]}


def keylog(ram: bytes, log_off: int) -> bytes:
    b = bda(ram)
    start = b["log_seg"] * 16 + log_off
    return ram[start:start + b["log_count"] * 4]


def screen(sav: Path) -> bytes:
    """The 320x200 mode-13h frame as palette indices. DOSBox-X keeps VRAM planar (4 planes
    interleaved per byte address); in chain-4 mode pixel x is at byte ((x & ~3) << 2) + (x & 3).

    The component goes on after the VRAM (DOSBox-X SerializeVga::getBytes): the mapping of the
    0xA0000 window (POD_Save_VGA_Memory's vgapages, 64-bit base page and mask), then the VRAM
    size, then card state. The VRAM ends where that mapping and size start."""
    vga = zipfile.ZipFile(sav).read("Vga")
    end = vga.rfind(struct.pack("<QQI", 0xA0, 0xFFFF, VRAM_SIZE))
    if end < VRAM_SIZE:
        raise ValueError("no mode-13h VRAM in the Vga component of %s" % sav)
    base = end - VRAM_SIZE
    return bytes(vga[base + ((x & ~3) << 2) + (x & 3)] for x in range(64000))


def write_png(pixels: bytes, width: int, height: int, path: Path) -> None:
    """8-bit grayscale PNG of `pixels` (row-major, one byte per pixel), per the PNG
    specification: signature, IHDR (bit depth 8, colour type 0), one IDAT of zlib-compressed
    rows each led by filter byte 0, IEND."""
    import zlib

    def chunk(kind: bytes, body: bytes) -> bytes:
        return (struct.pack(">I", len(body)) + kind + body
                + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF))
    rows = b"".join(b"\x00" + pixels[y * width:(y + 1) * width] for y in range(height))
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n"
                           + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


# --- LE image --------------------------------------------------------------------------------

@dataclass(frozen=True)
class LEObject:
    number: int         # 1-based, as in the LE object table and a wlink map's segment number
    base: int           # link vaddr
    size: int
    initial: bytes      # file-backed initial bytes (may be shorter than size)


def le_objects(exe: Path) -> list[LEObject]:
    """Objects of an LE image (a bare LE or one bound behind an MZ stub). Header fields per the
    IBM LX specification, which LE shares: +0x14 page count, +0x28 page size, +0x2C bytes on
    the last page, +0x40 / +0x44 object table offset / count, +0x80 data pages offset (from the
    file start); object entries are 24 bytes (size, base, flags, page map index, page count)."""
    d = exe.read_bytes()
    le = struct.unpack_from("<I", d, 0x3C)[0] if d[:2] == b"MZ" else 0
    if d[le:le + 2] != b"LE":
        raise ValueError("%s is not an LE image" % exe)
    u32 = lambda off: struct.unpack_from("<I", d, le + off)[0]
    n_pages, page, last = u32(0x14), u32(0x28), u32(0x2C)
    data = u32(0x80)
    objs = []
    for i in range(u32(0x44)):
        size, base, _flags, pmi, npages, _ = struct.unpack_from("<6I", d, le + u32(0x40) + 24 * i)
        chunks = []
        for p in range(pmi, pmi + npages):
            n = last if p == n_pages else page
            chunks.append(d[data + (p - 1) * page:data + (p - 1) * page + n])
        objs.append(LEObject(i + 1, base, size, b"".join(chunks)[:size]))
    return objs


class Locator:
    """Physical base of each LE object of one running EXE; a found placement is kept for the
    run and re-checked against its own voting signatures on every snapshot."""

    def __init__(self, objects: list[LEObject]):
        self.objects = {o.number: o for o in objects}
        self.found = {}         # number -> (base, [(offset, signature)])

    def base(self, ram: bytes, number: int) -> int:
        hit = self.found.get(number)
        if hit:
            base, sigs = hit
            if sum(ram[base + off:base + off + SIG_LEN] == s for off, s in sigs) * 2 > len(sigs):
                return base
        obj = self.objects[number]
        votes = {}
        for off in range(0, len(obj.initial) - SIG_LEN + 1, SIG_STEP):
            sig = obj.initial[off:off + SIG_LEN]
            if len(set(sig)) < 6:
                continue
            i = ram.find(sig)
            if i >= 0 and ram.find(sig, i + 1) < 0:
                votes.setdefault(i - off, []).append((off, sig))
        if not votes:
            raise LookupError("LE object %d not found in RAM" % number)
        ranked = sorted(votes.items(), key=lambda kv: -len(kv[1]))
        best, sigs = ranked[0]
        if len(sigs) < 3 or (len(ranked) > 1 and len(ranked[1][1]) * 4 > len(sigs)):
            raise LookupError("LE object %d placement not decided: %s" % (
                number, {hex(b): len(s) for b, s in ranked[:4]}))
        self.found[number] = (best, sigs)
        return best


# --- symbols ---------------------------------------------------------------------------------

WIDTH = {"uint8": 1, "int8": 1, "uint16": 2, "int16": 2, "uint32": 4, "int32": 4}
DECL = re.compile(r"^extern\s+(?:const\s+)?([A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)*?)\s*(\*?)\s*"
                  r"([A-Za-z_]\w*)\s*;[ \t]*(?:/\*(?![ \t]*0x)(?:[^*\n]|\*(?!/))*\*/[ \t]*)*"
                  r"/\*\s*(0x[0-9A-Fa-f]+)", re.M)
# Between the `;` and the address comment a declaration may carry other comments on the same
# line (`/* enum chapter_id */ /* 0x53C03 */`).


def _declared(include: Path) -> dict:
    """name -> (width, link vaddr, signed) of every scalar or pointer global declared in the
    headers of include; a pointer is an unsigned 4-byte value."""
    out = {}
    text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(include.glob("*.h")))
    for m in DECL.finditer(text):
        typ, star, name, addr = m.groups()
        if star:
            out[name] = (4, int(addr, 16), False)
        elif typ in WIDTH:
            out[name] = (WIDTH[typ], int(addr, 16), not typ.startswith("u"))
    return out


def declarations(include: Path = INCLUDE) -> dict:
    """name -> (width, link vaddr) of every scalar or pointer global declared in the headers of
    include (src/include/)."""
    return {n: (w, va) for n, (w, va, _) in _declared(include).items()}


@dataclass(frozen=True)
class Symbol:
    obj: int
    offset: int
    width: int
    signed: bool = False        # read as two's complement (an int8 / int16 / int32 declaration)


def layout_original(objects: list[LEObject], names, include: Path = INCLUDE) -> dict:
    decl = _declared(include)
    out = {}
    for n in names:
        if n not in decl:
            raise KeyError("%s has no scalar or pointer declaration in src/include/" % n)
        width, va, signed = decl[n]
        owner = [o for o in objects if o.base <= va < o.base + o.size]
        if len(owner) != 1:
            raise KeyError("%s: vaddr 0x%X is in no LE object" % (n, va))
        out[n] = Symbol(owner[0].number, va - owner[0].base, width, signed)
    return out


MAP_SYM = re.compile(r"^([0-9a-f]{4}):([0-9a-f]{8})[+* ]\s*(\w+)\s*$", re.M | re.I)
MAP_GROUP = re.compile(r"^(\w+)\s+([0-9a-f]{4}):([0-9a-f]{8})\s+([0-9a-f]{8})\s*$", re.M | re.I)


def layout_rebuild(objects: list[LEObject], map_text: str, names,
                   include: Path = INCLUDE) -> dict:
    """Symbols from a wlink map (segment number = LE object number). Widths come from
    src/include/, which the rebuild was compiled with. The map must belong to this EXE: every
    group's size must equal its object's size."""
    by_obj = {o.number: o for o in objects}
    groups = 0
    for m in MAP_GROUP.finditer(map_text):
        obj, off, size = int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16)
        if off == 0 and obj in by_obj:
            groups += 1
            if by_obj[obj].size != size:
                raise ValueError("map group %s is 0x%X bytes, LE object %d is 0x%X: map and EXE "
                                 "do not match" % (m.group(1), size, obj, by_obj[obj].size))
    if not groups:
        raise ValueError("no group table in the map")
    syms = {m.group(3): (int(m.group(1), 16), int(m.group(2), 16))
            for m in MAP_SYM.finditer(map_text)}
    decl = _declared(include)
    out = {}
    for n in names:
        if n not in syms:
            raise KeyError("%s not in the map" % n)
        if n not in decl:
            raise KeyError("%s has no scalar or pointer declaration in src/include/" % n)
        out[n] = Symbol(syms[n][0], syms[n][1], decl[n][0], decl[n][2])
    return out


# --- game state ------------------------------------------------------------------------------

SEED = "data_fd2_shared_rng_seed"
CHAPTER = "data_fd2_chapter_current_chapter_id"
TURN = "data_fd2_battle_turn_counter"
ACTIVE = "data_fd2_ui_play_active_flag"
END = "data_fd2_battle_end_code"
COUNT = "data_fd2_battle_runtime_char_count"
# Compared scalars, in report order: RNG seed, chapter, end code, turn, play-active flag, then the
# town state the town-slot load writes (fd2_load_state_from_selected_slot), the battle party
# count, and the battle view: cursor world and screen position, view window origin, and the AI's
# best physical / spell / item scores (the fields of the replay harness's state file,
# tests/play/capture.c, that nothing above covers).
VIEW = ["data_fd2_battle_cursor_world_x", "data_fd2_battle_cursor_world_y",
        "data_fd2_battle_cursor_screen_x", "data_fd2_battle_cursor_screen_y",
        "data_fd2_battle_view_window_origin_x", "data_fd2_battle_view_window_origin_y",
        "data_fd2_battle_ai_best_physical_score", "data_fd2_battle_ai_best_spell_score",
        "data_fd2_battle_ai_best_item_score"]
SCALARS = [SEED, CHAPTER, END, TURN, ACTIVE,
           "data_fd2_shared_menu_party_member_count", "data_fd2_shared_party_total_gold",
           "data_fd2_ui_terrain_hud_user_enabled", "data_fd2_ui_game_speed_flag",
           "data_fd2_audio_bgm_enabled_flag", "data_fd2_audio_sfx_enabled_flag", COUNT] + VIEW
POINTERS = {"RUNCHAR": "data_fd2_battle_runtime_char_array_ptr",
            "ROSTER": "data_fd2_shared_menu_party_roster_buffer_ptr",
            "TILEEVT": "data_fd2_chapter_battle_setup_ptr",
            "CONSUMED": "data_fd2_chapter_event_state_ptr",
            "TILEMAP": "data_fd2_battle_tile_map_ptr"}
BLOCKS = list(POINTERS)
NAMES = SCALARS + list(POINTERS.values())
# Read from the heap rather than from a global: the usable length of the block the runtime_char
# pointer points to (heap_size), 0 when the pointer is 0. Compared like a scalar.
RUNCHAR_ALLOC = "RUNCHAR_ALLOC"
DERIVED = [RUNCHAR_ALLOC]

RUNTIME_CHAR_SIZE = 0x50        # sizeof(runtime_char), src/include/common.h
# BATTLE_TILE_MAP_DIALOG_ONLY, src/include/battle.h: a value of the tile map pointer that is no
# address (a dialog shown outside a battle); there is no map, as with 0.
TILE_MAP_DIALOG_ONLY = 1


def heap_size(ram: bytes, ptr: int) -> int:
    """Usable length of the heap block malloc returned as `ptr`. Watcom CLIB3S __MemAllocator
    (0x3D270, the same library object in the original and in the rebuild) keeps a block's size,
    (request + 7) & ~3 but at least 12 and including the 4-byte size word, in that word, sets
    its bit 0 while the block is in use, and returns the address just past the word."""
    if ptr < 4 or ptr > len(ram):
        raise ValueError("heap block 0x%X outside RAM" % ptr)
    word = struct.unpack_from("<I", ram, ptr - 4)[0]
    if not word & 1 or word < 12:
        raise ValueError("no allocated heap block at 0x%X (size word 0x%X)" % (ptr, word))
    return (word & ~1) - 4


def fdfield_entry(fdfield: bytes, index: int) -> bytes:
    """Entry `index` of an LLLLLL archive (resource_info/overview.md): a 6-byte signature, then
    u32 offsets whose last one is a sentinel, the first pointing just past the table. Empty for
    an index the archive does not have."""
    entries = (struct.unpack_from("<I", fdfield, 6)[0] - 6) // 4 - 1
    if not 0 <= index < entries:
        return b""
    a, b = struct.unpack_from("<II", fdfield, index * 4 + 6)
    return fdfield[a:b]


def fdfield_entry_len(fdfield: bytes, index: int) -> int:
    return len(fdfield_entry(fdfield, index))


class StateReader:
    """Decode one run's snapshots. `layout` maps NAMES to Symbols; `objects` are the LE objects
    of the EXE that ran; `fdfield` the FDFIELD.DAT it read."""

    def __init__(self, objects: list[LEObject], layout: dict, fdfield: bytes):
        self.locator = Locator(objects)
        self.layout = layout
        self.fdfield = fdfield
        self.roster_len = srcsize.malloc_len(POINTERS["ROSTER"], SRC)
        self.consumed_len = srcsize.malloc_len(POINTERS["CONSUMED"], SRC)

    def value(self, ram: bytes, name: str) -> int:
        s = self.layout[name]
        a = self.locator.base(ram, s.obj) + s.offset
        return int.from_bytes(ram[a:a + s.width], "little", signed=s.signed)

    @staticmethod
    def block(ram: bytes, ptr: int, n: int) -> bytes:
        if not ptr or not n:
            return b""
        if ptr + n > len(ram):
            raise ValueError("heap block 0x%X+0x%X outside RAM" % (ptr, n))
        return bytes(ram[ptr:ptr + n])

    def read(self, ram: bytes) -> dict:
        st = {n: self.value(ram, n) for n in SCALARS}
        ptr = {k: self.value(ram, v) for k, v in POINTERS.items()}
        tmap = ptr["TILEMAP"]
        if tmap == TILE_MAP_DIALOG_ONLY:
            tmap = 0
        map_len = 0
        if tmap:
            # tile_map entry of FDFIELD.DAT (resource_info/fdfield.md): byte 0 = width,
            # byte 2 = height, then 4 bytes per tile
            hdr = self.block(ram, tmap, 4)
            map_len = 4 + hdr[0] * hdr[2] * 4
        # The tile-event block is loaded from FDFIELD.DAT entry chapter_id * 3 + 1
        # (resource_info/fdfield.md) and allocated at exactly that entry's length.
        tileevt_len = fdfield_entry_len(self.fdfield, st[CHAPTER] * 3 + 1)
        # The battle array is allocated at 0x1E00 bytes and holds the battle party count of
        # units. Other code points the pointer at blocks of its own (the title attract's
        # malloc(0xA0)) without touching the count, so never read past the allocation.
        alloc = heap_size(ram, ptr["RUNCHAR"]) if ptr["RUNCHAR"] else 0
        st[RUNCHAR_ALLOC] = alloc
        st.update({
            "RUNCHAR": self.block(ram, ptr["RUNCHAR"],
                                  min(st[COUNT] * RUNTIME_CHAR_SIZE, alloc)),
            "ROSTER": self.block(ram, ptr["ROSTER"], self.roster_len),
            "TILEEVT": self.block(ram, ptr["TILEEVT"], tileevt_len),
            "CONSUMED": self.block(ram, ptr["CONSUMED"], self.consumed_len),
            "TILEMAP": self.block(ram, tmap, map_len)})
        return st


def reader_for(exe: Path, fdfield: Path, map_path: Path | None = None) -> StateReader:
    """The original is decoded from the src/include/ declarations, a rebuild from its map."""
    objects = le_objects(exe)
    if map_path is None:
        layout = layout_original(objects, NAMES)
    else:
        layout = layout_rebuild(objects, map_path.read_text(encoding="latin-1"), NAMES)
    return StateReader(objects, layout, fdfield.read_bytes())
