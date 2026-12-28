#!/usr/bin/env python3
"""Tests of unit_scope.py.

  Unit : identifiers outside comments and literals; the verdict on made-up compare results; which
         changed paths are inputs of the test build; the changed paths of a scratch git
         repository (committed since the base, uncommitted, untracked) and the verdict with them.
  Head : the build of HEAD (tools/shared_cache mainline_build; built once if the cache has none).
         The scope is the game functions the suites name, closed over their calls; then real
         code_compare results of one change each: a byte of a tested function's code; a pointer of
         a table a tested function reads and no suite names (in memory), and a byte of a table a
         suite names (EXE copy, through the CLI); a byte of an untested function plus one of a
         data segment outside the tables. The first two must RUN, the third SKIP, and SKIP with
         --run does not run build_test.py.

  python tools/code_emit/test_unit_scope.py [-k Unit|Head]
"""
from __future__ import annotations

import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import unit_scope as U  # noqa: E402

C = U.CC
WS = REPO / "workspace" / "emit_drive" / "test_unit_scope"


def compare_result(**kw) -> dict:
    f = {k: [] for k in ("different", "only_old", "only_new", "affected_by_data")}
    d = {k: [] for k in ("different", "only_old", "only_new")}
    for k, v in kw.items():
        kind, _, field = k.partition("_")
        (f if kind == "f" else d)[field] = v
    return {"functions": f, "data": d}


class Unit(unittest.TestCase):
    def test_identifiers(self):
        text = ('/* fd2_a */ int fd2_b; // fd2_c\n char *s = "fd2_d \\" fd2_e"; '
                "char c = 'x'; data_fd2_f[1] = fd2_g(); /* multi\n fd2_h */")
        self.assertEqual({n for n in U.identifiers(text) if "fd2" in n},
                         {"fd2_b", "data_fd2_f", "fd2_g"})

    def test_verdicts(self):
        sc = U.Scope(frozenset({"fd2_t"}), frozenset({"fd2_t", "fd2_callee"}),
                     frozenset({"data_fd2_tab"}), frozenset())
        cases = [
            (compare_result(f_different=["fd2_t"]), True),            # tested function
            (compare_result(f_affected_by_data=["fd2_callee"]), True),  # what it calls
            (compare_result(f_only_new=["fd2_callee"]), True),
            (compare_result(d_different=["data_fd2_tab"]), True),      # table
            (compare_result(d_only_old=["data_fd2_tab"]), True),
            (compare_result(f_different=["fd2_other"], d_different=["data_fd2_other"]), False),
            (compare_result(), False),
        ]
        for res, want in cases:
            self.assertEqual(U.check(res, sc)["run"], want, res)
        v = U.check(compare_result(), U.Scope(sc.named, sc.functions, sc.tables,
                                              frozenset({"fd2_gone"})))
        self.assertEqual((v["run"], v["unresolved"]), (True, ["fd2_gone"]))


    def test_test_build_inputs(self):
        suites = ["battle/btlrng.c", "save/savechk.c"]
        paths = ["src/include/battle.h", "src/include/sub/x.h", "src/battle/battle.c",
                 "tests/testglob.c", "tests/testmain.c", "tests/battle/btlrng.c",
                 "tests/include/testharn.h", "tests/build.bat", "tests/dosbox.conf",
                 "tests/test.lnk", "tests/genbuild.py",
                 "tests/timing/fd2_x.md", "tests/emu/fd2_y.md", "tests/play/a.c",
                 "tests/_index.md", "rebuild_info/records/review/fd2_x.md", "tools/x.py"]
        self.assertEqual(U.test_build_inputs(paths, suites),
                         ["src/include/battle.h", "src/include/sub/x.h",
                          "tests/battle/btlrng.c", "tests/build.bat", "tests/dosbox.conf",
                          "tests/genbuild.py", "tests/include/testharn.h", "tests/test.lnk",
                          "tests/testglob.c", "tests/testmain.c"])
        self.assertEqual(U.test_build_inputs(["src/battle/battle.c"], suites), [])

    def test_changed_paths_and_verdict(self):
        """A prototype change in a header that a stub of tests/testglob.c no longer matches moves
        no tested function's machine code: the verdict must be RUN from the source change."""
        def git(*a):
            subprocess.run(["git", "-C", str(d)] + list(a), check=True, capture_output=True)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            git("init", "-q", "-b", "main")
            git("config", "user.email", "t@example.invalid")
            git("config", "user.name", "t")
            git("config", "core.autocrlf", "false")
            for rel in ("src/include/battle.h", "src/include/anim.h", "src/battle/battle.c",
                        "tests/testglob.c"):
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                (d / rel).write_text("char f(void);\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-q", "-m", "base")
            self.assertEqual(U.changed_paths(d), [])
            git("checkout", "-q", "-b", "rewrite/u")
            (d / "src/include/battle.h").write_text("unsigned f(void);\n", encoding="utf-8")
            (d / "src/battle/battle.c").write_text("unsigned f(void) { return 0; }\n",
                                                  encoding="utf-8")
            git("commit", "-q", "-am", "unit")                       # committed since the base
            (d / "src/include/anim.h").write_text("int g(void);\n", encoding="utf-8")  # uncommitted
            (d / "tests/include").mkdir()
            (d / "tests/include/newfix.h").write_text("\n", encoding="utf-8")       # untracked
            got = U.changed_paths(d)
            self.assertEqual(got, ["src/battle/battle.c", "src/include/anim.h",
                                   "src/include/battle.h", "tests/include/newfix.h"])
            self.assertEqual(U.changed_paths(d, "HEAD"),
                             ["src/include/anim.h", "tests/include/newfix.h"])
            with self.assertRaises(U.CC.CompareError):
                U.changed_paths(d, "no-such-commit")
            git("commit", "-q", "-am", "more")
            git("mv", "src/include/anim.h", "src/battle/anim.h")     # a move changes both paths
            self.assertIn("src/include/anim.h", U.changed_paths(d, "HEAD"))
        sc = U.Scope(frozenset({"fd2_t"}), frozenset({"fd2_t"}), frozenset(), frozenset())
        res = compare_result(f_different=["fd2_other"])
        self.assertFalse(U.check(res, sc)["run"])
        v = U.check(res, sc, U.test_build_inputs(got, []))
        self.assertTrue(v["run"])
        self.assertEqual(v["sources"], ["src/include/anim.h", "src/include/battle.h",
                                        "tests/include/newfix.h"])
        self.assertIn("  test build input changed: src/include/battle.h", U.verdict_lines(v))


