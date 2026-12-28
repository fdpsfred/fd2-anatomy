"""Tests of how run_test.py and pack_libs.py judge a DOSBox-X session by the files it left, of what
pack_libs.py leaves in out/ then, and of what carryover_synth_verdicts.py leaves of the recorded
verdicts when a check fails. No DOSBox-X: the files are written by the tests."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carryover_synth_verdicts as carryover  # noqa: E402
import pack_libs  # noqa: E402
import run_test  # noqa: E402


class RunTestVerdict(unittest.TestCase):
    def verdict(self, build_only=False, **files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                (Path(tmp) / name.replace("_log", ".log").replace("_txt", ".txt")).write_text(text)
            with mock.patch.object(run_test, "STAGE", Path(tmp)):
                return run_test.failure(build_only)

    def test_a_built_program_that_ran_to_its_end_passes(self):
        self.assertIsNone(self.verdict(build_result_txt="BUILD_OK \n",
                                       trace_log="[S1] init OK\n[FINAL]\n"))

    def test_build_only_needs_no_trace(self):
        self.assertIsNone(self.verdict(True, build_result_txt="BUILD_OK \n"))

    def test_a_failed_or_missing_build_fails(self):
        self.assertIn("COMPILE_FAILED", self.verdict(build_result_txt="COMPILE_FAILED \n"))
        self.assertIn("build", self.verdict())

    def test_a_program_that_did_not_reach_its_end_fails(self):
        self.assertIn("trace.log", self.verdict(build_result_txt="BUILD_OK\n"))
        self.assertIn("trace.log", self.verdict(build_result_txt="BUILD_OK\n",
                                                trace_log="[S1] init OK\n"))

    def test_dosbox_messages_are_read_whatever_bytes_surround_them(self):
        # DOSBox-X prints host names in the code page of Windows, which is not UTF-8
        with tempfile.TemporaryDirectory() as tmp:
            program = Path(tmp) / "dosbox.bat"
            program.write_bytes(b"@echo LOG: device \xb3\xc1 1>&2\r\n@echo E_Exit: fault 1>&2\r\n")
            with mock.patch.object(run_test, "DOSBOX", str(program)):
                self.assertIn("E_Exit: fault", run_test.run_dosbox(Path(tmp) / "x.conf").stderr or "")


class CarryOver(unittest.TestCase):
    def test_a_failed_check_leaves_the_recorded_verdicts_as_they_were(self):
        site = {"site_idx": 1, "inst_addr": "0x1", "opcode": "e8", "disp32": 0, "target_addr": "0x9",
                "parent_fn": "a", "parent_fn_entry": "0x1", "inst_size": 5, "disp32_offset_in_inst": 1}
        with tempfile.TemporaryDirectory() as tmp:
            synth, worklist = Path(tmp) / "synth.jsonl", Path(tmp) / "worklist.jsonl"
            synth.write_text(json.dumps(dict(site, verdict="AIL_to_AIL")) + "\n", encoding="utf-8")
            before = synth.read_bytes()
            for change in ({"parent_fn": "b"}, {"target_addr": "0x8"}, {"inst_addr": "0x2"}):
                worklist.write_text(json.dumps(dict(site, **change)) + "\n", encoding="utf-8")
                with mock.patch.multiple(carryover, SYNTH=synth, WORKLIST=worklist, BACKUP=Path(tmp) / "audit" / "b"):
                    self.assertRaises(SystemExit, carryover.main)      # one verdict is not the frozen counts
                self.assertEqual(synth.read_bytes(), before, change)


class PackLibsTest(unittest.TestCase):
    def pack(self, dosbox):
        """Run pack_libs.main() with one object file in objs/ and a library of an earlier run in
        out/. dosbox(build directory) stands for the session: it writes what WLIB would leave.
        -> (exit code, the library in out/ afterwards or None)."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            objs, build, out = tmp / "objs", tmp / "build", tmp / "out"
            objs.mkdir(), build.mkdir(), out.mkdir()
            (objs / "ail_a.obj").write_bytes(b"a")
            (out / "ailv3.lib").write_bytes(b"library of an earlier run")

            def session(conf):
                dosbox(build)
                return mock.Mock(returncode=0)

            with mock.patch.multiple(pack_libs, OBJS_DIR=objs, BUILD_DIR=build, OUT_DIR=out,
                                     BUILD_SHORT=build / "objshort", run_dosbox=session), \
                    mock.patch.object(sys, "argv", ["pack_libs.py"]):
                code = pack_libs.main()
            lib = out / "ailv3.lib"
            return code, lib.read_bytes() if lib.exists() else None

    def test_a_packed_library_replaces_the_earlier_one(self):
        def good(build):
            (build / "AILV3.LIB").write_bytes(b"new library")
            (build / "AILV3.LST").write_text("list")
            (build / "wlib_ailv3.log").write_text("")
        self.assertEqual(self.pack(good), (0, b"new library"))

    def test_a_failed_pack_fails_and_leaves_no_earlier_library(self):
        def no_output(build):
            (build / "wlib_ailv3.log").write_text("Error! E3033: cannot open\n")
        self.assertEqual(self.pack(no_output), (1, None))

    def test_a_library_packed_with_errors_fails(self):
        def with_errors(build):
            (build / "AILV3.LIB").write_bytes(b"new library")
            (build / "wlib_ailv3.log").write_text("Error! duplicate symbol\n")
        self.assertEqual(self.pack(with_errors)[0], 1)


if __name__ == "__main__":
    unittest.main()
