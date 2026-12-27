"""Tests of build.py at its command line: the files it leaves in workspace/t108_86box/.
    python tools/t108_86box/test_build.py        (compiles in DOSBox-X, about two minutes)"""
import re
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "workspace" / "t108_86box"
sys.path[:0] = [str(HERE.parent / "dosbox_slots"), str(HERE.parent / "shared_cache")]
import dosbox_slots  # noqa: E402
import shared_cache  # noqa: E402


def symbols(name):
    """{symbol: referenced} of a wlink map (a '*' after the address: nothing refers to it)."""
    text = (OUT / "build" / name).read_text(encoding="latin-1")
    return {m[2]: m[1] != "*" for m in re.finditer(r"^\d{4}:[0-9a-f]{8}([* +]) +(\S+)$", text, re.M)}


class Build(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = subprocess.run([sys.executable, str(HERE / "build.py")], capture_output=True, text=True)
        cls.rc, cls.said = r.returncode, r.stdout[-1500:] + r.stderr[-1500:]

    def test_game_builds_differ_in_the_emulator_only(self):
        self.assertEqual(self.rc, 0, self.said)
        a, b = symbols("GAMEA.MAP"), symbols("GAMEB.MAP")
        self.assertNotIn("__sys_init_387_emulator", a)
        self.assertIn("__sys_init_387_emulator", b)
        for syms in (a, b):
            self.assertEqual((syms["IF@DSQRT"], syms["sqrt"]), (True, False))
        for name in ("GAMEA.EXE", "GAMEB.EXE"):
            self.assertTrue((OUT / name).is_file(), name)

    def test_checks_run_to_the_end(self):
        self.assertEqual(self.rc, 0, self.said)
        run = OUT / "build" / "run"
        shutil.rmtree(run, ignore_errors=True)
        run.mkdir()
        for name in ("CHECKA.EXE", "CHECKB.EXE", "RUN.BAT"):
            shutil.copy(OUT / name, run)
        shutil.copy(next(p for p in shared_cache.game_dir().iterdir() if p.name.upper() == "DOS4GW.EXE"), run)
        (run / "t.conf").write_text("[sdl]\noutput=surface\n[cpu]\ncycles=max\n[autoexec]\n"
                                    'mount C "%s"\nC:\ncall RUN.BAT\necho x > DONE\nexit\n' % run)
        with dosbox_slots.slot("t108_86box") as s:
            p, end = s.popen(["-silent", "-conf", str(run / "t.conf")]), time.time() + 240
            while time.time() < end and p.poll() is None and not (run / "DONE").exists():
                time.sleep(0.5)
        text = (run / "CHECK.TXT").read_text()
        self.assertEqual(re.findall(r"^CHECK[AB]|^  END", text, re.M), ["CHECKA", "  END", "CHECKB", "  END"], text)
        # the known answer: the square root of a negative number takes the DOMAIN error path
        self.assertEqual(text.count("self-check: IF@DSQRT(-4)=0, DOMAIN errors 1"), 2, text)
        # DOSBox-X's FPU has no such defect: nothing is counted wrong
        self.assertEqual(set(re.findall(r"wrong +(\d+) of", text)), {"0"}, text)

    def test_only_the_intrinsic_call_turns_a_wrong_ftst_into_count_0(self):
        self.assertEqual(self.rc, 0, self.said)
        r = subprocess.run([sys.executable, str(HERE / "ftst_fault.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        rows = {ln.split()[0]: ln for ln in r.stdout.splitlines()}
        self.assertEqual(set(rows), {"original", "GAMEA", "GAMEB"})
        for ln in rows.values():
            self.assertIn("lengths as computed: yes, smallest 2;", ln)
        self.assertIn("wrong FTST: count 34", rows["original"])
        for name in ("GAMEA", "GAMEB"):
            self.assertIn("wrong FTST: count 0", rows[name])


if __name__ == "__main__":
    unittest.main()
