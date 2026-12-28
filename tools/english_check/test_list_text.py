"""Tests of tools/english_check/list_text.py. No Ghidra needed.

    python tools/english_check/test_list_text.py
"""
from __future__ import annotations

import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import english_check as ec  # noqa: E402
import list_text as lt  # noqa: E402

TEST = ec.WORKSPACE / "english_check" / "test"


def source(name: str, files: dict[str, str]) -> Path:
    d = TEST / name
    shutil.rmtree(d, ignore_errors=True)
    for rel, text in files.items():
        p = d / "src" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="")
    return d / "src"


class Collect(unittest.TestCase):
    def test_names_of_src(self):
        """Every identifier once, with the first place it is used: code, file and folder names, and
        the names inside the strings of inline assembly; not numbers, not the words of comments."""
        src = source("list_names", {"gfx/blit.c": "/* words here */\r\nint width_px = 0x10;\r\nint b(void) { return width_px; }\r\n"
                                                  "#pragma aux f = \"mov eax,data_x\";\r\n"})
        names, _ = lt.collect(src, [])
        rel = src.relative_to(ec.REPO).as_posix()
        self.assertEqual(names["width_px"], f"{rel}/gfx/blit.c:2")
        self.assertEqual(names["data_x"], f"{rel}/gfx/blit.c:4")
        self.assertEqual((names["gfx"], names["blit"]), (f"{rel}/gfx", f"{rel}/gfx/blit.c"))
        self.assertFalse({"words", "here", "x10"} & set(names))

    def test_comments(self):
        """Every comment once, whole, with its first place: consecutive // lines are one comment; a
        Ghidra comment that only repeats a src/ comment (its Callers: list aside) is not listed."""
        src = source("list_comments", {"a.c": "/* ----------\n * The header\n * of f.\n * ---------- */\nint f(void);\n// one\n// two\nint g;\n"
                                              "int h; /* The header of f. */\n"})
        texts = [("comment:PLATE", "00010010", "The header\nof f.\n\nCallers: g"),
                 ("comment:PRE", "00010020", "only in Ghidra"), ("comment:PRE", "00010030", "fixup to -> 00051234"),
                 ("symbol:Label", "00010020", "data_y"), ("symbol:Label", "00010030", "fix_off32_00010030")]
        names, comments = lt.collect(src, texts)
        rel = src.relative_to(ec.REPO).as_posix()
        self.assertEqual(comments, {"The header of f.": f"{rel}/a.c:1", "one two": f"{rel}/a.c:6",
                                    "only in Ghidra": "comment:PRE 00010020"})
        self.assertEqual(names["data_y"], "symbol:Label 00010020")
        self.assertNotIn("fix_off32_00010030", names)

    def test_splices_and_escapes(self):
        """A backslash-newline joins lines before anything else is read, places keep the line of
        the file, and an escape in a string is not part of the name after it."""
        src = source("list_splices", {"a.c": "// one \\\r\ntwo\r\nint ab\\\r\ncd;\r\nchar *s = \"\\nmov\\xab\\012ef\";\r\n"})
        names, comments = lt.collect(src, [])
        rel = src.relative_to(ec.REPO).as_posix()
        self.assertEqual(comments, {"one two": f"{rel}/a.c:1"})
        self.assertEqual((names.get("abcd"), names.get("mov")), (f"{rel}/a.c:3", f"{rel}/a.c:5"))
        self.assertIn("ef", names)
        self.assertFalse({"ab", "cd", "two", "nmov", "xab"} & set(names))


if __name__ == "__main__":
    unittest.main(verbosity=2)
