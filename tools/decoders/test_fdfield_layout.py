"""Tests of the FDFIELD battle-setup summaries (turn events, step events, pickups) on the real file.

Expected values were read by hand from a hex dump of the entries; field names are those of
src/include/field.h.

    python tools/decoders/test_fdfield_layout.py [-k NAME]
"""
from __future__ import annotations

import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fdfield_event_decoder as events  # noqa: E402
import fdfield_layout_inspector as layout  # noqa: E402

BLOB = events.FDFIELD.read_bytes()
OFFSETS = events.read_offset_table(BLOB)


def printed(command, *args) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        command(*args)
    return out.getvalue()


class TurnEvents(unittest.TestCase):
    def test_an_entry_without_a_handler_is_not_counted(self):
        # chapter 12: 01 23 00, 05 24 01, then 14 x FF FF 00
        self.assertIn("turn_events: 2/16 used", printed(events.cmd_chapter, BLOB, OFFSETS, 12))

    def test_a_phase_is_the_team_whose_turn_starts_next(self):
        # chapter 1 entry 0: 03 00 01
        self.assertIn("turn=  3  handler_idx=0x00  phase=1 (TEAM_NPC)",
                      printed(events.cmd_chapter, BLOB, OFFSETS, 1))

    def test_the_list_of_handlers_leaves_out_entries_without_one(self):
        text = printed(events.cmd_dump_opcodes, BLOB, OFFSETS)
        self.assertIn("  0x23 (1)  [ch12:t1/p0]", text)
        self.assertNotIn("  0xFF (", text)


class Layout(unittest.TestCase):
    def summary(self, chapter: int) -> dict:
        return layout.parse_battle_setup(layout.read_dat_entry(layout.FDFIELD_PATH, (chapter - 1) * 3 + 1), chapter - 1)

    def test_an_event_entry_without_a_handler_is_not_counted(self):
        # chapter 27: turn events ff 3f 00, ff 41 00, then ff ff 00; step events 3e 00, 54 01, then ff 00
        self.assertEqual(self.summary(27)["turn_events_used"], 2)
        self.assertEqual(self.summary(27)["step_events_used"], 2)

    def test_pickups_that_are_not_all_zero_are_counted(self):
        # an all-zero entry reads as "item 0"; chapter 27 fills 6, chapter 1 fills 3 and the last 4
        self.assertEqual(self.summary(27)["pickups_not_zero"], 6)
        self.assertEqual(self.summary(1)["pickups_not_zero"], 7)

if __name__ == "__main__":
    unittest.main()
