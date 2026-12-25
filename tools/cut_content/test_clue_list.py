"""Tests of the clue list: every source is read when the tool runs, every clue is in one bucket and
every clue needs a verdict. Sources are small folders laid out like the repo, and the repo itself.

    python tools/cut_content/test_clue_list.py [-k NAME]
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clue_list  # noqa: E402

RUN = ".scratch/src-ghidra-refine-run/"
FUNCTIONS = "rebuild_info/records/functions/"


class Folder(unittest.TestCase):
    """A repo-like folder holding only the files a test writes."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, path: str, text: str) -> None:
        f = self.root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def texts(self) -> list[str]:
        return [c.text for c in clue_list.collect(self.root)]


class Sources(Folder):
    def test_every_trace_candidate_of_a_function_record_is_a_clue(self):
        self.write(FUNCTIONS + "fd2_a.md", "# fd2_a\n\n## 計算類函式\n- 否：甲。依據：00010000\n\n## 痕跡候選\n"
                   "- 乙沒有人讀。依據：00010001\n- 丙走不到。依據：00010002\n\n## 只以位址傳出的堆疊實體\n- 無。依據：00010000\n")
        self.write(FUNCTIONS + "fd2_b.md", "# fd2_b\n\n## 痕跡候選\n- 無：都走得到。依據：00010003\n")
        got = clue_list.collect(self.root)
        self.assertEqual([c.text for c in got], ["乙沒有人讀。依據：00010001", "丙走不到。依據：00010002"])
        self.assertEqual({c.where for c in got}, {"fd2_a"})

    def test_main_has_a_record_too(self):
        self.write(FUNCTIONS + "main.md", "## 痕跡候選\n- 甲。依據：00025bf4\n")
        self.write(FUNCTIONS + "_index.md", "## 痕跡候選\n- 說明\n")
        self.assertEqual(self.texts(), ["甲。依據：00025bf4"])

    def test_follow_ups_given_to_ticket_43_are_clues(self):
        self.write(RUN + "phase1_followups.tsv", "n\tunit\ttickets\ttext\n1\tfd2_a\t36\t甲\n2\tfd2_b\t36,43\t乙\n"
                   "3\tfd2_c\t43\t丙\n4\tfd2_d\t143\t丁\n")
        got = clue_list.collect(self.root)
        self.assertEqual([(c.where, c.text) for c in got], [("fd2_b", "乙"), ("fd2_c", "丙")])

    def test_handed_over_items_of_a_design_record_that_speak_of_a_trace_are_clues(self):
        self.write("rebuild_info/records/data/object2_x.md", "## 決定\n- 沒有任何引用，但不在交出的事項。\n\n## 交出的事項\n\n"
                   "- 給 rest_x：這是 0x18。\n- 0x502C5 沒有任何引用。\n  - 前後都有人用。\n1. 0x51A93 的分支走不到。\n\n## 套用\n")
        got = clue_list.collect(self.root)
        self.assertEqual([c.text for c in got], ["0x502C5 沒有任何引用。\n  - 前後都有人用。", "0x51A93 的分支走不到。"])
        self.assertEqual([x.text for x in clue_list.passed_over(self.root)], ["給 rest_x：這是 0x18。"])

    def test_clues_handed_over_in_the_comments_of_ticket_68(self):
        self.write(RUN + "issues/68-cut-content-clue-list.md", "# 68\n\n- 第 1 張交接：不在 Comments。\n\n## Comments\n\n"
                   "- 第 28 張交接：甲。\n- 第 60 張第二批交接（線索）：乙\n\"。\n- 結論：丙。\n")
        self.assertEqual(self.texts(), ["第 28 張交接：甲。", "第 60 張第二批交接（線索）：乙\n\"。"])

    def test_data_clues_and_added_clues_keep_their_address(self):
        head = "來源\t函式或資料\t位址\t原文\t資源種類\t狀態\n"
        self.write(RUN + "cut_content_clues.tsv", head + "第 69 張\tTAI.DAT\tTAI.DAT+0x10\t\"「\"\"甲」\"\t戰鬥平台\t零引用\n")
        self.write(RUN + "cut_content_added_clues.tsv", "來源\t函式或資料\t位址\t原文\nfdps C5\tfd2_a\t0x12345\t乙\n")
        got = [(c.source, c.where, c.address, c.text) for c in clue_list.collect(self.root)]
        self.assertEqual(got, [("第 69 張", "TAI.DAT", "TAI.DAT+0x10", '「"甲」（戰鬥平台，零引用）'),
                               ("fdps C5", "fd2_a", "0x12345", "乙")])


