"""Tests of the per-file compiler (build_fd2.FILE_CC) and compile options (build_fd2.FILE_CF)
and of every tool that has to apply them. No DOSBox-X needed.

    python tools/fd2_build/test_build_fd2.py
"""
import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
for d in ("fd2_build", "fd2_play", "code_emit", "compiler_id"):
    sys.path.insert(0, str(ROOT / "tools" / d))
import build_fd2  # noqa: E402
import build_replay  # noqa: E402
import build_test  # noqa: E402
import compile as cc  # noqa: E402
import wppcheck  # noqa: E402
sys.path.insert(0, str(ROOT / "tools" / "ail_extract"))
import src_pool  # noqa: E402
sys.path.insert(0, str(ROOT / "tests"))
import genbuild  # noqa: E402

OTHER = {"WCC386": "WPP386", "WPP386": "WCC386"}


def compile_lines(bat, compilers=None):
    """{source path as written, with forward slashes: the words between it and -fo=}; with
    compilers, a dict that receives {the same path: the compiler of its line}."""
    out = {}
    for ln in bat.splitlines():
        m = re.match(r"\s*D:\\BIN\\(\w+)\.EXE\s+(\S+)\s+(.*?)-fo=", ln, re.I)
        if m:
            out[m.group(2).replace("\\", "/")] = m.group(3).split()
            if compilers is not None:
                compilers[m.group(2).replace("\\", "/")] = m.group(1)
    return out


class Tables:
    """The build's tables replaced for one test: the default compiler swapped, one more file
    given to the other compiler, the two compilers' flags made different."""
    FILE = "util/misc.c"

    def __enter__(self):
        self.saved = (build_fd2.DEFAULT_CC, dict(build_fd2.FILE_CC), dict(build_fd2.CC_CF))
        build_fd2.DEFAULT_CC = OTHER[self.saved[0]]
        build_fd2.FILE_CC[self.FILE] = self.saved[0]
        build_fd2.CC_CF["WCC386"] += " -DONLY_WCC"
        build_fd2.CC_CF["WPP386"] = " ".join(o for o in build_fd2.CC_CF["WPP386"].split()
                                             if not o.startswith("-m")) + " -DONLY_WPP"
        return self

    def __exit__(self, *exc):
        build_fd2.DEFAULT_CC = self.saved[0]
        for table, old in ((build_fd2.FILE_CC, self.saved[1]), (build_fd2.CC_CF, self.saved[2])):
            table.clear()
            table.update(old)