class Head(unittest.TestCase):
    def setUp(self):
        # the verdicts here are about the machine code alone: whatever the checkout has changed
        # in the test build's inputs is left out
        for name, val in (("OUT", WS / "unit_scope.json"), ("changed_paths", lambda *a: [])):
            p = mock.patch.object(U, name, val)
            p.start()
            self.addCleanup(p.stop)

    @classmethod
    def setUpClass(cls):
        cls.dir = C.shared_cache.mainline_build("HEAD")
        cls.B = C.Build(cls.dir / "FD2.EXE", cls.dir / "fd2.map", "HEAD")
        cls.scope = U.scope(cls.B)

    def test_scope(self):
        sc = self.scope
        named = set()
        for p in U.suite_paths():
            named |= U.identifiers(p.read_text(encoding="utf-8"))
        self.assertTrue(sc.named)
        self.assertEqual(sc.named, {n for n in named if n in self.B.functions
                                    and U.is_game_function(n)})
        self.assertTrue(sc.named <= sc.functions)
        self.assertEqual(sc.unresolved, frozenset())
        for t in ("data_fd2_battle_item_effect_table", "data_fd2_shared_rng_seed",
                  "data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21"):
            self.assertIn(t, sc.tables)
        # every function a tested function calls is tested too
        for fn in sc.functions:
            toks, _ = self.B.function_tokens(fn)
            for _, refs in toks:
                for _, f in refs:
                    if f and f[0] == "S" and f[1][1] == 0 and f[1][0] in self.B.functions \
                            and U.is_game_function(f[1][0]):
                        self.assertIn(f[1][0], sc.functions, fn)

    def plain_byte(self, lo, hi):
        """The first address in [lo, hi) of a nonzero, non-fixup byte the EXE file holds (an
        address past an object's file data reads as 0 and has no byte to change)."""
        fix = set()
        for s in self.B.fix_sorted:
            fix.update(range(s, s + 4))
        for a in range(lo, hi):
            off = self.B.file_offset(a)
            if a not in fix and self.B.image.img[a] and off is not None \
                    and self.B.blob[off] == self.B.image.img[a]:
                return a
        return None

    def mutated(self, tag: str, addrs) -> Path:
        """compare.json of HEAD against an EXE copy with the byte at each address changed (each a
        plain_byte)."""
        d = WS / tag
        d.mkdir(parents=True, exist_ok=True)
        blob = bytearray(self.B.blob)
        for a in addrs:
            self.assertEqual(self.plain_byte(a, a + 1), a)
            blob[self.B.file_offset(a)] ^= 0xFF
        (d / "FD2.EXE").write_bytes(bytes(blob))
        shutil.copyfile(self.B.mapf, d / "fd2.map")
        self.assertEqual(C.main(["compare", str(self.dir), str(d), "--tag", "unit_scope_" + tag]),
                         1)
        return C.WS / ("unit_scope_" + tag) / "compare.json"

    def verdict(self, path: Path) -> dict:
        res = json.loads(path.read_text(encoding="utf-8"))
        return U.check(res, U.scope(U.newer_build(res)))

    def test_tested_function_changed(self):
        entry, _ = self.B.functions["fd2_get_item_effect_entry"]
        v = self.verdict(self.mutated("tested_fn", [entry]))
        self.assertTrue(v["run"])
        self.assertEqual(v["functions"], ["fd2_get_item_effect_entry"])

    def test_table_changed(self):
        # a table a tested function reads and no suite names: the pointer tables, all fixups, so
        # one pointer is aimed at the next symbol in memory (as test_code_compare's fixup
        # mutations do)
        named = set()
        for p in U.suite_paths():
            named |= U.identifiers(p.read_text(encoding="utf-8"))
        t = "data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21"
        self.assertNotIn(t, named)
        self.assertIn(t, self.scope.tables)
        M = C.Build(self.dir / "FD2.EXE", self.dir / "fd2.map", "mutated")
        lo, hi = M.data[t]
        s = M.fixups_in(lo, hi)[0]
        old = M.fix[s]
        new = next(a for a in M.sorted_addrs if a > old)
        M.fix[s] = new
        struct.pack_into("<I", M.image.img, s, new)
        M._index_fixups()
        M.invalidate(s, s + 4)
        res = C.compare(self.B, M).as_json(self.B, M)
        self.assertIn(t, res["data"]["different"])
        v = U.check(res, U.scope(M))
        self.assertTrue(v["run"])
        self.assertIn(t, v["tables"])
        # a table a suite names, changed in the EXE file, through the CLI
        named_t = "data_fd2_battle_item_effect_table"
        self.assertIn(named_t, named)
        p = self.mutated("table", [self.plain_byte(*self.B.data[named_t])])
        self.assertEqual(U.main(["check", str(p)]), 0)
        got = json.loads(U.OUT.read_text(encoding="utf-8"))
        self.assertTrue(got["run"])
        self.assertIn(named_t, got["tables"])

    def test_neither_changed(self):
        sc, B = self.scope, self.B
        fn = next(n for n in sorted(B.functions) if U.is_game_function(n) and n not in sc.functions
                  and self.plain_byte(B.functions[n][0], B.functions[n][0] + 1) is not None)
        seg = next(k for k, (lo, hi) in sorted(B.data.items())
                   if k not in sc.tables and k.startswith("data_fd2_")
                   and self.plain_byte(lo, hi) is not None)
        p = self.mutated("neither", [B.functions[fn][0], self.plain_byte(*B.data[seg])])
        res = json.loads(p.read_text(encoding="utf-8"))
        self.assertIn(fn, res["functions"]["different"])
        self.assertIn(seg, res["data"]["different"])
        v = U.check(res, U.scope(U.newer_build(res)))
        self.assertFalse(v["run"], v)
        with mock.patch.object(U, "run_build_test") as bt:
            self.assertEqual(U.main(["check", str(p), "--run"]), 0)    # SKIP
        bt.assert_not_called()
        self.assertFalse(json.loads(U.OUT.read_text(encoding="utf-8"))["run"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
