"""Tests of the map symbol-line reader (wlink_map.py) and of the build's two checks: only static
symbols have a C++ name, and the game has no data symbol in the code object. No DOSBox-X needed.

    python tools/fd2_build/test_wlink_map.py

The C++ lines below are copied from maps wlink 9.5a wrote for src/ compiled with WPP386 9.5a
(the flat memory model, `option map`, `option statics`): CXX_STATIC with every header
inside extern "C" (the only C++ names left are statics), CXX_PUBLIC without extern "C".
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_fd2  # noqa: E402
import wlink_map as W  # noqa: E402

C_LINES = {
    "0001:00000010  main": (1, 0x10, " ", "main"),
    "0001:0000159a  fd2_display_cinematic_image_with_fade": (1, 0x159a, " ", "fd2_display_cinematic_image_with_fade"),
    "0002:000048b5+ data_fd2_audio_bgm_driver_handle": (2, 0x48b5, "+", "data_fd2_audio_bgm_driver_handle"),
    "0001:0000f25d* crt_equivalent_atexit_default_stub": (1, 0xf25d, "*", "crt_equivalent_atexit_default_stub"),
    "0001:00000bbas DLL_read": (1, 0xbba, "s", "DLL_read"),
    "0002:00000444s disk_err": (2, 0x444, "s", "disk_err"),
    "0000:00001234  _fltused_": (0, 0x1234, " ", "_fltused_"),
    "0001:0003a2f4  __CHK": (1, 0x3a2f4, " ", "__CHK"),
}
CXX_STATIC = {
    # the production build
    "0002:0000769cs char unsigned near * near g_ani_cursor": "g_ani_cursor",
    "0002:000034e1s char unsigned const near cutscene_event_script_data[]": "cutscene_event_script_data",
    # the replay build: the harness's statics (tests/play/)
    "0002:00008140s __iobuf near * near g_script": "g_script",
    "0002:00008144s int near g_active": "g_active",
    "0002:0000814cs long unsigned near g_hb_seq": "g_hb_seq",
    "0002:000047f0s char unsigned const near g_dir_sc[]": "g_dir_sc",
    "0001:0002884bs void near log_param_change()": "log_param_change",
    "0001:000288b7s void near kbd_inject( char unsigned, char unsigned )": "kbd_inject",
    "0001:000289eas void near replay_fail( char const near * )": "replay_fail",
    "0001:00028bcas void near dump_block( __iobuf near *, char const near *, long unsigned, long unsigned )":
        "dump_block",
}
CXX_PUBLIC = {
    "0002:00004884  long near data_fd2_battle_map_height_tiles": "data_fd2_battle_map_height_tiles",
    "0002:0000488c  char unsigned near * near data_fd2_chapter_event_state_ptr":
        "data_fd2_chapter_event_state_ptr",
    "0002:000048b5+ void near * near data_fd2_audio_bgm_driver_handle": "data_fd2_audio_bgm_driver_handle",
    "0002:000048cf  __4j2m0gchapter_battle_setup near * near data_fd2_chapter_battle_setup_ptr":
        "data_fd2_chapter_battle_setup_ptr",
    "0002:000048f3  REGS near data_fd2_input_int16_regs": "data_fd2_input_int16_regs",
    "0002:00004920  char unsigned near * near data_fd2_battle_special_cinematic_bg_layers[]":
        "data_fd2_battle_special_cinematic_bg_layers",
    "0002:0000042d+ char unsigned const near data_fd2_chapter_ch20_end_scene1_char_pos_x_table[]":
        "data_fd2_chapter_ch20_end_scene1_char_pos_x_table",
    "0002:00004b04+ __8h33c5saved_screen_block_header near * near data_fd2_dialog_frame_layer_save_buffer_ptrs[]":
        "data_fd2_dialog_frame_layer_save_buffer_ptrs",
    "0001:000002de+ int near fd2_main_menu_dispatcher()": "fd2_main_menu_dispatcher",
    "0001:00000585  void near fd2_load_save_and_init_engine()": "fd2_load_save_and_init_engine",
    "0001:00001679  void near fd2_play_figani_char_intro_animation( long unsigned )":
        "fd2_play_figani_char_intro_animation",
    "0001:00002b14  void near fd2_play_figani_animation_loop( long unsigned, long unsigned, char unsigned near *, "
    "char unsigned near *, long unsigned, long unsigned, long unsigned, long unsigned )":
        "fd2_play_figani_animation_loop",
    "0001:0000e08a  void near * near fd2_convert_battle_tiles_to_24px()": "fd2_convert_battle_tiles_to_24px",
    "0001:0000f265* int near crt_equivalent_matherr_default_thunk( void near * )":
        "crt_equivalent_matherr_default_thunk",
    "0002:000006f4  void (near * const near data_fd2_animation_ani_decoder_frame_dispatch_table[])()":
        "data_fd2_animation_ani_decoder_frame_dispatch_table",
    "0002:00000970  void (near * const near data_fd2_battle_spell_handler_table[])( long unsigned, long unsigned, "
    "char unsigned near * )": "data_fd2_battle_spell_handler_table",
}
NOT_SYMBOL_LINES = [
    "", "Module: E:\\out\\obj\\lifemain.obj(C:\\life\\main.c)",
    "Address        Symbol", "=======        ======",
    "_TEXT                  CODE                   0001:00000000   0003ab53",
    "DGROUP                         0002:00000000            0000c0f0",
    "Entry point address: 0001:00038efc",
]
UNKNOWN = [
    "0002:00000000x not_a_flag",            # unknown flag
    "0002:00000000",                        # no symbol
    "0002:00000000 ",
    "0002:00000000  two words[",            # C++ way, not a declaration this reader knows
    "0001:00000000  int near f( int ) const volatile",
    "0002:00000000  int (near g)[2]( int )",
]


class ParseLine(unittest.TestCase):
    def test_c_lines(self):
        for line, (seg, off, flag, name) in C_LINES.items():
            s = W.parse_line(line)
            self.assertEqual((s.seg, s.off, s.flag, s.name, s.cxx, s.text),
                             (seg, off, flag, name, False, name), line)
            self.assertEqual(s.static, flag == "s")

    def test_cxx_lines_give_the_identifier(self):
        for line, name in {**CXX_STATIC, **CXX_PUBLIC}.items():
            s = W.parse_line(line)
            self.assertEqual((s.name, s.cxx), (name, True), line)
            self.assertEqual((s.seg, s.off, s.flag), (int(line[:4], 16), int(line[5:13], 16), line[13]))
            self.assertEqual(s.text, line[14:].strip())
            # trailing carriage return or blanks change nothing
            self.assertEqual(W.parse_line(line + " \r"), s)

    def test_other_lines_are_not_symbols(self):
        for line in NOT_SYMBOL_LINES:
            self.assertIsNone(W.parse_line(line), line)

    def test_unknown_lines_are_errors(self):
        for line in UNKNOWN:
            with self.subTest(line), self.assertRaisesRegex(W.MapError, "unknown symbol line"):
                W.parse_line(line)


def a_map(lines, module="E:\\out\\obj\\anidec.obj(C:\\anim\\anidec.c)"):
    return "\n".join(["Module: " + module] + list(lines)) + "\n"


class Symbols(unittest.TestCase):
    def test_module_of_each_symbol(self):
        text = ("0000:00001234  _fltused_\n" + a_map(["0001:00000010  fd2_a"], "a.obj(C:\\x\\a.c)")
                + a_map(list(CXX_STATIC), "b.obj(C:\\x\\b.c)"))
        got = [(s.name, m) for s, m in W.symbols(text)]
        self.assertEqual(got, [("_fltused_", None), ("fd2_a", "a.obj(C:\\x\\a.c)"),
                               *[(n, "b.obj(C:\\x\\b.c)") for n in CXX_STATIC.values()]])

    def test_unknown_line_stops_the_reading(self):
        with self.assertRaises(W.MapError):
            list(W.symbols(a_map(list(C_LINES) + UNKNOWN[:1])))


class ModuleSource(unittest.TestCase):
    def test_source_path(self):
        self.assertEqual(W.module_source("E:\\out\\obj\\anidec.obj(C:\\anim\\anidec.c)"), "C:/anim/anidec.c")
        self.assertEqual(W.module_source("E:\\out\\obj\\a.obj(life\\main.c)"), "life/main.c")
        self.assertEqual(W.module_source("D:\\LIB386\\DOS\\CLIB3S.LIB(cstart)"), "cstart")
        self.assertEqual(W.module_source("plain"), "plain")


class CxxPublic(unittest.TestCase):
    """The build's check: a C++ name is allowed on a static symbol only."""

    def test_c_names_and_cxx_statics_pass(self):
        self.assertEqual(W.cxx_public_problems(a_map(list(C_LINES) + list(CXX_STATIC))), [])

    def test_every_cxx_public_is_reported(self):
        for line, name in CXX_PUBLIC.items():
            bad = W.cxx_public_problems(a_map(list(C_LINES) + list(CXX_STATIC) + [line]))
            self.assertEqual(len(bad), 1, line)
            self.assertTrue(bad[0].startswith(name + " (E:\\out\\obj\\anidec.obj(C:\\anim\\anidec.c)) "), bad[0])
        self.assertEqual(len(W.cxx_public_problems(a_map(CXX_PUBLIC))), len(CXX_PUBLIC))

    def test_build_report(self):
        """build_fd2.report_cxx_public: the number of problems; an unreadable or missing map is one."""
        import contextlib
        import io
        import tempfile
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as out:
            d = Path(d)
            for name, lines, want in (("ok.map", list(C_LINES) + list(CXX_STATIC), 0),
                                      ("pub.map", list(CXX_PUBLIC)[:3], 3),
                                      ("bad.map", UNKNOWN[:1], 1)):
                (d / name).write_text(a_map(lines), encoding="latin-1")
                self.assertEqual(build_fd2.report_cxx_public(d / name), want, name)
            self.assertEqual(build_fd2.report_cxx_public(d / "none.map"), 1)
        self.assertIn("data_fd2_battle_map_height_tiles", out.getvalue())

    def test_the_build_s_own_map(self):
        """The production build's map, when this checkout has built one: readable, no problem."""
        mp = build_fd2.EXE_DIR / "out" / "fd2.map"
        if not mp.is_file():
            self.skipTest("no production build in workspace/")
        text = mp.read_text(encoding="latin-1")
        self.assertGreater(sum(1 for _ in W.symbols(text)), 1000)
        self.assertEqual(W.cxx_public_problems(text), [])


