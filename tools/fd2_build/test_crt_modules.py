"""Tests of which Watcom library modules the build links, against the original.

    python tools/fd2_build/test_crt_modules.py

The tests of the build's own map read workspace/fd2_build/exe/out/fd2.map; run build_fd2.py first.
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import crt_modules  # noqa: E402
import wlink_map  # noqa: E402

BUILD_MAP = crt_modules.BUILD_MAP

MAP = """\
Module: E:\\out\\obj\\misc.obj(C:\\util\\misc.c)
0001:0002a7b8  fd2_delay
Module: D:\\LIB386\\DOS\\CLIB3S.LIB(stk)
0001:0002ac1a  __CHK
Module: D:\\LIB386\\MATH387S.LIB(fchop)
0001:0002b000  __CHP
"""


def entry(name, *modules, version="9.5a"):
    return {"name": name, "source_libs": [{"version": version, "lib": lib, "module": mod}
                                          for lib, mod in modules]}


class Unlinked(unittest.TestCase):
    def test_only_modules_the_map_does_not_have(self):
        """A function whose object is in several libraries counts as linked when one of them is."""
        lookup = {"00036cd7": entry("__CHK", ("CLIB3S", "stk")),
                  "00046114": entry("__Init_Argv", ("CLIB3S", "initargv")),
                  "000377a4": entry("__CHP", ("MATH387R", "fchop"), ("MATH387S", "fchop"))}
        self.assertEqual(crt_modules.unlinked(lookup, MAP),
                         {"initargv": [("00046114", "__Init_Argv")]})


class OwnBuild(unittest.TestCase):
    def setUp(self):
        if not BUILD_MAP.is_file():
            self.skipTest("no build: run tools/fd2_build/build_fd2.py")
        self.map_text = BUILD_MAP.read_text(encoding="latin-1")

    def test_main_s_arguments_bring_in_the_argument_splitter(self):
        """The original has __Init_Argv (0x46114): its main takes arguments."""
        names = {s.name for s, _ in wlink_map.symbols(self.map_text)}
        self.assertIn("__Init_Argv", names)

    def test_the_game_s_float_code_brings_in_the_387_emulator(self):
        """The original has the emulator: its game code was compiled with inline 387 instructions
        plus the reference to the emulator's initialisation (-fpi, the compilers' default)."""
        modules = {module for _, module in crt_modules.linked(self.map_text)}
        self.assertLessEqual({"386inite", "dosinite", "hook387", "emu387", "d_setvec"}, modules)

    def test_no_module_of_the_original_is_missing(self):
        lookup = json.loads(crt_modules.LOOKUP.read_text(encoding="utf-8"))["by_address"]
        self.assertEqual(crt_modules.unlinked(lookup, self.map_text), {})


if __name__ == "__main__":
    unittest.main()
