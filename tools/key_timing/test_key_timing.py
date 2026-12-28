"""Tests for tools/key_timing/key_timing.py.

    python tools/key_timing/test_key_timing.py [-k Unit]

Unit and UnitResults need no DOSBox-X, Watcom or LLVM and write only to a temporary folder.
SlowFunction needs DOSBox-X, Watcom and LLVM: it builds two variants of a copy of src/ and runs a
short CH01 battle schedule on them. Both variants report, on entry to FUNCTION, the keys the
injector counts as read and the head of the BIOS keyboard buffer (a line on port E9h, as readlog.S
does); the slow one then also spins in an empty loop. Both then wait for the next tick, so that
what follows starts at the same point of a tick in both: a delay that is not a whole number of
ticks also moves the keys after it across tick edges (measurement.md). So which keys go through
FUNCTION is known from the running game itself, not from the timing: the keys the tool lists
between the two variants must be exactly those. Output goes to workspace/key_timing_test/, emptied
first.
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import key_timing as KT  # noqa: E402
import cases  # noqa: E402  (tools/wgd/, put on the path by key_timing)
import keyinj  # noqa: E402

REPO = HERE.parents[1]
WORK = REPO / "workspace" / "key_timing_test"
FUNCTION, SOURCE = "fd2_open_cross_menu_with_slide", "ui_menu/menucfg.c"
FIRST_STATEMENT = "    cursor_char_idx = fd2_find_char_at_cursor_pos();\n"
# several BIOS ticks at 7800 cycles per ms (a round is 4 instructions, a tick about 428000)
SPIN = 430000
CASE = "slow_function"
# the menu opens on the empty corner tile (tests/wgd/end_turn/ch01.sched uses it) and Esc closes
# it; cursor moves and G keys in between do not open it
SCHED = ("gap=1 rest=500\n+60 esc*6 +36 up +18 enter\n+500 up*23 left*23\n"
         "enter esc\ng g right left\nenter esc enter esc\ndown up g*3\nenter esc\ng*3\n")
CALL = re.compile(r"CALL ([0-9a-f]{4})([0-9a-f]{4})\s*$", re.M)
BUF_LO = 0x1E           # first slot of the BIOS keyboard buffer (0040:001E), 16 slots of a word


class Unit(unittest.TestCase):
    def test_wait_runs_from_the_first_typing(self):
        # typed on 5; on the tick that saw the key before it read (delay 1); on the 10th tick
        sched = keyinj.parse("gap=1 rest=9 +5 esc enter +10 g")
        self.assertEqual(KT.waits([8, 20, 30], sched),
                         [KT.Key(5, 8), KT.Key(8, 20), KT.Key(29, 30)])
        self.assertEqual([k.wait for k in KT.waits([8, 20, 30], sched)], [3, 12, 1])

    def test_waits_refused(self):
        with self.assertRaisesRegex(KT.NotComparable, "1 of 2 keys read"):
            KT.waits([8], keyinj.parse("gap=1 rest=9 +5 esc enter"))
        with self.assertRaisesRegex(KT.NotComparable, "before the schedule types it"):
            KT.waits([8, 12], keyinj.parse("gap=1 rest=9 +5 esc +20 enter"))

    def test_reads(self):
        text = ("LOG: 1 boot\nBochs port E9h: FD2KEY 0001 0000007a\n\nother\n"
                "Bochs port E9h: CALL 0001001e\nBochs port E9h: FD2KEY 0002 00010000\n")
        self.assertEqual(KT.reads(text), [0x7A, 0x10000])
        self.assertEqual(KT.reads(text + "Bochs port E9h: FD2KEY 0003 000100"), [0x7A, 0x10000])
        with self.assertRaisesRegex(KT.NotComparable, "key 4 reported after key 2"):
            KT.reads(text + "Bochs port E9h: FD2KEY 0004 00010002\n")

    def test_schedule_lines(self):
        self.assertEqual(KT.schedule_lines("# x\ngap=1 rest=9\n+5 esc*2 up # g\n\n+3\ng\nenter"),
                         [3, 3, 3, 6, 7])

    def test_schedule_lines_of_every_case(self):
        for path in {c.sched for c in cases.read_cases().values()}:
            text = path.read_text(encoding="utf-8")
            if len(text.splitlines()) > 60:
                continue
            lines = KT.schedule_lines(text)
            self.assertEqual(lines, sorted(lines), path)
            self.assertEqual(len(lines), len(keyinj.parse(text).keys), path)


class UnitResults(unittest.TestCase):
    """Reading results back and the exit codes, on run.json files written to a temporary folder."""
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        patch = mock.patch.object(KT, "WORK", self.tmp / "work")
        patch.start()
        self.addCleanup(patch.stop)

    def main(self, *args):
        """Exit code and output of one command line."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = KT.main(list(args))
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 1     # as the interpreter exits
        return code, out.getvalue()

    def case(self, save="battle/ch01.sav"):
        """The case ch01_new_game on a copy of its schedule, which a test may edit."""
        sched = self.tmp / "case.sched"
        if not sched.exists():
            shutil.copyfile(REPO / "tests" / "wgd" / "ch01_new_game.sched", sched)
        return cases.Case("ch01_new_game", REPO / "tests" / "saves" / save, sched)

    def record(self, tag, case):
        """run_side with a stand-in for DOSBox-X, which logs every key read as soon as typed."""
        def popen(args, **kw):
            tick, lines = 0, []
            for k, (delay, _) in enumerate(keyinj.parse(case.sched.read_text("utf-8")).keys):
                tick += max(delay, 1)
                lines.append("Bochs port E9h: FD2KEY %04x %08x\n" % (k + 1, tick))
            (KT.WORK / case.name / tag / "dosbox.log").write_text("".join(lines))
            return mock.Mock(poll=mock.Mock(return_value=0))
        slot = mock.MagicMock()
        slot.return_value.__enter__.return_value.popen = popen
        def stage(run_dir, *args):
            run_dir.mkdir(parents=True, exist_ok=True)

        with mock.patch.object(KT.dosrun, "stage", stage), \
                mock.patch.object(KT, "assemble"), mock.patch.object(KT, "write_conf"), \
                mock.patch.object(KT.dosbox_slots, "slot", slot), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(KT.run_side(case, tag, KT.dosrun.ORIGINAL_EXE)["ended"], "done")

    def test_edited_schedule_is_not_comparable(self):
        case = self.case()
        self.record("orig", case)
        self.record("rebuild", case)
        text = case.sched.read_text("utf-8")
        case.sched.write_text("# a comment changes no key\n" + text, "utf-8")
        self.assertEqual(self.main("compare", "ch01_new_game")[0], 0)
        self.assertIn("+500 g", text)
        case.sched.write_text(text.replace("+500 g", "+400 g"), "utf-8")
        for cmd in ("compare", "slowest"):
            code, out = self.main(cmd, "ch01_new_game")
            self.assertEqual(code, 2, (cmd, out))
            self.assertIn("schedule was changed after the run", out)
        self.record("rebuild", case)            # one side run again: still not the same keys
        self.assertEqual(self.main("compare", "ch01_new_game")[0], 2)
        self.record("orig", case)
        self.assertEqual(self.main("compare", "ch01_new_game")[0], 0)

    def test_different_saves_are_not_comparable(self):
        self.record("orig", self.case())
        self.record("rebuild", self.case("battle/ch02.sav"))
        code, out = self.main("compare", "ch01_new_game")
        self.assertEqual(code, 2, out)
        self.assertIn("different saves", out)

    def test_result_without_digests_is_not_comparable(self):
        for tag in ("orig", "rebuild"):
            self.record(tag, self.case())
        path = KT.WORK / "ch01_new_game" / "orig" / "run.json"
        whole = json.loads(path.read_text("utf-8"))
        for name in ("keys_sha256", "save_sha256"):
            path.write_text(json.dumps({k: v for k, v in whole.items() if k != name}), "utf-8")
            for cmd in ("compare", "slowest"):
                code, out = self.main(cmd, "ch01_new_game")
                self.assertEqual(code, 2, (cmd, out))
                self.assertIn("does not record", out)

    def test_missing_schedule_is_not_comparable(self):
        case = self.case()
        self.record("orig", case)
        case.sched.unlink()
        code, out = self.main("slowest", "ch01_new_game")
        self.assertEqual(code, 2, out)
        self.assertIn("no schedule", out)

    def test_missing_result_is_not_comparable(self):
        for args in (("compare", "ch01_new_game", "--a", "orig", "--b", "nosuch"),
                     ("slowest", "ch01_new_game", "--tag", "nosuch")):
            code, out = self.main(*args)
            self.assertEqual(code, 2, out)
            self.assertIn("no result", out)

    def test_unknown_case_is_2(self):
        for args in (("diff", "nosuch"), ("run", "nosuch", "--tag", "t"),
                     ("compare", "nosuch"), ("slowest", "nosuch")):
            code, out = self.main(*args)
            self.assertEqual(code, 2, (args, out))
            self.assertIn("nosuch", out)

    def test_failed_build_is_2_and_shows_its_output(self):
        def build():
            print("the message of the compiler")
            raise SystemExit("build_fd2 failed")
        with mock.patch.object(cases, "build_rebuild", build), \
                mock.patch.object(KT, "run_side") as run_side:
            code, out = self.main("diff", "ch01_new_game")
        self.assertEqual(code, 2, out)
        self.assertIn("the message of the compiler", out)
        self.assertIn("build_fd2 failed", out)
        run_side.assert_not_called()


