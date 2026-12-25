"""Tests of the cut-content survey, against the real FD2.LE and game files (Ghidra has FD2.LE open).

    python tools/cut_content/test_cut_content.py [-k NAME]
"""
from __future__ import annotations

import csv
import io
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import game_data  # noqa: E402
import program  # noqa: E402
import story  # noqa: E402
import survey  # noqa: E402
from kinds import EMPTY_USED, LIMITED, UNSURE, ZERO  # noqa: E402

PROG = program.Program()
DATA = game_data.GameData(PROG.facts)
STORY = story.Story(PROG, DATA)
SURVEY = survey.Survey(PROG)


class ProgramSide(unittest.TestCase):
    def test_call_args_gives_every_immediate(self):
        """fd2_cutscene_event_trigger: every value is an immediate, also the four (0x27, 0x34, 0x37, 0x43)
        pushed in one branch and passed by a call another branch jumps to."""
        values = {a.value for a in PROG.call_args("fd2_cutscene_event_trigger", 0)}
        self.assertNotIn(None, values)
        self.assertLessEqual({0x63, 0x5A, 0x59, 0x27, 0x34, 0x37, 0x43}, values)

    def test_call_args_follows_pushes_that_jump_into_a_shared_call(self):
        """The dialog call at 0x16073 is shared: its page comes from two globals pushed on two paths."""
        texts = {a.text for a in PROG.call_args("fd2_display_dialog_scene", 1) if a.value is None}
        for want in ("data_fd2_dialog_last_action_text_id_param", "data_fd2_dialog_drop_swap_text_id_param"):
            self.assertTrue(any(want in t for t in texts), (want, texts))

    def test_reachability_starts_at_the_entry_point_and_narrows_dispatch_tables(self):
        full = PROG.reachable({})
        self.assertLessEqual({"main", "fd2_game_main_loop", "fd2_chapter_30_end"}, full)
        self.assertNotIn("fd2_render_battle_preview_screen", full)
        gone = full - PROG.reachable({"data_fd2_chapter_event_handler_table": set()})
        self.assertTrue(gone)
        self.assertTrue(all(n.startswith("fd2_") for n in gone), gone)


class GameFiles(unittest.TestCase):
    """Item counts against facts of the files that do not come from the parser under test."""

    def test_every_archive_is_covered_and_its_entries_fill_the_file(self):
        for name in game_data.ARCHIVES:
            raw = PROG.facts.game_bytes(name)
            items = DATA.entries(name)
            self.assertEqual(items[0].start, 6 + 4 * (len(items) + 1), name)
            self.assertEqual(sum(len(i.data) for i in items) + items[0].start, len(raw), name)

    def test_fdother_sheets_of_each_layout(self):
        """Counts written in the entries themselves (LMI1 and 24x24 headers) or known from the code."""
        for entry, layout, n in ((0x01, "tiles", 20), (0x02, "menu", 78), (0x05, "sprites", 138),
                                 (0x06, "sprites", 230), (0x1F, "archive", 13), (0x36, "frames", 111),
                                 (0x60, "tiles", 84)):
            sheet = DATA.fdother_sheet(entry)
            self.assertEqual((sheet.layout, len(sheet.items)), (layout, n), hex(entry))
        for entry in (0x00, 0x04, 0x0B, 0x61, 0x66):
            self.assertIsNone(DATA.fdother_sheet(entry), hex(entry))

    def test_every_entry_parses(self):
        self.assertEqual({len(DATA.portrait_frames(i)) for i in range(DATA.count("DATO.DAT"))}, {4})
        for i in range(DATA.count("FIGANI.DAT")):
            DATA.pose_sheet(i)
        self.assertEqual(len(DATA.icons), 1680)
        for c in range(DATA.maps):
            s = DATA.setup(c)
            w, h, tiles = DATA.tile_map(c)
            self.assertEqual(len(tiles), w * h)
            images, attrs = DATA.tile_images(s.tile_set), DATA.tile_attributes(s.tile_set)
            self.assertGreater(len(images), max(t[0] & 0x3FF for t in tiles))
            self.assertGreater(len(attrs), max(t[0] & 0x3FF for t in tiles))
        self.assertEqual(sum(DATA.text.page_count(i) for i in range(DATA.text.entry_count)), 1016)


