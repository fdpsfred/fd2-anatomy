"""Tests of the roll call, on the real FDTXT.DAT, FD2.EXE and Ghidra program.

Seam: rollcall.problems(folder of records, groups to check). Expected values are written by hand.

    python tools/shown_text/test_shown_text.py [-k NAME]
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rollcall  # noqa: E402

HEAD = "key\tverdict\twhere\tcondition\tcase\tevidence\tcut\tjudge\tcommit\tnote"
ROW = "會顯示\t開場\t開新遊戲\t序章\tghidra 0x3231B fd2_chapter_01_init\t\tagent\te96ba014b\t"


class RollCall(unittest.TestCase):
    """Entry 33 has six pages, 0 to 5, all with words."""

    def found(self, *rows: str, group="33", head=HEAD) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / rollcall.file_name(group)).write_text("\n".join([head, *rows]) + "\n", encoding="utf-8")
            return rollcall.problems(Path(d), [group])

    def pages(self, **other: str) -> list[str]:
        return [f"{p}\t{other.get(f'p{p}', ROW)}" for p in range(6)]

    def test_page_without_a_record_is_listed(self):
        self.assertEqual(self.found(*self.pages()), [])
        self.assertEqual(self.found(*self.pages()[:5]), ["entry_33.tsv：沒有 5 的判定"])

    def test_record_of_a_page_the_game_does_not_have_or_has_once(self):
        self.assertEqual(self.found(*self.pages(), f"6\t{ROW}", f"0\t{ROW}"),
                         ["entry_33.tsv:8：遊戲沒有 6", "entry_33.tsv:9：0 出現兩次"])

    def test_verdict_is_known_and_fits_whether_the_page_has_words(self):
        self.assertEqual(self.found(*self.pages(p2=ROW.replace("會顯示", "大概會"))),
                         ["entry_33.tsv:4：verdict 不是會顯示、部分不顯示、不會顯示、空白"])
        self.assertEqual(self.found(*self.pages(p2=ROW.replace("會顯示", "空白"))),
                         ["entry_33.tsv:4：這一頁有字，不是空白"])

    def test_a_page_without_words_is_called_empty(self):
        rows = [f"{p}\t{ROW}" for p in range(661)]
        bad = self.found(*rows, group="00")
        self.assertIn("entry_00.tsv:35：這一頁沒有字，要寫空白", bad)
        self.assertIn("entry_00.tsv:179：這一頁沒有字，要寫空白", bad)    # two blank characters

    def test_every_question_is_answered_by_a_judge(self):
        self.assertEqual(self.found(*self.pages(p0="會顯示\t開場\t\t\tghidra 0x3231B\t\tscript\te96ba014b\t")),
                         ["entry_33.tsv:2：沒有寫 condition", "entry_33.tsv:2：沒有寫 case",
                          "entry_33.tsv:2：judge 是空的或 script"])
        self.assertEqual(self.found(*self.pages(p0=ROW.replace("開場", " ").replace("e96ba014b", ""))),
                         ["entry_33.tsv:2：沒有寫 where", "entry_33.tsv:2：沒有寫 commit"])

    def test_evidence_must_exist_and_one_item_must_be_first_hand(self):
        row = "會顯示\t開場\t開新遊戲\t序章\t{}\t\tagent\te96ba014b\t"
        bad = self.found(*self.pages(p0=row.format("ghidra 0x3231B fd2_chapter_02_init"), p1=row.format("infer 像是")))
        self.assertEqual(bad, ["entry_33.tsv:2：0x3231B 不在 fd2_chapter_02_init 之內",
                               "entry_33.tsv:3：沒有第一手證據（src、ghidra、data、run）"])

    def test_a_text_that_is_not_shown_names_its_cut_content_entry(self):
        hidden = ROW.replace("會顯示", "不會顯示").replace("\t\tagent", "\t{}\tagent")
        self.assertEqual(self.found(*self.pages(p0=hidden.format(""), p1=hidden.format("C036"), p2=hidden.format("C999"))),
                         ["entry_33.tsv:2：沒有寫收在 cut_content/ 的哪一條", "entry_33.tsv:4：cut_content/ 沒有 C999 的紀錄"])

    def test_a_text_that_is_shown_names_no_entry(self):
        self.assertEqual(self.found(*self.pages(p0=ROW.replace("\t\tagent", "\tC036\tagent"))),
                         ["entry_33.tsv:2：會顯示、空白或不是給玩家的文字不寫 cut"])

    def test_strings_of_the_program_are_covered_too(self):
        bad = self.found("0x50018\t不是給玩家的文字\t讀檔\t讀檔\t開檔的模式\tghidra 0x50018\t\tagent\te96ba014b\t", group="exe")
        self.assertIn("exe.tsv：沒有 0x50004 的判定", bad)              # " Out of Memory !!!"
        self.assertIn("exe.tsv：沒有 0x502c5 的判定", bad)              # "Sorry your password is wrong !!!"
        self.assertIn("exe.tsv：沒有 0x3c965 的判定", bad)              # Watcom's copyright, in code, not typed in Ghidra
        self.assertIn("exe.tsv：沒有 FD2.EXE+0x2536 的判定", bad)       # "Stub exec failed:", before the LE header
        self.assertFalse([b for b in bad if "沒有" not in b or "0x50018" in b])

    def test_a_missing_file_or_a_wrong_table_is_a_problem(self):
        self.assertEqual(self.found(head=HEAD.replace("judge\t", "")),
                         ["entry_33.tsv：第一行要是欄名 " + " ".join(HEAD.split("\t"))])
        self.assertEqual(self.found(*self.pages()[:5], "5\t會顯示"), ["entry_33.tsv:7：要有 10 欄"])
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(rollcall.problems(Path(d), ["33"]), ["entry_33.tsv：沒有這個檔"])
            (Path(d) / "entry_33.tsv").touch()
            self.assertEqual(rollcall.problems(Path(d), ["33"]),
                             ["entry_33.tsv：第一行要是欄名 " + " ".join(HEAD.split("\t"))])

    def test_command_counts_the_verdicts_of_the_real_records(self):
        done = subprocess.run([sys.executable, rollcall.__file__, "--group", "33"], capture_output=True, encoding="utf-8")
        self.assertEqual((done.returncode, done.stdout.splitlines()[-1]), (0, "6 個文字，0 個問題：會顯示 6"))


if __name__ == "__main__":
    unittest.main()
