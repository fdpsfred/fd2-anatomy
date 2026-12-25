"""Tests of the FDTXT.DAT parser's description of the entries.

What entries 31-33 hold is in resource_info/fdtxt.md (the ending, loaded with chapter_id 30, and the
two prologue scenes, loaded by fd2_chapter_01_init with chapter_id 31 and 32).

    python tools/decoders/test_fdtxt_parser.py [-k NAME]
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fdtxt_parser  # noqa: E402


class Purpose(unittest.TestCase):
    def test_the_entries_after_the_chapters_are_the_ending_and_the_prologue(self):
        self.assertEqual([fdtxt_parser.purpose_for(i) for i in (31, 32, 33)],
                         ["ending (chapter_id=30)", "prologue, second scene (chapter_id=31)",
                          "prologue, first scene (chapter_id=32)"])


if __name__ == "__main__":
    unittest.main()
