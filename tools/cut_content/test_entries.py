"""Tests of the entry roll call: every candidate has a judged record, every record rests on first-hand
evidence and every judged entry stands where a reader looks for it. Evidence is looked up in the real FD2.LE.

    python tools/cut_content/test_entries.py [-k NAME]
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import entries  # noqa: E402

FACTS = entries.Facts()
RECORD = """# C001

判斷者：agent
commit：d0c038e3f
信心：高

## 條目 C001

結論：成立
分類：殘留內容
名稱：沒有使用的密碼輸入畫面
白話：遊戲裡有一個做好的密碼畫面，但沒有地方會叫出它。

- **是什麼**：甲。
- **為什麼到不了**：乙。
- **暗示**：丙。
- **素材**：無。

## 說法與證據

| 說法 | 證據 |
| --- | --- |
| 畫面沒有呼叫者 | ghidra 0x34010 |

## 必查清單

| 項目 | 查了什麼 |
| --- | --- |
| 過場腳本 | 沒有參照 |
| 編譯器產物 | 不是 |
| 第三方呼叫者 | 沒有 |
| 「舊版」推論 | 沒有用到 |
| 數字與措辭 | 重數過 |
"""

THEME = """# 刪減與未用：程式功能

## 殘留內容

### C001 沒有使用的密碼輸入畫面

分類：殘留內容｜`fd2_a`（0x34010）

- **是什麼**：甲。
"""
INDEX = """# 刪減與未用

## 總表

