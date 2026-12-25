"""PNG files with a palette, the same bytes on every machine."""
from __future__ import annotations

import struct
import zlib

BLOCK = 0xFFFF                     # longest stored deflate block


def _stored(data: bytes) -> bytes:
    """A zlib stream of stored blocks: what a compressor writes differs between zlib versions, this does not."""
    out = [b"\x78\x01"]
    for at in range(0, len(data), BLOCK):
        part = data[at:at + BLOCK]
        out.append(struct.pack("<BHH", at + BLOCK >= len(data), len(part), len(part) ^ 0xFFFF) + part)
    return b"".join(out) + struct.pack(">I", zlib.adler32(data))


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def encode(width: int, height: int, pixels: bytes, drawn: bytes, colours: list[tuple[int, int, int]]) -> bytes:
    """pixels are indices into colours; where drawn is 0 the picture is transparent.

    Transparent pixels get the lowest index no drawn pixel uses, so every drawn pixel keeps its own index.
    """
    if not len(pixels) == len(drawn) == width * height:
        raise ValueError("像素數與圖的大小不合")
    colours, alpha = list(colours), b""
    if 0 in drawn:
        used = {p for p, d in zip(pixels, drawn) if d}
        clear = min(set(range(256)) - used, default=None)
        if clear is None:
            raise ValueError("256 個顏色全部用到，沒有索引可以表示透明")
        pixels = bytes(p if d else clear for p, d in zip(pixels, drawn))
        colours += [(0, 0, 0)] * (clear + 1 - len(colours))
        alpha = b"\xff" * clear + b"\0"
    rows = b"".join(b"\0" + pixels[y * width:(y + 1) * width] for y in range(height))
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 3, 0, 0, 0))
            + _chunk(b"PLTE", b"".join(map(bytes, colours)))
            + (_chunk(b"tRNS", alpha) if alpha else b"")
            + _chunk(b"IDAT", _stored(rows)) + _chunk(b"IEND", b""))
