"""Tests for the lock on proto_asmalign_build.py's output folder: who holds it, who waits.

    python tools/src_ghidra_refine/test_proto_asmalign_build.py

No build, no emulator, no Ghidra: the build step is replaced. What the builds give is tested by the
three tests that use them (USERS). Output: workspace/src_ghidra_refine/test/, emptied at start.
"""
from __future__ import annotations

import importlib
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import proto_asmalign_build as pb  # noqa: E402

TEST = REPO / "workspace" / "src_ghidra_refine" / "test"
USERS = ("tools/asm_align/test_asm_align.py", "tools/func_io/test_func_io.py",
         "tools/timing/test_timing.py")
# a process of its own on the test's folder; BUILD runs the script with the build step replaced
HEAD = ("import sys; from pathlib import Path; sys.path.insert(0, %r); "
        "import proto_asmalign_build as pb; pb.WS = Path(%r); " % (str(HERE), str(TEST / "asmalign")))
BUILD = HEAD + "pb.build = lambda: print('built', flush=True) or 0; sys.exit(pb.main())"
HOLD = HEAD + "h = pb.hold(); h.__enter__(); print('held', flush=True); sys.stdin.read()"


class Stop(Exception):
    pass


class LockTest(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)

    def start(self, code: str) -> subprocess.Popen:
        p = subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, text=True)
        self.addCleanup(p.communicate)
        self.addCleanup(p.kill)
        return p

    def test_a_build_waits_for_the_holder(self):
        holder = self.start(HOLD)
        self.assertEqual(holder.stdout.readline(), "held\n")
        build = self.start(BUILD)
        self.assertIn("waiting", build.stdout.readline())       # said once, then silent
        with self.assertRaises(subprocess.TimeoutExpired):
            build.wait(2)
        holder.kill()                                           # however the holder ends
        self.assertEqual(build.stdout.readline(), "built\n")
        self.assertEqual(build.wait(30), 0)

    def test_the_holder_builds(self):
        """The builds a holder starts, several at once, do not wait for it; another folder's
        holder gives no right to this one."""
        with mock.patch.object(pb, "WS", TEST / "asmalign"):
            with pb.hold():
                builds = [self.start(BUILD) for _ in range(3)]
                self.assertEqual([b.communicate(timeout=30)[0] for b in builds], ["built\n"] * 3)
            self.assertNotIn(pb.HELD_ENV, os.environ)
        with mock.patch.dict(os.environ, {pb.HELD_ENV: str(TEST / "other")}):
            holder = self.start(HOLD)
            self.assertEqual(holder.stdout.readline(), "held\n")
            self.assertIn("waiting", self.start(BUILD).stdout.readline())

    def test_the_users_hold_it_before_anything_else(self):
        """Each test that builds with the script holds the folder for its whole run (a module
        context), and before it empties its own folder: a second run waits with it untouched."""
        for rel in USERS:
            with self.subTest(rel):
                path = REPO / rel
                sys.path.insert(0, str(path.parent))
                m = importlib.import_module(path.stem)
                hold = mock.MagicMock()
                hold.return_value.__enter__.side_effect = Stop
                with mock.patch.object(pb, "hold", hold), \
                        mock.patch.object(m, "lock_folder", create=True), \
                        mock.patch.object(shutil, "rmtree") as rmtree, \
                        mock.patch.object(subprocess, "run", side_effect=AssertionError("built")), \
                        self.assertRaises(Stop):
                    m.setUpModule()
                rmtree.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
