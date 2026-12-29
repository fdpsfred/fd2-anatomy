"""Tests of tools/compiler_id/.

    python test_compiler_id.py -k Unit      no DOSBox-X: the real FD2.LE, the Ghidra snapshot, src/
    python test_compiler_id.py              everything (DOSBox-X and Watcom; several minutes)

Each check has an independent second source: a brute-force algorithm, bytes assembled by hand,
the text of the test source files, or the original's raw bytes.
"""
from __future__ import annotations

import os
import re
import shutil
import struct
import sys
import tempfile
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cid  # noqa: E402
import compile as cc  # noqa: E402
import datalay  # noqa: E402
import diffcat  # noqa: E402
import explain  # noqa: E402
import memmodel  # noqa: E402
import micro  # noqa: E402
import noprobe  # noqa: E402
import omf  # noqa: E402
import signatures  # noqa: E402
import signedness  # noqa: E402
import fndiff  # noqa: E402
import fpmodel  # noqa: E402
import units  # noqa: E402
import strings_scan  # noqa: E402
import survey  # noqa: E402
import traces  # noqa: E402
import wppcheck  # noqa: E402
from cid import build_fd2  # noqa: E402

CAUSES = {"truth_test", "mask_literal", "const_width", "signedness", "regalloc", "src_structure"}


def code(hexbytes: str, **kw) -> cid.Code:
    return cid.Code(bytes.fromhex(hexbytes.replace(" ", "")), 0x1000, kw.pop("fix", []), **kw)


