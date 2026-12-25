"""The pictures of the game files as palette indices (rules.md, "圖像")."""
from __future__ import annotations

import struct
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "decoders"))
import rle_decoder  # noqa: E402

GLYPH_BODY, GLYPH_SHADOW = 0xCD, 0x4C        # DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR
GLYPH_CELL = 16
FRAME_HEADER = 9                             # anim_frame, before the picture of a frame


@dataclass(frozen=True)
class Picture:
    width: int
    height: int
    pixels: bytes
    drawn: bytes                             # 0 where the game leaves the background


def _rle_size(data: bytes, width: int, height: int) -> int | None:
    """Bytes the RLE commands of a picture take; None when they do not end at the end of every row."""
    at = 0
    for _ in range(height):
        left = width
        while left > 0:
            if at >= len(data):
                return None
            op, n = data[at] >> 6, (data[at] & 0x3F) + 1
            at += (2, 2, 1 + n, 1)[op]
            left -= 2 * n if op == 1 else n
        if left:
            return None
    return at


def _run_size(data: bytes, count: int) -> int | None:
    """Bytes the dialog-pixel stream of count pixels takes; None when it does not end with a run."""
    at = 0
    while count > 0:
        if at >= len(data):
            return None
        run = data[at] - 0xC0
        at += 2 if run > 0 else 1
        count -= max(run, 1)
    return at if count == 0 else None


def commands(data: bytes, width: int, height: int) -> Picture:
    """An RLE picture without a size in front."""
    if _rle_size(data, width, height) != len(data):
        raise ValueError("RLE 資料的長度與圖的大小不合")
    _, _, pixels, drawn = rle_decoder.rle_decode_sized(struct.pack("<2H", width, height) + data)
    return Picture(width, height, pixels, drawn)


def sized(data: bytes) -> Picture:
    """A picture with its width and height in front, in the one of the three codings that ends exactly where
    the data ends. Where more than one does, RLE comes first; run and raw then give the same pixels."""
    if len(data) < 4:
        raise ValueError("資料太短，不是圖像")
    width, height = struct.unpack_from("<2H", data)
    body, count = data[4:], width * height
    if count and _rle_size(body, width, height) == len(body):
        return commands(body, width, height)
    if count and _run_size(body, count) == len(body):
        pixels = rle_decoder.dialog_pixel_decode(body, count)
    elif count and count == len(body):
        pixels = body
    else:
        raise ValueError("資料的長度與三種圖像編碼都不合")
    return Picture(width, height, pixels, bytes(p != 0 for p in pixels))


def frame(data: bytes) -> Picture:
    """The picture of one anim_frame."""
    return sized(data[FRAME_HEADER:])


def glyph(data: bytes) -> Picture:
    """A 16x16 font glyph as dialog text shows it. Its shadow reaches one column to the left of the cell and
    one row below it, so the picture is 17x17."""
    side = GLYPH_CELL + 1
    pixels = bytearray(side * side)
    for y, row in enumerate(struct.unpack(f">{GLYPH_CELL}H", data)):
        for x in range(GLYPH_CELL):
            if row & 0x8000 >> x:
                at = y * side + x + 1
                pixels[at] = GLYPH_BODY
                pixels[at + side - 1] = pixels[at + side] = GLYPH_SHADOW
    return Picture(side, side, bytes(pixels), bytes(p != 0 for p in pixels))


def icon(data: bytes) -> tuple[Picture, list[tuple[int, int, int]]]:
    """A Windows icon file with one 16-colour picture, and its colours."""
    kind, count, size, start = struct.unpack_from("<2xHH8xII", data)
    head, width, rows, _, bits, packed = struct.unpack_from("<I2i2HI", data, start)
    if (kind, count, bits, packed) != (1, 1, 4, 0) or start + size != len(data):
        raise ValueError("不是只有一張 16 色圖的圖示檔")
    height, at = rows // 2, start + head
    colours = [(r, g, b) for b, g, r, _ in struct.iter_unpack("4B", data[at:at + 64])]
    stride, mask_stride = (width * 4 + 31) // 32 * 4, (width + 31) // 32 * 4
    at += 64
    mask = at + stride * height
    pixels, drawn = bytearray(), bytearray()
    for y in reversed(range(height)):                           # the bottom row comes first
        for x in range(width):
            pixels.append(data[at + y * stride + x // 2] >> (0 if x % 2 else 4) & 15)
            drawn.append(~data[mask + y * mask_stride + x // 8] >> (7 - x % 8) & 1)
    return Picture(width, height, bytes(pixels), bytes(drawn)), colours
