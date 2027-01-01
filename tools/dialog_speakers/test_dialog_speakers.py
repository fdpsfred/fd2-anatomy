"""Tests of the speaker records and of the transcript decoder that uses them, on the real FDTXT.DAT.

Expected transcripts are written out here by hand; only RealRecords uses the judges' records.

    python tools/dialog_speakers/test_dialog_speakers.py [-k NAME]
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "decoders"))
import fdtxt_dialog_decoder as decoder  # noqa: E402
from speakers import (CHAR_COLUMNS, ENTRY_COLUMNS, PLACE_COLUMNS, RecordError, Speakers)  # noqa: E402
from fdtxt_parser import OPCODES, FdtxtArchive  # noqa: E402

ARCHIVE = FdtxtArchive.from_default()
SOL = "0x00\t甲\t確定\t圖\t0x1\tagent\t"
THIEF = "0x61\t乙\t確定\t圖\t0x1\tagent\t"
SLOT = "4\t2\t1\tTOP_BY_SLOT\t0x18\t丙\t確定\t0x1\tagent\t"


class Case(unittest.TestCase):
    def load(self, chars, places=(), entries=("4\t16\t4\tagent\t",)) -> Speakers:
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        for name, columns, body in (("characters.tsv", CHAR_COLUMNS, chars),
                                    ("entry_04.tsv", PLACE_COLUMNS, places),
                                    ("entries.tsv", ENTRY_COLUMNS, entries)):
            (Path(d.name) / name).write_text("\n".join(["\t".join(columns), *body]) + "\n", encoding="utf-8")
        return Speakers(ARCHIVE, Path(d.name))

    def assertProblem(self, s: Speakers, text: str) -> None:
        self.assertTrue(any(text in p for p in s.problems), s.problems)


class Records(Case):
    def test_good_records_have_no_problem(self):
        self.assertEqual(self.load([SOL, THIEF], [SLOT]).problems, [])

    def test_marker_without_a_record_is_listed(self):
        s = self.load([SOL], [SLOT])
        self.assertIn("第 4 筆第 2 頁第 2 個標記（TOP_BY_SLOT 0x19） 沒有紀錄", s.missing([4]))
        self.assertNotIn("第 4 筆第 2 頁第 1 個標記（TOP_BY_SLOT 0x18） 沒有紀錄", s.missing([4]))

    def test_slot_marker_never_uses_the_character_table(self):
        s = self.load(["0x18\t丁\t確定\t圖\t0x1\tagent\t"])
        with self.assertRaises(RecordError):
            decoder.render_page(ARCHIVE, s, 4, 2)

    def test_operand_must_match_the_game_file(self):
        self.assertProblem(self.load([SOL], [SLOT.replace("0x18", "0x17")]), "遊戲檔是 TOP_BY_SLOT 0x18")

    def test_marker_that_does_not_exist(self):
        self.assertProblem(self.load([SOL], [SLOT.replace("4\t2\t1", "4\t2\t9")]), "沒有這個標記")

    def test_duplicates(self):
        self.assertProblem(self.load([SOL, SOL]), "出現兩次")
        self.assertProblem(self.load([SOL], [SLOT, SLOT]), "出現兩次")

    def test_a_row_for_a_character_only_when_it_differs(self):
        same = "4\t6\t1\tTOP_BY_CHAR_ID\t0x61\t乙\t確定\t0x1\tagent\t"
        self.assertProblem(self.load([SOL, THIEF], [same]), "不必另寫一列")
        self.assertEqual(self.load([SOL, THIEF], [same.replace("確定", "待確認") + "原因"]).problems, [])

    def test_every_entry_was_read_by_a_judge(self):
        self.assertIn("第 4 筆沒有列在 entries.tsv：還沒有判斷者讀過整筆", self.load([SOL], entries=[]).missing([4]))
        self.assertProblem(self.load([SOL], entries=["4\t15\t4\tagent\t"]), "遊戲檔有 16 個角色編號標記、4 個欄位標記")

    def test_uncertain_needs_a_reason(self):
        self.assertProblem(self.load([SOL.replace("確定", "待確認")]), "待確認的要在 note 寫原因")

    def test_name_basis_and_judge(self):
        self.assertProblem(self.load([SOL.replace("甲", "角色0x18")]), "名稱")
        self.assertProblem(self.load([SOL.replace("甲", "END")]), "和控制碼同名")
        self.assertProblem(self.load([SOL.replace("\t0x1\t", "\t\t")]), "沒有寫依據")
        self.assertProblem(self.load([SOL.replace("agent", "script")]), "判斷者")


class ControlCodes(unittest.TestCase):
    def test_names_and_values_are_those_of_the_source(self):
        header = (HERE.parents[1] / "src" / "include" / "dialog.h").read_text(encoding="utf-8")
        body = re.search(r"enum dialog_opcode \{(.*?)\};", header, re.S).group(1)
        source = {int(v, 0) & 0xFFFF: n for n, v in re.findall(r"DIALOG_OP_(\w+)\s*=\s*(-\w+)", body)}
        self.assertEqual(len(source), 10)
        self.assertEqual({value: name for value, (name, _) in OPCODES.items()}, source)


class Transcript(Case):
    def test_page_with_names(self):
        s = self.load([SOL, THIEF, "0x04\t戊\t確定\t圖\t0x1\tagent\t"])
        self.assertEqual(decoder.render_page(ARCHIVE, s, 4, 1).split("\n")[:6], [
            "[乙]", "『你們想到賽拉村嗎？", "　你們是來幹什麼的？』", "[甲]", "『干你屁事！不要礙路！』", "[乙]"])

    def test_embedded_names_stand_within_the_text(self):
        self.assertEqual(decoder.render_page(ARCHIVE, self.load([SOL]), 0, 425),
                         "拿起[EMBED_LAST_ACTION_TEXT]，\n把[EMBED_DROP_SWAP_TEXT]放了回去！\n[END]")

    def test_line_advance_after_text_is_only_the_line_break(self):
        self.assertEqual(decoder.plain_breaks("[乙]\n甲\n[LINE_ADVANCE]\n乙\n[LINE_ADVANCE]\n[甲]\n丙\n[END]"),
                         "[乙]\n甲\n乙\n[甲]\n丙\n[END]")
        for page in ("甲\n[LINE_ADVANCE]\n[LINE_ADVANCE]\n乙", "[甲]\n[LINE_ADVANCE]\n乙",
                     "甲\n[LINE_ADVANCE]\n[PAGE_BREAK]\n乙", "甲\n[LINE_ADVANCE]\n[END]"):
            with self.subTest(page=page):
                self.assertEqual(decoder.plain_breaks(page), page)

    def test_a_place_row_overrides_the_character_table(self):
        s = self.load([SOL, THIEF], ["4\t6\t1\tTOP_BY_CHAR_ID\t0x61\t己\t確定\t0x1\tagent\t"])
        self.assertEqual(decoder.render_page(ARCHIVE, s, 4, 6), "[己]\n『哇‥啊‥‥！』\n[END]")

    def test_rewrite_touches_only_the_blocks(self):
        chars = [SOL, "0x01\t庚\t確定\t圖\t0x1\tagent\t", "0x04\t戊\t確定\t圖\t0x1\tagent\t",
                 "0x08\t辛\t確定\t圖\t0x1\tagent\t", THIEF, "0x66\t壬\t確定\t圖\t0x1\tagent\t"]
        s = self.load(chars, [SLOT] + [f"4\t2\t{n}\tTOP_BY_SLOT\t0x{0x17 + n:02X}\t丙\t確定\t0x1\tagent\t"
                                       for n in (2, 3, 4)])
        doc = "# T\n\n## 對話\n\n說明\n\n" + "".join(
            f"### Page {p} (註)\n\n```text\n舊\n```\n\n" for p in range(7)) + "```text\n不是對話\n```\n"
        new, diffs = decoder.rewrite(ARCHIVE, s, "chapters/chapter_04.md", doc)
        self.assertEqual(len(diffs), 7)
        self.assertTrue(new.startswith("# T\n\n## 對話\n\n說明\n\n### Page 0 (註)\n\n```text\n[辛]\n"))
        self.assertTrue(new.endswith("### Page 6 (註)\n\n```text\n[乙]\n『哇‥啊‥‥！』\n[END]\n```\n\n"
                                     "```text\n不是對話\n```\n"))
        self.assertEqual(decoder.rewrite(ARCHIVE, s, "chapters/chapter_04.md", new), (new, []))
        with self.assertRaisesRegex(ValueError, "缺 第 4 筆第 6 頁"):
            decoder.rewrite(ARCHIVE, s, "chapters/chapter_04.md", new.replace("### Page 6", "### 第 6 頁"))


    def test_an_unclosed_block_is_named(self):
        s = self.load([SOL])
        for after in ("", "說明\n\n```c\nx\n```\n", "### Page 1\n\n```\n"):
            with self.subTest(after=after), self.assertRaisesRegex(ValueError, "沒有結尾"):
                decoder.rewrite(ARCHIVE, s, "chapters/chapter_04.md", "### Page 0\n\n```text\n舊\n" + after)


class RealRecords(unittest.TestCase):
    def test_every_marker_is_covered(self):
        s = Speakers(ARCHIVE)
        self.assertEqual(s.problems, [])
        self.assertEqual(s.missing(range(ARCHIVE.entry_count)), [])

    def test_documents_are_up_to_date(self):
        r = subprocess.run([sys.executable, decoder.__file__, "--check", "--all"], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-2000:])


if __name__ == "__main__":
    unittest.main()