class Unit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orig = cid.Original()

    # ---- sequences
    def test_lcs_matches_dynamic_programming(self):
        import random
        rnd = random.Random(7)
        for _ in range(200):
            a = [rnd.choice("abcd") for _ in range(rnd.randrange(0, 40))]
            b = [rnd.choice("abcd") for _ in range(rnd.randrange(0, 40))]
            t = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
            for i, x in enumerate(a):
                for j, y in enumerate(b):
                    t[i + 1][j + 1] = t[i][j] + 1 if x == y else max(t[i][j + 1], t[i + 1][j])
            self.assertEqual(cid.lcs_len(a, b), t[-1][-1])
            self.assertEqual(cid.distance(a, b), len(a) + len(b) - 2 * t[-1][-1])
        self.assertEqual(cid.distance(list("abc"), list("abc")), 0)

    # ---- signatures on hand-assembled code
    def test_loop_shapes(self):
        # jmp T; L: inc eax; T: cmp eax,5; jge X; nop; jmp L; X: ret       (step before the test)
        p = code("eb01 40 83f805 7d03 90 ebf7 c3")
        self.assertEqual(cid.loops(p), (1, 0))
        self.assertEqual(signatures.fire(p)["loop_step_before_test"], [0])
        # jmp T; L: nop; inc eax; T: cmp eax,5; jl L; ret                  (bottom test)
        c = code("eb02 90 40 83f805 7cf9 c3")
        self.assertEqual(cid.loops(c), (0, 1))
        self.assertEqual(signatures.fire(c)["loop_step_before_test"], [])
        # a plain if/else has neither
        self.assertEqual(cid.loops(code("85c0 7402 eb00 c3")), (0, 0))
        # jmp T; L: call X; inc eax; T: cmp eax,5; jge X; jmp L; X: ret   (WCC386 -ox: body before the test)
        j = code("eb06 e8 08000000 40 83f805 7d02 ebf3 c3")
        self.assertEqual(cid.loop_heads(j), ([], [], [0]))
        self.assertEqual(cid.loop_heads(p), ([0], [], [0]))
        self.assertEqual(signatures.fire(j)["loop_closed_by_backward_jmp"], [0])
        self.assertEqual(signatures.fire(j)["loop_step_before_test"], [])

    def test_byte_compare_shapes(self):
        n = code("807b0505 c3")                    # cmp byte [ebx+5], 5
        w = code("0fb64305 83f805 c3")             # movzx eax, byte [ebx+5]; cmp eax, 5
        z = code("0fb64305 85c0 c3")               # movzx eax, byte [ebx+5]; test eax, eax
        other = code("0fb64305 83fa05 c3")         # the compare is on another register
        self.assertEqual(cid.byte_compares(n), (1, 0, 0))
        self.assertEqual(cid.byte_compares(w), (0, 1, 0))
        self.assertEqual(cid.byte_compares(z), (0, 0, 1))
        self.assertEqual(cid.byte_compares(other), (0, 0, 0))
        self.assertEqual(cid.byte_compares(code("807b0500 c3")), (0, 0, 0))    # compare with 0 is not N
        f = signatures.fire(code("807b0500 f6430501 0fb64305 a801 c3"))
        self.assertEqual(f["byte_mem_cmp_zero_narrow"], [0])
        self.assertEqual(f["byte_mem_test_mask_narrow"], [1])
        self.assertEqual(f["byte_mem_test_mask_wide"], [2])

    def test_norm_masks_fixups_and_branch_targets(self):
        a = code("a1 44332211 e8 00000000 c3", fix=[1])
        b = code("a1 88776655 e8 10000000 c3", fix=[1])
        self.assertEqual(a.norm(), b.norm())
        self.assertNotEqual(code("a1 44332211 c3").norm(), code("a1 88776655 c3").norm())

    def test_probe(self):
        self.assertEqual(code("6a20 e8 00000000 c3", chk_calls={2}).probe(), 0x20)
        self.assertIsNone(code("6a20 e8 00000000 c3").probe())
        self.assertEqual(code("6a20 e8 f90f0000 c3", chk_addr=0x2000).probe(), 0x20)

    # ---- the original
    def test_probed_functions_against_raw_bytes(self):
        """probe() against a byte-level reading of every game function's first instructions."""
        o = self.orig
        seen = 0
        for name in o.game_functions():
            a, _ = o.funcs[name]
            b = o.img.img
            n = None
            if b[a] == 0x6A and b[a + 2] == 0xE8:
                tgt = a + 7 + struct.unpack_from("<i", b, a + 3)[0]
                n = b[a + 1] if tgt == o.chk else None
            elif b[a] == 0x68 and b[a + 5] == 0xE8:
                tgt = a + 10 + struct.unpack_from("<i", b, a + 6)[0]
                n = struct.unpack_from("<I", b, a + 1)[0] if tgt == o.chk else None
            self.assertEqual(o.code(name).probe(), n, name)
            seen += n is not None
        self.assertGreater(seen, 400)

    def test_game_functions_are_the_snapshot_s(self):
        text = (cid.REPO / "ghidra_snapshot" / "functions.txt").read_text(encoding="utf-8")
        names = set(re.findall(r"\b(fd2_\w+|main)\(", "\n".join(ln for ln in text.splitlines()
                                                                 if re.match(r"^[0-9a-f]{8} \|", ln))))
        self.assertEqual(set(self.orig.game_functions()), names)

    def test_original_fixup_fields_are_inside_instructions(self):
        for name in self.orig.game_functions():
            c = self.orig.code(name)
            if c.probe() is None:
                continue                    # hand-written assembly may hold data
            self.assertTrue(c.decoded_all(), name)
            spans = [(c.off(i.address), c.off(i.address) + i.size) for i in c.insns()]
            for f in c.fix:
                self.assertTrue(any(lo < f and f + 4 <= hi for lo, hi in spans), (name, f))

    # ---- WPP386 check of src/ and tests/
    def test_wppcheck_flags_are_the_builds_without_a_memory_model(self):
        self.assertEqual(wppcheck.flat_cf("-bt=dos4g -3s -ms -zp4 -i=include"), "-bt=dos4g -3s -zp4 -i=include")
        self.assertEqual(wppcheck.flat_cf("-3s -mf"), "-3s")
        self.assertEqual(wppcheck.flat_cf("-3s -zp4"), "-3s -zp4")
        self.assertNotIn("-m", [o[:2] for o in wppcheck.flat_cf().split()])

    def test_wppcheck_jobs_cover_every_c_file(self):
        js = wppcheck.jobs()
        self.assertEqual({j[1] for j in js}, {"WPP386"})
        # every .c of src/ once as the build compiles it, except the C module
        src = sorted(p.relative_to(build_fd2.SRC).as_posix() for p in build_fd2.SRC.rglob("*.c"))
        self.assertEqual(sorted(j[2].replace("\\", "/") for j in js if j[0] == "WS"),
                         [s for s in src if s != "ail/dllload.c"])
        self.assertIn("ail/dllload.c", src)
        # every .c of tests/ (found by walking the directory, not by the module's own list)
        tests = []
        for d, _, fs in os.walk(wppcheck.TESTS):
            rel = Path(d).relative_to(wppcheck.TESTS).as_posix()
            if rel.split("/")[0] != "OUT":
                tests += [("T/" + (rel + "/" if rel != "." else "") + f) for f in fs if f.endswith(".c")]
        self.assertEqual(sorted(j[2] for j in js if j[0] == "WT"), sorted(tests))
        self.assertTrue(any(j[2] == "T/testglob.c" for j in js))
        # object stems are unique within a tag (two jobs would overwrite each other's object)
        keys = [(j[0], j[3].lower()) for j in js]
        self.assertEqual(len(keys), len(set(keys)))
        # a file with a conditional section is compiled once more with the macro defined
        for tag, (macro, opt) in wppcheck.VARIANTS.items():
            want = sorted(s for s in src if s != "ail/dllload.c"
                          and macro.encode() in (build_fd2.SRC / s).read_bytes())
            self.assertTrue(want, macro)
            got = [j for j in js if j[0] == tag]
            self.assertEqual(sorted(j[2].replace("\\", "/") for j in got), want)
            for j in got:
                self.assertIn(opt, j[4])
        # the replay harness is compiled with the replay macro, the unit tests without
        for j in js:
            if j[0] == "WT":
                self.assertEqual("-DFD2_REPLAY" in j[4], j[2].startswith("T/play/"), j[2])
        for j in js:
            line = r"D:\BIN\%s.EXE %s %s -fo=E:\obj\%s\%s.obj > E:\log\%s\%s.txt" % (
                j[1], j[2], " ".join(j[4]), j[0], j[3], j[0], j[3])
            self.assertLessEqual(len(line), 120, line)

    def test_wppcheck_messages(self):
        clean = "x.c: 37 lines, included 595, no warnings, no errors\n"
        self.assertEqual(wppcheck.messages(clean), [])
        self.assertEqual(wppcheck.messages("x.c(3): Error! E029: symbol 'memset' has not been declared\n" + clean),
                         ["x.c(3): Error! E029: symbol 'memset' has not been declared"])
        self.assertEqual(len(wppcheck.messages("a(1): Warning! W211: #pragma attributes may be inconsistent\n")), 1)

    def test_wppcheck_stage_copies_sources_only(self):
        with tempfile.TemporaryDirectory() as d:
            src, tests, tree = Path(d) / "src", Path(d) / "tests", Path(d) / "tree"
            (src / "a").mkdir(parents=True)
            (src / "a" / "x.c").write_bytes(b"int a;\r\n")
            (tests / "include").mkdir(parents=True)
            (tests / "OUT" / "obj").mkdir(parents=True)
            (tests / "include" / "h.h").write_bytes(b"/* h */\n")
            (tests / "t.c").write_bytes(b"int t;\n")
            (tests / "OUT" / "obj" / "o.c").write_bytes(b"x")
            (tests / "build.bat").write_bytes(b"x")
            tree.mkdir()
            (tree / "stale.c").write_bytes(b"x")
            wppcheck.stage(tree, src, tests)
            got = sorted(p.relative_to(tree).as_posix() for p in tree.rglob("*") if p.is_file())
            self.assertEqual(got, ["T/include/h.h", "T/t.c", "a/x.c"])
            self.assertEqual((tree / "a" / "x.c").read_bytes(), b"int a;\r\n")
            self.assertEqual(wppcheck.test_files(tests), ["t.c"])

    def test_copy_src(self):
        with tempfile.TemporaryDirectory() as d:
            src, dest = Path(d) / "src", Path(d) / "out"
            (src / "a").mkdir(parents=True)
            (src / "a" / "x.c").write_bytes(b"int a;\r\n")
            dest.mkdir()
            (dest / "stale.c").write_bytes(b"x")
            cc.copy_src(dest, src)
            self.assertEqual(sorted(p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()), ["a/x.c"])
            self.assertEqual((dest / "a" / "x.c").read_bytes(), b"int a;\r\n")

    # ---- a function laid out in several stretches
    def test_original_stretches_away_from_the_entry(self):
        """Original.elsewhere against the raw bytes: the game functions with code away from
        their entry are the two whose entry stretch ends in a JMP into a stretch that lies
        between two other functions; that stretch starts where the body of the function in
        front of it ends, ends with RET where the next function begins, holds the target of the
        entry's JMP, and no jump of it goes outside it."""
        o = self.orig
        img = o.img.img
        away = {n: o.elsewhere(n) for n in o.game_functions() if o.elsewhere(n)}
        self.assertEqual(sorted(away), ["fd2_check_battle_end_condition", "fd2_play_palette_fade_to_black"])
        ends = {a + sz: n for n, (a, sz) in o.funcs.items()}
        for name, stretches in away.items():
            self.assertEqual(len(stretches), 1, name)
            (lo, size), hi = stretches[0], stretches[0][0] + stretches[0][1]
            a, sz = o.extent(name)
            self.assertEqual(o.pieces(name), [(a, sz), (lo, size)])
            self.assertFalse(a <= lo < a + sz)
            # the entry stretch ends in E9 rel32 or EB rel8, and the jump lands in the stretch
            if img[a + sz - 2] == 0xEB:
                target = a + sz + struct.unpack_from("<b", img, a + sz - 1)[0]
            else:
                self.assertEqual(img[a + sz - 5], 0xE9, name)
                target = a + sz + struct.unpack_from("<i", img, a + sz - 4)[0]
            self.assertTrue(lo <= target < hi, name)
            # it sits between two other functions and ends with RET
            self.assertIn(lo, ends, name)
            self.assertNotEqual(ends[lo], name)
            self.assertIn(hi, o.entries, name)
            self.assertEqual(img[hi - 1], 0xC3, name)
            # no fixup site of the stretch holds an address inside it (no jump table), and every
            # short jump (7x rel8, EB rel8) found at an instruction start stays inside
            c = o.code(name)
            self.assertTrue(c.decoded_all())
            self.assertEqual(len(c.code), sz + size)
            self.assertEqual([i.address for i in c.insns()][0], a)
            for i in c.insns():
                if lo <= i.address < hi and (0x70 <= img[i.address] <= 0x7F or img[i.address] == 0xEB):
                    t = i.address + 2 + struct.unpack_from("<b", img, i.address + 1)[0]
                    self.assertTrue(lo <= t < hi, (name, hex(i.address)))
        # the stretches of different functions do not overlap, and none lies in the stretch a
        # snapshot function starts with
        taken = set()
        for name, stretches in away.items():
            for lo, size in stretches:
                span = set(range(lo, lo + size))
                self.assertFalse(span & taken)
                taken |= span
        for n, (a, _) in o.funcs.items():
            pa, psz = o._piece(n)
            self.assertFalse(taken & set(range(pa, pa + psz)), n)
        # the loop counts as one: entered by the JMP of the entry stretch, the step in front
        # of the test in the other stretch
        self.assertEqual(cid.loops(o.code("fd2_check_battle_end_condition"))[0], 1)
        self.assertEqual(units.ties(o).get("fd2_check_battle_end_condition"), None)

    def test_original_function_ends_where_another_one_s_probe_begins(self):
        """A function that runs on into the entry of another compiled function (one that opens with
        its own PUSH n / CALL __CHK) ends there, as it does in an object, where the other function
        has a symbol; one that runs on into a piece without a probe (the snapshot's cut inside one
        compiled function) goes on through it."""
        o = self.orig
        img = o.img.img
        # 0x205B4: PUSH 4 ; CALL __CHK, then the entry of fd2_check_battle_end_condition
        self.assertEqual(o.extent("fd2_check_battle_end_default_handler"), (0x205B4, 0xA))
        self.assertEqual(o.code("fd2_check_battle_end_default_handler").norm(), ["push 4", "call"])
        # 0x1F87F: ADD ESP,0xC, then the entry of fd2_play_palette_fade_to_black
        self.assertEqual(o.extent("fd2_load_and_fade_in_cinematic_image"), (0x1F81E, 0x64))
        # 0x34BE2: PUSH n alone, then the CALL __CHK of an identical function; 0x10B43: an epilogue
        self.assertEqual(o.extent("fd2_chapter_event_handler_20__ch10_ally_spawn")[1],
                         5 + o._piece("fd2_spawn_group_1_and_show_dialog_page_1")[1])
        self.assertEqual(o.code("fd2_load_chapter_battle_data").norm()[-1], "ret")

        def opens_with_probe(a):
            n = {0x6A: 2, 0x68: 5}.get(img[a])
            return n is not None and img[a + n] == 0xE8 \
                and a + n + 5 + struct.unpack_from("<i", img, a + n + 1)[0] == o.chk
        for name in o.game_functions():
            a, sz = o.extent(name)
            self.assertEqual([hex(e) for e in o.entries if a < e < a + sz and opens_with_probe(e)], [], name)

    def test_code_in_two_stretches(self):
        # entry stretch at 0x2000: xor edx,edx; jmp T      other stretch at 0x1000:
        # L: inc edx; T: cmp edx,5; jge X; call rel32; jmp L; X: ret
        c = cid.Code(bytes.fromhex("31d2 e9faefffff" "42 83fa05 7d07 e8f1ffffff ebf3 c3".replace(" ", "")),
                     0x2000, [14], chk_calls=[13], parts=[(0, 0x2000), (7, 0x1000)])
        self.assertEqual([i.address for i in c.insns()],
                         [0x2000, 0x2002, 0x1000, 0x1001, 0x1004, 0x1006, 0x100B, 0x100D])
        self.assertTrue(c.decoded_all())
        self.assertEqual(c.norm(), ["xor edx, edx", "jmp", "inc edx", "cmp edx, 5", "jge", "call", "jmp", "ret"])
        self.assertEqual((c.off(0x2002), c.off(0x1000), c.off(0x100D), c.off(0x100E), c.off(0x2007)),
                         (2, 7, 20, None, None))
        self.assertEqual((c.addr(0), c.addr(6), c.addr(7), c.addr(20)), (0x2000, 0x2006, 0x1000, 0x100D))
        self.assertEqual(c.masked()[13:18], bytes.fromhex("e800000000"))
        self.assertTrue(c.is_chk_call(c.insns()[5]))            # by its offset in code
        # the loop: JMP T in the entry stretch, L the first instruction of the other one
        self.assertEqual(cid.loop_heads(c), ([1], [], [1]))
        d = cid.Code(bytes.fromhex("31d2 e9faefffff" "42 83fa05 7d03 90 ebf7 c3".replace(" ", "")),
                     0x2000, [], parts=[(0, 0x2000), (7, 0x1000)])
        self.assertEqual(cid.loops(d), (1, 0))
        # the same bytes as one stretch at one address: the JMP then leaves the code
        self.assertEqual(cid.loops(cid.Code(d.code, 0x2000, [])), (0, 0))
        with self.assertRaises(ValueError):
            cid.Code(b"\x90\x90", 0x10, [], parts=[(1, 0x10)])

    # ---- records
    def test_nearer_wcc_record_format(self):
        rows = [ln.split("\t") for ln in (HERE / "data" / "nearer_wcc.tsv").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(rows[0], ["function", "cause", "note"])
        names = [r[0] for r in rows[1:]]
        self.assertEqual(len(names), len(set(names)))
        for r in rows[1:]:
            self.assertEqual(len(r), 3, r)
            self.assertIn(r[1], CAUSES, r[0])
            self.assertTrue(r[2].strip(), r[0])

    # ---- strings
    def test_strings_scan_patterns(self):
        blob = b"\0\0main.cpp\0junk\0W?foo$n()v\0__wcpp_1_x\0rb\0FD2.SAV\0WATCOM C/C++32 Run-Time\0x::y\0"
        cats = {c for c, _, _ in strings_scan.scan(blob)}
        self.assertEqual(cats, {"source file name", "Watcom C++ mangled name", "C++ run-time symbol",
                                "compiler or run-time banner", "scope operator"})
        self.assertEqual([s for c, _, s in strings_scan.scan(b"\0FD2.SAV\0ANI.DAT\0") if c == "source file name"], [])

    def test_literal_runs(self):
        self.assertEqual(datalay.run_of(["rb", "A.DAT"]), b"rb\0A.DAT\0")
        self.assertEqual(datalay.interleave([(3, "a"), (1, "a"), (2, "b"), (9, "b")]),
                         [["a", 1, 1, 1], ["b", 2, 2, 1], ["a", 3, 3, 1], ["b", 9, 9, 1]])

    def test_original_literal_copies_against_raw_file(self):
        """The copies datalay counts in the loaded image against a count in the raw LE file."""
        raw = (cid.shared_cache.game_dir() / "FD2.LE").read_bytes()
        img = datalay.data_image(self.orig)
        for lit in (b"FDICON.B24\0", b"FD2.SAV\0", b"%0.8d\0"):
            self.assertEqual(len(re.findall(re.escape(lit), img)), len(re.findall(re.escape(lit), raw)), lit)
            self.assertGreater(len(re.findall(re.escape(lit), img)), 1)

    def test_shape_and_hunks(self):
        self.assertEqual(diffcat.shape("mov eax, dword ptr [ebx + 0x10]"), "mov R, dword ptr [R + N]")
        self.assertEqual(diffcat.shape("mov al, 5"), "mov B, N")
        self.assertEqual(diffcat.hunks(list("abcd"), list("abxd")), [(2, 3, 2, 3)])
        self.assertEqual(explain.matched(list("abcd"), list("abxd")), {0, 1, 3})

    def test_side_of(self):
        # build a's hunk [1,2) pairs with the original, build b's [1,3) does not
        self.assertEqual(diffcat.side_of({0, 1, 2}, {0, 3}, 1, 2, 1, 3), "a")
        self.assertEqual(diffcat.side_of({0, 2}, {0, 1, 2, 3}, 1, 2, 1, 3), "b")
        self.assertEqual(diffcat.side_of({0, 1}, {0, 1, 2}, 1, 2, 1, 3), "both")
        self.assertEqual(diffcat.side_of({0}, {0}, 1, 2, 1, 3), "neither")
        # one side has nothing: the original has the extra instructions or it does not
        self.assertEqual(diffcat.side_of({0}, {0, 1}, 1, 1, 1, 2), "b")
        self.assertEqual(diffcat.side_of({0}, {0}, 1, 1, 1, 2), "a")

    def test_evidence_runs_against_survey_counts(self):
        """The functions evidence_runs marks against an independent count with the detectors."""
        text = survey.evidence_runs(self.orig)
        m = re.match(r"probed functions (\d+): with a WPP386-side pattern (\d+), with the WCC386-side pattern (\d+)", text)
        probed = [n for n in self.orig.game_functions() if self.orig.code(n).probe() is not None]
        marked = 0
        for n in probed:
            f = signatures.fire(self.orig.code(n))
            marked += any(f[d] for d in survey.EVIDENCE)
        self.assertEqual((int(m.group(1)), int(m.group(2))), (len(probed), marked))
        lens = [int(x) for x in re.findall(r"^\s+(\d+) functions,", text, re.M)]
        self.assertEqual(lens, sorted(lens, reverse=True))
        self.assertLessEqual(sum(lens), len(probed) - marked)

    def test_asmdecl_edits_one_declaration(self):
        import asmdecl
        with tempfile.TemporaryDirectory() as d:
            tree = Path(d)
            (tree / "include").mkdir()
            (tree / "g").mkdir()
            h = tree / "include" / "g.h"
            c = tree / "g" / "g.c"
            for variant, want_h, want_c in (
                    ("plain", "void fd2_x(int a,\n           int b);\nvoid fd2_xy(void);\n", "void fd2_x(int a, int b)\n{\n}\n"),
                    ("modify", "int b);\n#pragma aux fd2_x modify [eax ebx ecx edx];\nvoid fd2_xy", None),
                    ("aux_cdecl", "int b);\n#pragma aux (cdecl) fd2_x;\nvoid fd2_xy", None),
                    ("extern_c", '#ifdef __cplusplus\nextern "C"\n#endif\nvoid fd2_x(int a,', None),
                    ("cdecl_kw", "void cdecl fd2_x(int a,\n           int b);\nvoid fd2_xy(void);", "void cdecl fd2_x(int a, int b)\n{")):
                h.write_text("void fd2_x(int a,\n           int b);\nvoid fd2_xy(void);\n", encoding="latin-1", newline="\n")
                c.write_text("void fd2_x(int a, int b)\n{\n}\nvoid fd2_xy(void)\n{\n    fd2_x(1, 2);\n}\n", encoding="latin-1", newline="\n")
                asmdecl.edit_tree(tree, variant, ["fd2_x"])
                self.assertIn(want_h, h.read_text(encoding="latin-1"), variant)
                self.assertIn(want_c or "void fd2_x(int a, int b)\n{", c.read_text(encoding="latin-1"), variant)
                self.assertIn("void fd2_xy(void)", c.read_text(encoding="latin-1"), variant)
                self.assertIn("    fd2_x(1, 2);", c.read_text(encoding="latin-1"), variant)

    def test_asmdecl_edits_a_function_with_a_portable_twin(self):
        # as src/ has it: a `modify` line in the header, one definition per branch of FD2_PORTABLE_C
        import asmdecl
        header = "void fd2_x(int a);\n#pragma aux fd2_x modify [eax ebx ecx edx];\n"
        source = ("#ifdef FD2_PORTABLE_C\nvoid fd2_x(int a)\n{\n    a = 1;\n}\n#else\n"
                  "void fd2_x(int a)\n{\n    fd2_x_asm(a);\n}\n#endif\n")
        with tempfile.TemporaryDirectory() as d:
            tree = Path(d)
            (tree / "include").mkdir()
            h, c = tree / "include" / "g.h", tree / "g.c"
            for variant, want_h in (("plain", "void fd2_x(int a);\n"), ("modify", header),
                                    ("aux_cdecl", "void fd2_x(int a);\n#pragma aux (cdecl) fd2_x;\n"),
                                    ("cdecl_kw", "void cdecl fd2_x(int a);\n"),
                                    ("extern_c", '#ifdef __cplusplus\nextern "C"\n#endif\nvoid fd2_x(int a);\n')):
                h.write_text(header, encoding="latin-1", newline="\n")
                c.write_text(source, encoding="latin-1", newline="\n")
                asmdecl.edit_tree(tree, variant, ["fd2_x"])
                self.assertEqual(h.read_text(encoding="latin-1"), want_h, variant)
                self.assertEqual(c.read_text(encoding="latin-1").count("void cdecl fd2_x(int a)\n{"),
                                 2 if variant == "cdecl_kw" else 0, variant)
            (tree / "h.c").write_text("void fd2_x(int a)\n{\n}\n", encoding="latin-1", newline="\n")
            with self.assertRaises(SystemExit):
                asmdecl.edit_tree(tree, "cdecl_kw", ["fd2_x"])

    def test_callers_found_in_the_original_by_raw_bytes(self):
        """asmdecl.callers against a search of the E8 rel32 encoding in the code object."""
        import asmdecl
        o = self.orig
        target = "fd2_rle_blit_sprite"
        ta = o.funcs[target][0]
        lo, hi = traces.code_range(o)
        sites = [a for a in range(lo, hi - 5) if o.img.img[a] == 0xE8
                 and a + 5 + struct.unpack_from("<i", o.img.img, a + 1)[0] == ta]
        owners = set()
        for a in sites:
            for n in o.game_functions():
                b, sz = o.extent(n)
                if b <= a < b + sz:
                    owners.add(n)
        self.assertEqual(set(asmdecl.callers(o, target)), owners)
        self.assertGreater(len(owners), 5)

    def test_table_row_of_the_original(self):
        """The original's row of survey.table against the detectors counted directly."""
        text = survey.table(self.orig, [])
        nums = [int(x) for x in text.splitlines()[1].split("|")[1].split()]
        probed = [self.orig.code(n) for n in self.orig.game_functions() if self.orig.code(n).probe() is not None]
        self.assertEqual(nums[0], sum(len(cid.loop_heads(x)[0]) for x in probed))
        self.assertEqual(nums[3], sum(cid.byte_compares(x)[1] for x in probed))

    def test_cpp_name_pattern(self):
        for n in ("__wcpp_1_ctor_array_", "W?foo$n()v", "__pure_error"):
            self.assertTrue(traces.CPP_NAME.search(n), n)
        for n in ("fd2_save_slot_selector_ui", "__Nan_Inf", "fd2_delete_item", "malloc"):
            self.assertFalse(traces.CPP_NAME.search(n), n)

    def test_init_tables_point_at_functions(self):
        """Every pointer of the two start-up tables is the entry of a function of the snapshot."""
        lab = {n: a for a, n in traces.labels().items()}
        entries = set(self.orig.entries)
        ends = sorted(lab.values())
        for t in ("data_crt_xi_init_table", "data_crt_yi_fini_table"):
            a = lab[t]
            end = next(x for x in ends if x > a)
            self.assertEqual((end - a) % 6, 0, t)
            self.assertGreater(end, a)
            for k in range(a, end, 6):
                ptr = struct.unpack_from("<I", self.orig.img.img, k + 2)[0]
                self.assertIn(ptr, entries, (t, hex(k)))

    def test_tags(self):
        self.assertEqual(cc.where("CAS"), (cc.OUT, build_fd2.SRC))
        self.assertEqual(cc.where("P0S"), (cc.OUT, build_fd2.SRC))
        self.assertEqual(cc.where("C03"), (cc.OPT, build_fd2.SRC))
        self.assertEqual(cc.tag("P", "0"), "P0S")
        self.assertEqual(cc.where("KAS"), (cc.OUT, build_fd2.SRC))
        self.assertEqual(cc.where("Q03"), (cc.OPT, build_fd2.SRC))
        for bad in ("XYZ", "CAF", "PAF"):
            with self.assertRaises(SystemExit):
                cc.where(bad)
        # K and Q: the two compilers with the small model's option after the file's own options
        small = cc.src_jobs(cc.BUILD_VERSION, build_fd2.SRC, "KQ")
        plain = cc.src_jobs(cc.BUILD_VERSION, build_fd2.SRC, "CP")
        self.assertEqual({(j[0], j[1]) for j in small}, {("KAS", "WCC386"), ("QAS", "WPP386")})
        self.assertEqual([j[4] for j in small], [j[4] + ["-ms"] for j in plain])
        self.assertNotIn("-ms", build_fd2.CC_CF["WCC386"].split() + build_fd2.CC_CF["WPP386"].split())
        self.assertEqual(cid.plain_name("W?fd2_x$n(ui)v"), "fd2_x")
        self.assertEqual(cid.plain_name("fd2_x"), "fd2_x")
        self.assertIsNone(cid.plain_name("W?g$n(i)v"))
        self.assertIsNone(cid.plain_name("crt_x"))


    # ---- functions without a stack probe

    def test_unprobed_functions_against_raw_bytes(self):
        """probed + unprobed are the game functions; unprobed by an independent reading of the
        first bytes (PUSH imm8/imm32 followed by a CALL whose target is __CHK)."""
        o = self.orig
        img = o.img.img
        raw = []
        for n in o.game_functions():
            a = o.funcs[n][0]
            k = 2 if img[a] == 0x6A else 5 if img[a] == 0x68 else None
            opens = k is not None and img[a + k] == 0xE8 \
                and a + k + 5 + struct.unpack_from("<i", img, a + k + 1)[0] == o.chk
            if not opens:
                raw.append(n)
        self.assertEqual(noprobe.unprobed(o), raw)
        self.assertEqual(sorted(noprobe.unprobed(o) + noprobe.probed(o)), sorted(o.game_functions()))

    def test_forms_and_direction(self):
        c = code("8bec 89e5 03c2 01d0 8b4508 ac f3aa 660fafc3 38e9 3aca e2fe 60")
        self.assertEqual([noprobe.direction(i) for i in c.insns()],
                         ["load", "store", "load", "store", None, None, None, None, "store", "load", None, None])
        self.assertEqual([noprobe.form(i) for i in c.insns()],
                         ["mov r32,r32", "mov r32,r32", "add r32,r32", "add r32,r32", "mov r32,m32",
                          "lodsb r8,m8", "rep stosb m8,r8", "imul r16,r16", "cmp r8,r8", "cmp r8,r8",
                          "loop imm", "pushal"])
        self.assertEqual(noprobe.directions(c), {"load": 3, "store": 3})

    def _flow(self, hexbytes):
        """noprobe.Flow over hand-assembled code at 0x1000; a CALL goes to 0x2000."""
        blob = bytes.fromhex(hexbytes.replace(" ", ""))
        img = bytearray(0x3000)
        img[0x1000:0x1000 + len(blob)] = blob
        image = types.SimpleNamespace(img=img, fix={}, obj_of=lambda a: {"base_addr": 0x1000, "virt_size": 0x1000})
        return noprobe.Flow(types.SimpleNamespace(img=image), 0x1000)

    def _live(self, hexbytes):
        got = self._flow(hexbytes).live_after_calls()
        self.assertEqual(len(got), 1)
        return {r for r, _part in next(iter(got.values()))}

    def test_registers_kept_across_a_call(self):
        call = "e8 fb0f0000"                       # at 0x1000 this would reach 0x2000; the target is not followed
        # mov ebx,1 ; call ; add eax,ebx ; ret            EBX is read after the call
        self.assertEqual(self._live("bb01000000 e8f60f0000 01d8 c3"), {"eax", "ebx"})
        # call ; mov ebx,1 ; add eax,ebx ; ret            written before it is read
        self.assertEqual(self._live(call + "bb01000000 01d8 c3"), {"eax"})
        # call ; mov bl,[esi] ; movzx eax,bl ; ret        the low byte is written first; ESI is read
        self.assertEqual(self._live(call + "8a1e 0fb6c3 c3"), {"esi"})
        # call ; mov bl,1 ; mov eax,ebx ; ret             the rest of EBX is still read
        self.assertEqual(self._live(call + "b301 89d8 c3"), {"ebx"})
        # call ; test eax,eax ; je +5 ; mov esi,1 ; mov eax,esi ; ret     live on one path
        self.assertEqual(self._live(call + "85c0 7405 be01000000 89f0 c3"), {"eax", "esi"})
        # call ; xor ebx,ebx ; mov eax,ebx ; pop ebx ; ret                XOR r,r does not read
        self.assertEqual(self._live(call + "31db 89d8 5b c3"), set())
        # the return value: EAX is live after the call when the caller reads or returns it
        self.assertEqual(self._live(call + "c3"), {"eax"})
        f = self._flow(call + "b301 89d8 c3")
        part, at = noprobe.first_read(f, 0x1000, "ebx")
        self.assertEqual((part, at.address), ("hi", 0x1007))

    def test_entry_facts_against_raw_bytes(self):
        o = self.orig
        x = noprobe.Xrefs(o)
        pn = set(noprobe.probed(o))
        img = o.img.img
        lo, hi = traces.code_range(o)
        extents = sorted(o.extent(n) for n in o.game_functions())
        for target in ("fd2_rle_blit_sprite", "fd2_clear_keyboard_buffer", "fd2_flood_fill_neighbor_step"):
            ta = o.funcs[target][0]
            sites = [a for a in range(lo, hi - 5) if img[a] == 0xE8
                     and a + 5 + struct.unpack_from("<i", img, a + 1)[0] == ta]
            f = noprobe.entry_facts(o, x, target, pn)
            mine = f["calls_probed"] + f["calls_unprobed"]
            self.assertTrue(set(mine) <= set(sites), target)
            # every raw site inside a game function is reported
            inside = [a for a in sites if any(b <= a < b + sz for b, sz in extents)]
            self.assertTrue(set(inside) <= set(mine), target)
            self.assertTrue(mine, target)
        f = noprobe.entry_facts(o, x, "fd2_chapter_16_init", pn)
        a = f["address"]
        self.assertEqual(img[a], 0x68)
        self.assertEqual(img[a + 5], 0xE9)
        t = a + 10 + struct.unpack_from("<i", img, a + 6)[0]
        self.assertEqual(f["push_jmp_chk"], t)
        self.assertEqual(img[t], 0xE8)
        self.assertEqual(t + 5 + struct.unpack_from("<i", img, t + 1)[0], o.chk)
        self.assertEqual(f["calls_probed"] + f["calls_unprobed"], [])
        self.assertTrue(f["data_refs"])
        for s in f["data_refs"]:
            self.assertEqual(struct.unpack_from("<I", img, s)[0], a)
        # the tail a jump enters two bytes in
        f = noprobe.entry_facts(o, x, "fd2_flood_fill_neighbor_step", pn)
        for s, _owner, tgt in f["jumps_in"]:
            self.assertEqual(img[s], 0x0F)                  # Jcc rel32
            self.assertEqual(s + 6 + struct.unpack_from("<i", img, s + 2)[0], tgt)

    def test_call_sites_of_the_liveness_report(self):
        """Every site call_liveness reports is an E8 call to that target inside the caller."""
        o = self.orig
        callers = noprobe.probed(o)[:60]
        live = noprobe.call_liveness(o, callers, why=("ebx",))
        n = 0
        for target, sites in live.items():
            for site, caller, regs, note in sites:
                a, sz = o.extent(caller)
                self.assertTrue(a <= site < a + sz)
                self.assertEqual(o.img.img[site], 0xE8)
                self.assertEqual(site + 5 + struct.unpack_from("<i", o.img.img, site + 1)[0], target)
                self.assertEqual(set(note), regs & {"ebx"})
                n += 1
        self.assertGreater(n, 100)

    def test_library_calls_of_the_liveness_report(self):
        """The calls to library functions, by the module the function belongs to: each CALL once, the
        stack probe's own CALL __CHK in none (what is read after it are the prologue's PUSHes of the
        caller's registers, not values the function keeps), and VMM_lock with DLLLOAD.C."""
        o = self.orig
        groups = noprobe.library_calls(o, noprobe.call_liveness(o, noprobe.probed(o)))
        self.assertEqual(sorted(groups), ["AIL", "CRT", "DLLLOAD.C"])
        target = lambda site: site + 5 + struct.unpack_from("<i", o.img.img, site + 1)[0]
        sites = {g: [s for s, _caller, _regs, _note in v] for g, v in groups.items()}
        every = sum(sites.values(), [])
        self.assertEqual(len(every), len(set(every)))
        self.assertNotIn(o.chk, {target(s) for s in every})
        self.assertEqual(sites["DLLLOAD.C"], [0x25A0E])                         # CALL 0x36316
        self.assertEqual(target(0x25A0E), o.funcs["VMM_lock"][0])
        self.assertIn(0x1F515, sites["CRT"])        # CALL delay in the loop laid out away from its entry
        self.assertEqual({target(s) for s in sites["CRT"]} & {o.funcs[n][0] for n in o.funcs if n.startswith("AIL_")}, set())

    def test_no_probe_record(self):
        rows = noprobe.read_record()
        self.assertEqual(noprobe.rollcall(self.orig, rows), [])
        self.assertIn("missing " + rows[0][0], noprobe.rollcall(self.orig, rows[1:]))
        self.assertIn("duplicate " + rows[0][0], noprobe.rollcall(self.orig, rows + rows[:1]))
        self.assertTrue(any(b.startswith("not an unprobed") for b in
                            noprobe.rollcall(self.orig, rows + [("fd2_composite_battle_frame", "asm", "x")])))
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "r.tsv"
            bad.write_text("func\tverdict\tbasis\nfd2_x\tmaybe\tb\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                noprobe.read_record(bad)
            bad.write_text("func\tverdict\tbasis\nfd2_x\tasm\t\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                noprobe.read_record(bad)

    def test_asmdecl_each_edits_one_declaration(self):
        import asmdecl
        with tempfile.TemporaryDirectory() as d:
            inc = Path(d)
            h = inc / "g.h"
            base = "void fd2_x(int a);\n#pragma aux fd2_x modify [eax ecx edx esi];\nvoid fd2_xy(void);\n#pragma aux fd2_xy modify [eax];\n"
            for variant, want in (("plain", "void fd2_x(int a);\nvoid fd2_xy(void);\n#pragma aux fd2_xy modify [eax];\n"),
                                  ("modify", "void fd2_x(int a);\n#pragma aux fd2_x modify [eax ebx ecx edx esi];\nvoid fd2_xy(void);\n#pragma aux fd2_xy modify [eax];\n")):
                h.write_text(base, encoding="latin-1", newline="\n")
                self.assertEqual(asmdecl.edit_one(inc, variant, "fd2_x"), ["eax", "ecx", "edx", "esi"])
                self.assertEqual(h.read_text(encoding="latin-1"), want)
            h.write_text(base, encoding="latin-1", newline="\n")
            with self.assertRaises(SystemExit):
                asmdecl.edit_one(inc, "aux_cdecl", "fd2_x")          # cannot keep ESI
            h.write_text("int fd2_y(void);\nvoid fd2_yz(void);\n", encoding="latin-1", newline="\n")
            self.assertIsNone(asmdecl.edit_one(inc, "aux_cdecl", "fd2_y"))
            self.assertEqual(h.read_text(encoding="latin-1"), "int fd2_y(void);\n#pragma aux (cdecl) fd2_y;\nvoid fd2_yz(void);\n")
        rows = asmdecl.read_decl_record()
        self.assertEqual(asmdecl.decl_rollcall(self.orig, rows), [])
        self.assertIn("missing " + rows[0]["func"], asmdecl.decl_rollcall(self.orig, rows[1:]))
        self.assertTrue(any("not a hand-assembly" in b for b in
                            asmdecl.decl_rollcall(self.orig, rows + [dict(rows[0], func="fd2_delay_400ms")])))
        with tempfile.TemporaryDirectory() as d:        # headers without the lines: every row is reported
            inc = Path(d)
            for hfile in (build_fd2.SRC / "include").glob("*.h"):
                text = hfile.read_bytes().decode("latin-1")
                (inc / hfile.name).write_bytes(re.sub(r"#pragma aux \w+ modify \[[a-z ]*\];", "", text).encode("latin-1"))
            self.assertEqual(len([b for b in asmdecl.decl_rollcall(self.orig, rows, inc) if "does not say" in b]), len(rows))
        targets = asmdecl.default_targets(self.orig)
        verdict = {r[0]: r[1] for r in noprobe.read_record()}
        self.assertTrue(targets)
        for t in targets:
            self.assertEqual(verdict[t], "asm")
            self.assertTrue(set(asmdecl.callers(self.orig, t)) & set(noprobe.probed(self.orig)))


    def test_lidata_iterated_data_expands_nested_blocks(self):
        # repeat 3 of one block "ab"; then repeat 2 of two blocks: 2 x "c", 1 x "de"
        flat = (3).to_bytes(4, "little") + b"\0\0" + b"\x02ab"
        inner = (2).to_bytes(4, "little") + b"\0\0" + b"\x01c" + (1).to_bytes(4, "little") + b"\0\0" + b"\x02de"
        nested = (2).to_bytes(4, "little") + (2).to_bytes(2, "little") + inner
        d = flat + nested
        a, j = omf._iterated(d, 0, 4)
        b, k = omf._iterated(d, j, 4)
        self.assertEqual((a, j), (b"ababab", len(flat)))
        self.assertEqual((b, k), (b"ccdeccde", len(d)))
        # the 16-bit record form has a 2-byte repeat count
        self.assertEqual(omf._iterated((4).to_bytes(2, "little") + b"\0\0" + b"\x01\0", 0, 2), (b"\0" * 4, 6))

    def test_memmodel_string_instructions_and_es_loads(self):
        # mov eax,ds; mov es,eax; rep movsd; movsd; movsw; movsb; movsx eax,al; push es; pop es;
        # repne scasb; repe cmpsb; stosd; ret
        raw = bytes.fromhex("8cd8 8ec0 f3a5 a5 66a5 a4 0fbec0 06 07 f2ae f3a6 ab c3")
        c = cid.Code(raw, 0, [])
        self.assertTrue(c.decoded_all())
        self.assertEqual(memmodel.string_forms(c),
                         ["rep movsd", "movsd", "movsw", "movsb", "repne scasb", "repe cmpsb", "stosd"])
        self.assertEqual(memmodel.es_loads(c), ["mov es, eax", "pop es"])
        self.assertEqual(memmodel.es_loads(cid.Code(bytes.fromhex("8ed8 1e 1f c3"), 0, [])), [])   # DS, not ES

    def test_memmodel_table_start_is_the_run_of_code_fixups_at_the_end(self):
        o = omf.Obj("x")
        o.segs.append(omf.Seg("_TEXT", "CODE", 32, bytearray(32), bytearray(32)))
        fx = lambda off, **kw: omf.Fixup(1, off, kw.get("w", 4), kw.get("rel", False), kw.get("kind", "seg"),
                                         kw.get("target", "_TEXT"), 0)
        o.fixups = [fx(4), fx(20), fx(24), fx(28)]
        self.assertEqual(memmodel.table_start(o, 1, 32), 20)     # 4 is not part of the run
        self.assertEqual(memmodel.table_start(o, 1, 16), 16)     # no table at this end
        o.fixups = [fx(24, rel=True), fx(28, target="_DATA")]    # a call, a data address
        self.assertEqual(memmodel.table_start(o, 1, 32), 32)
        o.fixups = [fx(24, kind="ext", target="f"), fx(28)]
        self.assertEqual(memmodel.table_start(o, 1, 32), 28)

    def test_lidata_record_fills_its_segment(self):
        """parse(): an LIDATA record writes its expansion at its offset and marks it filled."""
        def rec(t, body):
            return bytes([t]) + (len(body) + 1).to_bytes(2, "little") + body + b"\0"
        lnames = b"".join(bytes([len(n)]) + n for n in (b"", b"_DATA", b"DATA"))
        segdef = bytes([0xA9]) + (8).to_bytes(4, "little") + bytes([2, 3, 1])
        lidata = bytes([1]) + (2).to_bytes(4, "little") + (3).to_bytes(4, "little") + b"\0\0" + b"\x02ab"
        blob = rec(0x80, b"\x01x") + rec(0x96, lnames) + rec(0x99, segdef) + rec(0xA3, lidata) + rec(0x8A, b"\0")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "t.obj"
            path.write_bytes(blob)
            o = omf.parse(path)
        seg = o.segs[1]
        self.assertEqual((seg.name, seg.length), ("_DATA", 8))
        self.assertEqual(bytes(seg.data), b"\0\0ababab")
        self.assertEqual(bytes(seg.filled), b"\0\0" + b"\x01" * 6)

    def test_easy_omf_module_is_refused(self):
        """parse(): the COMENT 0xAA "80386" of Easy OMF-386 raises OmfError; the compilers' own
        0xAA comment ("OS220") does not."""
        def rec(t, body):
            return bytes([t]) + (len(body) + 1).to_bytes(2, "little") + body + b"\0"
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "t.obj"
            for text, easy in ((b"80386", True), (b"OS220", False)):
                path.write_bytes(rec(0x80, b"\x01x") + rec(0x88, b"\x80\xaa" + text) + rec(0x8A, b"\0"))
                if easy:
                    self.assertRaisesRegex(omf.OmfError, "Easy OMF-386", omf.parse, path)
                else:
                    omf.parse(path)

    def test_fixup_width_of_the_sound_library_s_calls_and_jumps(self):
        """The self-relative fixups of libs/ailv3/ailv3.lib are the distances of CALL, JMP and Jcc:
        the field ends where the instruction ends, as capstone decodes it."""
        seen = 0
        for o in omf.objects(build_fd2.LIBS / "ailv3" / "ailv3.lib"):
            for f in o.fixups:
                if not f.self_relative:
                    continue
                d = o.segs[f.seg].data
                at = f.off - (1 if d[f.off - 1] in (0xE8, 0xE9) else 2)     # E8, E9 or 0F 8x
                insn = next(omf.MD.disasm(bytes(d[at:at + 16]), at))
                self.assertIn(insn.mnemonic[0], "cj", (o.path, f, insn))
                self.assertEqual(insn.address + insn.size, f.off + f.width, (o.path, f, insn))
                seen += 1
        self.assertGreater(seen, 0)

    def test_memmodel_function_name_of_both_compilers(self):
        self.assertEqual(memmodel.function_name("m_copy_s12"), "m_copy_s12")
        self.assertEqual(memmodel.function_name("W?m_copy_s12$n(pn$s12$$pn$s12$$)v"), "m_copy_s12")
        self.assertIsNone(memmodel.function_name("g_const"))
        self.assertIsNone(memmodel.function_name("W?g_const$n[]xi"))

    def test_memmodel_original_game_functions_never_load_es(self):
        o = cid.Original()
        rows, others = memmodel.scan_original(o)
        asm = memmodel.hand_assembly()
        self.assertEqual([r[0] for r in rows], [n for n in o.game_functions() if n not in asm])
        self.assertTrue(asm and asm <= set(o.game_functions()))
        self.assertEqual([r[0] for r in rows if r[2]], [])
        self.assertEqual([r[0] for r in rows if r[3]], [])
        with_string = [r for r in rows if r[1]]
        self.assertTrue(len(with_string) > 20)
        for n, forms, _, _ in with_string:          # raw bytes: every such function holds A4 or A5
            raw = o.code(n).code
            self.assertTrue(b"\xa5" in raw or b"\xa4" in raw, n)
            self.assertTrue(set(forms) <= {"rep movsd", "movsd", "movsw", "movsb"}, (n, forms))
        # raw search, independent of the decoder: no MOV ES,r (8E C0..C7) preceded by MOV r,DS
        for n in (r[0] for r in rows):
            self.assertIsNone(re.search(rb"\x8c[\xd8-\xdf]\x8e[\xc0-\xc7]", o.code(n).code), n)
        # the small-model library routines do load it
        for n in ("strlen", "memcpy"):
            self.assertIn(n, others)
        self.assertFalse(set(others) & set(r[0] for r in rows))


def lead_obj(code_hex: str, lead: int, refs, data_refs=()) -> omf.Obj:
    """An object whose _TEXT is `lead` zero bytes and then one function f with this code; refs:
    (offset in the function, target offset in _TEXT, self-relative) fixups in f, the target
    stored at the location the way the compilers write it; data_refs: target offsets that 4-byte
    fields of a _DATA segment point to."""
    body = bytearray(lead) + bytearray.fromhex(code_hex.replace(" ", ""))
    o = omf.Obj("made")
    o.segs.append(omf.Seg("_TEXT", "CODE", len(body), body, bytearray(b"\1" * len(body))))
    o.publics.append((1, lead, "f"))
    for off, target, rel in refs:
        body[lead + off:lead + off + 4] = target.to_bytes(4, "little")
        o.fixups.append(omf.Fixup(1, lead + off, 4, rel, "seg", "_TEXT", 0))
    if data_refs:
        d = bytearray(4 * len(data_refs))
        o.segs.append(omf.Seg("_DATA", "DATA", len(d), d, bytearray(b"\1" * len(d))))
        for k, target in enumerate(data_refs):
            d[4 * k:4 * k + 4] = target.to_bytes(4, "little")
            o.fixups.append(omf.Fixup(2, 4 * k, 4, False, "seg", "_TEXT", 0))
    return o


class JumpsAndUnits(unittest.TestCase):
    """signedness.py and units.py: the pure parts on hand-written sequences, and the original itself."""

    def test_signedness_places(self):
        o = ["cmp eax, 4", "jbe", "mov eax, 1", "cmp ebx, ecx", "jl", "ret"]
        self.assertEqual(signedness.places(o, list(o)), [])
        b = ["cmp eax, 4", "jle", "mov eax, 1", "cmp ebx, ecx", "jb", "ret"]
        self.assertEqual(signedness.places(o, b), [("jbe", "jle", "cmp eax, 4"), ("jl", "jb", "cmp ebx, ecx")])
        # another relation, or a jump against something that is no jump, is not a signedness difference
        self.assertEqual(signedness.places(["cmp eax, 4", "jbe", "ret"], ["cmp eax, 4", "jge", "ret"]), [])
        self.assertEqual(signedness.places(["cmp eax, 4", "ja", "ret"], ["cmp eax, 4", "nop", "ret"]), [])
        # an inserted instruction elsewhere does not hide the place
        self.assertEqual(signedness.places(["push ebx", "cmp eax, 4", "jae", "ret"], ["cmp eax, 4", "jge", "ret"]),
                         [("jae", "jge", "cmp eax, 4")])

    def test_fndiff_stretches_and_report(self):
        o = ["push ebx", "cmp eax, 4", "jbe", "mov eax, 1", "ret"]
        self.assertEqual(fndiff.differing(fndiff.stretches(o, list(o))), 0)
        b = ["push ebx", "cmp eax, 4", "jle", "xor eax, eax", "inc eax", "ret"]
        ops = fndiff.stretches(o, b)
        self.assertEqual([t for t in ops if t[0] != "equal"], [("replace", 2, 4, 2, 5)])
        self.assertEqual(fndiff.differing(ops), 3)
        # an instruction only one side has counts once
        self.assertEqual(fndiff.differing(fndiff.stretches(o, o[1:])), 1)
        self.assertEqual(fndiff.differing(fndiff.stretches(o[:-1], o)), 1)

    def test_fndiff_on_the_original(self):
        """A function of the original against itself has no differing stretch and --all lists every
        instruction once; against another function, every instruction of both sides that is not in
        an equal stretch is printed, the original's at its address, the other side's at its offset."""
        orig = cid.Original()
        a = orig.code("fd2_check_battle_end_condition")
        b = orig.code("fd2_play_palette_fade_to_black")
        same = fndiff.report("x", a, a)
        self.assertEqual(same, ["x\toriginal %d insns\tbuild %d insns\tdiffering 0" % (len(a.norm()), len(a.norm()))])
        whole = fndiff.report("x", a, a, True)
        self.assertEqual(len(whole), len(a.norm()) + 1)
        only = fndiff.original_listing("x", a)
        self.assertEqual(only[0], "x")
        self.assertEqual(["  = " + line[4:] for line in only[1:]], whole[:-1])
        self.assertEqual(whole[0], "  = %05x %s" % (a.insns()[0].address, (a.insns()[0].mnemonic + " " + a.insns()[0].op_str).strip()))
        diff = fndiff.report("x", a, b)
        ops = fndiff.stretches(a.norm(), b.norm())
        want_o = sum(i2 - i1 for t, i1, i2, j1, j2 in ops if t != "equal")
        want_b = sum(j2 - j1 for t, i1, i2, j1, j2 in ops if t != "equal")
        self.assertGreater(want_o, 0)
        self.assertEqual(sum(1 for line in diff if line.startswith("  O ")), want_o)
        self.assertEqual(sum(1 for line in diff if line.startswith("  B ")), want_b)
        self.assertTrue(diff[-1].endswith("differing %d" % fndiff.differing(ops)))
        first_o = next(line for line in diff if line.startswith("  O "))
        self.assertTrue(orig.holds("fd2_check_battle_end_condition", int(first_o.split()[1], 16)))
        first_b = next(line for line in diff if line.startswith("  B "))
        self.assertLess(int(first_b.split()[1], 16), len(b.code))

    def test_clusters(self):
        found = {"a": [(0x100, 0x300)], "b": [(0x250, 0x120), (0x400, 0x400)], "c": [(0x500, 0x520)]}
        self.assertEqual(units.clusters(found), [[0x100, 0x300, 2], [0x400, 0x400, 1], [0x500, 0x520, 1]])
        self.assertEqual(units.clusters({}), [])

    def test_ties_of_the_original(self):
        """Read from the original again, by hand: a function the judge's shared-epilogue record names leaves
        its body by the JMP recorded there; every tie starts inside its function and ends outside it; no
        stretch reaches into the separately compiled DLLLOAD.C module."""
        orig = cid.Original()
        found = units.ties(orig)
        self.assertIn((0x1D518, 0x1A80A), found["fd2_stop_and_free_spell_sfx_bank"])
        self.assertIn((0x219A8, 0x10B43), found["fd2_play_rising_pre_cast_effect"])
        for name, v in found.items():
            a, sz = orig.extent(name)
            for at, t in v:
                self.assertTrue(orig.holds(name, at) or at == t == a + sz, name)
                self.assertFalse(a <= t < a + sz, name)
                self.assertFalse(orig.holds(name, t), name)
        # the JMP from a function's entry to its own loop, laid out behind another function,
        # is not a tie (E9 at 0x205D5 and at 0x1F88F, read in test_original_stretches_...)
        for name in ("fd2_check_battle_end_condition", "fd2_play_palette_fade_to_black"):
            self.assertNotIn(name, found)
        # a JMP to the entry of a function that opens with the stack probe is a call in tail position
        # (read by hand: E9 at these addresses, 68 .. E8 at the target), which any object file can make
        jumps = {at for v in found.values() for at, t in v if at != t}
        for at in (0x22AEF, 0x33AA9, 0x34CAE, 0x354D8, 0x35D03):
            self.assertNotIn(at, jumps)
        cl = units.clusters(found)
        dll = orig.funcs["DLL_read"][0]
        big = max(cl, key=lambda c: c[2])
        self.assertLess(big[0], 0x10100)
        self.assertLess(big[1], 0x33AA9)
        self.assertTrue(all(e < dll or s > dll for s, e, _ in cl))


class LeadingData(unittest.TestCase):
    """omf.leading_data / omf.functions on bytes in front of a code segment's first symbol:
    made objects for each way of referring to them (the compilers' own object is read in
    Dosbox.test_dllload_module_is_the_original_s)."""

    MOV_ABS = "a1 00000000 c3"                  # mov eax, [moffs32] ; ret
    MOV_MODRM = "8b 1d 00000000 c3"             # mov ebx, [disp32] ; ret
    STORE = "55 89 2d 00000000 5d c3"           # push ebp ; mov [disp32], ebp ; pop ebp ; ret
    LEA = "8d 05 00000000 c3"                   # lea eax, [disp32] ; ret
    MOV_IMM = "b8 00000000 c3"                  # mov eax, imm32 ; ret
    PUSH_IMM = "68 00000000 58 c3"              # push imm32 ; pop eax ; ret
    CALL = "e8 00000000 c3"                     # call rel32 ; ret

    def test_accessed_in_place_is_data(self):
        for code_hex, off in ((self.MOV_ABS, 1), (self.MOV_MODRM, 2), (self.STORE, 3)):
            o = lead_obj(code_hex, 8, [(off, 0, False)])
            self.assertEqual(omf.leading_data(o), 8, code_hex)
            self.assertEqual(omf.functions(o), {"f": (8, o.segs[1].length)})
        # two values, both read; a fixup to the function itself is not a reference to the data
        o = lead_obj("a1 00000000 8b 1d 00000000 b8 00000000 c3", 8,
                     [(1, 0, False), (7, 4, False), (12, 8, False)])
        self.assertEqual(omf.leading_data(o), 8)

    def test_no_leading_bytes(self):
        o = lead_obj(self.MOV_IMM, 0, [(1, 0, False)])      # the address of f itself
        self.assertEqual(omf.leading_data(o), 0)
        self.assertEqual(omf.functions(o), {"f": (0, 6)})

    def test_address_taken_or_unreferenced_refused(self):
        cases = {
            "lea": lead_obj(self.LEA, 8, [(2, 0, False)]),
            "immediate": lead_obj(self.MOV_IMM, 8, [(1, 0, False)]),
            "push immediate": lead_obj(self.PUSH_IMM, 8, [(1, 0, False)]),
            "one read, one immediate": lead_obj("a1 00000000 b8 00000000 c3", 8,
                                                [(1, 0, False), (6, 4, False)]),
            "pointer in data": lead_obj(self.MOV_ABS, 8, [(1, 0, False)], data_refs=[4]),
            "self-relative": lead_obj(self.CALL, 8, [(1, 0, True)]),
            "nothing refers to them": lead_obj("c3", 8, []),
            "offset 0 not referred to": lead_obj(self.MOV_ABS, 8, [(1, 4, False)]),
            "fixup not at the displacement": lead_obj("90 a1 00000000 c3", 8, [(1, 0, False)]),
            "jump into them": lead_obj("a1 00000000 eb f5", 8, [(1, 0, False)]),     # jmp -> 4
            "call into them": lead_obj("a1 00000000 e8 eeffffff c3", 8, [(1, 0, False)]),  # -> 0
        }
        for why, o in cases.items():
            with self.assertRaisesRegex(omf.OmfError, "does not start with a public symbol", msg=why):
                omf.leading_data(o)
            with self.assertRaises(omf.OmfError, msg=why):
                omf.functions(o)
        # a pointer inside the leading bytes themselves, and a 16-bit fixup
        o = lead_obj(self.MOV_ABS, 8, [(1, 0, False)])
        o.fixups.append(omf.Fixup(1, 4, 4, False, "seg", "_TEXT", 0))
        with self.assertRaisesRegex(omf.OmfError, "holds the address"):
            omf.leading_data(o)
        o = lead_obj(self.MOV_ABS, 8, [(1, 0, False)])
        o.fixups[0].width = 2
        with self.assertRaisesRegex(omf.OmfError, "not a 32-bit offset"):
            omf.leading_data(o)
        o = lead_obj(self.MOV_ABS, 8, [(1, 0, False)])
        o.groups.append("FLAT")
        o.fixups.append(omf.Fixup(1, 9, 4, False, "grp", "FLAT", 0))
        with self.assertRaisesRegex(omf.OmfError, "group FLAT"):
            omf.leading_data(o)

    def test_no_symbol_at_all_refused(self):
        o = lead_obj("c3", 0, [])
        o.publics.clear()
        with self.assertRaisesRegex(omf.OmfError, "no public symbol"):
            omf.functions(o)


def made_obj(code_hex: str, publics, fixups=()) -> omf.Obj:
    """An object whose _TEXT is this code. publics: [(name, offset)]; fixups: [(offset, kind,
    target)], the offset a segment fixup refers to being the value stored at its location."""
    body = bytearray.fromhex(code_hex.replace(" ", ""))
    o = omf.Obj("made")
    o.segs.append(omf.Seg("_TEXT", "CODE", len(body), body, bytearray(b"\1" * len(body))))
    for name, off in publics:
        o.publics.append((1, off, name))
    for off, kind, target in fixups:
        o.fixups.append(omf.Fixup(1, off, 4, kind == "ext", kind, target, 0))
    return o


class Stretches(unittest.TestCase):
    """omf.pieces on made objects: whose code each stretch of a code segment is (the compilers'
    own objects are read in Dosbox.test_function_laid_out_in_two_stretches)."""

    def test_loop_in_front_of_the_entry_behind_another_function(self):
        # f1 @0: xor eax,eax; ret
        #    @3: L: inc edx; T: cmp edx,5; jge X; jmp L; X: ret          (f2's loop)
        # w  @c: push 4; call __CHK                                      (runs on into f2)
        # f2 @13: xor edx,edx; jmp T
        o = made_obj("31c0 c3" "42 83fa05 7d02 ebf8 c3" "6a04 e800000000" "31d2 ebed",
                     [("f1", 0), ("w", 0xC), ("f2", 0x13)], [(0xF, "ext", "__CHK")])
        self.assertEqual(omf.functions(o), {"f1": (0, 0xC), "w": (0xC, 0x13), "f2": (0x13, 0x17)})
        self.assertEqual(omf.pieces(o), {"f1": [(0, 3)], "w": [(0xC, 0x13)], "f2": [(0x13, 0x17), (3, 0xC)]})
        self.assertEqual(omf.displaced(o), [("f2", (3, 0xC))])
        f1, w, f2 = (cid.object_code(o, omf.pieces(o)[n]) for n in ("f1", "w", "f2"))
        self.assertEqual(f1.norm(), ["xor eax, eax", "ret"])
        self.assertEqual(w.norm(), ["push 4", "call"])
        self.assertEqual(w.probe(), 4)
        self.assertEqual(f2.norm(), ["xor edx, edx", "jmp", "inc edx", "cmp edx, 5", "jge", "jmp", "ret"])
        self.assertEqual(cid.loops(f2), (1, 0))
        self.assertEqual(f2.base, 0x13)

    def test_shared_tail_padding_and_calls_stay(self):
        # f1 @0: push ebx; jmp T        f2 @3: push ebx; xor eax,eax; inc eax; T: pop ebx; ret
        o = made_obj("53 eb04" "53 31c0 40 5b c3", [("f1", 0), ("f2", 3)])
        self.assertEqual(omf.pieces(o), {"f1": [(0, 3)], "f2": [(3, 9)]})
        self.assertEqual(omf.displaced(o), [])
        # bytes no flow reaches (padding behind a RET) stay with the symbol in front of them
        o = made_obj("c3 8bc0" "c3", [("f1", 0), ("f2", 3)])
        self.assertEqual(omf.pieces(o), {"f1": [(0, 3)], "f2": [(3, 4)]})
        # a CALL is not followed: f1 calls a place behind f2's RET that f2 does not reach
        o = made_obj("e802000000 c3" "c3 90 c3", [("f1", 0), ("f2", 6)])
        self.assertEqual(omf.pieces(o), {"f1": [(0, 6)], "f2": [(6, 9)]})
        # a symbol at the end of the segment has no bytes
        o = made_obj("c3", [("f1", 0), ("end", 1)])
        self.assertEqual(omf.pieces(o), {"f1": [(0, 1)], "end": [(1, 1)]})
        self.assertEqual(omf.pieces(made_obj("", [("only", 0)])), {"only": [(0, 0)]})
        # a jump whose operand a fixup fills goes to another module
        o = made_obj("e9fcffffff" "c3 90 c3", [("f1", 0), ("f2", 5)], [(1, "ext", "far_away")])
        self.assertEqual(omf.pieces(o), {"f1": [(0, 5)], "f2": [(5, 8)]})

    def test_jump_table_is_nobodys_code_and_is_followed(self):
        # f1 @0: ret      @1: inc eax; ret (a case of f2's switch)
        # @3: nop, which aligns the table: nobody's code either
        # @4: dd 0x13, dd 1 (the table)      f2 @c: jmp [eax*4 + table]      @13: xor eax,eax; ret
        o = made_obj("c3" "40c3" "90" "13000000 01000000" "ff2485 04000000" "31c0 c3",
                     [("f1", 0), ("f2", 0xC)],
                     [(4, "seg", "_TEXT"), (8, "seg", "_TEXT"), (0xF, "seg", "_TEXT")])
        self.assertEqual(omf.pieces(o), {"f1": [(0, 1)], "f2": [(0xC, 0x16), (1, 3)]})
        # four unreached bytes or more in front of a table are more than its alignment needs: they stay
        o = made_obj("c3" "31c040 c3" "90 9090" "14000000" "ff2485 08000000" "c3",
                     [("f1", 0), ("f2", 0xC)], [(8, "seg", "_TEXT"), (0xF, "seg", "_TEXT")])
        self.assertEqual(omf.pieces(o), {"f1": [(0, 8)], "f2": [(0xC, 0x14)]})
        # without the fixups there is no table: the bytes stay where the symbols put them
        o = made_obj("c3" "40c3" "90" "13000000 01000000" "ff2485 04000000" "31c0 c3",
                     [("f1", 0), ("f2", 0xC)])
        self.assertEqual(omf.pieces(o), {"f1": [(0, 0xC)], "f2": [(0xC, 0x16)]})

    def test_refused(self):
        # @1 is reached from f2 and from f3 and not from f1
        o = made_obj("c3 90 c3" "ebfc" "ebfa", [("f1", 0), ("f2", 3), ("f3", 5)])
        with self.assertRaisesRegex(omf.OmfError, "is also code of the function"):
            omf.pieces(o)
        # f2 jumps into the middle of an instruction f1 runs through
        o = made_obj("b8c3000000 c3" "ebf9", [("f1", 0), ("f2", 6)])     # jmp -> 1
        with self.assertRaisesRegex(omf.OmfError, "is also code of the function"):
            omf.pieces(o)
        # f1 leaves through JMP EAX, so what it reaches is not known, and f2 jumps into its range
        o = made_obj("ffe0 90 c3" "ebfb", [("f1", 0), ("f2", 4)])        # jmp -> 2
        with self.assertRaisesRegex(omf.OmfError, "has no jump table"):
            omf.pieces(o)
        self.assertEqual(omf.pieces(made_obj("ffe0 90 c3" "c3", [("f1", 0), ("f2", 4)])),
                         {"f1": [(0, 4)], "f2": [(4, 5)]})               # nobody else reaches it: stays
        # the table of f2's switch lies over an instruction f1 runs through (mov eax, offset f1)
        o = made_obj("b8 00000000 c3" "9090" "ff2485 01000000",
                     [("f1", 0), ("f2", 8)], [(1, "seg", "_TEXT"), (0xB, "seg", "_TEXT")])
        with self.assertRaisesRegex(omf.OmfError, "jump table .* overlaps code"):
            omf.pieces(o)


class LinkOrder(unittest.TestCase):
    """Reads the production build (tools/fd2_build/build_fd2.py): its objects and wlink map."""

    def setUp(self):
        if not (fpmodel.BUILD / "out" / "fd2.map").is_file():
            self.skipTest("no build: run tools/fd2_build/build_fd2.py")

    def test_the_build_s_library_modules_in_the_order_of_its_map(self):
        """wlink takes the undefined symbols in the order the objects name them; a module it
        pulls in adds its own at the end. The rule gives every library module of the map."""
        self.assertEqual([m.module for m in fpmodel.library_order(fpmodel.BUILD)],
                         fpmodel.map_modules(fpmodel.BUILD))

    def test_the_original_s_emulator_was_asked_for_before_dllload_c(self):
        """In the original the emulator's module follows the startup code, which only main's
        object asks for, and precedes the modules DLLLOAD.C asks for (in the order its object
        names them): an object in front of DLLLOAD.C named it, not a sound or CRT library."""
        asked = [m.module for m in fpmodel.library_order(fpmodel.BUILD) if m.by == "dllload"]
        self.assertIn("memcpy", asked)
        original = fpmodel.original_modules()
        at = original.index("386inite")
        self.assertEqual(original[at - 1], "cstart")
        self.assertEqual(original[at + 1:at + 1 + len(asked)], asked)


class Dosbox(unittest.TestCase):
    """Compiles inside DOSBox-X."""

    @classmethod
    def setUpClass(cls):
        cls.orig = cid.Original()
        cls.loops_out = micro.build("loops", cc.BUILD_VERSION)
        cls.src_names = re.findall(r"\b(fd2_m_\w+)\(", (micro.MICRO / "loops.c").read_text())

    def _fns(self, compiler, k=0, name="loops", out=None):
        obj, text = cc.result(out or self.loops_out, micro.tag(compiler, cc.BUILD_VERSION, k), name)
        self.assertIsNotNone(obj, text[-300:])
        return obj, cid.object_functions(obj)

    def test_object_functions_are_the_source_s(self):
        for c in "CP":
            obj, fs = self._fns(c)
            self.assertEqual(list(fs), self.src_names)          # same names, in source order
            o = omf.parse(obj)
            seg = o.segs[o.seg_index("_TEXT")]
            self.assertEqual(sum(len(x.code) for x in fs.values()), seg.length)
            for x in fs.values():
                self.assertTrue(x.decoded_all())
                # a loop may be laid out last, and a function may leave through another
                # function's epilogue (the compilers share tails inside a module)
                self.assertIn(x.insns()[-1].mnemonic, ("ret", "jmp"))
                self.assertIsNotNone(x.probe())

    def test_step_before_test_loops_per_compiler(self):
        _, c = self._fns("C")
        _, p = self._fns("P")
        self.assertEqual(sum(cid.loops(x)[0] for x in c.values()), 0)
        self.assertEqual(cid.loops(p["fd2_m_for_continue"])[0], 1)
        self.assertEqual(cid.loops(p["fd2_m_for_lt_const"])[0], 0)
        _, pd = self._fns("P", micro.MATRIX.index(["-od"]))
        self.assertEqual(cid.loops(pd["fd2_m_for_lt_const"])[0], 1)
        # without the stack probe option the probe is gone
        _, cs = self._fns("C", micro.MATRIX.index(["-s"]))
        self.assertIsNone(cs["fd2_m_for_lt_const"].probe())

    def test_compare_phrasings(self):
        out = micro.build("compare", cc.BUILD_VERSION)
        _, c = self._fns("C", name="compare", out=out)
        _, p = self._fns("P", name="compare", out=out)
        self.assertEqual(cid.byte_compares(c["fd2_m_eq_lit_ptr"]), (1, 0, 0))
        self.assertEqual(cid.byte_compares(p["fd2_m_eq_lit_ptr"]), (0, 1, 0))
        self.assertEqual(cid.byte_compares(c["fd2_m_eq_cast_int_lhs"]), (0, 1, 0))
        self.assertEqual(cid.byte_compares(p["fd2_m_zero_ne"]), (0, 0, 1))
        self.assertEqual(signatures.fire(p["fd2_m_zero_truth"])["byte_mem_cmp_zero_narrow"], [3])
        self.assertTrue(signatures.fire(p["fd2_m_mask_enum"])["byte_mem_test_mask_wide"])
        self.assertTrue(signatures.fire(p["fd2_m_mask_lit"])["byte_mem_test_mask_narrow"])

    def test_string_literals_merged_or_not(self):
        out = micro.build("strings", cc.BUILD_VERSION)
        counts = {}
        for c in "CP":
            obj, _ = cc.result(out, micro.tag(c, cc.BUILD_VERSION, 0), "strings")
            counts[c] = datalay.literals(omf.parse(obj)).count("DUP.TXT")
        uses = (micro.MICRO / "strings.c").read_text().count('"DUP.TXT"')
        self.assertEqual(counts, {"C": 1, "P": uses})

    def test_math_functions_by_name_or_as_intrinsics(self):
        """With <math.h> as it comes WCC386 calls the IF@D* helpers for sqrt, sin and cos, and
        the library functions only when __NO_MATH_OPS is defined; WPP386 calls the library
        functions either way."""
        named = {"sqrt", "sin", "cos"}
        called = {}
        for name in ("mathi", "mathn"):
            out = micro.build(name, cc.BUILD_VERSION)
            for c in "CP":
                obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, 0), name)
                self.assertIsNotNone(obj, text[-300:])
                called[c, name] = {e for e in omf.parse(obj).externs[1:] if e in named or e.startswith("IF@")}
        self.assertEqual(called["C", "mathi"], {"IF@DSQRT", "IF@DSIN", "IF@DCOS"})
        self.assertEqual(called["C", "mathn"], named)
        self.assertEqual(called["P", "mathi"], named)
        self.assertEqual(called["P", "mathn"], named)

    def test_floating_point_options(self):
        """Among the options only -fpi, which is also what no option gives, makes an object with
        floating-point code name the emulator's initialisation; WPP386 names it for a
        floating-point variable alone, WCC386 does not. The instructions of -fpi and -fpi87 are
        the same."""
        got = fpmodel.options()
        self.assertEqual(set(got), {(c, src, opt) for c in ("WCC386", "WPP386")
                                    for src in ("fpcode", "fpdata", "fpnone")
                                    for opt in ("", "-fpi", "-fpi87", "-fpc")})
        for c in ("WCC386", "WPP386"):
            for opt in ("", "-fpi", "-fpi87", "-fpc"):
                self.assertFalse(got[c, "fpnone", opt].emulator, (c, opt))
                self.assertEqual(got[c, "fpcode", opt].emulator, opt in ("", "-fpi"), (c, opt))
                self.assertEqual(got[c, "fpdata", opt].emulator, c == "WPP386" and opt in ("", "-fpi"), (c, opt))
                libs = {"-fpi87": ["math387s", "noemu387"], "-fpc": ["math3s"]}.get(opt, ["math387s", "emu387"])
                for src in ("fpcode", "fpdata", "fpnone"):
                    self.assertEqual(got[c, src, opt].libs, libs, (c, src, opt))
            self.assertEqual(got[c, "fpcode", ""].code, got[c, "fpcode", "-fpi"].code)
            self.assertEqual(got[c, "fpcode", "-fpi87"].code, got[c, "fpcode", "-fpi"].code)
            self.assertNotEqual(got[c, "fpcode", "-fpc"].code, got[c, "fpcode", "-fpi"].code)

    def test_uninitialised_globals_order(self):
        """Neither compiler makes an uninitialised global a communal variable: both define it in
        _BSS. WPP386 lays them out in the order of their definitions, whatever was declared
        before; WCC386 does not, and its order changes with the declarations in front."""
        defined = re.findall(r"^(?:int|unsigned char) (fd2_m_\w+);", (micro.MICRO / "bss.c").read_text(), re.M)
        self.assertEqual(len(defined), 5)
        order = {}
        for name in ("bss", "bssdecl"):
            out = micro.build(name, cc.BUILD_VERSION)
            for c in "CP":
                obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, 0), name)
                self.assertIsNotNone(obj, text[-300:])
                o = omf.parse(obj)
                self.assertEqual(o.comdefs, [], (c, name))
                bss = o.seg_index("_BSS")
                at = sorted((off, re.match(r"(?:W\?)?(\w+)", n).group(1)) for seg, off, n in o.publics if seg == bss)
                order[c, name] = [n for _, n in at]
                self.assertEqual(sorted(order[c, name]), sorted(defined), (c, name))
        self.assertEqual(order["P", "bss"], defined)
        self.assertEqual(order["P", "bssdecl"], defined)
        self.assertNotEqual(order["C", "bss"], defined)
        self.assertNotEqual(order["C", "bssdecl"], order["C", "bss"])

    def test_src_and_tests_compile_with_wpp386_without_a_message(self):
        work = cid.WORK / "test_wppcheck"
        self.addCleanup(shutil.rmtree, work, True)
        bad, n = wppcheck.check(work)
        self.assertEqual(bad, [])
        # one object per compilation is on disk
        self.assertEqual(len(list((work / "build" / "obj").rglob("*.obj"))), n)
        self.assertGreater(n, len(list(build_fd2.SRC.rglob("*.c"))))

    def test_enum_constants_and_identical_functions(self):
        out = micro.build("arith", cc.BUILD_VERSION)
        _, c = self._fns("C", name="arith", out=out)
        _, p = self._fns("P", name="arith", out=out)
        # a function identical to an earlier one is PUSH n / JMP into it, under both compilers
        for fs in (c, p):
            self.assertEqual(fs["fd2_m_div_define"].norm(), ["push 8", "jmp"])
        # an enum constant chosen as a value: an int under WCC386, a byte under WPP386
        self.assertEqual(c["fd2_m_choice_enum"].norm(), ["push 4", "jmp"])       # same as choice_lit
        self.assertIn("mov al, 0x1f", p["fd2_m_choice_enum"].norm())
        self.assertIn("mov eax, 0x1f", p["fd2_m_choice_lit"].norm())

    def test_enum_constant_uses_that_need_a_cast(self):
        """micro/enums.c under the build's flags. WPP386: an enum constant gives the literal's
        instructions in every use but three -- masking a byte and testing it (any enum: the byte is
        widened first), a constant of an enum whose values all fit a byte or a word used as
        a value (it is made in that size and widened), and an ordering compare of an unsigned 32-bit
        value with a constant of any enum (the jump is the signed one) -- and there `(int)CONSTANT`
        gives the literal's. WCC386: the literal's instructions everywhere but the signed compare, division
        and remainder with a constant of an enum that has a member above a byte, which become
        unsigned."""
        out = micro.build("enums", cc.BUILD_VERSION)
        text = (micro.MICRO / "enums.c").read_text()
        names = re.findall(r"\b(fd2_m_\w+)\(", text)
        body = {}
        for c in "CP":
            obj, _ = self._fns(c, name="enums", out=out)
            body[c] = micro.bodies(obj)
            self.assertEqual(list(body[c]), names)
        # every function is <family>_<phrasing>, the literal's first in its family
        families = {}
        for n in names:
            fam, how = n[len("fd2_m_"):].split("_")
            families.setdefault(fam, []).append(how)
        for fam, hows in families.items():
            self.assertEqual(hows[0], "lit", fam)
        self.assertEqual(sorted(families), ["arg", "clr", "cmp", "div", "fld", "mask", "mod", "mul", "or", "scmp", "set", "sgt", "ucmp", "ueq", "val"])
        differs = {c: sorted("%s_%s" % (fam, how) for fam, hows in families.items() for how in hows[1:]
                             if body[c]["fd2_m_%s_%s" % (fam, how)] != body[c]["fd2_m_%s_%s" % (fam, hows[0])])
                   for c in "CP"}
        self.assertEqual(differs["P"], ["fld_enum", "fld_wide", "mask_anon", "mask_enum", "mask_wide",
                                        "mask_word", "sgt_ge", "ucmp_anon", "ucmp_enum", "ucmp_swap", "ucmp_wide",
                                        "ucmp_word", "val_enum", "val_word"])
        self.assertEqual(differs["C"], ["div_wide", "div_word", "mod_wide", "mod_word", "scmp_wide", "scmp_word", "sgt_ge"])
        # x > 3 and x >= 4 behave alike and compile differently, under both compilers: the constant is the one written
        for c in "CP":
            self.assertIn("cmp dword ptr [esp + 4], 3", body[c]["fd2_m_sgt_lit"])
            self.assertIn("cmp dword ptr [esp + 4], 4", body[c]["fd2_m_sgt_ge"])
        p = body["P"]
        self.assertIn("movzx eax, byte ptr [0]", p["fd2_m_mask_enum"])
        self.assertIn("test byte ptr [0], 0x40", p["fd2_m_mask_cint"])
        self.assertIn("mov al, 0x40", p["fd2_m_val_enum"])
        self.assertIn("mov eax, 0x40", p["fd2_m_val_cint"])
        self.assertIn("cwde", p["fd2_m_val_word"])
        self.assertNotIn("cwde", p["fd2_m_val_cint"])
        for fam in ("div", "mod"):
            self.assertTrue(any(x.startswith("idiv") for x in p["fd2_m_%s_word" % fam]))
            self.assertTrue(any(x.startswith("div") for x in body["C"]["fd2_m_%s_word" % fam]))
        self.assertEqual(("jl" in p["fd2_m_scmp_wide"], "jb" in p["fd2_m_scmp_wide"]), (True, False))
        self.assertEqual(("jl" in body["C"]["fd2_m_scmp_wide"], "jb" in body["C"]["fd2_m_scmp_wide"]), (False, True))
        # an unsigned 32-bit value against an enum constant: WPP386 jumps signed unless the constant is cast
        for how in ("enum", "word", "wide", "anon", "swap"):
            self.assertEqual(("jg" in p["fd2_m_ucmp_" + how], "ja" in p["fd2_m_ucmp_" + how]), (True, False), how)
        for how in ("lit", "cint", "cuns"):
            self.assertEqual(("jg" in p["fd2_m_ucmp_" + how], "ja" in p["fd2_m_ucmp_" + how]), (False, True), how)
        self.assertTrue(all("ja" in body["C"]["fd2_m_ucmp_" + how] for how in families["ucmp"]))
        self.assertEqual(families["ueq"], ["lit", "enum", "wide"])              # equality has no sign: never differs
        # the phrasings the rule is about are all in the file
        for how in ("enum", "word", "anon", "wide", "cint", "def"):
            self.assertIn(how, families["mask"])
        for fam in ("val", "scmp", "div", "mod"):
            self.assertEqual(families[fam], ["lit", "enum", "word", "wide", "cint"])

    def test_unprobed_phrasings(self):
        out = noprobe.micro_build()
        cells, failed = noprobe.micro_codes(out)
        self.assertEqual(len(cells) + len(failed), 2 * len(noprobe.micro_sets()))
        names = re.findall(r"^(?:u8 \*|u32 cdecl |u32 |void )(fd2_m_\w+)\(", (micro.MICRO / "noprobe.c").read_text(), re.M)
        names = [n for n in dict.fromkeys(names) if n != "fd2_m_inline_helper"]
        for c in "CP":
            fs = cells[(c, 0)]
            self.assertEqual(sorted(fs), sorted(names))
            # a cdecl function leaves EBX to its caller to save; a plain one saves it
            self.assertNotIn("ebx", noprobe.saved_registers(fs["fd2_m_cdecl_four"]))
            self.assertIn("ebx", noprobe.saved_registers(fs["fd2_m_plain_four"]))
            self.assertTrue(any(i.reg_name(op.reg) == "ebx" for i in fs["fd2_m_cdecl_four"].insns()
                                for op in i.operands if op.type == 1))
            # the inline assembler picks the r/m,reg opcode
            d = noprobe.directions(fs[noprobe.INLINE_ASM])
            self.assertEqual((d["load"], d["store"] >= 5), (0, True))
            # with -s the probe is gone and still no string instruction, LOOP or rotate
            s = cells[(c, noprobe.micro_sets().index(["-s"]))]
            self.assertIsNone(s["fd2_m_checksum"].probe())
            self.assertIsNotNone(fs["fd2_m_checksum"].probe())
            for k in range(len(noprobe.micro_sets())):
                if (c, k) not in cells:
                    continue
                for fn in ("fd2_m_checksum", "fd2_m_crypt", "fd2_m_fill", "fd2_m_copy", "fd2_m_remap", "fd2_m_rng",
                           "fd2_m_bios_tick", "fd2_m_rows_copy", "fd2_m_palette", "fd2_m_mul8"):
                    for f in noprobe.forms(cells[(c, k)][fn]):
                        self.assertFalse(f.split()[0] in ("loop", "pushal", "popal", "rol", "ror")
                                         or f.startswith(("lods", "stos", "rep ", "repne ")), (c, k, fn, f))

    def test_driver_picks_the_compiler_by_extension(self):
        import driver
        rows = {e: (banner, lang) for e, banner, lang, _n, _l, _err in driver.probe(cc.BUILD_VERSION)}
        self.assertIn("C32", rows["C"][0])
        self.assertEqual(rows["C"][1], "C")
        for e in ("CPP", "CC", "CXX"):
            self.assertIn("C++32", rows[e][0])
            self.assertEqual(rows[e][1], "C++")

    def test_memory_model_micro(self):
        """micro/model.c: no -m option is -mf; under -ms every function with a string instruction
        loads ES and under -mf none does; WCC386 -mf puts const data into _TEXT, WPP386 does not."""
        memmodel.build_micro()
        src = (cid.HERE / "micro" / "model.c").read_text(encoding="latin-1")
        names = re.findall(r"^[\w \*]+?\b(m_\w+)\(", src, re.M)
        self.assertTrue(len(names) > 25 and len(set(names)) == len(names))
        for c in "CP":
            for k, _ in enumerate(memmodel.EXTRAS):
                v = memmodel.micro_views(c, k)
                self.assertEqual(v["D"][0].read_bytes(), v["F"][0].read_bytes(), (c, k))
                small, flat = v["S"][1], v["F"][1]
                self.assertEqual(list(small[1]), names, (c, k))
                self.assertEqual(list(flat[1]), names, (c, k))
                loaded = 0
                for fn in names:
                    cs, cf = small[1][fn][0], flat[1][fn][0]
                    self.assertEqual(memmodel.es_loads(cf), [], (c, k, fn))
                    if memmodel.string_forms(cs):
                        self.assertTrue(memmodel.es_loads(cs), (c, k, fn))
                    if memmodel.es_loads(cs):
                        loaded += 1
                    else:
                        self.assertEqual(cid.distance(cs.norm(), cf.norm()), 0, (c, k, fn))
                self.assertTrue(loaded >= 10, (c, k, loaded))
                self.assertEqual(small[2], [], (c, k))                  # no data symbol in _TEXT
                # under the flat model a const object that is not an array is in _TEXT with
                # both compilers; a const array only with WCC386 (WPP386: _DATA)
                scalars = ["k_dbl", "k_int", "k_s8"]
                self.assertEqual(sorted(g.split("$")[0].replace("W?", "") for g in flat[2]),
                                 sorted(["g_const", "s_const"] + scalars) if c == "C" else scalars, (c, k))
                homes = {n.split("$")[0].replace("W?", ""): small[0].segs[si].name for si, _, n in small[0].publics}
                self.assertEqual({homes[n] for n in scalars}, {"CONST2"}, (c, k))
                self.assertEqual(homes["g_const"], "CONST2" if c == "C" else "_DATA", (c, k))
                # a local byte array with an initial value: 4 bytes are one dword move, 3 bytes
                # MOVSW + MOVSB, 1 byte one byte move (both compilers); with WPP386 the value is
                # in _DATA
                b4, b3, b1 = (flat[1][fn] for fn in ("m_init_byte4", "m_init_byte3", "m_init_byte1"))
                self.assertEqual(b4[0].norm()[3:5], ["mov eax, dword ptr [0]", "mov dword ptr [esp], eax"], (c, k))
                self.assertEqual(memmodel.string_forms(b4[0]), [], (c, k))
                self.assertEqual(b3[0].norm()[5:9],
                                 ["mov edi, esp", "mov esi, 0", "movsw word ptr es:[edi], word ptr [esi]",
                                  "movsb byte ptr es:[edi], byte ptr [esi]"], (c, k))
                self.assertEqual(b1[0].norm()[3:5], ["mov al, byte ptr [0]", "mov byte ptr [esp], al"], (c, k))
                self.assertEqual(memmodel.string_forms(b1[0]), [], (c, k))
                self.assertEqual({r for f in (b4, b3, b1) for r in f[1]}, {"_TEXT" if c == "C" else "_DATA"}, (c, k))
                # a const scalar compared in the module that defines it: WPP386 folds the value,
                # the compare and the dead branch are gone and nothing reads the object; WCC386
                # reads it. A variable that is not const is read by both.
                kfold, gfold = flat[1]["m_kfold"], flat[1]["m_gfold"]
                self.assertEqual(kfold[1], ["_TEXT"] if c == "C" else [], (c, k))
                self.assertEqual(any(i.startswith("cmp") for i in kfold[0].norm()), c == "C", (c, k))
                self.assertEqual(gfold[1], ["_DATA"], (c, k))
                self.assertEqual(gfold[0].norm()[2], "cmp dword ptr [0], 5", (c, k))
                self.assertEqual(flat[0].groups[1:], ["DGROUP", "FLAT"], (c, k))
                self.assertEqual(small[0].groups[1:], ["DGROUP"], (c, k))
                self.assertEqual(small[0].libs, flat[0].libs, (c, k))

    def test_dllload_module_is_the_original_s(self):
        """src/ail/dllload.c the build's way (flat model): every function of the vendor module at
        distance 0 and of the original's size, in the original's order, and the two initial
        values of cword in front of the first function, as in the original (the 8 bytes before
        its first function are 20 20 00 00 twice); with the game's -3s some functions differ;
        with -ms the same functions and no data in the code segment."""
        import dllload
        o = cid.Original()
        self.assertNotIn("-m", [x[:2] for x in build_fd2.CC_CF["WCC386"].split() + cc.file_opts(dllload.REL)])
        _, obj, text = dllload.build(cc.BUILD_VERSION, "WCC386", cc.file_opts(dllload.REL))
        self.assertIsNotNone(obj, text)
        rows, lead, _ = dllload.measure(o, obj)
        objf = dllload.OUT / "own.obj"          # the next builds clear the directory of obj
        shutil.copyfile(obj, objf)
        built = omf.parse(objf)
        # the module's functions, independently: the DLL.H names plus the static, by address
        sys.path.insert(0, str(cid.REPO / "tools" / "ail_extract"))
        import src_pool
        want = sorted(list(src_pool.DLLLOAD_FUNCTIONS) + ["DLL_read"], key=lambda n: o.funcs[n][0])
        self.assertEqual([r[0] for r in rows], want)
        self.assertEqual([r for r in rows if r[3] or r[1] != r[2]], [])
        first = o.funcs[want[0]][0]
        self.assertEqual(lead, 8)
        self.assertEqual(bytes(o.img.img[first - 8:first]), bytes.fromhex("2020000020200000"))
        self.assertEqual(bytes(built.segs[built.seg_index("_TEXT")].data[:8]),
                         bytes.fromhex("2020000020200000"))
        # the functions follow each other without a gap, up to the first hand-assembly function
        for a, b in zip(want, want[1:]):
            self.assertEqual(o.funcs[a][0] + len(o.code(a).code), o.funcs[b][0], a)
        _, obj3, text = dllload.build(cc.BUILD_VERSION, "WCC386", ["-3s"])
        self.assertIsNotNone(obj3, text)
        self.assertTrue(sum(r[3] for r in dllload.measure(o, obj3)[0]) > 0)
        _, objs, text = dllload.build(cc.BUILD_VERSION, "WCC386", cc.file_opts(dllload.REL) + ["-ms"])
        self.assertIsNotNone(objs, text)
        rows_s, lead_s, _ = dllload.measure(o, objs)
        self.assertEqual(sum(r[3] for r in rows_s), 0)
        self.assertEqual(lead_s, 0)
        small = omf.parse(objs)
        # the readers of whole builds take the 8 bytes for what they are: data that DLL_size and
        # DLL_load read in place, in front of the same 18 functions
        self.assertEqual(omf.leading_data(built), 8)
        self.assertEqual(omf.leading_data(small), 0)
        self.assertEqual({n: hi - lo for n, (lo, hi) in omf.functions(built).items()},
                         {n: hi - lo for n, (lo, hi) in omf.functions(small).items()})
        self.assertEqual(cid.object_functions(objf), {})        # no game function in the module
        # and refuse them once anything takes their address
        di = built.seg_index("_DATA")
        built.segs[di].data[0:4] = (4).to_bytes(4, "little")    # a pointer to the second value
        built.fixups.append(omf.Fixup(di, 0, 4, False, "seg", "_TEXT", 0))
        with self.assertRaisesRegex(omf.OmfError, "holds the address"):
            omf.functions(built)

    def test_toolchain_traps(self):
        """quirks.py: every trap of rebuild_info/build_test/toolchain_quirks.md as measured with
        the build's tools inside DOSBox-X."""
        import quirks
        f = quirks.collect()
        # a declaration after a statement: the C compiler stops, the C++ compiler takes it
        d = f["declarations"]
        self.assertFalse(d["C"]["object"])
        self.assertTrue(any("E1077" in m for m in d["C"]["messages"]))
        self.assertEqual(d["P"], {"object": True, "messages": []})
        # names longer than 8.3: a host file with such a name is not found, a name the tools
        # write is cut to 8 characters, WLINK opens the cut name, WLIB refuses the long one
        n = f["long names"]
        self.assertFalse(n["source on WCC386's command line"])
        self.assertFalse(n["source on WPP386's command line"])
        self.assertEqual(len(n["WCC386 said"]), 1)
        self.assertTrue(any("E059" in m for m in n["WPP386 said"]))
        self.assertFalse(n["object named by -fo"])
        self.assertEqual(n["the files -fo wrote"], [quirks.LONG_OBJ[:8] + ".obj"])
        self.assertTrue(n["object in a WLINK directive file"])
        self.assertEqual(n["WLINK directive file messages"], [])
        self.assertTrue(n["object on WLINK's command line"])
        self.assertEqual(n["object on WLIB's command line"], [])
        self.assertEqual(n["object in a WLIB command file"], [])
        self.assertTrue(any("Could not open" in m for m in n["WLIB command file messages"]))
        self.assertEqual(n["short object in a WLIB command file"], ["C:\\hello.c"])    # the THEADR name
        # COMMAND.COM: no if/else block (both branches and what follows run), no cut of an
        # internal command's line, `rename` leaves an existing target alone
        b = f["batch"]
        self.assertEqual(b["if block wrote"], ["ifafter.txt", "ifno.txt", "ifyes.txt"])
        ln = b["line length"]
        self.assertEqual(ln["of an internal command: kept of it"], ln["of an internal command: expanded value"])
        self.assertEqual(ln["of an internal command: expanded value"] + len("set LEN="), 295)
        # a program gets a command tail of at most 126 characters: the compiler loses what is
        # beyond; a DOS/4G program, whose stub passes on its path, a blank and the tail, does not start
        self.assertEqual(ln["tail given to WPP386 -> its last flag arrived"],
                         {k: k <= 126 for k in quirks.CC_TAILS})
        self.assertIn(126, quirks.CC_TAILS)
        self.assertIn(127, quirks.CC_TAILS)
        most = 125 - len(ln["program's path"])
        self.assertIn(most, quirks.TAILS)
        self.assertIn(most + 1, quirks.TAILS)
        for k, got in ln["tail given to the program -> tail it got"].items():
            if k <= most:
                self.assertEqual(got, k + 1)    # it gets one more blank in front
            else:
                self.assertIn("Argument list too big", got, k)
                # the stub names the DOS4GW.EXE it found on the builds' path: DOSBox-X's own
                self.assertIn("Z:\\BIN\\dos4gw.exe", got, k)
        self.assertGreater(ln["flags on the line: the tail"], 126)
        self.assertFalse(ln["flags on the line: object"])
        self.assertTrue(any("E080" in m for m in ln["flags on the line: messages"]))
        self.assertEqual(ln["flags in the variable: its length"], 195)
        self.assertTrue(ln["flags in the variable: object"])
        self.assertEqual(ln["flags in the variable: messages"], [])
        self.assertEqual(b["rename onto an existing file"], {"source still there": True, "target holds": "second"})
        # a DOS/4G program needs DOS4GW.EXE on the path; DOSBox-X brings one on Z:, in front of
        # Watcom's on the builds' path
        g = f["dos4gw"]
        self.assertTrue(g["linked"])
        self.assertEqual(g["link messages"], [])
        self.assertTrue(g["DOSBox-X has its own on Z:"])
        path = g["the builds' path"].upper().split(";")
        self.assertLess(path.index("Z:\\BIN"), path.index("D:\\BIN"))
        self.assertIn("Stub exec failed", g["run with no DOS4GW.EXE on the path"])
        self.assertEqual(g["run with Watcom's on the path"], "fd2_m_hello ran")
        self.assertEqual(g["run with DOS4GW.EXE only in the current directory"], "fd2_m_hello ran")
        # a symbol defined by two objects: one warning, the program is linked
        t = f["twice"]
        self.assertTrue(t["linked"])
        self.assertEqual(len(t["messages"]), 1)
        self.assertRegex(t["messages"][0], r"Warning\(1027\).*redefinition of fd2_m_defined_twice ignored")
        # the network redirector stops WLINK only
        r = f["redirector"]
        self.assertFalse(r["WLINK"]["program"])
        self.assertTrue(any("Error(2010)" in x and "stdaux" in x for x in r["WLINK"]["said"]))
        self.assertEqual(r["WLIB"], {"library": ["C:\\hello.c"], "said": []})
        self.assertEqual(r["WLIB with a command file"], {"library": ["C:\\hello.c"], "said": []})
        self.assertEqual(r["WPP386"], {"object": True, "messages": []})

    def test_type_layout(self):
        """micro/layout.c, anon.c and anonst.c under the build's flags: the facts of
        rebuild_info/equivalence/watcom_abi.md, "type layout and constants"."""
        out = micro.build("layout", cc.BUILD_VERSION)
        # the functions in source order: the ones written out, and for each FIELD_FAMILY line
        # the ones the macro defines
        text = (micro.MICRO / "layout.c").read_text()
        fams = re.findall(r"fd2_m_(\w+)_##how\(", text)
        self.assertEqual(fams, ["rd", "wr", "wrv", "cp", "eq", "ne0", "lt", "ge", "sw", "idx"])
        names = []
        for m in re.finditer(r"\b(fd2_m_\w+)\(|^FIELD_FAMILY\((\w+),", text, re.M):
            names += [m.group(1)] if m.group(1) else ["fd2_m_%s_%s" % (f, m.group(2)) for f in fams]
        names = [x for x in dict.fromkeys(names) if x != "fd2_m_take"]
        body, objs = {}, {}
        for c in "CP":
            objs[c], _ = self._fns(c, name="layout", out=out)
            body[c] = {k[len("fd2_m_"):]: v[2:] for k, v in micro.bodies(objs[c]).items()}     # without the probe
            self.assertEqual(list(body[c]), [x[len("fd2_m_"):] for x in names])
        p, w = body["P"], body["C"]

        def value(b, fn):
            m = re.fullmatch(r"mov eax, (\w+)", b[fn][0])
            self.assertIsNotNone(m, (fn, b[fn]))
            return int(m.group(1), 0)

        # an enum is as wide as its range needs, under both compilers
        sizes = {"u7": 1, "u8": 1, "s8": 1, "s8x": 2, "u15": 2, "u16": 2, "s16": 2, "neg": 1, "big": 4, "one": 1}
        for b in (p, w):
            self.assertEqual({k: value(b, "size_" + k) for k in sizes}, sizes)
        # its signedness: WPP386 takes the signed type whenever the values fit it, WCC386 the
        # unsigned one whenever no value is negative
        ext = lambda b: {k[len("load_"):]: v[0].split()[0] for k, v in b.items() if k.startswith("load_")}
        self.assertEqual(ext(p), {"u7": "movsx", "u8": "movzx", "s8": "movsx", "neg": "movsx",
                                  "u15": "movsx", "u16": "movzx", "s16": "movsx"})
        self.assertEqual(ext(w), {"u7": "movzx", "u8": "movzx", "s8": "movsx", "neg": "movsx",
                                  "u15": "movzx", "u16": "movzx", "s16": "movsx"})
        # -ei makes every enum an int under WCC386; WPP386 does not have the option
        k = micro.MATRIX.index(["-ei"])
        obj, text = cc.result(out, micro.tag("C", cc.BUILD_VERSION, k), "layout")
        ei = {n[len("fd2_m_"):]: v[2:] for n, v in micro.bodies(obj).items()}
        self.assertEqual({x: value(ei, "size_" + x) for x in sizes}, dict.fromkeys(sizes, 4))
        obj, text = cc.result(out, micro.tag("P", cc.BUILD_VERSION, k), "layout")
        self.assertIn("W366", text)
        pei = {n[len("fd2_m_"):]: v[2:] for n, v in micro.bodies(obj).items()}
        self.assertEqual({x: value(pei, "size_" + x) for x in sizes}, sizes)
        # a field of a byte-sized enum, a uint8 field with enum constants and one with #define
        # constants: the same instructions in each family (the switch shares blocks with other
        # functions and is compared by its compares)
        self.assertEqual((value(p, "size_recenum"), value(p, "size_recu8")), (3, 3))
        for b in (p, w):
            for fam in ("rd", "wr", "wrv", "cp", "eq", "ne0", "lt", "ge", "idx"):
                self.assertEqual(b[fam + "_enumfld"], b[fam + "_u8def"], fam)
                self.assertEqual(b[fam + "_u8enum"], b[fam + "_u8def"], fam)
            cmps = lambda x: [i for i in x if i.startswith("cmp")]
            self.assertEqual(cmps(b["sw_enumfld"]), ["cmp al, 5", "cmp al, 0xc8", "cmp al, 1"])
            self.assertEqual(cmps(b["sw_u8enum"]), cmps(b["sw_enumfld"]))
            self.assertEqual(cmps(b["sw_u8def"]), cmps(b["sw_enumfld"]))
        self.assertIn("movzx eax, byte ptr [eax + 1]", p["eq_u8def"])        # WPP386 widens the byte
        self.assertIn("cmp byte ptr [eax + 1], 1", w["eq_u8def"])
        # bitfields
        for b in (p, w):
            self.assertEqual([value(b, "size_" + x) for x in ("bf8", "recbf", "bfint", "bfintmix", "nib")],
                             [1, 3, 4, 6, 1])
            self.assertEqual(b["bit_b0"][0], "or byte ptr [0], 1")         # allocated from bit 0 up
            self.assertEqual(b["bit_b7"][0], "or byte ptr [0], 0x80")
            self.assertEqual(b["bit_hi"][:2], ["and byte ptr [0], 0xf", "or byte ptr [0], 0x30"])
            for fam in ("if7", "set7", "clr7", "get0", "set0", "clr0", "set3", "clr3"):
                self.assertEqual(b[fam + "_bf"], b[fam + "_mask"], fam)
            self.assertIn("shr al, 7", b["get7_bf"])
            self.assertIn("sar eax, 7", b["get7_shift"])
            self.assertIn("test byte ptr [eax + 1], 0x80", b["get7_mask"])
            self.assertNotIn("movzx eax, byte ptr [eax + 1]", b["get7_mask"])
            self.assertIn("shl al, 4", b["get3_bf"])
            self.assertEqual(b["get3_mask"][1:4], ["movzx eax, byte ptr [eax + 1]", "sar eax, 3", "and eax, 1"])
            self.assertIn("or byte ptr [eax + 1], dl", b["put7_bf"])        # in memory
            self.assertIn("mov byte ptr [eax + 1], dh", b["put7_mask"])     # in a register, stored back
        # odd offsets in a packed struct
        self.assertEqual(value(p, "size_odd"), 10)
        for b in (p, w):
            self.assertIn("movzx eax, word ptr [eax + 1]", b["odd_rdw"])
            self.assertIn("mov word ptr [edx + 1], ax", b["odd_wrw"])
            self.assertIn("mov word ptr [eax + 1], 0x1234", b["odd_wrwconst"])
            self.assertIn("movzx eax, byte ptr [eax + 3]", b["odd_rdb"])
            self.assertIn("mov eax, dword ptr [eax + 4]", b["odd_rdd"])
            self.assertIn("mov dword ptr [eax + 4], 0x11223344", b["odd_wrd"])
            self.assertIn("movzx eax, word ptr [eax + 8]", b["odd_rdw2"])
            # offsetof is a constant: a returned value, an argument, a case label
            self.assertEqual([value(b, "off_" + x) for x in "wbz"], [1, 3, 6])
            self.assertEqual(b["off_arg"][0], "push 6")
            self.assertEqual(b["off_case"][0], "cmp dword ptr [esp + 4], 6")
            self.assertEqual([i for i in b["case_enum"] if i.startswith("cmp")], ["cmp al, 3", "cmp al, 9"])
        for c in "CP":
            o = omf.parse(objs[c])
            data = bytes(o.segs[o.seg_index("_DATA")].data)
            self.assertEqual(data, bytes([1, 6]), c)                        # an initial value, too
            # the assertion as a typedef defines nothing; as a file-scope array it is one byte
            syms = [x for _, _, x in o.publics if "assert" in x]
            self.assertEqual(len(syms), 1, c)
            self.assertIn("fd2_m_assert_object", syms[0])
            bss = sorted(off for seg, off, _ in o.publics if seg == o.seg_index("_BSS")) + [o.segs[o.seg_index("_BSS")].length]
            at = next(off for _, off, x in o.publics if "fd2_m_assert_object" in x)
            self.assertEqual(bss[bss.index(at) + 1] - at, 1, c)
        self.assertIn("setne al", p["get7_mask"])
        # the assertion typedef alone: an object with nothing in it when the condition holds,
        # one error and no object when it does not
        out = micro.build("dimok", cc.BUILD_VERSION)
        for c in "CP":
            obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, 0), "dimok")
            self.assertIsNotNone(obj, text)
            self.assertNotRegex(text, "Warning|Error")
            o = omf.parse(obj)
            self.assertEqual([x.name for x in o.segs if x and x.length], [], c)
            self.assertEqual(o.publics, [], c)
        out = micro.build("dimneg", cc.BUILD_VERSION)
        for c, code in (("C", "E1020"), ("P", "E035")):
            obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, 0), "dimneg")
            self.assertIsNone(obj, c)
            self.assertEqual(re.findall(r"Error! (E\d+)", text), [code])
        # an anonymous union: both compilers, without a message; the members are at the
        # union's place
        out = micro.build("anon", cc.BUILD_VERSION)
        for c in "CP":
            obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, 0), "anon")
            self.assertIsNotNone(obj, text)
            self.assertNotRegex(text, "Warning|Error")
            b = {n[len("fd2_m_"):]: v[2:] for n, v in micro.bodies(obj).items()}
            self.assertEqual(value(b, "size_union"), 4)
            self.assertIn("movzx eax, word ptr [eax + 1]", b["union_rdw"])
            self.assertIn("movzx eax, byte ptr [eax + 2]", b["union_rdb1"])
            self.assertIn("movzx eax, byte ptr [eax + 3]", b["union_rdy"])
        # an anonymous struct: the C compiler only
        out = micro.build("anonst", cc.BUILD_VERSION)
        obj, text = cc.result(out, micro.tag("C", cc.BUILD_VERSION, 0), "anonst")
        self.assertIsNotNone(obj, text)
        self.assertNotRegex(text, "Warning|Error")
        obj, text = cc.result(out, micro.tag("P", cc.BUILD_VERSION, 0), "anonst")
        self.assertIsNone(obj)
        # E308 at each of the two structs; their members are then unknown where they are used (E029)
        errs = re.findall(r"Error! (E\d+)", text)
        self.assertEqual(errs.count("E308"), 2)
        self.assertEqual(errs[0], "E308")
        self.assertEqual(set(errs), {"E308", "E029"})

    def test_fixup_widths_of_near_and_far_addresses(self):
        """micro/fixwidth.c: the known value written behind each address of the table starts where
        the fixup's field ends, and the far call's field ends with its instruction."""
        out = micro.build("fixwidth", cc.BUILD_VERSION)
        for c in "CP":
            obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, 0), "fixwidth")
            self.assertIsNotNone(obj, text)
            o = omf.parse(obj)
            far, near = sorted((f for f in o.fixups if o.segs[f.seg].name == "_DATA"), key=lambda f: f.off)
            data = o.segs[far.seg].data
            self.assertEqual((far.width, near.width), (6, 4))
            self.assertEqual(data[far.off + far.width:near.off], (0x11223344).to_bytes(4, "little"))
            self.assertEqual(data[near.off + near.width:][:4], (0x55667788).to_bytes(4, "little"))
            call = [f for f in o.fixups if f.width == 6 and o.segs[f.seg].name == "_TEXT"]
            self.assertEqual(len(call), 1)
            code_ = o.segs[call[0].seg].data
            insn = next(omf.MD.disasm(bytes(code_[call[0].off - 1:]), call[0].off - 1))
            self.assertEqual(insn.mnemonic, "lcall")
            self.assertEqual(insn.address + insn.size, call[0].off + call[0].width)

    def test_aux_burst_that_calls_a_later_function(self):
        """A #pragma aux code burst calling a function by name: WPP386 wants that function
        defined before the burst's pragma (E229 at the definition otherwise), while the function
        that uses the burst may stand in front of both; then the two functions are in the
        object in the order they are written, the caller first. WCC386 takes either order."""
        want = {"fd2_m_caller": ["push ebp", "call", "pop ebp", "ret"]}
        out = micro.build("auxlate", cc.BUILD_VERSION)
        for c in "CP":
            obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, 0), "auxlate")
            self.assertIsNotNone(obj, text)
            self.assertNotRegex(text, "Warning|Error")
            fs = cid.object_functions(obj)
            self.assertEqual(list(fs), ["fd2_m_caller", "fd2_m_callee"])
            self.assertEqual(fs["fd2_m_caller"].norm(), want["fd2_m_caller"])
            self.assertIn("stosb byte ptr es:[edi], al", fs["fd2_m_callee"].norm())
        out = micro.build("auxearly", cc.BUILD_VERSION)
        obj, text = cc.result(out, micro.tag("C", cc.BUILD_VERSION, 0), "auxearly")
        self.assertIsNotNone(obj, text)
        self.assertEqual(list(cid.object_functions(obj)), ["fd2_m_caller", "fd2_m_callee"])
        obj, text = cc.result(out, micro.tag("P", cc.BUILD_VERSION, 0), "auxearly")
        self.assertIsNone(obj)
        self.assertEqual(re.findall(r"Error! (E\d+)", text), ["E229"])

    def test_function_laid_out_in_two_stretches(self):
        """micro/runon.c: both compilers lay fd2_m_target's loop out in front of fd2_m_wrapper,
        behind the RET of fd2_m_before, so the range of fd2_m_before's symbol holds it. Each
        function's code must refer to exactly the globals its source text names (the second
        source), under every option set; under the build's flags the stretches are pinned."""
        src = (micro.MICRO / "runon.c").read_text()
        text = dict(re.findall(r"^void (fd2_m_\w+)\([^)]*\)\n(\{.*?^\})", src, re.M | re.S))
        self.assertEqual(list(text), ["fd2_m_before", "fd2_m_target", "fd2_m_wrapper"])
        want = {n: set(re.findall(r"\bfd2_m_(?:units|slots|count|code)\b", b)) for n, b in text.items()}
        self.assertEqual(want["fd2_m_before"], {"fd2_m_slots"})
        self.assertEqual(want["fd2_m_target"], {"fd2_m_units", "fd2_m_count", "fd2_m_code"})

        def named(target):          # the C name of an external: fd2_x, _fd2_x, fd2_x_ or W?fd2_x$...
            m = re.search(r"fd2_m_[a-z]+", target)
            return m.group(0) if m else target

        out = micro.build("runon", cc.BUILD_VERSION)
        trapped = 0
        for c in "CP":
            for k in range(len(micro.MATRIX)):
                obj, msg = cc.result(out, micro.tag(c, cc.BUILD_VERSION, k), "runon")
                self.assertIsNotNone(obj, msg)
                o = omf.parse(obj)
                si = o.seg_index("_TEXT")
                cut, pcs = omf.functions(o), omf.pieces(o)
                refs = lambda spans: {named(f.target) for f in o.fixups if f.seg == si and f.kind == "ext"
                                      and any(lo <= f.off < hi for lo, hi in spans)} - {"__CHK"}
                starts = [lo for lo, _ in cut.values()]
                for public, stretches in pcs.items():
                    name = (cid.plain_name(public) or "").rstrip("_")       # -3r: trailing _
                    if name not in want or starts.count(cut[public][0]) > 1:
                        continue        # a debugging symbol, or two functions merged into one
                    # a call of fd2_m_target by name is the wrapper's own reference
                    self.assertEqual(refs(stretches) - {"fd2_m_target"}, want[name], (c, k, name))
                # every byte of the segment is in exactly one function's stretches
                spans = sorted({x for v in pcs.values() for x in v})
                self.assertEqual(spans[0][0], 0, (c, k))
                self.assertEqual([spans[j][1] for j in range(len(spans) - 1)], [x[0] for x in spans[1:]], (c, k))
                self.assertEqual(spans[-1][1], o.segs[si].length, (c, k))
                trapped += refs([cut[p] for p in cut if (cid.plain_name(p) or "").rstrip("_") == "fd2_m_before"]) \
                    != want["fd2_m_before"]
        self.assertGreater(trapped, 40)     # most option sets lay the loop out in fd2_m_before's range
        for c in "CP":
            obj, fs = self._fns(c, name="runon", out=out)
            o = omf.parse(obj)
            cut, pcs = omf.functions(o), omf.pieces(o)
            name = {cid.plain_name(p): p for p in cut}
            before, wrapper, target = (name["fd2_m_" + x] for x in ("before", "wrapper", "target"))
            self.assertEqual(list(fs), ["fd2_m_before", "fd2_m_wrapper", "fd2_m_target"])     # by symbol offset
            # cut at the symbols, fd2_m_before would hold fd2_m_target's loop
            self.assertEqual(cut[before][1], cut[wrapper][0])
            self.assertEqual(cut[wrapper][1], cut[target][0])
            lo, hi = pcs[target][1]
            self.assertEqual(pcs[target], [cut[target], (lo, cut[before][1])])
            self.assertEqual(pcs[before], [(cut[before][0], lo)])
            self.assertEqual(pcs[wrapper], [cut[wrapper]])
            self.assertEqual(omf.displaced(o), [(target, (lo, hi))])
            data = o.segs[o.seg_index("_TEXT")].data
            self.assertEqual(data[lo - 1], 0xC3)            # fd2_m_before's RET
            self.assertEqual(data[hi - 1], 0xC3)            # fd2_m_target's RET
            self.assertEqual(fs["fd2_m_before"].norm()[-1], "ret")
            self.assertNotIn("ret", fs["fd2_m_before"].norm()[:-1])
            self.assertEqual(fs["fd2_m_wrapper"].norm(), ["push 4", "call"])
            self.assertEqual(fs["fd2_m_wrapper"].probe(), 4)
            t = fs["fd2_m_target"]
            self.assertEqual(len(t.spans()), 2)
            first = [i for i in t.insns() if cut[target][0] <= i.address < cut[target][1]]
            self.assertEqual(first[-1].mnemonic, "jmp")     # the entry stretch jumps to the loop's test
            self.assertTrue(lo <= first[-1].operands[0].imm < hi)
            self.assertEqual(t.norm()[-1], "ret")
            self.assertEqual(t.norm().count("ret"), 1)
            self.assertEqual(sum(len(x.code) for x in fs.values()), len(data))
            # the loop is seen across the two stretches: WPP386 puts the step in front of the
            # test, WCC386 tests at the bottom
            self.assertEqual(cid.loops(t), (1, 1) if c == "P" else (0, 1))
            self.assertEqual(micro.bodies(obj)["fd2_m_target"], t.norm())

    def test_loop_stays_where_its_function_is_defined(self):
        """micro/runlate.c: the wrapper is defined first, then another function, then the function
        it calls. The entry of the called function is put behind the wrapper and its loop stays at
        the place of its definition, behind the function between them: the layout the original has
        for fd2_check_battle_end_condition. In runon.c the called function is defined first."""
        out = micro.build("runlate", cc.BUILD_VERSION)
        for c in "CP":
            obj, fs = self._fns(c, name="runlate", out=out)
            layout = sorted((lo, hi, cid.plain_name(p)) for p, v in omf.pieces(omf.parse(obj)).items()
                            for lo, hi in v)
            self.assertEqual([n for _lo, _hi, n in layout],
                             ["fd2_m_wrapper", "fd2_m_target", "fd2_m_between", "fd2_m_target"], c)
            self.assertEqual(fs["fd2_m_wrapper"].norm(), ["push 4", "call"])
            entry = [i for i in fs["fd2_m_target"].insns() if i.address < layout[1][1]]
            self.assertEqual(entry[-1].mnemonic, "jmp")
            self.assertTrue(layout[3][0] <= entry[-1].operands[0].imm < layout[3][1])
        # the original: 0x205B4 the wrapper, 0x205BE the entry, 0x205DA another function, 0x2067D the loop
        o = self.orig
        entry, loop = o.pieces("fd2_check_battle_end_condition")
        between = o.funcs["fd2_init_battle_state_for_chapter"][0]
        self.assertEqual(sum(o.extent("fd2_check_battle_end_default_handler")), entry[0])
        self.assertTrue(entry[0] < between < loop[0])

    def test_phrasings_of_the_rewriters_table(self):
        """The rows of rebuild_info/original_compiler.md, "the phrasing behind the original's
        instructions", that the other tests do not pin: WPP386 under the build's flags."""
        out = micro.build("compare", cc.BUILD_VERSION)
        obj, _ = self._fns("P", name="compare", out=out)
        fs = cid.object_functions(obj)
        p = {k[len("fd2_m_"):]: v[2:] for k, v in micro.bodies(obj).items()}
        # no phrasing compares a byte in memory with a non-zero constant in place
        self.assertEqual(sum(cid.byte_compares(c)[0] for c in fs.values()), 0)
        for fn in ("eq_lit_ptr", "ne_lit", "gt_lit", "eq_define", "eq_enum", "eq_char_lit"):
            self.assertEqual(cid.byte_compares(fs["fd2_m_" + fn]), (0, 1, 0), fn)
        for fn in ("zero_ne", "zero_eq", "zero_gt"):
            self.assertEqual(cid.byte_compares(fs["fd2_m_" + fn]), (0, 0, 1), fn)
        for fn in ("zero_truth", "zero_not"):
            self.assertIn("cmp byte ptr [eax + 0x10], 0", p[fn])
        self.assertEqual(p["zero_schar_truth"][0], "cmp byte ptr [0], 0")
        self.assertEqual(p["word_truth"][0], "cmp word ptr [0], 0")
        self.assertEqual(p["word_ne_zero"][:2], ["movzx eax, word ptr [0]", "test eax, eax"])
        # through a uint8 local; a switch; a call's uint8 result
        self.assertEqual(p["eq_local"][1:4], ["mov al, byte ptr [eax + 0x10]", "movzx eax, al", "cmp eax, 5"])
        self.assertEqual(p["eq_int_local"][1:3], ["movzx eax, byte ptr [eax + 0x10]", "cmp eax, 5"])
        self.assertEqual(p["switch_two"][1:3], ["mov al, byte ptr [eax + 0x10]", "cmp al, 5"])
        self.assertEqual(p["zero_call_truth"][:2], ["call", "test al, al"])
        self.assertEqual(p["zero_call_ne"][:3], ["call", "movzx eax, al", "test eax, eax"])
        # masks
        for fn in ("mask_lit", "mask_define", "mask_lit_ne_zero", "mask_lit_eq_zero", "mask_lit_not"):
            self.assertIn("test byte ptr [eax + 0x10], 1", p[fn], fn)
        self.assertEqual(p["mask_lit_eq_mask"][1:4], ["mov al, byte ptr [eax + 0x10]", "and al, 1", "cmp al, 1"])
        self.assertIn("and al, 1", p["mask_return"])
        self.assertFalse(any(x.startswith("test") for x in p["mask_return"]))
        self.assertTrue(any(x.startswith("test byte ptr") for x in p["mask_return_ne"]))
        self.assertIn("setne al", p["mask_return_ne"])
        # an enum constant of a byte-sized enum as a value: made in AL, then widened twice
        out = micro.build("enums", cc.BUILD_VERSION)
        obj, _ = self._fns("P", name="enums", out=out)
        e = micro.bodies(obj)
        self.assertIn("cbw", e["fd2_m_val_enum"])
        self.assertIn("cwde", e["fd2_m_val_enum"])
        # loops: the step in front of the test only with a continue in the body
        _, lp = self._fns("P")
        strict = {k[len("fd2_m_"):] for k, c in lp.items() if cid.loops(c)[0]}
        self.assertEqual(strict, {"for_continue"})
        for fn in ("for_break", "for_nested", "for_and_cond", "for_big_body", "while_lt", "do_while"):
            self.assertIn("fd2_m_" + fn, lp)


if __name__ == "__main__":
    unittest.main()
