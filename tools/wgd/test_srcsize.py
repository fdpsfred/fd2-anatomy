"""Tests of tools/wgd/srcsize.py: the length of a heap block read from the code of src/.

    python tools/wgd/test_srcsize.py

No external tool. The lengths of the real src/ are checked in test_wgd.py.
"""
from __future__ import annotations

import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import srcsize as Z  # noqa: E402

TEST = HERE.parents[1] / "workspace" / "wgd" / "test_srcsize"


class SrcSize(unittest.TestCase):
    def tree(self, code: str, header: str = "") -> Path:
        shutil.rmtree(TEST, ignore_errors=True)
        (TEST / "include").mkdir(parents=True)
        (TEST / "include" / "a.h").write_text(header, encoding="utf-8")
        (TEST / "a.c").write_text(code, encoding="latin-1")
        return TEST

    def test_code_not_comment(self):
        head = "enum k {\n A = 0x20, /* B = 9, */\n B,\n C = A * 2, // x\n D = sizeof(int), E };\n"
        old = "/* p = (uint32)malloc(0xA00); */\n// p = (uint8 *)malloc(7);\n"
        self.assertEqual(Z.malloc_len("p", self.tree(old + "p = (uint8 *)malloc(A * 0x50);\n", head)), 0xA00)
        self.assertEqual(Z.malloc_len("p", self.tree("p = malloc((B + 1u) << 1);", head)), 0x44)
        with self.assertRaises(ValueError):         # only a comment says it
            Z.malloc_len("p", self.tree(old, head))

    def test_refuses_what_it_cannot_work_out(self):
        head = "enum k { A = 1, D = sizeof(int), E };"
        for arg in ("sizeof(x)", "n", "D", "E", "A * n", "010", "A ? 1 : 2", "f(1)", ""):
            with self.assertRaises(ValueError, msg=arg):
                Z.malloc_len("p", self.tree("p = (uint32)malloc(%s);" % arg, head))
        with self.assertRaises(ValueError):         # two lengths
            Z.malloc_len("p", self.tree("p = malloc(1);\np = malloc(2);"))
        self.assertEqual(Z.malloc_len("p", self.tree("p = malloc(2);\nxp = malloc(3);\np = malloc(1 + 1);")), 2)

    def test_literals_and_later_headers(self):
        self.assertEqual(Z.strip_comments('a = "/* no */"; /* yes */ b'), 'a = "/* no */";   b')
        root = self.tree("", "enum { X = Y + 1 };")
        (root / "include" / "b.h").write_text("enum { Y = 4 };", encoding="utf-8")
        self.assertEqual(Z.enum_constants(root / "include"), {"X": 5, "Y": 4})


if __name__ == "__main__":
    unittest.main()
