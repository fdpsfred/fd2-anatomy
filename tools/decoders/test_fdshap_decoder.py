"""Tests of the FDSHAP.DAT decoder's text for a tile's attribute flags.

Expected names are those of src/include/battle.h; what each bit does is in resource_info/fdshap.md.

    python tools/decoders/test_fdshap_decoder.py [-k NAME]
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fdshap_decoder as decoder  # noqa: E402


class Flags(unittest.TestCase):
    def test_animation_bits_have_their_names_in_the_source(self):
        self.assertEqual(decoder.flag_names(0x10), "TILE_ATTR_ANIM_AMBIENT")
        self.assertEqual(decoder.flag_names(0x0C), "TILE_ATTR_ANIM_STEP_1|TILE_ATTR_ANIM_STEP_2")
        self.assertEqual(decoder.flag_names(0x00), "-")

    def test_pickup_and_overlay_bits_have_their_names_in_the_source(self):
        # 0x60 is the mask of the two pickup kinds, not a bit of its own
        self.assertEqual(decoder.flag_names(0xA0), "TILE_ATTR_PICKUP_CHEST|TILE_ATTR_OVER_CHARS")
        self.assertEqual(decoder.flag_names(0x40), "TILE_ATTR_PICKUP_BURIED")


if __name__ == "__main__":
    unittest.main()
