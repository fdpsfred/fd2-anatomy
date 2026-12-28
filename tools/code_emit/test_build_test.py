"""Tests for the reading of the build output in tools/code_emit/build_test.py (no DOSBox-X).

    python tools/code_emit/test_build_test.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_test as B  # noqa: E402


class Diagnostics(unittest.TestCase):
    def test_compiler_and_linker_errors(self):
        """Compiler diagnostics and linker errors count; the linker's redefinition warnings, which
        the stand-ins of tests/testglob.c cause on purpose, do not."""
        lines = ["E:\\a.c(3): Error! E1009: Expecting ';' but found '}'",
                 "E:\\a.c(9): Warning! W131: No prototype found for function 'f'",
                 "Warning(1027): file t.obj(t.c): redefinition of fd2_x ignored",
                 "Error(2008): cannot open E:\\nope.obj : file not found",
                 "loading object files"]
        errors, warnings = B.diagnostics(lines)
        self.assertEqual(errors, [lines[0], lines[3]])
        self.assertEqual(warnings, [lines[1]])


if __name__ == "__main__":
    unittest.main()
