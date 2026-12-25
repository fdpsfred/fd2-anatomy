"""Tests of the chapter shop sections, on the tables of the original FD2.LE.

Expected lists are the bytes of data_fd2_chapter_town_metadata_table (0x6238D) read by hand; which
entry belongs to which chapter is in assets/tables/chapter_town_metadata.md.

    python tools/kb_overhaul/test_gen_ch_shops.py [-k NAME]
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_ch_shops as gen  # noqa: E402


class Shops(unittest.TestCase):
    def test_a_chapter_has_the_entry_of_the_town_before_it(self):
        # entry 24: 00 04 58, weapons 09 1c 29 32 ..., items c2 c3 c4 c5, mystery c3 cf 28
        text = gen.chapter_section(26)
        self.assertIn("第 24 筆", text)
        self.assertRegex(text, r"\*\*武器店\*\*：[^、]+\(0x09\)、[^、]+\(0x1C\)、")
        self.assertRegex(text, r"\*\*神秘商店\*\*（.*）：[^、]+\(0xC3\)、[^、]+\(0xCF\)、[^、]+\(0x28\)$")

    def test_chapters_without_a_town_have_no_shop(self):
        # chapter 1 starts in the battle; the others have a flag in data_fd2_chapter_no_town_flag_table
        self.assertEqual([n for n in range(1, 31) if gen.chapter_section(n) == "## 商店\n\n本章出戰前沒有城鎮，沒有商店。"],
                         [1, 23, 24, 25, 28, 29, 30])

    def test_the_hidden_hotkey_and_the_option_it_works_on_are_named(self):
        # entry 24: cursor 4 (church), scan code 0x58; entry 0: cursor 0 (tavern), 0x54
        self.assertIn("**神秘商店**（游標停在教會時按 Shift+F5）：", gen.chapter_section(26))
        self.assertIn("**神秘商店**（游標停在酒店時按 Shift+F1）：", gen.chapter_section(2))


if __name__ == "__main__":
    unittest.main()
