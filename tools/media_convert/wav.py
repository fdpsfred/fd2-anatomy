"""WAV files of the sound effect samples."""
from __future__ import annotations

import struct

RATE = 0x2B11                      # 11025 Hz: AIL_internal_init_sample_inner 0x411FE
CHANNELS, BYTES = 1, 1             # format 0 (0x411F0): 8-bit unsigned mono, the sample format of 8-bit WAV


def encode(samples: bytes) -> bytes:
    form = struct.pack("<2H2I2H", 1, CHANNELS, RATE, RATE * CHANNELS * BYTES, CHANNELS * BYTES, 8 * BYTES)
    body = (b"WAVEfmt " + struct.pack("<I", len(form)) + form
            + b"data" + struct.pack("<I", len(samples)) + samples + b"\0" * (len(samples) % 2))
    return b"RIFF" + struct.pack("<I", len(body)) + body
