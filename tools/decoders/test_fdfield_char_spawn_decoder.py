"""Tests of the FDFIELD spawn-record decoder and the tools built on it, on the real FDFIELD.DAT.

Expected values were read by hand from a hex dump of the records and from src/include/common.h.

    python tools/decoders/test_fdfield_char_spawn_decoder.py [-k NAME]
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "kb_overhaul"), str(HERE.parent / "chevt_audit")]
import enum_live_consequence  # noqa: E402
import fdfield_char_spawn_decoder as decoder  # noqa: E402
import fdfield_event_decoder as events  # noqa: E402
import gen_ch_encounters  # noqa: E402
import gen_ch_section3  # noqa: E402

BLOB = events.FDFIELD.read_bytes()
OFFSETS = events.read_offset_table(BLOB)


def record(chapter: int, index: int) -> dict:
    return decoder.decode_record(decoder.chapter_entry(BLOB, OFFSETS, chapter), index)


class Decoder(unittest.TestCase):
    def test_ai_class_has_its_name_in_the_source(self):
        # chapter 10 record 1: +0x11 = 04; chapter 15 record 58: +0x11 = 07
        self.assertIn("ai=AI_CLASS_MOVE_TO_TILE(", decoder.fmt_record(1, record(10, 1))[0])
        self.assertIn("ai=AI_CLASS_ESCAPE_AT_TILE(", decoder.fmt_record(58, record(15, 58))[0])

    def test_ai_fields_have_the_names_of_char_spawn_record(self):
        # chapter 10 record 1 walks to (8, 10): 00 50 01 01 04 ... 04 08 0a
        r = record(10, 1)
        self.assertEqual((r["ai_tile_event"], r["ai_param1"], r["ai_param2"]), (1, 8, 10))
        self.assertIn("ai_param1=0x08 ai_param2=0x0A ai_tile_event=0x01", decoder.fmt_record(1, r)[0])

class Encounters(unittest.TestCase):
    """Chapter 12: records 0-30 are placed (groups 0-4), 31-59 have spawn_group 0xFF."""

    def test_records_of_the_reserved_group_are_left_out(self):
        d = gen_ch_encounters.chapter_data(BLOB, OFFSETS, 12)
        self.assertEqual(d["reserved_record_indices"], list(range(31, 60)))
        self.assertEqual(d["spawning_record_count"], 31)

    def test_the_chapter_text_calls_the_reserved_records_by_their_group(self):
        d = gen_ch_encounters.chapter_data(BLOB, OFFSETS, 12)
        text = gen_ch_section3.fmt_chapter(d, {}, {}, {}, {"enemy": set(), "item": set()})
        self.assertIn("另有 29 筆出場群組 0xFF 的紀錄不生成", text)
        self.assertNotIn("race_id", text)

class LiveConsequences(unittest.TestCase):
    def test_a_drop_event_is_live_only_when_its_record_can_be_placed(self):
        # chapter 12 record 1 (group 0) drops 02 25 00; no other record of the chapter drops an event
        drops = [r for r in enum_live_consequence.enum_chapter(BLOB, OFFSETS, 12) if r.path == "P2_kill_drop"]
        self.assertEqual([(r.local_idx, r.index, enum_live_consequence.is_live(r)) for r in drops], [(1, 0x25, True)])
        r = enum_live_consequence.Ref(1, "P2_kill_drop", 0, 3, "", enum_live_consequence.UNPLACED)
        self.assertFalse(enum_live_consequence.is_live(r))

    def test_a_turn_event_that_a_handler_arms_is_live(self):
        # turn_events of chapter 27: [0] 1b... the entries with turn 0xFF and a handler are armed by
        # writes to turn_events[].turn in src/field/chevt1.c and chevt2.c; nothing writes [1] of chapter 27
        waiting = {(r.chapter, r.local_idx, r.index): enum_live_consequence.is_live(r)
                   for n in range(1, 31) for r in enum_live_consequence.enum_chapter(BLOB, OFFSETS, n)
                   if r.path == "P3_turn_event" and r.raw.startswith("turn=255") and r.index != 0xFF}
        self.assertEqual(len(waiting), 11)
        self.assertEqual([k for k, live in waiting.items() if not live], [(27, 1, 0x41)])


if __name__ == "__main__":
    unittest.main()