class Chapters(unittest.TestCase):
    """What happens in each chapter; expectations read by hand from src/field and FDFIELD.DAT."""

    def test_groups_placed_by_script_and_by_turn(self):
        self.assertEqual(set_of_groups(0), {0, 1, 2, 3, 4, 5, 6, 7})          # chapter 1: 10 and 11 are never placed
        self.assertEqual(set_of_groups(7), {0, 2, 3, 4, 5, 6, 7})             # handler 1b places group = turn
        self.assertEqual(set_of_groups(0x1F), {0, 1, 3, 5})                   # second prologue scene
        self.assertEqual(set_of_groups(28), {0, 1, 2, 3, 4, 5, 6, 7, 8, 9})   # state starts at 4, up to 7

    def test_events_that_only_fire_after_their_turn_is_rewritten(self):
        live = STORY.handlers(28)
        self.assertLessEqual({0x4A, 0x4C, 0x4F, 0x4B, 0x48}, set(live))
        self.assertFalse(STORY.turn_fires(26, 1))              # its turn is 0xFF and nothing rewrites it

    def test_tail_shared_by_two_functions_belongs_to_both(self):
        a = PROG.call_args("fd2_place_spawn_group_and_dump_tmp", 0)
        tail = next(x for x in a if x.func == "fd2_spawn_group_1_and_show_dialog_page_1")
        self.assertIn("fd2_chapter_event_handler_05__ch13_thunk", PROG.entries_reaching(tail.push))

    def test_a_handler_without_a_return_runs_into_the_next_function(self):
        """Handler 0x20 of chapter 10 pushes and falls into the code that places group 1 and shows page 1;
        handlers 0x18 and 0x22 reach page 3 the same way."""
        self.assertIn(1, STORY.groups(9))
        self.assertEqual(status("文字", (10, 1), (10, 3), (7, 3)), {None})

    def test_a_tail_jump_counts_as_running_the_function(self):
        """Spell 8 pushes its id and jumps into the handler of spell 0."""
        run = PROG.closure(("fd2_spell_handler_id_8_via_targeted_blink",))
        self.assertIn("fd2_animate_spell_impact_per_target", run)


def set_of_groups(chapter):
    return set(STORY.groups(chapter))


def kind(name):
    return next(k for k in SURVEY.kinds if k.name == name)


def status(name, *keys):
    return {kind(name).entries[k].status for k in keys}


