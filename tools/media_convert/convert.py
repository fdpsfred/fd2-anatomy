"""Convert one picture, music track or sound effect of the original game files to PNG, standard MIDI or WAV.

    python tools/media_convert/convert.py FDOTHER.DAT 0x1e 3
    python tools/media_convert/convert.py FDOTHER.DAT 0x61 --palette 0x63 --out title.png

The numbers each file takes and the rules of the conversions: _index.md and rules.md.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _d in (HERE.parent / "decoders", HERE.parent / "cut_content", HERE):
    sys.path.insert(0, str(_d))
import midi  # noqa: E402
import pictures  # noqa: E402
import png  # noqa: E402
import wav  # noqa: E402
from game_data import ICON_FRAMES, TILE, GameData  # noqa: E402
from facts import Facts  # noqa: E402  (tools/kb_rollcall/, put on the path by game_data)
from rle_decoder import load_vga_palette_6bit  # noqa: E402

OUT = HERE.parents[1] / "workspace" / "media_convert"
FDOTHER = "FDOTHER.DAT"
PALETTE_BYTES = 256 * 3
FONT = 0x04
NOT_PICTURES = {0x03: "是換色表"}
PICTURE_ARCHIVES = {0x07, 0x0C, 0x3F}        # the nested archives whose items are pictures; the others are sounds
# FDOTHER.DAT entry of the palette the game shows a picture with; every other picture uses the base palette.
BASE_PALETTE = 0x00
PALETTES = {0x07: 0x08, **dict.fromkeys(range(0x45, 0x4A), 0x65), 0x4A: 0x4C, 0x4B: 0x4C, 0x64: 0x63, 0x3A: 0x39}
TITLE_PALETTE = PALETTES[0x07]               # TITLE.DAT holds the same pictures as entry 0x07


class CannotConvert(ValueError):
    pass


@dataclass(frozen=True)
class Media:
    suffix: str
    data: bytes


@lru_cache(maxsize=1)
def _game() -> GameData:
    return GameData(Facts())


def _pick(items, i: int, what: str):
    if not 0 <= i < len(items):
        raise CannotConvert(f"{what}沒有編號 {i:#x}，只有 0 到 {len(items) - 1:#x}")
    return items[i]


def _entry(name: str, i: int) -> bytes:
    game = _game()
    return game.entry(name, _pick(range(game.count(name)), i, name)).data


def _colours(entry: int):
    data = _entry(FDOTHER, entry)
    if len(data) != PALETTE_BYTES:
        raise CannotConvert(f"FDOTHER.DAT 第 {entry:#x} 條不是調色盤")
    return load_vga_palette_6bit(data)


def _png(picture: pictures.Picture, colours) -> Media:
    return Media(".png", png.encode(picture.width, picture.height, picture.pixels, picture.drawn, colours))


def _fdother(index: tuple[int, ...], palette: int | None) -> Media:
    e = index[0]
    data, sheet = _entry(FDOTHER, e), _game().fdother_sheet(e)
    if e in NOT_PICTURES or len(data) == PALETTE_BYTES:
        raise CannotConvert(f"FDOTHER.DAT 第 {e:#x} 條{NOT_PICTURES.get(e, '是調色盤')}，不是圖像或音效")
    items = _game().glyphs(e) if e == FONT else sheet.items if sheet else None
    if (items is None) != (len(index) == 1):
        raise CannotConvert(f"FDOTHER.DAT 第 {e:#x} 條" + ("只有一張圖，不要給格號" if items is None else
                                                         f"有 {len(items)} 項，要指定是哪一項"))
    if items is not None:
        data = _pick(items, index[1], f"FDOTHER.DAT 第 {e:#x} 條").data
    if sheet and sheet.layout == "archive" and e not in PICTURE_ARCHIVES:
        _no_palette(palette)
        return Media(".wav", wav.encode(data))
    if e == FONT:
        picture = pictures.glyph(data)
    elif sheet and sheet.layout == "tiles":
        picture = pictures.commands(data, TILE, TILE)
    elif sheet and sheet.layout == "frames":
        picture = pictures.frame(data)
    else:
        picture = pictures.sized(data)
    return _png(picture, _colours(PALETTES.get(e, BASE_PALETTE) if palette is None else palette))


def _no_palette(palette: int | None) -> None:
    if palette is not None:
        raise CannotConvert("這個項目不使用遊戲的調色盤，不能指定 --palette")


def _picture(name: str, index: tuple[int, ...]) -> pictures.Picture:
    game = _game()
    if name in ("BG.DAT", "TAI.DAT", "TITLE.DAT"):
        return pictures.sized(_entry(name, *index))
    group, i = index
    if name == "FDICON.B24":
        forms = len(game.icons) // ICON_FRAMES
        form = _pick(range(forms), group, name)
        icons = game.icons[form * ICON_FRAMES:(form + 1) * ICON_FRAMES]
        return pictures.commands(_pick(icons, i, f"形態 {group:#x} 的圖示").data, TILE, TILE)
    if name == "FDSHAP.DAT":
        tile_set = _pick(range(game.count(name) // 2), group, "圖磚組")
        return pictures.commands(_pick(game.tile_images(tile_set), i, f"第 {group:#x} 組圖磚").data, TILE, TILE)
    _entry(name, group)
    what = f"{name} 第 {group:#x} 條"
    if name == "DATO.DAT":
        return pictures.sized(_pick(game.portrait_frames(group), i, what).data)
    sheet = game.pose_sheet(group)
    if sheet is None:
        raise CannotConvert(f"{what}是空的")
    return pictures.frame(_pick(sheet.frames, i, what).data)


# file -> what its numbers are
NUMBERS = {FDOTHER: ("條目", "格、字模或取樣（只有一張圖的條目不給）"), "TITLE.DAT": ("條目",), "BG.DAT": ("條目",),
           "TAI.DAT": ("條目",), "DATO.DAT": ("頭像", "表情"), "FIGANI.DAT": ("條目", "畫格"),
           "FDSHAP.DAT": ("圖磚組", "圖磚"), "FDICON.B24": ("形態", "圖示"), "FDMUS.DAT": ("曲目",), "FLAME.ICO": ()}


def convert(name: str, *index: int, palette: int | None = None) -> Media:
    """One item as a file. palette is the FDOTHER.DAT entry of another palette than the one the game uses."""
    name = name.upper()
    if name not in NUMBERS:
        raise CannotConvert(f"{name} 沒有可以轉換的圖像、樂曲或音效；可用的檔案：{'、'.join(NUMBERS)}")
    want = NUMBERS[name]
    if len(index) not in ((1, 2) if name == FDOTHER else (len(want),)):
        raise CannotConvert(f"{name} 的編號是：{'、'.join(want) or '不用編號'}")
    if name == FDOTHER:
        return _fdother(index, palette)
    if name == "FDMUS.DAT":
        _no_palette(palette)
        data = _entry(name, *index)
        if data[:4] != b"FORM":
            raise CannotConvert(f"曲目 {index[0]} 是空的")
        return Media(".mid", midi.from_xmidi(data))
    if name == "FLAME.ICO":
        _no_palette(palette)
        return _png(*pictures.icon(_game().facts.game_bytes(name)))
    default = TITLE_PALETTE if name == "TITLE.DAT" else BASE_PALETTE
    return _png(_picture(name, index), _colours(default if palette is None else palette))


def number(text: str) -> int:
    """Decimal, or hexadecimal with 0x."""
    return int(text, 0)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", help="遊戲檔名：" + "、".join(NUMBERS))
    p.add_argument("number", type=number, nargs="*", help="項目的編號，十進位或 0x 開頭的十六進位；各檔的意思見 _index.md")
    p.add_argument("--palette", type=number, help="改用 FDOTHER.DAT 的這一條調色盤")
    p.add_argument("--out", type=Path, help="輸出檔；預設在 workspace/media_convert/，檔名由遊戲檔名與編號組成")
    args = p.parse_args()
    try:
        media = convert(args.file, *args.number, palette=args.palette)
    except ValueError as e:                     # CannotConvert, or a game file that breaks a rule
        print(f"不能轉換：{e}", file=sys.stderr)
        return 1
    stem = "_".join([args.file.lower().replace(".", "_"), *(f"{n:02x}" for n in args.number)])
    if args.palette is not None:
        stem += f"_palette_{args.palette:02x}"
    out = args.out or OUT / (stem + media.suffix)
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(media.data)
    except OSError as e:
        print(f"不能寫入 {out}：{e.strerror}", file=sys.stderr)
        return 1
    print(f"{out}（{len(media.data)} byte）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