class FileCc(unittest.TestCase):
    """Which compiler compiles which file, and with which flags."""

    def test_tables(self):
        self.assertEqual(set(build_fd2.CC_CF), {"WCC386", "WPP386"})
        self.assertEqual(build_fd2.COMPILERS, tuple(build_fd2.CC_CF))
        self.assertIn(build_fd2.DEFAULT_CC, build_fd2.COMPILERS)
        self.assertTrue(build_fd2.FILE_CC)
        for rel, c in build_fd2.FILE_CC.items():
            self.assertTrue((build_fd2.SRC / rel).is_file(), rel)
            self.assertIn(c, build_fd2.COMPILERS)
        # the sound library's support module is the C compiler's output whatever the default is
        self.assertEqual(build_fd2.FILE_CC["ail/dllload.c"], "WCC386")

    def test_file_cc_takes_either_slash(self):
        with Tables() as t:
            self.assertEqual(build_fd2.file_cc(t.FILE), OTHER[build_fd2.DEFAULT_CC])
            self.assertEqual(build_fd2.file_cc(t.FILE.replace("/", "\\")), OTHER[build_fd2.DEFAULT_CC])
            self.assertEqual(build_fd2.file_cc("util/noop.c"), build_fd2.DEFAULT_CC)
            self.assertEqual(build_fd2.file_cc("E:\\testmain.c"), build_fd2.DEFAULT_CC)

    def test_flags_reach_each_compiler_through_its_own_variable(self):
        with Tables():
            flags = build_fd2.cc_cf("-DX")
            self.assertEqual(flags, {c: build_fd2.CC_CF[c] + " -DX" for c in build_fd2.COMPILERS})
            self.assertNotEqual(flags["WCC386"], flags["WPP386"])
            for conf, extra in ((build_fd2.gen_conf(cf=flags), " -DX"),
                                (build_fd2.gen_conf(), ""),
                                (build_replay.gen_conf(), " " + build_replay.REPLAY_CF),
                                (build_replay.gen_conf(build_replay.REPLAY_CF + build_replay.COV_CF),
                                 " " + build_replay.REPLAY_CF + build_replay.COV_CF)):
                lines = conf.splitlines()
                for c in build_fd2.COMPILERS:
                    self.assertIn("set %s=%s%s" % (c, build_fd2.CC_CF[c], extra), lines)
                self.assertEqual(lines[-1], r"E:\build.bat")       # the variables are set before it
        # the longest flag set of any build (the replay coverage build) fits a DOS command line
        for line in build_fd2.cc_env_lines(build_fd2.cc_cf(build_replay.REPLAY_CF + build_replay.COV_CF)):
            self.assertLess(len(line), 127, line)

    def check(self, bat, src):
        """Every src file's line names the file's compiler; every other line the default."""
        compilers = {}
        compile_lines(bat, compilers)
        self.assertTrue(src <= set(compilers))
        for path, c in compilers.items():
            want = build_fd2.file_cc(path) if path in src else build_fd2.DEFAULT_CC
            self.assertEqual(c, want, path)
        return compilers

    def test_build_bats_name_each_file_s_compiler(self):
        src = {rel for rel, _ in build_fd2.src_obj_list()}
        for tables in (None, Tables()):
            with tables or contextlib.nullcontext():
                got = self.check(build_fd2.gen_build_bat(build_fd2.src_obj_list()), src)
                self.assertEqual(set(got), src)
                self.assertEqual(got["ail/dllload.c"], "WCC386")
                got = self.check(build_replay.gen_build_bat(build_replay.src_obj_list()), src)
                self.assertTrue(set(got) - src, "the replay harness files")
                src_list = list(build_fd2.src_obj_list())
                bat = genbuild.gen_bat([{"rel": "battle/btlrng.c"}], {"battle/btlrng.c": "tbtlrng"}, src_list)
                got = self.check(bat, src)
                self.assertEqual({p for p in got if p not in src},
                                 {"E:/testmain.c", "E:/testglob.c", "E:/battle/btlrng.c"})
                # the generator reads its own lines back whichever compiler they name
                back = [(m.group(1).replace("\\", "/"), m.group(2))
                        for m in map(genbuild.SRC_LINE_RE.search, bat.splitlines())
                        if m and not m.group(1).startswith("E:")]
                self.assertEqual(back, src_list)
                self.assertEqual(build_test.build_bat_problems(bat), [])
                if tables:
                    self.assertEqual(len(set(got.values())), 2)

    def test_unit_test_bat_with_another_compiler_is_reported(self):
        text = (ROOT / "tests" / "build.bat").read_text(encoding="latin-1")
        self.assertEqual(build_test.build_bat_problems(text), [])
        with Tables() as t:
            bad = build_test.build_bat_problems(text)
            n = len(compile_lines(text))
            # every line but dllload.c's and the file moved to the old default
            self.assertEqual(len(bad), n - 2)
            self.assertFalse(any("dllload" in b or t.FILE.replace("/", "\\") in b for b in bad), bad[:3])
            self.assertTrue(all("production build's compiler" in b for b in bad))

    def test_unit_test_conf(self):
        """tests/dosbox.conf has one marked line per compiler; build_test fills each with that
        compiler's production flags; genbuild writes exactly those lines."""
        text = (ROOT / "tests" / "dosbox.conf").read_text(encoding="latin-1")
        self.assertEqual(genbuild.gen_conf().splitlines(), text.splitlines())
        self.assertEqual(genbuild.CF_MARK, build_test.CF_MARK)
        marked = [ln for ln in text.splitlines() if build_test.CF_MARK in ln]
        self.assertEqual(marked, [r"set %s=%s -i=E:\include" % (c, build_test.CF_MARK)
                                  for c in build_fd2.COMPILERS])
        one = "\n".join(ln for ln in text.splitlines() if not ln.startswith("set WPP386=")) + "\n"
        self.assertEqual(genbuild.gen_conf(one).splitlines(), text.splitlines())
        saved = build_test.CONF, build_test.RUN_CONF
        import tempfile
        with tempfile.TemporaryDirectory() as d, Tables():
            try:
                build_test.CONF, build_test.RUN_CONF = Path(d) / "dosbox.conf", Path(d) / "run.conf"
                build_test.CONF.write_text(text, encoding="latin-1")
                run = build_test.gen_run_conf().read_text(encoding="latin-1").splitlines()
                for c in build_fd2.COMPILERS:
                    self.assertIn(r"set %s=%s -i=E:\include" % (c, build_fd2.CC_CF[c]), run)
                self.assertFalse(any(build_test.CF_MARK in ln for ln in run))
                build_test.CONF.write_text(one, encoding="latin-1")
                with self.assertRaisesRegex(SystemExit, "WPP386"):
                    build_test.gen_run_conf()
            finally:
                build_test.CONF, build_test.RUN_CONF = saved

    def test_compiler_id(self):
        with Tables() as t:
            jobs = cc.src_jobs(cc.BUILD_VERSION, build_fd2.SRC, cc.BUILD_CC)
            self.assertEqual({j[0] for j in jobs}, {cc.BUILD_CC + cc.BUILD_VERSION + "S"})
            self.assertEqual({rel: c for _t, c, rel, _s, _e in jobs},
                             {rel: build_fd2.file_cc(rel) for rel, _ in build_fd2.src_obj_list()})
            self.assertEqual(cc.where(jobs[0][0]), (cc.OUT, build_fd2.SRC))
            self.assertEqual(wppcheck.not_cpp(),
                             {"ail/dllload.c"} | ({t.FILE} if build_fd2.DEFAULT_CC == "WPP386" else set()))
            self.assertEqual(wppcheck.flat_cf(), build_fd2.CC_CF["WPP386"])
        self.assertNotIn("-ms", wppcheck.flat_cf().split())
        jobs = cc.src_jobs(cc.BUILD_VERSION, build_fd2.SRC, "CP")
        self.assertEqual({(j[0], j[1]) for j in jobs}, {("CAS", "WCC386"), ("PAS", "WPP386")})

    def test_ail_stand_alone_programs(self):
        """tools/ail_extract/src_pool.stage: each pool file with the build's compiler and flags for it."""
        import tempfile
        with Tables():
            with tempfile.TemporaryDirectory() as d:
                lines, objs = src_pool.stage(d, bin_dir=r"C:\BIN")
            self.assertEqual(objs, ["dllload.obj"])
            for rel, line in zip(src_pool.SRC_FILES, lines):
                c = build_fd2.file_cc(rel)
                words = line.split()
                self.assertEqual(words[0], "C:\\BIN\\" + c)
                self.assertIn("-DONLY_" + c[:3], words)
                self.assertNotIn("-DONLY_" + OTHER[c][:3], words)
                self.assertTrue(set(build_fd2.file_cf(rel).split()) <= set(words))


