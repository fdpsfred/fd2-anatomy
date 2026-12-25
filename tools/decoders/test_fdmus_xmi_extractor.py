"""Tests of the FDMUS.DAT tool's chapter music table.

Expected values are the bytes at 0x51E63 (player) and 0x51E81 (enemy) of FD2.LE, one per chapter
(resource_info/fdmus.md).

    python tools/decoders/test_fdmus_xmi_extractor.py [-k NAME]
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fdmus_xmi_extractor as fdmus  # noqa: E402


class TurnMusic(unittest.TestCase):
    def test_the_tables_are_read_from_the_program(self):
        player, enemy = fdmus.turn_tracks()
        self.assertEqual((len(player), player[:5], player[29]), (30, bytes([0x13, 0x13, 0x13, 0x13, 0x03]), 0x08))
        self.assertEqual((len(enemy), enemy[:5], enemy[29]), (30, bytes([0x0C, 0x0C, 0x01, 0x0C, 0x06]), 0x08))


if __name__ == "__main__":
    unittest.main()
