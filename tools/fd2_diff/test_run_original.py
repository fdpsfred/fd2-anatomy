"""The exit code of run_original.py tells a hung game from a finished schedule. No game is run
(the run itself is tested by tools/wgd/test_wgd.py).
Run: python tools/fd2_diff/test_run_original.py"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_original  # noqa: E402


def exit_code(ended, snapshots=1, keep=False):
    meta = {"ended": ended, "snapshots": [{}] * snapshots, "run_dir": "x"}
    with tempfile.TemporaryDirectory() as d:
        sched = Path(d) / "s.sched"
        sched.write_text("", encoding="utf-8")
        argv = ["run_original.py", "--sav", "a", "--out", "b", "--sched", str(sched)] + ["--keep"] * keep
        with mock.patch.object(run_original, "run", return_value=meta), \
                mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
            return run_original.main()


class ExitCode(unittest.TestCase):
    def test_finished_schedule(self):
        self.assertEqual(exit_code("done"), 0)

    def test_no_snapshot(self):
        self.assertEqual(exit_code("done", snapshots=0), 2)

    def test_hung_game(self):
        self.assertEqual(exit_code("timeout"), 3)

    def test_keep_runs_until_the_timeout(self):
        self.assertEqual(exit_code("timeout", keep=True), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