class Program(unittest.TestCase):
    """What only FD2.LE can tell (Ghidra has it open)."""

    @classmethod
    def setUpClass(cls):
        cls.book = clue_list.ClueBook()

    def test_functions_the_game_cannot_run_are_clues(self):
        """0x212b9 has no caller, only its twin 0x21227 is called; the event handler of slot 0x55 sits in
        the dispatch table but no chapter triggers it."""
        got = {c.where: c for c in clue_list.unreached(self.book.survey)}
        self.assertEqual(got["fd2_execute_offensive_targeted_spell_variant_b"].address, "0x212b9")
        self.assertIn("沒有任何呼叫、跳躍或指標指到它", got["fd2_execute_offensive_targeted_spell_variant_b"].text)
        self.assertIn("0x51ce5", got["fd2_chapter_event_handler_55__unref_sentinel"].text)
        self.assertNotIn("fd2_execute_offensive_targeted_spell", got)
        self.assertNotIn("fd2_chapter_01_end", got)

    def test_clues_about_one_function_or_data_object_share_a_bucket(self):
        clue = clue_list.Clue
        got = self.book.buckets([
            clue("函式層級判斷", "fd2_noop_ret_pad", "沒有呼叫者。依據：0004e915"),
            clue("第 1 階段後續事項第 9 則", "fd2_blit_sprite_scaled_with_skip", "0x4E915 只有一條 RET。"),
            clue("設計紀錄「交出的事項」", "object2_x", "給 `x`：`data_fd2_battle_pathfind_move_cost_table_ptr` 沒有讀取。"),
            clue("第 69 張", "FD2.LE 的資料物件", "只有寫入", "0x6006a"),
            clue("第 69 張", "FD2.LE 的資料物件", "零引用", "0x502c5"),
            clue("設計紀錄「交出的事項」", "object2_x", "0x502C5 起沒有任何引用。"),
            clue("第 69 張", "TAI.DAT", "空的", "TAI.DAT+0x10"),
        ])
        self.assertEqual({b: len(cs) for b, cs in got.items()},
                         {"fd2_noop_ret_pad": 2, "data_fd2_battle_pathfind_move_cost_table_ptr": 2, "0x502c5": 2,
                          "TAI.DAT": 1})

    def test_a_changed_source_gives_another_clue_key(self):
        """Verdicts are kept by key, so a changed clue has none any more."""
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / FUNCTIONS / "main.md"
            f.parent.mkdir(parents=True)
            keys = []
            for text in ("甲。", "甲。", "乙。"):
                f.write_text(f"## 痕跡候選\n- {text}\n", encoding="utf-8")
                keys.append(clue_list.ClueBook(self.book.survey, Path(tmp)).all_buckets()["main"][0].key)
        self.assertEqual(keys[0], keys[1])
        self.assertNotEqual(keys[0], keys[2])

    def test_related_clues_of_other_buckets_are_pointed_out(self):
        """Item 0xc is ITEM_KNIFE and page 0xc1 of the game text is its name (page = id + 0xb5, 0x1857b);
        form 0x4a has its name on page 0x4b and the same number in DATO.DAT."""
        clue = clue_list.Clue
        item = clue("第 69 張", "data_fd2_battle_item_effect_table", "道具 0x0c ITEM_KNIFE：查過", "0x603c1")
        name = clue("第 69 張", "FDTXT.DAT 的頁", "全遊戲文字第 0xc1 頁：查過（「小刀」）", "FDTXT.DAT+0xa9e")
        form = clue("第 69 張", "單位形態（角色、敵兵、友軍）", "形態 0x4a UNIT_DEMON_UNUSED：查過", "0x61b35")
        face = clue("第 69 張", "DATO.DAT 的頭像與表情", "頭像 0x4a 的表情 0x0-0x3：查過", "DATO.DAT+0x118c13")
        demon = clue("第 69 張", "FDTXT.DAT 的頁", "全遊戲文字第 0x4b 頁：查過（「惡魔」）", "FDTXT.DAT+0x760")
        stage = clue("第 69 張", "FDTXT.DAT 的頁", "地圖 5 的文字第 0xc1 頁：查過", "FDTXT.DAT+0x9000")
        dead = clue("原版走不到的函式", "fd2_noop_ret_pad", "走不到", "0x4e915")
        user = clue("第 69 張", "FD2.LE 的資料物件", "只有 fd2_noop_ret_pad 0x4e915 用", "0x502c5")
        got = self.book.related([item, name, form, face, demon, stage, dead, user])
        self.assertEqual({k: set(v) for k, v in got.items() if v},
                         {item: {name}, name: {item}, form: {face, demon}, face: {form, demon}, demon: {form, face},
                          dead: {user}, user: {dead}})

    def test_race_name_pages_are_not_form_names(self):
        """Page 0x8c is the first race name, not the name of form 0x8b."""
        clue = clue_list.Clue
        page = clue("第 69 張", "FDTXT.DAT 的頁", "全遊戲文字第 0x8c 頁：查過", "FDTXT.DAT+0x900")
        form = clue("第 69 張", "單位形態（角色、敵兵、友軍）", "形態 0x8b：查過", "FDICON.B24+0x9846a")
        self.assertEqual(self.book.related([page, form]), {page: [], form: []})

    def test_batches_hold_every_bucket_once_and_stay_within_the_limit(self):
        got = self.book.batches(self.book.all_buckets())
        names = [n for b in got for n in b]
        self.assertEqual(sorted(names), sorted(self.book.all_buckets()))
        self.assertLessEqual(max(len(b) for b in got), clue_list.MAX_BUCKETS)
        where = {n: i for i, b in enumerate(got) for n in b}
        # neighbours; the limit on the clues of a batch may still fall between them
        for first, second in (("data_fd2_battle_item_effect_table", "FDTXT.DAT 的頁"), ("fd2_chapter_01_init", "fd2_chapter_08_init")):
            self.assertIn(where[second] - where[first], (0, 1))

    def test_a_function_belongs_to_the_folder_that_defines_it(self):
        """Headers define nothing: status.h declares fd2_run_status_screen_member_menu, status.c has it."""
        self.assertEqual(self.book.subsystem("fd2_run_status_screen_member_menu"), "ui_menu")

    def test_work_sheets_hold_the_clues_without_a_verdict(self):
        """Rerunning after a break hands out only what is left; each sheet shows the related clues."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / FUNCTIONS).mkdir(parents=True)
            (root / FUNCTIONS / "main.md").write_text("## 痕跡候選\n- 甲。\n- 乙，見 fd2_noop_ret_pad。\n", encoding="utf-8")
            book = clue_list.ClueBook(self.book.survey, root)
            first, second = book.all_buckets()["main"]
            judged = root / RUN / "cut_content_judged"
            judged.mkdir(parents=True)
            (judged / "01.tsv").write_text("線索\t結論\n" + first.key + "\t排除\n", encoding="utf-8")
            sheets = book.write_batches(root / "out")
            text = "".join(f.read_text(encoding="utf-8") for f in sheets)
            pad = book.all_buckets()["fd2_noop_ret_pad"][0]
            self.assertNotIn(first.key, text)
            self.assertIn(f"### {second.key}", text)
            self.assertIn(f"相關線索 {pad.key}（fd2_noop_ret_pad）", text.split(f"### {second.key}")[1].split("###")[0])


class Repo(unittest.TestCase):
    """The checkout as it is now."""

    @classmethod
    def setUpClass(cls):
        cls.book = clue_list.ClueBook()
        cls.placed = [c for cs in cls.book.all_buckets().values() for c in cs]

    def test_every_candidate_line_and_every_follow_up_is_in_one_bucket(self):
        texts = [c.text for c in self.placed]
        want = []
        for f in (clue_list.REPO / FUNCTIONS).glob("*.md"):
            lines = iter(f.read_text(encoding="utf-8").splitlines())
            for _ in iter(lambda: next(lines, "## 痕跡候選"), "## 痕跡候選"):
                pass
            for line in iter(lambda: next(lines, "## "), None):
                if line.startswith("## "):
                    break
                if line.startswith("- ") and line[2:4] not in ("無。", "無：", "無，"):
                    want.append(line[2:])
        self.assertGreater(len(want), 600)
        for line in (clue_list.REPO / RUN / "phase1_followups.tsv").read_text(encoding="utf-8").splitlines():
            if "43" in line.split("\t")[2].split(","):
                want.append(line.split("\t")[3])
        self.assertEqual([w for w in want if texts.count(w) != 1], [])


class Verdicts(unittest.TestCase):
    """problems(): what is missing between the clues, the verdicts and the entries."""

    A, B = clue_list.Clue("s", "fd2_a", "甲"), clue_list.Clue("s", "fd2_b", "乙")

    def verdict(self, clue, **other):
        return {"線索": clue.key, "結論": "排除", "條目": "", "初步分類": "", "說明": "理由", "依據": "0x12345",
                "判斷者": "agent 1", **other}

    def problems(self, verdicts, entries=()):
        return clue_list.problems([self.A, self.B], list(verdicts), list(entries))

    def test_every_clue_needs_a_verdict_with_a_reason_and_an_address(self):
        self.assertEqual(self.problems([self.verdict(self.A), self.verdict(self.B)]), [])
        self.assertIn(self.B.key, self.problems([self.verdict(self.A)])[0])
        for other in ({"說明": ""}, {"依據": "看過了"}, {"判斷者": ""}, {"結論": "待查"}, {"線索": "00000000"}):
            with self.subTest(other):
                self.assertNotEqual(self.problems([self.verdict(self.A, **other), self.verdict(self.A), self.verdict(self.B)]), [])
        self.assertEqual(self.problems([self.verdict(self.A, 依據="TAI.DAT+0x10"), self.verdict(self.B)]), [])

    def test_entries_and_candidate_verdicts_name_the_same_clues(self):
        yes = self.verdict(self.A, 結論="候選", 初步分類="空殼")
        entry = {"編號": "1", "初步分類": "空殼", "描述": "甲是什麼", "起點": "0x12345", "線索": self.A.key}
        rest = self.verdict(self.B)
        self.assertEqual(self.problems([yes, rest], [entry]), [])
        self.assertNotEqual(self.problems([yes, rest]), [])                                       # in no entry
        self.assertNotEqual(self.problems([yes, rest], [{**entry, "線索": f"{self.A.key}、{self.B.key}"}]), [])
        self.assertNotEqual(self.problems([yes, rest], [{**entry, "初步分類": "其他"}]), [])
        self.assertNotEqual(self.problems([yes, rest], [{**entry, "描述": ""}]), [])
        self.assertNotEqual(self.problems([yes, rest], [{**entry, "起點": "某處"}]), [])
        self.assertNotEqual(self.problems([yes, rest], [entry, entry]), [])                       # number used twice
        self.assertNotEqual(self.problems([{**yes, "初步分類": "不知道"}, rest], [entry]), [])

    def test_an_entry_gets_its_sources_and_judges_from_its_clues(self):
        a = clue_list.Clue("第 69 張", "TAI.DAT", "甲", "TAI.DAT+0x10")
        b = clue_list.Clue("函式層級判斷", "fd2_b", "乙。依據：00012345, 00012350")
        got = clue_list.fill({"編號": "1", "線索": f"{a.key}、{b.key}"}, [a, b],
                             [self.verdict(a, 結論="候選"), self.verdict(b, 結論="候選", 判斷者="agent 2")])
        self.assertEqual(got["來源"], "第 69 張：TAI.DAT（TAI.DAT+0x10）；函式層級判斷：fd2_b（0x12345、0x12350）")
        self.assertEqual(got["初判者"], "agent 1、agent 2")


if __name__ == "__main__":
    unittest.main()
