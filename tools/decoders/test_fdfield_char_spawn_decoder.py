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
        self.assertIn("紀錄 31～59 的出場群組是 0xFF，不會出場", gen_ch_section3.chapter_section(12))

    def test_only_the_treasures_on_the_map_are_listed(self):
        # chapter 1: pickups 0-2 and 12-15 are filled, but the map has three pickup tiles, numbered 0-2;
        # (7,13) is F8 00 00 00: tile 0xF8, attribute 0x20 (chest), number 0
        d = gen_ch_encounters.chapter_data(BLOB, OFFSETS, 1)
        self.assertEqual([(t["x"], t["y"], t.get("item_id"), t.get("gold")) for t in d["map_pickups"]],
                         [(7, 13, 0xC0, None), (3, 12, None, 3000), (0, 10, None, 5000)])

    def test_item_0_is_a_drop(self):
        # chapter 4 record 0, a thief, ends 01 00 00 00 00: group 1, kind 0 (item), item 0x00; its
        # other placed records with a drop are items 4, events 0x0C 4, dialog page 6
        d = gen_ch_encounters.chapter_data(BLOB, OFFSETS, 4)
        first = d["drops"][0]
        self.assertEqual((first["idx"], first["char_id"], first["type"], first["item_id"]), (0, 0x60, "item", 0))

    def test_a_drop_is_told_apart_by_its_kind(self):
        # chapter 15: record 48 drops 03 07 00 (dialog page 7), record 58 drops 02 27 00 (event 0x27),
        # record 33 drops CB 00 00 (no such kind)
        d = {r["idx"]: r for r in gen_ch_encounters.chapter_data(BLOB, OFFSETS, 15)["drops"]}
        self.assertEqual((d[48]["type"], d[48]["page"]), ("dialog", 7))
        self.assertEqual((d[58]["type"], d[58]["handler_idx"]), ("event", 0x27))
        self.assertEqual((d[33]["type"], d[33]["kind"]), ("invalid", 0xCB))

    def test_units_of_different_spawn_groups_are_not_added_up(self):
        # chapter 12: the orcs of level 10 are records of groups 0, 2, 3 and 4 (+0x15), so the table must not
        # read as one starting force
        d = gen_ch_encounters.chapter_data(BLOB, OFFSETS, 12)
        self.assertEqual([(u["char_id"], u["count"], u["records"]) for u in d["units"] if u["spawn_group"] == 3],
                         [(0x5B, 2, [19, 20]), (0x66, 3, [21, 22, 23]), (0x58, 1, [24])])

    def test_the_chapter_text_has_a_row_per_group_with_its_records(self):
        # chapter 12: group 3 is records 19-24 (two 0x5B, three 0x66, one 0x58); record 0 (0x11, team 1) is an ally
        text = gen_ch_section3.chapter_section(12)
        self.assertIn("| 3 | 21～23 | 獸人 (0x66) | 15 | 3 | 0 |", text)
        self.assertIn("| 1 | 0 | 米亞斯多德 (0x11) | 18 | 1 | 4 |", text)

    def test_chests_that_run_an_event_are_listed_with_the_treasures(self):
        # chapter 26: pickups 0-4 are 02 3A 00
        text = gen_ch_section3.chapter_section(26)
        self.assertEqual(text.count("| 事件 0x3A |"), 5)

class LiveConsequences(unittest.TestCase):
    def test_a_drop_event_is_live_only_when_its_record_can_be_placed(self):
        # chapter 12 record 1 (group 0) drops 02 25 00; no other record of the chapter drops an event
        drops = [r for r in enum_live_consequence.enum_chapter(BLOB, OFFSETS, 12) if r.path == "P2_kill_drop"]
        self.assertEqual([(r.local_idx, r.index, enum_live_consequence.is_live(r)) for r in drops], [(1, 0x25, True)])
        r = enum_live_consequence.Ref(1, "P2_kill_drop", 0, 3, "", enum_live_consequence.UNPLACED)
        self.assertFalse(enum_live_consequence.is_live(r))

    def test_a_turn_event_that_a_handler_arms_is_live(self):
        # the entries with turn 0xFF and a handler are armed by writes to turn_events[].turn in
        # src/field/chevt1.c and chevt2.c; nothing writes turn_events[1] of chapter 27
        waiting = {(r.chapter, r.local_idx, r.index): enum_live_consequence.is_live(r)
                   for n in range(1, 31) for r in enum_live_consequence.enum_chapter(BLOB, OFFSETS, n)
                   if r.path == "P3_turn_event" and r.raw.startswith("turn=255") and r.index != 0xFF}
        self.assertEqual(len(waiting), 11)
        self.assertEqual([k for k, live in waiting.items() if not live], [(27, 1, 0x41)])


if __name__ == "__main__":
    unittest.main()
