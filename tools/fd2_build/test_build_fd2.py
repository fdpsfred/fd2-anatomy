"""Tests of the per-file compile options (build_fd2.FILE_CF) and of every tool that has to
apply them. No DOSBox-X needed.

    python tools/fd2_build/test_build_fd2.py
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for d in ("fd2_build", "fd2_play", "code_emit", "compiler_id"):
    sys.path.insert(0, str(ROOT / "tools" / d))
import build_fd2  # noqa: E402
import build_replay  # noqa: E402
import build_test  # noqa: E402
import compile as cc  # noqa: E402
sys.path.insert(0, str(ROOT / "tests"))
import genbuild  # noqa: E402


def compile_lines(bat):
    """{source path as written, with forward slashes: the words between it and -fo=}."""
    out = {}
    for ln in bat.splitlines():
        m = re.match(r"\s*D:\\BIN\\WCC386\.EXE\s+(\S+)\s+(.*?)-fo=", ln, re.I)
        if m:
            out[m.group(1).replace("\\", "/")] = m.group(2).split()
    return out


class FileCf(unittest.TestCase):
    def test_table_names_real_files(self):
        self.assertTrue(build_fd2.FILE_CF)
        for rel in build_fd2.FILE_CF:
            self.assertTrue((build_fd2.SRC / rel).is_file(), rel)

    def test_file_cf_takes_either_slash(self):
        for rel, opts in build_fd2.FILE_CF.items():
            self.assertEqual(build_fd2.file_cf(rel), opts)
            self.assertEqual(build_fd2.file_cf(rel.replace("/", "\\")), opts)
        self.assertEqual(build_fd2.file_cf("util/misc.c"), "")

    def check(self, lines, n_src):
        """Every src file's line carries exactly its own options and nothing else."""
        src = {rel for rel, _ in build_fd2.src_obj_list()}
        self.assertEqual(len(src), n_src)
        seen = 0
        for path, words in lines.items():
            if path in src:
                seen += 1
                self.assertEqual(words, build_fd2.file_cf(path).split(), path)
        self.assertEqual(seen, len(src))

    def test_production_build_bat(self):
        files = build_fd2.src_obj_list()
        self.check(compile_lines(build_fd2.gen_build_bat(files)), len(files))

    def test_replay_build_bat(self):
        items = build_replay.src_obj_list()
        lines = compile_lines(build_replay.gen_build_bat(items))
        self.check(lines, sum(not play for _, _, play in items))
        for path, _obj, play in items:
            if play:
                self.assertEqual(lines[path.replace("\\", "/")], [], path)

    def test_compiler_id_jobs(self):
        jobs = cc.src_jobs("S", cc.BUILD_VERSION, build_fd2.SRC, "C")
        self.assertEqual({rel: extra for _t, _c, rel, _s, extra in jobs},
                         {rel: build_fd2.file_cf(rel).split() for rel, _ in build_fd2.src_obj_list()})

    def test_unit_test_generator(self):
        """tests/genbuild.py writes each src file's own options and reads its own lines back
        (a line it cannot read back makes it treat the file as new and move it to the end)."""
        src_list = [(rel, obj) for rel, obj in build_fd2.src_obj_list()]
        bat = genbuild.gen_bat([], {}, src_list)
        lines = compile_lines(bat)
        for rel, _obj in src_list:
            words = [w for w in lines[rel] if w != "%CF%" and not w.startswith("-Dmain=")]
            self.assertEqual(words, build_fd2.file_cf(rel).split(), rel)
        back = [(m.group(1).replace("\\", "/"), m.group(2))
                for m in map(genbuild.SRC_LINE_RE.search, bat.splitlines())
                if m and not m.group(1).startswith("E:")]      # E: = the test files
        self.assertEqual(back, src_list)

    def test_unit_test_bat_is_in_step(self):
        text = (ROOT / "tests" / "build.bat").read_text(encoding="latin-1")
        self.assertEqual(build_test.file_cf_problems(text), [])
        compiled = [p for p in compile_lines(text) if p in build_fd2.FILE_CF]
        self.assertTrue(compiled, "tests/build.bat compiles none of the files with own options")
        for rel, opts in build_fd2.FILE_CF.items():
            stripped = text.replace(" " + opts + " ", " ")
            if rel in compiled:
                self.assertNotEqual(stripped, text)
                self.assertEqual(len(build_test.file_cf_problems(stripped)), 1, rel)


if __name__ == "__main__":
    unittest.main()
