"""Tests for enum_live_consequence.py against the real FDFIELD.DAT and FDSHAP.DAT.
Run: python tools/chevt_audit/test_enum_live_consequence.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enum_live_consequence as E  # noqa: E402

BLOB = E.fev.FDFIELD.read_bytes()
OFFSETS = E.fev.read_offset_table(BLOB)


def refs(chapter, path):
    return {r.local_idx: r for r in E.enum_chapter(BLOB, OFFSETS, chapter) if r.path == path}


class Placed(unittest.TestCase):
    def test_pickup_without_a_tile_is_not_live(self):
        # chapters 1 and 2 fill pickup 12 as an event, but no tile of the map carries its number
        for chapter in (1, 2):
            ref = refs(chapter, "P1_tile_event")[12]
            self.assertEqual((ref.note, E.is_live(ref)), (E.NO_TILE, False), chapter)

    def test_pickups_on_the_map_are_live(self):
        # chapter 26: the five chests that share one handler
        got = refs(26, "P1_tile_event")
        self.assertEqual(sorted(got), [0, 1, 2, 3, 4])
        self.assertTrue(all(E.is_live(r) for r in got.values()))

    def test_step_events_need_a_tile_too(self):
        # chapter 7: every step event the table names has a tile on the map
        got = refs(7, "P4_tile_step")
        self.assertTrue(got and all(E.is_live(r) for r in got.values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
