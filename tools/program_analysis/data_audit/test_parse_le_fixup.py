"""Tests for parse_le_fixup.py run as a script, on the real FD2.LE.

    python tools/program_analysis/data_audit/test_parse_le_fixup.py

No Ghidra, no build. Output: workspace/data_audit/test/, emptied at start.
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import parse_le_fixup as P  # noqa: E402

TEST = P.REPO / "workspace" / "data_audit" / "test"


class MainTest(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)
        for name, value in (("WORKSPACE", TEST), ("OUT", TEST / "le_fixups.json")):
            p = mock.patch.object(P, name, value)
            p.start()
            self.addCleanup(p.stop)

    def run_main(self) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return P.main()

    def test_writes_both_indexes_of_the_game_file(self):
        self.assertEqual(self.run_main(), 0)
        out = json.loads(P.OUT.read_text(encoding="utf-8"))
        fwd, rev = out["source_addr_to_target"], out["target_addr_to_sources"]
        self.assertTrue(fwd)
        self.assertEqual({(s, t["target_addr"]) for s, t in fwd.items()},
                         {(s, t) for t, ss in rev.items() for s in ss})

    def test_missing_game_file_is_an_error(self):
        missing = TEST / "game" / "FD2.LE"
        with mock.patch.object(P, "LE_FILE", missing):
            with self.assertRaises(SystemExit) as e:
                self.run_main()
        self.assertEqual(str(e.exception), "ERROR: %s not found" % missing)
        self.assertFalse(P.OUT.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
