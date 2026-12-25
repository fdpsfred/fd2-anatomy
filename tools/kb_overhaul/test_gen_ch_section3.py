"""Tests of the names the chapter generators print: they are the pages of FDTXT.DAT entry 0.

    python tools/kb_overhaul/test_gen_ch_section3.py [-k NAME]
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_ch_section3 as gen  # noqa: E402


class Names(unittest.TestCase):
    def test_every_item_has_the_name_of_its_page(self):
        # 215 items; the pages of 0x6C-0x7A are blank
        names = gen.load_item_names()
        self.assertEqual((len(names), names[0x00], names[0x65], names[0xD6]), (215 - 15, "短劍", "傳送法杖", "火之眼"))

    def test_every_unit_has_the_name_of_its_page(self):
        # enemy_data index = unit id - 0x44; the pages of the six speakers (0x4B, 0x80-0x84) are blank
        names = gen.load_enemy_names()
        self.assertEqual((len(names), names[0x01], names[0x2C], names[0x43]), (68 - 6, "騎兵", "機甲突擊兵", "卡納恩三世"))

    def test_every_character_has_the_name_of_its_page(self):
        names = gen.load_char_names()
        self.assertEqual((len(names), names[0x00], names[0x1F]), (0x20, "索爾", "渥德"))


if __name__ == "__main__":
    unittest.main()