LIBRARY = "D:\\LIB386\\DOS\\CLIB3S.LIB(itoa)"
VENDOR = "E:\\out\\obj\\dllload.obj(ail\\dllload.c)"


class CodeObjectData(unittest.TestCase):
    """The build's check: in the code object, a module compiled from src/ has functions only."""

    def test_functions_pass(self):
        lines = ["0001:00000010  main", "0001:0000159a  fd2_display_cinematic_image_with_fade",
                 "0001:0000f25d* crt_equivalent_atexit_default_stub",
                 "0001:0002884bs void near fd2_local_helper()",
                 "0002:00000948  data_fd2_battle_view_window_width_tiles",
                 "0002:0000346ds char unsigned const near cutscene_event_script_data[]",
                 "0000:00001234  _fltused_"]
        self.assertEqual(W.code_object_data_problems(a_map(lines)), [])

    def test_a_data_symbol_in_the_code_object_is_reported(self):
        for line, name in (("0001:0002f3a0  data_fd2_graphics_forced_tile_anim_frame",
                            "data_fd2_graphics_forced_tile_anim_frame"),
                           ("0001:0002f3a0+ data_fd2_battle_spell_ap_boost_factor_015",
                            "data_fd2_battle_spell_ap_boost_factor_015"),
                           ("0001:0002f3a0s long unsigned const near k_local", "k_local"),
                           ("0001:0002f3a0s char unsigned const near k_table[]", "k_table"),
                           ("0001:0002f3a0  some_scalar", "some_scalar")):
            bad = W.code_object_data_problems(a_map(["0001:00000010  fd2_a", line]))
            self.assertEqual(len(bad), 1, line)
            self.assertTrue(bad[0].startswith(name + " (E:\\out\\obj\\anidec.obj(C:\\anim\\anidec.c)) "), bad[0])

    def test_only_modules_compiled_from_src(self):
        """Libraries, objects without a .c source, a .c of another drive than src/'s and the
        listed vendor sources are not the game's."""
        odd = ["0001:00000010  itoa", "0001:00000020+ utoa", "0001:00000030  DLL_size"]
        self.assertEqual(len(W.code_object_data_problems(a_map(odd))), 3)
        for module in (LIBRARY, "F:\\ailv3\\ailv3.lib(ail_api.obj)", "E:\\fd2bb.obj(fd2bb)", "stk",
                       "E:\\out\\obj\\replay.obj(G:\\replay.c)"):
            self.assertEqual(W.code_object_data_problems(a_map(odd, module)), [], module)
        self.assertEqual(len(W.code_object_data_problems(a_map(odd, VENDOR))), 3)
        self.assertEqual(W.code_object_data_problems(a_map(odd, VENDOR), vendor=["ail/dllload.c"]), [])
        # a symbol above the first Module line belongs to no module
        self.assertEqual(W.code_object_data_problems("0001:00000010  some_scalar\n"), [])

    def test_build_report(self):
        """build_fd2.report_code_object_data: the number of problems; an unreadable map is one."""
        import contextlib
        import io
        import tempfile
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as out:
            d = Path(d)
            (d / "ok.map").write_text(a_map(["0001:00000010  fd2_a"]) + a_map(["0001:00000100s DLL_read"], VENDOR),
                                      encoding="latin-1")
            (d / "data.map").write_text(a_map(["0001:00000010  fd2_a", "0001:00000020  data_fd2_x"]),
                                        encoding="latin-1")
            (d / "bad.map").write_text(a_map(UNKNOWN[:1]), encoding="latin-1")
            self.assertEqual(build_fd2.report_code_object_data(d / "ok.map"), 0)
            self.assertEqual(build_fd2.report_code_object_data(d / "data.map"), 1)
            self.assertEqual(build_fd2.report_code_object_data(d / "bad.map"), 1)
            self.assertEqual(build_fd2.report_code_object_data(d / "none.map"), 1)
        self.assertIn("data_fd2_x", out.getvalue())

    def test_the_build_s_own_map(self):
        """The production build's map, when this checkout has built one: no data in the code object
        outside the libraries and the vendor module."""
        mp = build_fd2.EXE_DIR / "out" / "fd2.map"
        if not mp.is_file():
            self.skipTest("no production build in workspace/")
        text = mp.read_text(encoding="latin-1")
        self.assertEqual(W.code_object_data_problems(text, vendor=build_fd2.FILE_CC), [])
        # the check sees the game's modules: without the vendor list, the vendor module is reported
        self.assertTrue(W.code_object_data_problems(text))


if __name__ == "__main__":
    unittest.main()
