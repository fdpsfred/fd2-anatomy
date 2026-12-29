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
from kinds import EMPTY, EMPTY_USED, LIMITED, UNREAD, UNSURE, ZERO  # noqa: E402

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
        full = PROG.reachable({})[0]
        self.assertLessEqual({"main", "fd2_game_main_loop", "fd2_chapter_30_end"}, full)
        self.assertNotIn("fd2_render_password_screen", full)
        gone = full - PROG.reachable({"data_fd2_chapter_event_handler_table": set()})[0]
        self.assertTrue(gone)
        self.assertTrue(all(n.startswith("fd2_") for n in gone), gone)


    def test_a_function_in_two_pieces(self):
        """The loop of fd2_check_battle_end_condition lies behind the next function; its exit is 0x206c4."""
        rows = PROG.code["fd2_check_battle_end_condition"]
        self.assertEqual(sum(i.size for i in rows), next(iter(PROG.ghidra.functions["fd2_check_battle_end_condition"]))[1])
        self.assertEqual((rows[-1].addr, rows[-1].op), (0x206C4, "ret"))
        self.assertFalse(any("fd2_load_chapter_battle_data" in i.text for i in rows))
        self.assertEqual(PROG.func_at(0x205DF), "fd2_init_battle_state_for_chapter")

    def test_stores_are_told_from_reads(self):
        """0x11ac9 only writes the BIOS tick word; the movement cost table is only read or passed on."""
        name = "data_fd2_input_idle_current_bios_tick_word"
        slots = [s for s, t in PROG.fix.items() if t == PROG.addr(name)]
        self.assertTrue(slots and all(map(PROG.stores, slots)))
        slots = [s for s, t in PROG.fix.items() if t == PROG.addr("data_fd2_battle_movement_cost_table")]
        self.assertTrue(slots and not any(map(PROG.stores, slots)))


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
        self.assertIn("fd2_chapter_event_handler_05__ch13_reinforcement", PROG.entries_reaching(tail.push))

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
        self.assertEqual(status("戰鬥圖", (337, 18), (0x20 * 3, 0), (0x27 * 3 + 1, 0)), {None})

    def test_pictures_of_casts_and_fights(self):
        """Enemies never cast spell 8, the ending skips frames held for 0 ticks, unarmed units never attack."""
        self.assertEqual(status("圖像條目", 0x1E), {ZERO})
        self.assertEqual(status("圖集格", *[(0x1E, i) for i in range(0x20)]), {ZERO})
        self.assertEqual(status("圖像條目", 0x12, 0x14, 0x1C, 0x21, 0x2B, 0x2C), {None})
        self.assertEqual(status("圖集格", (0x06, 0x4C), (0x02, 3 * 0x19)), {None})
        self.assertEqual(status("戰鬥圖", (337, 19)), {ZERO})
        self.assertEqual(status("戰鬥圖", *[(None, 3 * f + 1) for f in (0x85, 0x86, 0x87)]), {EMPTY})
        self.assertEqual(status("戰鬥圖", (None, 3 * 0x30 + 1)), {EMPTY_USED})

    def test_data_objects(self):
        at = PROG.addr
        self.assertEqual(status("執行檔資料", at("data_fd2_ui_game_options_menu_slots_template"),
                                at("data_fd2_audio_bgm_driver_handle")), {UNREAD})
        self.assertEqual(status("執行檔資料", at("data_fd2_battle_end_code")), {None})
        self.assertNotIn(0x51555, kind("執行檔資料").entries)

    def test_text_units_items_and_spells(self):
        self.assertEqual(status("文字", (0, 0), (0, 0x226), (1, 0x0A), (32, 0x0A)), {ZERO})
        self.assertEqual(status("文字", (0, 1), (1, 0), (32, 0), (0, 0x218), (0, 0x23C)), {None})
        self.assertEqual(status("單位", 0x27, 0x4A, 0x80), {ZERO})
        self.assertEqual(status("單位", 0x00, 0x30, 0x42, 0x86), {None})
        self.assertEqual(status("道具", 0x0C, 0xA3), {ZERO})
        self.assertEqual(status("道具", 0x0D, 0x4C), {LIMITED})
        self.assertEqual(status("法術", 0x1F), {ZERO})
        self.assertEqual(status("法術", 0x09), {LIMITED})
        self.assertEqual(status("法術", 0x0D, 0x1C), {None})       # units the player commands on maps 4 and 22

    def test_a_guest_learns_from_the_level_of_its_record(self):
        """Marin joins at level 8, but fights on map 4 as a level 6 unit of the player: level 7 comes there."""
        self.assertEqual(status("習得法術", (1, 0)), {None})

    def test_a_spell_twice_in_one_row_is_learned_at_the_lower_level(self):
        """Row 17 has spell 0x0B at level 15 (0x6277F) and again at level 23 (0x62783)."""
        self.assertEqual(status("習得法術", (17, 0)), {None})
        self.assertEqual(status("習得法術", (17, 2)), {ZERO})
        self.assertIn("較低的等級", kind("習得法術").entries[17, 2].reason)

    def test_the_status_screen_names_what_enemy_units_have_except_for_dragons(self):
        """0x118FC-0x11926 and 0x11A00-0x11A17 open it for any unit but form 0x79 and race 0x0A."""
        self.assertEqual(status("文字", (0, 0x1C2)), {None})                        # 咒殺術, only cast by enemies
        self.assertEqual(status("文字", (0, 0x11C), (0, 0x11F), (0, 0x120), (0, 0x16D)), {ZERO})     # items of dragons

    def test_the_shop_embeds_the_name_page_of_a_promoted_form(self):
        """0x2F385 and 0x2F6A2 add 1 to the form, so the blank page 0x21 of form 0x20 is shown."""
        self.assertEqual(status("文字", (0, 0x21)), {EMPTY_USED})

    def test_sound_events_and_files(self):
        self.assertEqual(status("音樂", 0, 2, 5, 7, 9), {EMPTY_USED})
        self.assertEqual(status("音效", (0x33, 3)), {ZERO})
        refs = {r for e in kind("音效").entries.values() for r in e.refs}
        self.assertFalse([r for r in refs if "第 314 條" in r or "第 118 條" in r])     # silent: a cast, the ending
        self.assertTrue([r for r in refs if "第 313 條" in r])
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


class Portraits(unittest.TestCase):
    def test_a_unit_that_speaks_by_its_slot_on_a_story_map_shows_its_portrait(self):
        """The opening on map 32 has no party (+1 is 0), so slot 1 is spawn record 1, form 0x42
        (FDFIELD.DAT+0x3b135); FDTXT.DAT entry 33 page 0 opens her portrait."""
        self.assertEqual([kind("頭像").entries[0x42, f].status for f in range(4)], [None] * 4)


class BattlePoses(unittest.TestCase):
    def test_the_line_item_never_shows_the_first_attack_frame_of_its_user(self):
        """Form 0x71 only carries item 0x4F, a line item of attack range 0, so its attack sheet plays
        only in fd2_play_figani_char_intro_animation. The loop index is EDI, never cleared there
        (0x28960); the caller left the number of targets in it (0x1511C), at least 1."""
        self.assertEqual([kind("戰鬥圖").entries[0x154, f].status for f in range(2)], ["零引用", None])
        self.assertIn("這一格被跳過", kind("戰鬥圖").entries[0x154, 0].reason)


if __name__ == "__main__":
    unittest.main()
