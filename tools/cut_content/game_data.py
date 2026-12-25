"""The items inside the real game files that the survey counts: archive entries, pictures, sheets,
maps, chapter data and text. Every parser checks the structure it reads and raises when it does not fit.
"""
from __future__ import annotations

import struct
import sys
from dataclasses import dataclass
from functools import cached_property, lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("decoders", "kb_rollcall"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import fdtxt_parser  # noqa: E402

ARCHIVES = ("FDOTHER.DAT", "DATO.DAT", "FIGANI.DAT", "BG.DAT", "TAI.DAT", "FDSHAP.DAT", "FDFIELD.DAT",
            "FDTXT.DAT", "FDMUS.DAT", "ANI.DAT", "TITLE.DAT")
MAGIC = b"LLLLLL"
SPRITE_MAGIC = b"LMI1"
ENTRIES_PER_CHAPTER = 3          # FDFIELD.DAT: map, battle setup, spawn positions
TILE, GLYPH, ICON_FRAMES = 24, 0x20, 12


def _table(blob: bytes, at: int, end: int, count: int | None = None) -> list[int]:
    """int32 offsets from `at`; without a count, as many as fit before the first item."""
    first = struct.unpack_from("<i", blob, at)[0]
    n = count if count is not None else (first - at) // 4
    if n <= 0 or at + 4 * n > end or first < at + 4 * n:
        raise ValueError("offset 表的長度不合")
    offs = list(struct.unpack_from(f"<{n}i", blob, at))
    if any(b < a for a, b in zip(offs, offs[1:])) or offs[-1] > end:
        raise ValueError("offset 不是遞增或超出條目")
    return offs


@dataclass(frozen=True)
class Item:
    index: int
    start: int          # offset in the game file
    data: bytes


@dataclass(frozen=True)
class Sheet:
    """An entry that holds several pictures or samples."""
    layout: str         # archive (nested LLLLLL), sprites (LMI1), frames (anim_sheet), tiles, menu
    items: tuple[Item, ...]


class GameData:
    def __init__(self, facts):
        self.facts = facts

    # ------------------------------------------------------------ archives
    def count(self, name: str) -> int:
        return len(self.facts.dat_entries(name))

    @lru_cache(maxsize=None)
    def entry(self, name: str, i: int) -> Item:
        s, e = self.facts.dat_entries(name)[i]
        return Item(i, s, self.facts.game_bytes(name)[s:e])

    def entries(self, name: str) -> list[Item]:
        return [self.entry(name, i) for i in range(self.count(name))]

    @lru_cache(maxsize=None)
    def fdother_sheet(self, i: int) -> Sheet | None:
        """The pictures or samples of an FDOTHER.DAT entry; None for a single picture, a palette or the font."""
        e = self.entry("FDOTHER.DAT", i)
        d, n = e.data, len(e.data)

        def cut(layout, offs, end=n):
            ends = offs[1:] + [end]
            return Sheet(layout, tuple(Item(k, e.start + a, d[a:b]) for k, (a, b) in enumerate(zip(offs, ends))))

        if d[:6] == MAGIC:
            offs = _table(d, 6, n)
            return cut("archive", offs[:-1], offs[-1])
        if d[:4] == SPRITE_MAGIC:
            return cut("sprites", _table(d, 6, n, struct.unpack_from("<H", d, 4)[0]))
        for layout, at, count in (("tiles", 6, struct.unpack_from("<H", d, 4)[0]
                                   if d[:4] == struct.pack("<2H", TILE, TILE) else 0),
                                  ("frames", 8, d[0]), ("menu", 0, None)):
            if count == 0:
                continue
            try:
                offs = _table(d, at, n, count)
            except (ValueError, struct.error):
                continue
            if offs[0] == at + 4 * len(offs):
                return cut(layout, offs)
            if offs[0] == at + 4 * (len(offs) + 1):         # one more offset: the end of the data
                return cut(layout, offs, struct.unpack_from("<i", d, at + 4 * len(offs))[0])
        return None

    # ------------------------------------------------------------ FIGANI.DAT
    @lru_cache(maxsize=None)
    def pose_sheet(self, i: int) -> "PoseSheet | None":
        """A pose sheet of FIGANI.DAT; None for the 3-byte placeholder."""
        e = self.entry("FIGANI.DAT", i)
        d = e.data
        if len(d) == 3:
            return None
        offs = _table(d, 8, len(d), d[0])
        ends = offs[1:] + [len(d)]
        frames = tuple(Item(k, e.start + a, d[a:b]) for k, (a, b) in enumerate(zip(offs, ends)))
        return PoseSheet(frames, d[1], d[2], d[4], tuple(f.data[5] for f in frames))

    # ------------------------------------------------------------ DATO.DAT, FDICON.B24, font
    @lru_cache(maxsize=None)
    def portrait_frames(self, i: int) -> tuple[Item, ...]:
        e = self.entry("DATO.DAT", i)
        offs = _table(e.data, 0, len(e.data))
        ends = offs[1:] + [len(e.data)]
        return tuple(Item(k, e.start + a, e.data[a:b]) for k, (a, b) in enumerate(zip(offs, ends)))

    @cached_property
    def icons(self) -> list[Item]:
        b = self.facts.game_bytes("FDICON.B24")
        w, h, n = struct.unpack_from("<3H", b, 0)
        if (w, h) != (TILE, TILE):
            raise ValueError("FDICON.B24 的檔頭不是 24x24")
        offs = _table(b, 6, len(b))
        if len(offs) == n + 1:                      # last offset = end of the data
            offs, end = offs[:-1], offs[-1]
        else:
            end = len(b)
        if len(offs) != n:
            raise ValueError(f"FDICON.B24 檔頭說 {n} 張、offset 表有 {len(offs)} 項")
        return [Item(k, a, b[a:z]) for k, (a, z) in enumerate(zip(offs, offs[1:] + [end]))]

    def glyphs(self, entry: int) -> list[Item]:
        e = self.entry("FDOTHER.DAT", entry)
        if len(e.data) % GLYPH:
            raise ValueError("字模條目的大小不是 32 的倍數")
        return [Item(k, e.start + k * GLYPH, e.data[k * GLYPH:(k + 1) * GLYPH])
                for k in range(len(e.data) // GLYPH)]

    # ------------------------------------------------------------ maps
    @property
    def maps(self) -> int:
        n = self.count("FDFIELD.DAT")
        if n % ENTRIES_PER_CHAPTER:
            raise ValueError("FDFIELD.DAT 的條目數不是 3 的倍數")
        return n // ENTRIES_PER_CHAPTER

    @lru_cache(maxsize=None)
    def tile_map(self, chapter: int) -> tuple[int, int, tuple[tuple[int, int, int, int], ...]]:
        """(width, height, tiles (tile word, flags, range mark, file offset))."""
        e = self.entry("FDFIELD.DAT", chapter * ENTRIES_PER_CHAPTER)
        w, h = struct.unpack_from("<2h", e.data)
        if len(e.data) < 4 + 4 * w * h:
            raise ValueError(f"第 {chapter} 張地圖的大小不合")
        return w, h, tuple((*struct.unpack_from("<HBB", e.data, 4 + 4 * k), e.start + 4 + 4 * k)
                           for k in range(w * h))

    @lru_cache(maxsize=None)
    def setup(self, chapter: int) -> "Setup":
        return Setup(chapter, self.entry("FDFIELD.DAT", chapter * ENTRIES_PER_CHAPTER + 1))

    @lru_cache(maxsize=None)
    def tile_images(self, tile_set: int) -> tuple[Item, ...]:
        e = self.entry("FDSHAP.DAT", tile_set * 2)
        w, h, n = struct.unpack_from("<3H", e.data)
        if (w, h) != (TILE, TILE):
            raise ValueError(f"圖磚組 {tile_set} 的檔頭不是 24x24")
        offs = _table(e.data, 6, len(e.data), n)
        return tuple(Item(k, e.start + a, e.data[a:b])
                     for k, (a, b) in enumerate(zip(offs, offs[1:] + [len(e.data)])))

    @lru_cache(maxsize=None)
    def tile_attributes(self, tile_set: int) -> tuple[tuple[int, int, int, int], ...]:
        d = self.entry("FDSHAP.DAT", tile_set * 2 + 1).data
        if len(d) % 4:
            raise ValueError(f"圖磚組 {tile_set} 的屬性表大小不是 4 的倍數")
        return tuple(struct.iter_unpack("4B", d))

    # ------------------------------------------------------------ text
    @cached_property
    def text(self) -> fdtxt_parser.FdtxtArchive:
        return fdtxt_parser.FdtxtArchive(self.facts.game_bytes("FDTXT.DAT"))

    @lru_cache(maxsize=None)
    def tokens(self, entry: int, page: int) -> tuple:
        return tuple(self.text.tokenize_page(entry, page))


@dataclass(frozen=True)
class PoseSheet:
    frames: tuple[Item, ...]
    lead_in: int                     # lead_in_scene: the first part plays before the background scrolls
    first_part: int
    sfx_bank: int
    sfx: tuple[int, ...]


class Setup:
    """chapter_battle_setup of one map (src/include/field.h; the field offsets are its ASSERT_OFFSETs)."""
    SIZES = dict(turn=(0x03, 3), step=(0x33, 2), pickup=(0x53, 3), spawn=(0x83, 0x1A))

    def __init__(self, chapter: int, item: Item):
        d = item.data
        at, size = self.SIZES["spawn"]
        n, rest = divmod(len(d) - at, size)
        if rest or n < d[2]:
            raise ValueError(f"第 {chapter} 份章節資料的大小 {len(d):#x} 不是 chapter_battle_setup")
        self.chapter, self.start = chapter, item.start
        self.tile_set, self.party_slots, self.spawn_count = d[0], d[1], d[2]
        self.turn_events = [tuple(d[self._o("turn", i):self._o("turn", i) + 3]) for i in range(16)]
        self.step_events = [tuple(d[self._o("step", i):self._o("step", i) + 2]) for i in range(16)]
        self.pickups = [struct.unpack_from("<BH", d, self._o("pickup", i)) for i in range(16)]
        self.spawns = [Spawn(i, item.start + self._o("spawn", i), d[self._o("spawn", i):self._o("spawn", i) + size])
                       for i in range(n)]

    @classmethod
    def _o(cls, what: str, i: int) -> int:
        at, size = cls.SIZES[what]
        return at + size * i

    def offset(self, what: str, i: int) -> int:
        return self.start + self._o(what, i)


class Spawn:
    """char_spawn_record."""

    def __init__(self, index: int, start: int, d: bytes):
        self.index, self.start, self.raw = index, start, d
        self.team, self.char_id, self.level = d[0], d[1], d[4]
        self.items = [x for x in d[5:13] if x != 0xFF]
        self.spells = {b for b in range(32) if d[13 + b // 8] >> (b % 8) & 1}
        self.group = d[0x15]
        self.drop = struct.unpack_from("<BH", d, 0x16)

    @property
    def empty(self) -> bool:
        return self.raw in (b"\0" * len(self.raw), b"\xff" * len(self.raw))
