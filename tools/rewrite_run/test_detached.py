"""Tests of detached.py: real processes started through Win32_Process, logs under workspace/.

    python tools/rewrite_run/test_detached.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = REPO / "workspace" / "rewrite_run" / "test" / "detached"
sys.path.insert(0, str(HERE))
import detached  # noqa: E402


def cli(*args, cwd=REPO):
    return subprocess.run([sys.executable, str(HERE / "detached.py"), *args], cwd=cwd,
                          capture_output=True, text=True, errors="replace")


class Detached(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(OUT, ignore_errors=True)
        OUT.mkdir(parents=True, exist_ok=True)

    def test_exit_code_reads_only_a_last_line(self):
        p = OUT / "parse.log"
        self.assertIsNone(detached.exit_code(OUT / "absent.log"))
        p.write_text("building\nexit=7 is not the end\nmore\n", encoding="utf-8")
        self.assertIsNone(detached.exit_code(p))
        p.write_text("building\nexit=0\nmore output\n", encoding="utf-8")
        self.assertIsNone(detached.exit_code(p))
        p.write_text("building\r\nexit=3 \r\n\r\n", encoding="utf-8")
        self.assertEqual(detached.exit_code(p), 3)

    def test_run_returns_the_commands_code_and_output(self):
        log = OUT / "dir with space" / "five.log"
        r = cli("run", "--log", str(log), "--", sys.executable, "-c",
                "import os,sys; print('cwd', os.getcwd()); print('err', file=sys.stderr); sys.exit(5)")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        text = log.read_text(encoding="utf-8", errors="replace")
        self.assertIn("cwd %s" % REPO, text)       # started in the caller's directory
        self.assertIn("err", text)                 # both streams
        self.assertEqual(text.strip().splitlines()[-1].strip(), "exit=5")
        self.assertIn("exit=5", r.stdout)
        # the process is not a child of the caller: started through Win32_Process
        self.assertRegex(r.stdout, r"started process \d+")

    def test_a_last_line_without_a_line_end_does_not_hide_the_exit_code(self):
        log = OUT / "open.log"
        r = cli("run", "--log", str(log), "--", sys.executable, "-c",
                "import sys; sys.stdout.write('no line end'); sys.exit(3)")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("no line end\n", log.read_text(encoding="utf-8", errors="replace"))

    def test_a_run_empties_the_log_of_the_run_before(self):
        log = OUT / "again.log"
        log.write_text("old output\nexit=9\n", encoding="utf-8")
        r = cli("run", "--log", str(log), "--", sys.executable, "-c", "print('new')")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("old output", log.read_text(encoding="utf-8", errors="replace"))

    def test_timeout_leaves_the_command_running_and_wait_picks_it_up(self):
        log = OUT / "slow.log"
        r = cli("run", "--log", str(log), "--timeout", "1", "--", sys.executable, "-c",
                "import time; time.sleep(6); print('late')")
        self.assertEqual(r.returncode, detached.TIMED_OUT, r.stdout + r.stderr)
        self.assertIn("still running", r.stdout)
        r = cli("wait", "--log", str(log), "--timeout", "60")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("late", r.stdout)

    def test_chained_commands_stop_at_the_first_failure(self):
        log = OUT / "chain.log"
        py = [sys.executable, "-c"]
        # arguments with characters cmd.exe reads (parentheses, &, |, <, >) reach the command as they are
        r = cli("run", "--log", str(log), "--", *py, "print('one(a)&b|c<d>e')", "++", *py, "print('two')")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = log.read_text(encoding="utf-8", errors="replace")
        self.assertLess(text.index("one(a)&b|c<d>e"), text.index("two"))
        r = cli("run", "--log", str(log), "--", *py, "import sys; sys.exit(4)", "++", *py, "print('never')")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertNotIn("never", log.read_text(encoding="utf-8", errors="replace"))
        r = cli("run", "--log", str(log), "--", *py, "print(1)", "++")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("empty command", r.stderr)

    def test_a_command_cmd_cannot_read_is_reported_not_waited_for(self):
        # an unbalanced quote: cmd.exe never reaches the echo of the exit line
        log = OUT / "gone.log"
        r = cli("run", "--log", str(log), "--timeout", "120", "--", "echo", 'a"b')
        self.assertEqual(r.returncode, detached.GONE, r.stdout + r.stderr)
        self.assertIn("ended without writing its exit line", r.stdout)
        self.assertFalse(detached.alive(4_000_000_000 // 4 * 4 + 3))
        import os
        self.assertTrue(detached.alive(os.getpid()))

    def test_no_command_is_refused(self):
        r = cli("run", "--log", str(OUT / "none.log"), "--")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no command", r.stderr)
        self.assertFalse((OUT / "none.log").exists())


if __name__ == "__main__":
    unittest.main()
