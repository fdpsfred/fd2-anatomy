"""Tests of tools/data_comments/ (Ghidra open with FD2.LE; the program is not changed).

    python tools/data_comments/test_data_comments.py

Works in workspace/data_comments_test/, emptied first; never touches the units of a run.
"""
from __future__ import annotations

import json
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_comments as dc  # noqa: E402
ga = dc.ga
TEST = dc.REPO / "workspace" / "data_comments_test"


class Live(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)
        ga.collect(TEST / "facts", data_only=True)
        cls.st = ga.parse_src().types
        cls.src, cls.other = dc.items(TEST / "facts", cls.st)
        cls.known = {i["name"] for i in cls.src + cls.other}

    def facts(self):
        ga.collect(TEST / "after", data_only=True)
        return [(TEST / d / n).read_bytes() for n in ga.DATA_FACT_FILES for d in ("facts", "after")]

    def test_every_item_once(self):
        units = dc.make_units(self.src, self.other)
        got = [i["addr"] for d in units.values() for i in d["items"]]
        self.assertEqual(sorted(got), sorted(i["addr"] for i in self.src + self.other))
        self.assertEqual(len(got), len(set(got)))
        files = [{i["path"] for i in d["items"]} for d in units.values() if d["kind"] == "src"]
        self.assertEqual(sum(map(len, files)), len(set().union(*files)), "a file belongs to one unit")
        self.assertEqual({i["name"] for i in self.src}, set(ga.global_headers(self.st)))
        commented = {r["addr"] for r in ga.read_facts_tsv(TEST / "facts" / "data_comments.tsv")
                     if r["data"] != "code"}
        self.assertLessEqual(commented, set(got))

    def test_references(self):
        i = next(i for i in self.src if i["name"] == "data_fd2_chapter_cutscene_event_state")
        a = int(i["addr"], 16)
        (TEST / "r.txt").write_text(f"{a:08x} {a + 3:08x}\n", encoding="utf-8")
        dc.script("DataRefs.java", f"{(TEST / 'r.txt').as_posix()} {(TEST / 'r.tsv').as_posix()}")
        rows = ga.read_facts_tsv(TEST / "r.tsv")
        self.assertIn(("000138cc", "fd2_cutscene_event_trigger"), {(r["from"], r["func"]) for r in rows})

    def run_ops(self, text: str) -> str:
        (TEST / "ops.tsv").write_text(text, encoding="utf-8", newline="\n")
        return dc.script("DataCommentApply.java", f"{(TEST / 'ops.tsv').as_posix()} trial")

    def test_trial_changes_nothing(self):
        a = self.src[0]["addr"]
        self.assertIn("mode=trial changes=", self.run_ops(f"data\t{a}\tx\\ny\\\\\n"))
        b = self.facts()
        self.assertEqual(b[0], b[1])

    def test_bad_target_is_an_error(self):
        for line in ("data\t00010011\tx\n", "code\t00053afb\tx\n", "code\t00010010\tx\n", "data\t00053afb\n"):
            with self.assertRaises(RuntimeError, msg=line):
                self.run_ops(f"data\t{self.src[0]['addr']}\tchanged\n" + line)
        b = self.facts()
        self.assertEqual(b[0], b[1])


class Rules(unittest.TestCase):
    def test_check_text(self):
        known = {"data_ail_x"}
        self.assertEqual(dc.check_text("data_ail_x", "00053afb", "data_ail_x @ 0x53AFB\n\nText.", known), [])
        for bad in ("data_ail_x @ 0x53afb\n\nText.", "data_ail_x @ 0x53AFB", "data_ail_x @ 0x53AFB\nText.",
                    "data_ail_x @ 0x53AFB\n\nPool: ail.", "data_ail_x @ 0x53AFB\n\n" + "a" * 101, "data_ail_x @ 0x53AFB\n\nSee data_ail_gone."):
            self.assertNotEqual(dc.check_text("data_ail_x", "00053afb", bad, known), [], bad)

    def test_set_extern(self):
        f = dc.set_extern
        self.assertEqual(f("a\nextern int x;   /* 0x1 old */\nb", "x", "0x1"), "a\nextern int x;   /* 0x1 */\nb")
        self.assertEqual(f("extern uint8 x[3]; /* enum facing */ /* 0x1 */", "x", "0x1  t"),
                         "extern uint8 x[3]; /* enum facing */ /* 0x1  t */")
        self.assertEqual(f("extern int x;", "x", "0x1"), "extern int x; /* 0x1 */")
        self.assertRaises(ValueError, f, "extern int xy;", "x", "0x1")

    def test_code_tokens(self):
        self.assertEqual(dc.code_tokens("/* a */ int x; // b\n"), dc.code_tokens("int\nx;"))
        self.assertNotEqual(dc.code_tokens("int x;"), dc.code_tokens("int y;"))

    def test_check_ghidra_unit(self):
        work, dc.WORK = dc.WORK, TEST / "w"
        self.addCleanup(setattr, dc, "WORK", work)
        shutil.rmtree(dc.WORK, ignore_errors=True)
        (dc.WORK / "answers").mkdir(parents=True)
        def item(a, n, w="data"):
            return {"addr": a, "name": n, "type": "", "where": w}
        (dc.WORK / "units.json").write_text(json.dumps({"g01": {"kind": "ghidra", "items": [
            item("00050001", "data_ail_x"), item("00050002", "data_ail_string_s"),
            item("00050003", "", "stray"), item("00010001", "", "code")]}}), encoding="utf-8")
        known, dc.known_names = dc.known_names, lambda: {"data_ail_x", "data_ail_string_s"}
        self.addCleanup(setattr, dc, "known_names", known)
        def errs(plates):
            (dc.WORK / "answers" / "g01.json").write_text(json.dumps({"plates": plates}), encoding="utf-8")
            return dc.check("g01")
        good = {"00050001": "data_ail_x @ 0x50001\n\nFact.", "00050003": None, "00010001": None}
        self.assertEqual(errs(good), [])
        self.assertEqual(len(errs({})), 3)
        for a, t in (("00050002", "x"), ("00050003", "x"), ("00010001", "Phase G"), ("00050009", "x"),
                     ("00050001", " ")):
            self.assertEqual(len(errs({**good, a: t})), 1, a)


if __name__ == "__main__":
    unittest.main(verbosity=2)