class BuildOut(unittest.TestCase):
    def test_warnings_of_compiler_and_linker(self):
        """The compiler's and the linker's way of writing a warning (the linker's line is from a
        WPP386 build whose harness declared a symbol outside extern "C")."""
        text = "\n".join([
            r"anim\anicine.c: 1391 lines, included 6781, no warnings, no errors",
            r"ail\dllload.c: 746 lines, included 26057, 0 warnings, 0 errors",
            r"battle\btlai.c(120): Warning! W106: Constant out of range - truncated",
            r"Warning(1028): char unsigned near fd2cov_bitmap[] is an undefined reference",
            r"file E:\out\obj\replay.obj(G:\replay.c): undefined symbol char unsigned near fd2cov_bitmap[]",
        ])
        self.assertEqual(build_fd2.parse_warnings(text), text.splitlines()[2:4])
        self.assertEqual(build_fd2.parse_undefined(text), ["fd2cov_bitmap"])
        self.assertEqual(build_fd2.parse_errors(text), [])

    # What WLINK 9.5a printed for a link of a C and a C++ object that each need a function and
    # an array nothing defines, with and without `option undefsok`: an undefined symbol is
    # always a Warning(1028), never an Error.
    UNDEFINED = "\n".join([
        "loading object files",
        "searching libraries",
        "Warning(1028): data_fd2_x is an undefined reference",
        "Warning(1028): fd2_y is an undefined reference",
        "Warning(1028): char unsigned near fd2_arr[] is an undefined reference",
        "Warning(1028): int near fd2_f( int ) is an undefined reference",
        "creating a Rational Systems executable",
        r"file E:\u.obj(u.c): undefined symbol data_fd2_x",
        r"file E:\u.obj(u.c): undefined symbol fd2_y",
        r"file E:\v.obj(C:\v.cpp): undefined symbol char unsigned near fd2_arr[]",
        r"file E:\v.obj(C:\v.cpp): undefined symbol int near fd2_f( int )",
    ])

    def test_undefined_symbols_of_a_real_link(self):
        self.assertEqual(build_fd2.undefined_refs(self.UNDEFINED),
                         {"data_fd2_x": {"u.obj"}, "fd2_y": {"u.obj"},
                          "fd2_arr": {"v.obj"}, "fd2_f": {"v.obj"}})

    def test_the_replay_build_names_undefined_symbols_as_the_production_build_does(self):
        """build_replay.build() on a build that ends with the lines above."""
        with tempfile.TemporaryDirectory() as d:
            exe_dir = Path(d)
            out = exe_dir / "out"

            class Slot:
                def __enter__(self):
                    return self

                def __exit__(self, *exc):
                    return False

                def popen(self, args):
                    (out / "build.out").write_text(BuildOut.UNDEFINED, encoding="latin-1")
                    (out / "build.done").write_text("done")
                    return mock.Mock(poll=mock.Mock(return_value=0))

            printed = io.StringIO()
            with mock.patch.multiple(build_replay, EXE_DIR=exe_dir, OUT=out, OBJ=out / "obj"), \
                    mock.patch.object(build_replay.dosbox_slots, "slot", lambda tool: Slot()), \
                    contextlib.redirect_stdout(printed):
                self.assertEqual(build_replay.build(), 1)
        listed = printed.getvalue().split("===== 4 undefined symbols =====\n")[1].split("=====")[0]
        self.assertEqual(listed.split(), ["data_fd2_x", "fd2_arr", "fd2_f", "fd2_y"])

    def test_the_worklist_names_the_symbol_and_the_objects(self):
        """analyze_undefined.py on a build.out with undefined symbols written the C and the C++
        way: each one once, under its identifier, with the objects that need it."""
        import analyze_undefined
        with tempfile.TemporaryDirectory() as d:
            raw, out = Path(d) / "build.out", Path(d) / "worklist.tsv"
            raw.write_text("\n".join([
                r"file E:\out\obj\a.obj(C:\a.c): undefined symbol data_fd2_x",
                r"file E:\out\obj\b.obj(C:\b.c): undefined symbol data_fd2_x",
                r"file E:\out\obj\b.obj(C:\b.c): undefined symbol strcpy",
                r"file E:\out\obj\c.obj(G:\c.c): undefined symbol char unsigned near fd2cov_bitmap[]",
            ]), encoding="latin-1")
            with mock.patch.object(analyze_undefined, "RAW", str(raw)), \
                    mock.patch.object(analyze_undefined, "OUT", str(out)), \
                    contextlib.redirect_stdout(io.StringIO()):
                analyze_undefined.main()
            self.assertEqual(out.read_text(encoding="utf-8").splitlines()[1:],
                             ["data_fd2_x\tdata\ta.obj,b.obj", "fd2cov_bitmap\tother\tc.obj"])

    def test_errors_of_both_compilers(self):
        """A compile error still leaves an object, so the link succeeds and only build.out tells.
        The lines are what WPP386 and WCC386 9.5a print for `modify [ebp]`."""
        text = "\n".join([
            "Error! E098: illegal register modified by 'f_hdr' #pragma ",
            r"gfx\blitspr.c: 9 lines, no warnings, 2 errors",
            r"ebp1.c(9): Error! E1122: Illegal register modified by 'f_hdr' #pragma",
            r"anim\anicine.c: 1391 lines, included 6781, no warnings, no errors",
            r"ail\dllload.c: 746 lines, included 26057, 0 warnings, 0 errors",
        ])
        self.assertEqual(build_fd2.parse_errors(text), [ln.strip() for ln in text.splitlines()[:3]])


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
        jobs = cc.src_jobs(cc.BUILD_VERSION, build_fd2.SRC, "C")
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
        self.assertEqual(build_test.build_bat_problems(text), [])
        compiled = [p for p in compile_lines(text) if p in build_fd2.FILE_CF]
        self.assertTrue(compiled, "tests/build.bat compiles none of the files with own options")
        for rel, opts in build_fd2.FILE_CF.items():
            stripped = text.replace(" " + opts + " ", " ")
            if rel in compiled:
                self.assertNotEqual(stripped, text)
                self.assertEqual(len(build_test.build_bat_problems(stripped)), 1, rel)

    def test_unit_test_bat_with_an_option_too_many_is_reported(self):
        text = (ROOT / "tests" / "build.bat").read_text(encoding="latin-1")
        for path in ("table\\table.c", "ail\\dllload.c", "E:\\testmain.c"):
            extra = re.sub(r"(\.EXE %s .*?)(-fo=)" % re.escape(path), r"\1-od \2", text)
            self.assertNotEqual(extra, text, path)
            bad = build_test.build_bat_problems(extra)
            self.assertEqual(len(bad), 1, path)
            self.assertIn(path + " with -od", bad[0])


if __name__ == "__main__":
    unittest.main()