def variant(name, spin):
    """Build a copy of src/ whose FUNCTION reports its calls and spins `spin` rounds."""
    top = WORK / name
    shutil.copytree(REPO / "src", top / "src")
    path = top / "src" / SOURCE
    text = path.read_text(encoding="utf-8")
    head = re.search(r"^void %s\(.*\)\n\{\n" % FUNCTION, text, re.M)
    at = text.index(FIRST_STATEMENT, head.end())
    code = """    {
        volatile int32 spin;
        int32 i;
        uint32 seen;

        seen = (uint32)*(volatile uint16 *)0x4F0uL << 16 | BIOS_KBD_HEAD;
        _disable();
        for (i = 0; i < 5; i++) {
            outp(0xE9, "CALL "[i]);
        }
        for (i = 28; i >= 0; i -= 4) {
            outp(0xE9, "0123456789abcdef"[(seen >> i) & 15]);
        }
        outp(0xE9, 10);
        _enable();
        for (spin = 0; spin < %dL; spin++) {
        }
        seen = BIOS_TICK_WORD;
        while (seen == BIOS_TICK_WORD) {
        }
    }
""" % spin
    text = "#include <conio.h>\n#include <dos.h>\n" + text[:at] + code + text[at:]
    path.write_text(text, encoding="utf-8", newline="\n")
    r = subprocess.run([sys.executable, str(REPO / "tools" / "fd2_build" / "build_fd2.py"), "--no-gate", "--src", str(top / "src"), "--out", str(top / "build")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-3000:]
    return top / "build" / "out" / "FD2.EXE"


def reported_keys(tag):
    """The keys (0-based) whose wait covers a call of FUNCTION, from the variant's own report.
    The key the game last took from the buffer is the one handled; the injector counts it a tick
    later, so the buffer head (one slot per key, a cleared key keeps its slot) says whether it is
    in the count yet. The key that waits is the one after it."""
    out = []
    log = (KT.WORK / CASE / tag / "dosbox.log").read_text(encoding="latin-1")
    for count, head in ((int(a, 16), int(b, 16)) for a, b in CALL.findall(log)):
        ahead = ((head - BUF_LO) // 2 - count) % 16
        assert ahead in (0, 1), (count, hex(head))
        out.append(count + ahead)
    return out


class SlowFunction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(WORK, ignore_errors=True)
        WORK.mkdir(parents=True)
        KT.WORK = WORK / "runs"
        sched = WORK / "slow.sched"
        sched.write_text(SCHED, encoding="utf-8")
        case = cases.Case(CASE, REPO / "tests" / "saves" / "battle" / "ch01.sav", sched)
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            built = {n: pool.submit(variant, n, s) for n, s in (("plain", 0), ("slow", SPIN))}
            cls.built = {n: f.result() for n, f in built.items()}
            runs = [pool.submit(KT.run_side, case, tag, cls.built[name])
                    for tag, name in (("plain", "plain"), ("plain2", "plain"), ("slow", "slow"))]
            for r in runs:
                r.result()

    def compare(self, a, b):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = KT.compare(CASE, a, b)
        self.assertNotEqual(code, 2, out.getvalue())
        return code, json.loads((KT.WORK / CASE / ("keys_%s_%s.json" % (a, b))).read_text())

    def test_same_build_twice(self):
        code, result = self.compare("plain", "plain2")
        self.assertEqual((code, result["differing_keys"]), (0, []))
        self.assertEqual(result["keys"], len(keyinj.parse(SCHED).keys))

    def test_lists_exactly_the_keys_through_the_slowed_function(self):
        expected = reported_keys("plain")
        self.assertEqual(expected, reported_keys("slow"))
        # the schedule opens the menu four times
        self.assertEqual(len(expected), 4)
        code, result = self.compare("plain", "slow")
        self.assertEqual((code, result["differing_keys"]), (1, expected))
        self.assertEqual(result["b_slower"], 4)


if __name__ == "__main__":
    unittest.main()