| 編號 | 名稱 | 分類 | 說明 |
| --- | --- | --- | --- |
| [C001](code.md#c001-沒有使用的密碼輸入畫面) | 沒有使用的密碼輸入畫面 | 殘留內容 | 遊戲裡有一個做好的密碼畫面，但沒有地方會叫出它。 |

## 排除清單

| 編號 | 名稱 | 理由 |
| --- | --- | --- |
"""


class Folder(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, path: str, text: str) -> Path:
        f = self.root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        return f

    def record(self, *changes: tuple[str, str]) -> list[str]:
        text = RECORD
        for old, new in changes:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        return entries.record_problems(self.write("C001.md", text), FACTS)

    def assertNames(self, found: list[str], *words: str):
        self.assertEqual(len(found), len(words), found)
        for f, w in zip(found, words):
            self.assertIn(w, f)


class Record(Folder):
    def test_a_complete_record_has_no_problem(self):
        self.assertEqual(self.record(), [])

    def test_an_entry_needs_a_conclusion_a_plain_summary_and_every_point(self):
        self.assertNames(self.record(("結論：成立", "結論：大概")), "結論")
        self.assertNames(self.record(("分類：殘留內容", "分類：死資料")), "分類")
        self.assertNames(self.record(("白話：遊戲裡有一個做好的密碼畫面，但沒有地方會叫出它。\n", "")), "白話")
        self.assertNames(self.record(("- **暗示**：丙。\n", "")), "暗示")
        self.assertNames(self.record(("- **素材**：無。\n", "")), "素材")

    def test_an_entry_that_does_not_hold_needs_only_a_reason(self):
        points = RECORD[RECORD.index("- **是什麼"):RECORD.index("\n## 說法")]
        held = ("結論：成立\n分類：殘留內容", "結論：不成立")
        self.assertEqual(self.record(held, (points, "- **理由**：編譯器產物。\n")), [])
        self.assertNames(self.record(held, (points, "")), "理由")

    def test_a_record_has_the_entry_of_its_own_candidate(self):
        self.assertNames(self.record(("## 條目 C001", "## 條目 C002")), "C001")
        self.assertEqual(self.record(("## 條目 C001", "## 條目 C001a")), [])

    def test_evidence_has_to_exist_and_one_piece_be_first_hand(self):
        self.assertNames(self.record(("ghidra 0x34010 |", "ghidra 0x99999 |")), "0x99999")
        self.assertNames(self.record(("| ghidra 0x34010 |", "| |")), "沒有證據", "第一手")
        self.assertNames(self.record(("ghidra 0x34010 |", "infer 沒有找到 |")), "第一手")
        self.assertNames(self.record(("ghidra 0x34010 |", "repo program_info/battle.md |")), "第一手")

    def test_a_record_without_any_claim_has_no_evidence(self):
        self.assertNames(self.record(("| 畫面沒有呼叫者 | ghidra 0x34010 |\n", "")), "第一手")

    def test_the_five_checks_every_entry_needs_are_answered(self):
        self.assertNames(self.record(("| 編譯器產物 | 不是 |\n", "")), "編譯器產物")
        self.assertNames(self.record(("| 編譯器產物 | 不是 |\n", "| 編譯器產物 | |\n")), "編譯器產物")

    def test_a_judge_who_is_not_sure_is_followed_by_a_second_one(self):
        self.assertNames(self.record(("判斷者：agent", "判斷者：script")), "判斷者")
        self.assertNames(self.record(("信心：高\n", "")), "信心")
        self.assertNames(self.record(("信心：高", "信心：低")), "複審")
        self.assertEqual(self.record(("信心：高", "信心：低\n複審：agent，同意")), [])


class Coverage(Folder):
    """The candidates, their records and the documents that tell a reader about them."""

    def setUp(self):
        super().setUp()
        self.write(".scratch/src-ghidra-refine-run/cut_content_candidates.tsv",
                   "編號\t初步分類\t描述\t起點\t線索\t來源\t初判者\nC001\t殘留內容\t甲\t0x34010\taaaaaaaa\tx\ty\n")
        self.write("rebuild_info/records/cut_content/C001.md", RECORD)
        self.write("cut_content/code.md", THEME)
        self.write("cut_content/_index.md", INDEX)

    def found(self) -> list[str]:
        return entries.coverage_problems(self.root, FACTS)

    def assertFound(self, *words: str):
        """One of the problems is about all of these words."""
        found = self.found()
        self.assertTrue(any(all(w in f for w in words) for f in found), found)

    def test_every_candidate_has_a_record_and_every_record_a_candidate(self):
        self.write("rebuild_info/records/cut_content/C001.md", RECORD)
        self.write("rebuild_info/records/cut_content/C002.md", RECORD.replace("C001", "C002"))
        self.assertFound("C002", "候選")
        (self.root / "rebuild_info/records/cut_content/C001.md").unlink()
        self.assertFound("C001", "沒有紀錄")

    def test_a_judged_entry_stands_in_exactly_one_theme_document(self):
        self.assertEqual(self.found(), [])
        self.write("cut_content/items.md", THEME)
        self.assertFound("C001", "2 份主題檔")
        (self.root / "cut_content/items.md").unlink()
        self.write("cut_content/code.md", "# 刪減與未用：程式功能\n")
        self.assertFound("C001", "0 份主題檔")

    def test_the_theme_document_repeats_the_name_and_class_of_the_record(self):
        self.write("cut_content/code.md", THEME.replace("分類：殘留內容", "分類：空殼"))
        self.assertFound("code.md", "C001", "分類")
        self.write("cut_content/code.md", THEME.replace("C001 沒有使用的", "C001 沒人用的"))
        self.assertFound("code.md", "C001", "名稱")
        self.write("cut_content/code.md", THEME + "\n### C002 沒有判斷過\n\n分類：空殼\n")
        self.assertFound("code.md", "C002", "沒有成立")

    def test_the_index_tells_an_entry_in_the_plain_words_of_its_record(self):
        self.write("cut_content/_index.md", INDEX.replace("做好的密碼畫面", "沒做好的密碼畫面"))
        self.assertFound("總表", "C001", "白話")

    def test_the_index_lists_every_entry_where_it_belongs(self):
        self.write("cut_content/_index.md", INDEX.replace("| 殘留內容 |", "| 空殼 |"))
        self.assertFound("總表", "少了", "C001")
        self.write("cut_content/_index.md", INDEX.replace("(code.md#", "(items.md#"))
        self.assertFound("總表", "少了", "C001")
        points = RECORD[RECORD.index("- **是什麼"):RECORD.index("\n## 說法")]
        self.write("rebuild_info/records/cut_content/C001.md", RECORD.replace(
            "結論：成立\n分類：殘留內容", "結論：不成立").replace(points, "- **理由**：編譯器產物。\n"))
        self.write("cut_content/code.md", "# 刪減與未用：程式功能\n")
        self.write("cut_content/_index.md", INDEX.replace("| [C001]", "| [C009]") +
                   "| C001 | 沒有使用的密碼輸入畫面 | 編譯器產物 |\n")
        self.assertNames(self.found(), "C009")
        self.write("cut_content/_index.md", INDEX)
        self.assertFound("排除清單", "少了", "C001")


class Dossier(unittest.TestCase):
    def test_it_holds_the_candidate_and_every_clue_with_what_the_first_judge_said(self):
        clue = entries.Clue("函式層級判斷", "fd2_a", "乙沒有人讀。", "0x10001")
        entry = {"編號": "C001", "初步分類": "空殼", "描述": "甲的描述", "起點": "0x10001", "線索": clue.key}
        verdict = {"線索": clue.key, "結論": "候選", "說明": "丙的說明", "依據": "0x10002", "判斷者": "agent"}
        got = entries.dossier(entry, [clue], [verdict])
        for text in ("C001", "空殼", "甲的描述", "乙沒有人讀。", "丙的說明", "0x10002"):
            self.assertIn(text, got)


if __name__ == "__main__":
    unittest.main()