class Rules(unittest.TestCase):
    """Used and unused items of every kind; the expectations were read by hand from src and the assembly."""

    def test_kinds_cover_the_ticket_and_every_item_of_the_files(self):
        raw = PROG.facts.game_bytes
        first = lambda n: struct.unpack_from("<I", raw(n), 6)[0]  # noqa: E731
        archive = {n: (first(n) - 6) // 4 - 1 for n in game_data.ARCHIVES}     # offsets, the last is the file end
        shapes = []
        at = struct.unpack_from(f"<{archive['FDSHAP.DAT']}I", raw("FDSHAP.DAT"), 6)
        for a in at[::2]:                                    # tile sheet, then its attributes
            table = struct.unpack_from("<I", raw("FDSHAP.DAT"), a + 6)[0]
            shapes.append((table - 6) // 4)
        total = {k.name: len(k.entries) for k in SURVEY.kinds}
        want = {"圖像條目": archive["FDOTHER.DAT"], "頭像": 4 * archive["DATO.DAT"], "戰鬥背景": archive["BG.DAT"],
                "戰鬥平台": archive["TAI.DAT"], "地圖圖示": struct.unpack_from("<H", raw("FDICON.B24"), 4)[0],
                "字模": 1824, "片頭與結局動畫": archive["ANI.DAT"], "TITLE.DAT 的圖": archive["TITLE.DAT"],
                "地圖": archive["FDFIELD.DAT"] // 3, "音樂": archive["FDMUS.DAT"],
                "道具": PROG.size("data_fd2_battle_item_effect_table") // 23,
                "法術": PROG.size("data_fd2_battle_spell_effect_table") // 7}
        for name, n in want.items():
            self.assertEqual(total[name], n, name)
        self.assertLessEqual(abs(total["圖磚"] - sum(shapes)), len(shapes))
        self.assertLessEqual({"文字", "單位", "轉職資料", "回合事件", "踩踏事件", "寶箱與埋藏物", "音效", "戰鬥圖", "圖磚",
                              "事件處理函式", "過場腳本", "執行檔資料", "遊戲檔案"}, set(total))

    def test_pictures(self):
        self.assertEqual(status("圖像條目", 0x60, 0x61, 0x62), {ZERO})
        self.assertEqual(status("圖像條目", 0x10, 0x11, 0x23, 0x24, 0x28, 0x2E, 0x45, 0x5B), {None})
        self.assertEqual(status("圖集格", (0x01, 0x13), (0x05, 0x3A), (0x06, 0x7D), (0x36, 0x6D), (0x0D, 0x17)), {ZERO})
        self.assertEqual(status("圖集格", (0x01, 0x12), (0x05, 0x82), (0x06, 0x4A), (0x06, 0x4C), (0x0C, 0x17)), {None})
        self.assertEqual(status("戰鬥背景", 38, 45), {ZERO})
        self.assertEqual(status("戰鬥圖", (337, 19), (0x20 * 3, 0)), {None})

    def test_text_units_items_and_spells(self):
        self.assertEqual(status("文字", (0, 0), (0, 0x226), (1, 0x0A), (32, 0x0A)), {ZERO})
        self.assertEqual(status("文字", (0, 1), (1, 0), (32, 0), (0, 0x218), (0, 0x23C)), {None})
        self.assertEqual(status("單位", 0x27, 0x4A, 0x80), {ZERO})
        self.assertEqual(status("單位", 0x00, 0x30, 0x42, 0x86), {None})
        self.assertEqual(status("道具", 0x0C, 0xA3), {ZERO})
        self.assertEqual(status("道具", 0x0D, 0x4C), {LIMITED})
        self.assertEqual(status("法術", 0x1F), {ZERO})
        self.assertEqual(status("法術", 0x09, 0x0D, 0x1C), {LIMITED})

    def test_sound_events_and_files(self):
        self.assertEqual(status("音樂", 0, 2, 5, 7, 9), {EMPTY_USED})
        self.assertEqual(status("音效", (0x33, 3)), {ZERO})
        self.assertEqual(status("音效", (0x5B, 2), (0x5E, 2), (0x5C, 1)), {None})
        self.assertEqual(status("回合事件", (26, 1)), {ZERO})
        self.assertEqual(status("遊戲檔案", "NULL.MDI"), {UNSURE})
        self.assertEqual(status("遊戲檔案", "TITLE.DAT", "FLAME.ICO"), {ZERO})
        self.assertEqual(status("遊戲檔案", "SAMPLE.AD", "FDTXT.DAT"), {None})


class ClueList(unittest.TestCase):
    def test_a_reader_gets_every_clue_with_its_required_fields(self):
        text = survey.tsv(survey.COLUMNS, SURVEY.clue_rows())
        rows = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
        self.assertEqual(len(rows), sum(int(t[-1]) for t in SURVEY.totals()))
        for r in rows:
            for col in ("來源", "函式或資料", "位址", "原文", "資源種類", "狀態"):
                self.assertTrue(r[col], r)
            self.assertRegex(r["位址"], r"^(0x[0-9a-f]+|[A-Z0-9]+\.[A-Z0-9]+\+0x[0-9a-f]+)$")
            self.assertNotIn("\n", r["原文"])

    def test_the_list_in_the_repository_is_current(self):
        self.assertEqual(survey.CLUES.read_text(encoding="utf-8"),
                         survey.tsv(survey.COLUMNS, SURVEY.clue_rows()))


if __name__ == "__main__":
    unittest.main()
