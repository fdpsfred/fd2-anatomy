"""Tests of battlesnap.keep_build, through the two tools that file a build next to its snapshots.

    python tools/emu/test_battlesnap.py

Small stand-in files; no build, no emulator, no Ghidra.
"""
from __future__ import annotations

import shutil
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "timing"))
import emu  # noqa: E402
import timing  # noqa: E402

TEST = REPO / "workspace" / "emu" / "test_battlesnap"


class Stop(Exception):
    pass


def by_timing(exe: Path, mp: Path, snaps: Path) -> None:
    timing.prepare_sides(["rebuild=%s,%s" % (exe, mp)], snaps)


def by_emu(exe: Path, mp: Path, snaps: Path) -> None:
    with mock.patch.object(emu, "original_symbols", side_effect=Stop):     # the step after the copy
        try:
            emu.snap([2], ["rebuild"], exe=exe, map_path=mp, snap_dir=snaps)
        except Stop:
            pass


class KeepBuild(unittest.TestCase):
    def test_the_map_follows_the_build(self):
        for name, prepare in (("timing", by_timing), ("emu", by_emu)):
            with self.subTest(tool=name):
                d = TEST / name
                shutil.rmtree(d, ignore_errors=True)
                d.mkdir(parents=True)
                exe, mp, snaps = d / "new.exe", d / "new.map", d / "snap"
                kept = snaps / "rebuild"
                exe.write_bytes(b"one")
                mp.write_text("fd2_old_name")
                prepare(exe, mp, snaps)
                self.assertEqual((kept / "fd2.map").read_text(), "fd2_old_name")
                (kept / "idle_ch02.json").write_text("{}")
                # a rename: the same EXE with another map; the snapshots stay valid
                mp.write_text("fd2_new_name")
                prepare(exe, mp, snaps)
                self.assertEqual((kept / "fd2.map").read_text(), "fd2_new_name")
                self.assertTrue((kept / "idle_ch02.json").is_file())
                # another EXE: its snapshots are discarded
                exe.write_bytes(b"two")
                prepare(exe, mp, snaps)
                self.assertEqual((kept / "FD2.EXE").read_bytes(), b"two")
                self.assertFalse((kept / "idle_ch02.json").exists())


if __name__ == "__main__":
    unittest.main()
