"""The exit code of run_original.py tells a hung game from a finished schedule, and
verify_battle_saves.py takes a save folder written as a relative path or outside the repo. No game is
run (the run itself is tested by tools/wgd/test_wgd.py).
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
import verify_battle_saves  # noqa: E402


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


class SaveFolder(unittest.TestCase):
    def test_save_is_named_in_the_report(self):
        with mock.patch.object(verify_battle_saves, "run_rebuild", return_value=(None, "stub")):
            for path, name in ((Path("tests/saves/battle/ch08.sav"), "tests/saves/battle/ch08.sav"),
                               (verify_battle_saves.ROOT / "tests/saves/battle/ch08.sav", "tests/saves/battle/ch08.sav"),
                               (Path("C:/elsewhere/ch08.sav"), "C:/elsewhere/ch08.sav")):
                with contextlib.chdir(verify_battle_saves.ROOT):
                    self.assertEqual(verify_battle_saves.verify(8, path)["save"], name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
