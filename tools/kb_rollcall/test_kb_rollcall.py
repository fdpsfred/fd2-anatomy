"""Tests of the knowledge-base roll call and its two comparison tools, on copies of real documents.

    python tools/kb_rollcall/test_kb_rollcall.py [-k NAME]

Needs Ghidra with FD2.LE open (127.0.0.1:8089) and the real game files; about 40 s. The
documents are taken from the commit BASE, so later corrections of the knowledge base do not change
what is tested. Copies and records are written to workspace/kb_rollcall/test/, emptied first.
"""
from __future__ import annotations

import contextlib
import io
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kb_rollcall as kb  # noqa: E402
from compare_cli import run_rule  # noqa: E402
from facts import OUT, REPO, Facts, git  # noqa: E402
from kb_doc import Doc, Rule, read_record  # noqa: E402
import tomllib  # noqa: E402

BASE = "44294ceb7"
LAYOUT_BASE = "cfad94b41"   # the last fdfield.md with the table GameFileTable compares
WORK = OUT / "test"
CHAPTER, TABLE, SPELLS, ITEMS = "chapters/chapter_04.md", "assets/tables/spell_effect.md", "assets/spells.md", "assets/items.md"
CLAIMS = "| 說法 | 證據 | 結論 | 說明 |\n| --- | --- | --- | --- |\n"
PAGE = r"block = 'Page (?P<page>\d+)'"
DIALOGUE = f'kind = "text"\nbasis = "測試"\nfile = "FDTXT.DAT"\nentry = 4\nheading = "對話"\n{PAGE}\n'
ATTACK_SPELLS = r'''
kind = "table"
basis = "table.h 的 struct spell_effect；名稱是 FDTXT 第 0 筆第 0x1B9 頁起"
heading = "1. 攻擊法術"
index = '[text(0x1B9 + k) for k in range(count)].index(cells[0])'
indexes = '[*range(0x0D), 0x20]'
[source]
symbol = "data_fd2_battle_spell_effect_table"
[columns]
"#1" = 'text(0x1B9 + i)'
"距離" = 'e.cast_range'
"範圍" = 'e.area'
"MP" = 'e.mp_cost'
"基礎傷害" = 'e.damage'
"實際傷害" = 'f"{e.damage * 9 // 10}-{e.damage * 9 // 10 + 99 * e.damage // 1000}"'
'命中率 ~ ^(\d+)%' = 'e.hit_rate'
'''
ITEM_EFFECTS = r'''
kind = "table"
basis = "table.h 的 struct item_effect"
heading = "完整裝備一覽 (0x00..0xD6)"
index = 'int(cell["編號"], 16)'
indexes = '[k for k in range(count) if k not in (0x7D, 0x7E) and text(0xB5 + k)]'
[source]
symbol = "data_fd2_battle_item_effect_table"
[columns]
"編號" = 'f"{i:02X}"'
'功用與增值 ~ (?:^|  )AP (\d+)' = 'e.ap or ""'
'功用與增值 ~ HIT (\d+)' = 'e.ht or ""'
'功用與增值 ~ (?:^|  )DP (\d+)' = 'e.dp or ""'
'功用與增值 ~ EV (\d+)' = 'e.ev or ""'
[skip]
"物品" = "名稱依專有名詞對照表另外核對"
'''
FACTS = Facts()


def setUpModule():
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True, exist_ok=True)
    FACTS.ghidra                                       # one export for all tests


class Case(unittest.TestCase):
    """A copy of one real document and a complete record for it."""
    path = CHAPTER
    rules: dict[str, str] = {"對話": DIALOGUE}
    exempt: tuple[str, ...] = ()

    def setUp(self):
        self.root = WORK / self.id().split(".", 1)[-1]
        self.docs, self.records = self.root / "docs", self.root / "records"
        for d in (self.docs, self.records):
            (d / self.path).parent.mkdir(parents=True, exist_ok=True)
        self.doc = self.docs / self.path
        self.record = self.records / self.path
        self.doc.write_text(git("show", f"{BASE}:{self.path}"), encoding="utf-8", newline="\n")
        self.write_record()

    def write_record(self):
        """What a judge would write: a segment per block of lines, the compared lines as one segment."""
        doc = Doc.read(self.doc)
        out = [f"# {self.path}", "", "判斷者：test", f"commit：{BASE}", ""]
        taken = set()
        for name, toml in self.rules.items():
            o = run_rule(doc, Rule(name, 0, tomllib.loads(toml)), FACTS)
            taken |= o.lines
            out += [f"## L{min(o.lines)}-{max(o.lines)}", "", CLAIMS + f"| 與遊戲檔相同 | compare {name} | 保留 | |"]
            if o.by_hand:
                out.append("| 其餘文字 | ghidra 0x10C50 fd2_init_runtime_char_for_battle | 保留 | |")
            out.append("")
        for a, b in kb.runs([n for n in doc.content_lines() if n not in taken]):
            out += [f"## L{a}-{b}", "", CLAIMS + f"| 第 {a} 行起的說法 \\| 測試 | src src/table/btltab.c:1-20 | 保留 | |", ""]
        if self.exempt:
            out += ["## 引用例外", "", "| 引用 | 理由 |", "| --- | --- |", *(f"| {e} | 測試 |" for e in self.exempt), ""]
        for name, toml in self.rules.items():
            out += [f"## 比對 {name}", "", "```toml", toml.strip(), "```", ""]
        self.record.write_text("\n".join(out), encoding="utf-8", newline="\n")
        self.assertEqual(kb.stamp(self.path, self.docs, self.records)[1], [])

    def fails(self) -> list[str]:
        return kb.check(self.path, FACTS, self.docs, self.records).fails

    def edit(self, old: str, new: str, file: Path | None = None):
        file = file or self.doc
        t = file.read_text(encoding="utf-8")
        self.assertIn(old, t)
        file.write_text(t.replace(old, new, 1), encoding="utf-8", newline="\n")

    def assertOnly(self, *patterns: str):
        """Every failure matches one of the patterns and every pattern a failure."""
        fails = self.fails()
        for p in patterns:
            self.assertTrue(any(re.search(p, f) for f in fails), (p, fails))
        for f in fails:
            self.assertTrue(any(re.search(p, f) for p in patterns), f)


class RollCall(Case):
    def test_complete_record_passes(self):
        self.assertEqual(self.fails(), [])

    def test_line_not_covered(self):
        n = self.doc.read_text(encoding="utf-8").split("\n").index("無新加入角色。") + 1
        t = self.record.read_text(encoding="utf-8")
        cut = re.sub(rf"## L{n}-{n} .*?(?=\n## )", "", t, flags=re.S)
        self.assertNotEqual(cut, t)
        self.record.write_text(cut, encoding="utf-8", newline="\n")
        self.assertOnly(rf"^L{n}-{n} 沒有被任何一段")

    def test_added_line_is_not_covered(self):
        self.edit("## 加入角色\n", "## 加入角色\n\n新的一行。\n")
        kb.update(self.path, self.docs, self.records)
        self.assertOnly("沒有被任何一段.*新的一行")

    def test_code_comment_in_a_fence_is_content(self):
        self.edit("## 加入角色\n", "## 加入角色\n\n```sh\n# 不是標題\n```\n")
        kb.update(self.path, self.docs, self.records)
        self.assertOnly("^L7-9 沒有被任何一段")

    def test_stale_range_is_rejected_and_moved_by_update(self):
        before = read_record(self.record)
        self.edit("# 第 4 章 — 塞拉村前\n", "# 第 4 章 — 塞拉村前\n\n\n\n")
        self.assertTrue(all("行範圍過期" in f or "沒有被任何一段" in f for f in self.fails()))
        self.assertTrue(self.fails())
        self.assertEqual(kb.update(self.path, self.docs, self.records)[1], [])
        self.assertEqual(self.fails(), [])
        after = read_record(self.record)
        self.assertEqual([(s.first + 3, s.fingerprint, s.claims) for s in before.segments],
                         [(s.first, s.fingerprint, s.claims) for s in after.segments])

    def test_moved_section_needs_no_new_check(self):
        t = self.doc.read_text(encoding="utf-8")
        shop = t[t.index("## 商店"):t.index("## 特殊機制")]
        self.doc.write_text(t.replace(shop, "").replace("## 對話\n", shop + "## 對話\n"), encoding="utf-8", newline="\n")
        self.assertTrue(self.fails())
        self.assertEqual(kb.update(self.path, self.docs, self.records)[1], [])
        self.assertEqual(self.fails(), [])

    def test_changed_text_must_be_checked_again(self):
        self.edit("可為盜賊方補血", "不可為盜賊方補血")
        n = next(i for i, l in enumerate(self.doc.read_text(encoding="utf-8").split("\n"), 1) if "補血" in l)
        self.assertOnly(rf"^L{n}-{n}：這一段的文字改變了", rf"^L{n}-{n} 沒有被任何一段")
        self.assertEqual(len(kb.update(self.path, self.docs, self.records)[1]), 1)
        kb.stamp(self.path, self.docs, self.records)           # does not accept the new text
        self.assertOnly(rf"^L{n}-{n}：這一段的文字改變了", rf"^L{n}-{n} 沒有被任何一段")
        self.record.write_text(re.sub(rf"(## L{n}-{n}) \S+", r"\1", self.record.read_text(encoding="utf-8")),
                               encoding="utf-8", newline="\n")
        self.assertOnly("還沒有指紋")
        kb.stamp(self.path, self.docs, self.records)
        self.assertEqual(self.fails(), [])

    def test_function_that_does_not_exist(self):
        self.edit("`fd2_check_battle_end_default_handler` 判定", "`fd2_check_battle_end_defualt_handler` 判定")
        self.assertOnly("fd2_check_battle_end_defualt_handler：src/ 與 Ghidra 都沒有", "文字改變了", "沒有被任何一段")

    def test_references_that_do_not_hold(self):
        for old, new, want in (
                ("fd2_chapter_04_end @ 0x000231BC`", "fd2_chapter_04_end @ 0x000231BD`", r"fd2_chapter_04_end @ 0x000231BD：Ghidra 中這個名稱在 0x231BC"),
                ("| End | `fd2_chapter_04_end @ 0x000231BC`", "| End | `fd2_chapter_04_end @ 0x0009FFFF`", "@ 0x0009FFFF：Ghidra "),
                ("`resource_info/fdfield.md`", "`resource_info/fdfeild.md`", "resource_info/fdfeild.md：檔案或資料夾不存在"),
                ("無新加入角色。", "見[索引](_indx.md)。", "_indx.md：連結指向不存在的檔案"),
                ("無新加入角色。", "見[索引](_index.md#沒有這個標題)。", "連結的標題不存在"),
                ("無新加入角色。", "見 `fd2_chapter_04_end`（`src/field/chinit.c`）。", r"定義在 src/field/chend\d.c"),
                ("無新加入角色。", "見 `chinit.c:12`。", "行號只寫在核對紀錄"),
                ("無新加入角色。", "見 `FDTXT.DAT` offset 0x99999999。", "超出檔案大小"),
                ("無新加入角色。", "見 `FDTXT.DAT[34]`。", "這個檔只有 34 筆"),
                ("無新加入角色。", "見 `legacy/notes.md`。", "不能引用 legacy/"),
                ("無新加入角色。", "見 `data_fd2_nothing_*`。", "都沒有符合 data_fd2_nothing_"),
                ("無新加入角色。", "見 0x13536 `fd2_load_save_and_init_engine`。", "不在這個函式或資料之內"),
                ("無新加入角色。", "見 0x13536（`fd2_load_save_and_init_engine`）。", "不在這個函式或資料之內"),
                ("無新加入角色。", "`fd2_load_save_and_init_engine`，位址 0x13536。", "不在這個函式或資料之內"),
                ("無新加入角色。", "`fd2_load_save_and_init_engine` 位於 0x13536。", "不在這個函式或資料之內"),
                ("無新加入角色。", "`dllload.c` 中的 `fd2_chapter_04_end`。", "這個檔案沒有定義它"),
                ("無新加入角色。", "`dllload.c`：`fd2_chapter_04_end`。", "這個檔案沒有定義它"),
                ("無新加入角色。", "`fd2_chapter_04_end` 在 `dllload.c`。", "這個檔案沒有定義它"),
                ("無新加入角色。", "| 名稱 | 檔案 |\n|---|---|\n| `fd2_chapter_04_end` | `dllload.c` |", "這個檔案沒有定義它"),
                ("無新加入角色。", "只在測試中的 `data_fd2_also_gone`。", "都沒有這個名稱"),
                ("無新加入角色。", "位址 0x5A000。", "0x5A000：Ghidra 沒有這個位址")):
            with self.subTest(new=new):
                self.setUp()
                self.edit(old, new)
                self.write_record()
                self.assertOnly("引用 L.*" + want)

    def test_references_that_hold(self):
        self.edit("無新加入角色。", "見 [`索引`](_index.md)、`chapter_NN.md`、`fd2_chapter_NN_end`、`chend1.c` 的 "
                  "`fd2_chapter_04_end`（0x231BC）、`fd2_get_*_entry`、`foo[i](x)`、`FDTXT.DAT[33]`、`FDTXT.DAT` offset 0x92、"
                  "`src/{table,battle}/*.c`、`~/x`、https://example.com/tools/none.py、`fd2_blit_rectangle(0xA0504)`、位址 0x556B0。")
        self.write_record()
        self.assertEqual(self.fails(), [])

    def test_exemption(self):
        self.edit("無新加入角色。", "另一個發行版的 `x @ 0x7AD51`。")
        self.exempt = ("@ 0x7AD51",)
        self.write_record()
        self.assertEqual(self.fails(), [])
        self.edit("`x @ 0x7AD51`", "`x`")
        self.write_record()
        self.assertOnly("引用例外 @ 0x7AD51：正文沒有")

    def test_replaced_by_a_link(self):
        self.edit("無新加入角色。", "見[索引](_index.md)。")
        self.write_record()
        row = r"\| 第 7 行起的說法 \\\| 測試 \| .*? \| 保留 \| \|"

        def verdict(evidence):
            t, n = re.subn(row, f"| 加入角色 | {evidence} | 改成連結 | 原本重複一份 |", self.record.read_text(encoding="utf-8"))
            self.assertEqual(n, 1)
            self.record.write_text(t, encoding="utf-8", newline="\n")
        verdict("repo chapters/_index.md")
        self.assertEqual(self.fails(), [])
        self.write_record()
        verdict("repo assets/characters.md")
        self.assertOnly("沒有指向 assets/characters.md 的 Markdown 連結")
        self.write_record()
        verdict("ghidra 0x10C50")
        self.assertOnly("證據要有 repo")

    def test_evidence(self):
        good = "src src/table/btltab.c:1-20"
        for ev, want in (
                ("src src/field/chinit.c:331-346 fd2_chapter_04_init；src src/include/table.h:1-400 item_effect；ghidra 0x51D01, 0x10C50-0x10C60；"
                 "ghidra /fd2/table/item_effect；data FDTXT.DAT[4]+0x10；data FD2.LE+0x10-0x20；repo tools/_index.md；"
                 f"commit {BASE[:9]}；run 執行 x，結果 y；ext Watcom 手冊", None),
                ("", "證據空白"), ("guess 0x1", "證據種類"), ("src src/table/btltab.c", "要寫成"),
                ("src src/table/btltab.c:1-99999", "行，沒有"), ("src src/table/none.c:1", "沒有 src/table/none.c"),
                ("src src/table/btltab.c:1 fd2_main_menu_dispatcher", "沒有定義"),
                ("src src/field/chinit.c:210-240 fd2_chapter_04_init", "不在 fd2_chapter_04_init 之內；.* 331-346"), ("ghidra 0x5A000", "沒有這個位址範圍"),
                ("ghidra 0x10C50 fd2_main_menu_dispatcher", "不在 fd2_main_menu_dispatcher 之內"),
                ("ghidra /fd2/none", "沒有型別"), ("data NONE.DAT+0x1", "沒有 NONE.DAT"), ("data FDTXT.DAT+0xFFFFFFF", "超出範圍"),
                ("data FDTXT.DAT[34]", "只有 34 筆"), ("repo tools/none.py", "不存在"), ("commit 0000000", "沒有 commit"),
                ("compare 沒有", "紀錄沒有"), ("infer 沒有直接證據", "明確標成「推論」"), ("run", "沒有寫位置或內容")):
            with self.subTest(evidence=ev):
                self.write_record()
                self.edit(good, ev, self.record)
                self.assertOnly(want) if want else self.assertEqual(self.fails(), [])

    def test_record_format(self):
        for old, new, want in (
                ("判斷者：test", "判斷者：script", "判斷者"), (f"commit：{BASE}", "", "commit"),
                (f"# {self.path}", "# chapters/chapter_05.md", "紀錄的標題"), ("| 保留 |", "| 大概對 |", "結論"),
                ("| 保留 | |", "| 修改 | |", "說明要寫"), ("| 保留 | |", "| 刪除 | 不成立 |", "結論"),
                ("| 說法 | 證據", "commit：deadbee（這次）\n\n| 說法 | 證據", "段落的 commit"),
                ("## 比對 對話", "## 筆記", "不認得的二級標題")):
            with self.subTest(new=new):
                self.write_record()
                self.edit(old, new, self.record)
                self.assertTrue(any(want in f for f in self.fails()), self.fails())

    def test_overlapping_segments(self):
        s = read_record(self.record).segments[1]
        doc = Doc.read(self.doc)
        with self.record.open("a", encoding="utf-8", newline="\n") as f:
            f.write(f"\n## L{s.first}-{s.last + 3} {doc.fingerprint(s.first, s.last + 3)}\n\n{CLAIMS}| x | run y | 保留 | |\n")
        self.assertTrue(any("已經在" in f for f in self.fails()), self.fails())

    def test_deleted_claims_and_the_list_of_changes(self):
        with self.record.open("a", encoding="utf-8", newline="\n") as f:
            f.write(f"\n## 刪除\n\n{CLAIMS}| 這章有隱藏關 | ghidra 0x231BC fd2_chapter_04_end | 刪除 | 函式中沒有 |\n")
        self.assertEqual(self.fails(), [])
        text = kb.changes([self.path], self.records)
        self.assertIn("| （已刪除） | 刪除 | 這章有隱藏關 | 函式中沒有 | ghidra 0x231BC fd2_chapter_04_end |", text)
        self.assertEqual(len(re.findall(r"(?m)^\| （已刪除） ", text)), 1)
        self.assertNotIn("保留", text)

    def test_deleted_document(self):
        self.doc.unlink()
        self.assertOnly("文件不存在")
        self.record.write_text(f"# {self.path}\n\n判斷者：test\ncommit：{BASE}\n\n## 刪除\n\n{CLAIMS}"
                               "| 整份 | repo tools/_index.md | 刪除 | 不再使用 |\n", encoding="utf-8", newline="\n")
        self.assertEqual(self.fails(), [])

    def test_prose_cannot_hide_behind_a_comparison(self):
        t = self.record.read_text(encoding="utf-8")
        s = read_record(self.record).segments[0]
        doc = Doc.read(self.doc)
        intro = next(i for i, l in enumerate(doc.lines, 1) if l.startswith("對話文字 7 pages"))
        t = t.replace(f"## L{s.first}-{s.last} {s.fingerprint}", f"## L{intro}-{s.last}")
        t = re.sub(rf"## L{intro}-{intro} .*?(?=\n## )", "", t, flags=re.S)
        t = t.replace("| 其餘文字 | ghidra 0x10C50 fd2_init_runtime_char_for_battle | 保留 | |\n", "")
        self.record.write_text(t, encoding="utf-8", newline="\n")
        kb.stamp(self.path, self.docs, self.records)
        self.assertOnly(rf"只有 compare 一種證據，但 L{intro} ", "說話者標記寫的是誰不由比對涵蓋")

    def test_exit_codes_for_named_documents(self):
        run = lambda: subprocess.run([sys.executable, str(HERE / "kb_rollcall.py"), "check", self.path,  # noqa: E731
                                      "--docs", str(self.docs), "--records", str(self.records)],
                                     capture_output=True, text=True, encoding="utf-8")
        r = run()
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        self.assertIn(f"[1/1] {self.path}: 通過", r.stdout)
        self.edit("無新加入角色。", "有新加入角色。")
        r = run()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAIL", r.stdout)
        self.assertEqual((OUT / "check" / f"{self.path}.txt").read_text(encoding="utf-8"), r.stdout)


class DuplicateText(Case):
    """Several segments with the same text: moved in order, never guessed."""
    path, rules = TABLE, {}

    def setUp(self):
        super().setUp()
        self.doc.write_text("# t\n\n無\n\n甲\n\n無\n\n乙\n", encoding="utf-8", newline="\n")
        self.write_record()

    def test_same_number(self):
        self.doc.write_text("# t\n\n新標題下\n\n無\n\n甲\n\n無\n\n乙\n", encoding="utf-8", newline="\n")
        self.assertEqual(kb.update(self.path, self.docs, self.records)[1], [])
        self.assertOnly("^L3-3 沒有被任何一段")

    def test_one_more(self):
        self.doc.write_text("# t\n\n無\n\n無\n\n甲\n\n無\n\n乙\n", encoding="utf-8", newline="\n")
        self.assertEqual(len(kb.update(self.path, self.docs, self.records)[1]), 2)


class Dialogue(Case):
    def compare(self, toml=DIALOGUE):
        return run_rule(Doc.read(self.doc), Rule("x", 0, tomllib.loads(toml)), FACTS)

    def test_no_difference(self):
        o = self.compare()
        self.assertEqual(o.diffs, [])
        self.assertIn("7 頁", o.summary)

    def test_one_character(self):
        self.edit("『快到賽拉村啦！抄這條近路", "『快到賽拉村啦！抄這條遠路")
        self.assertEqual(self.compare().diffs, ["L114: 第 0 頁第 2 行：文件 '『快到賽拉村啦！抄這條遠路'，遊戲檔 '『快到賽拉村啦！抄這條近路'"])

    def test_who_speaks_is_not_compared(self):
        t = self.doc.read_text(encoding="utf-8")
        t, n = re.subn(r"\[(亞雷斯|盜賊)\]", r"[人物\1]", t)
        self.assertGreater(n, 0)
        self.doc.write_text(t, encoding="utf-8", newline="\n")
        self.assertEqual(self.compare().diffs, [])

    def test_control_code_missing_line_missing_page(self):
        self.edit("[LINE_ADVANCE]\n　很快就到了", "[LINE_ADVNACE]\n　很快就到了")
        self.assertEqual(len(self.compare().diffs), 1)
        self.setUp()
        self.edit("　很快就到了。怎樣？\n", "")
        self.assertIn("第 0 頁文件", " ".join(self.compare().diffs))
        self.setUp()
        t = self.doc.read_text(encoding="utf-8")
        self.doc.write_text(t[:t.index("### Page 6")], encoding="utf-8", newline="\n")
        self.assertEqual(self.compare().diffs, ["L106: 缺第 6 頁"])

    def test_line_advance_written_as_a_line_break(self):
        t = self.doc.read_text(encoding="utf-8").replace("[LINE_ADVANCE]\n", "")
        self.doc.write_text(t, encoding="utf-8", newline="\n")
        self.assertEqual(self.compare().diffs, [])
        self.edit("　很快就到了。怎樣？\n", "　很快就到了。怎樣？\n[LINE_ADVANCE]\n")
        self.assertTrue(self.compare().diffs)

    def test_wrong_entry(self):
        self.assertTrue(self.compare(DIALOGUE.replace("entry = 4", "entry = 5")).diffs)

    def test_rule_that_cannot_be_applied(self):
        for old, new in (("entry = 4", "entry = 99"), ('"對話"', '"沒有"'), ("(?P<page>", "("), ('basis = "測試"', ""),
                         ("FDTXT", "NOTXT"), ("FDTXT", "FDFIELD"), ('heading = "對話"', 'heading = "對話"\nnth = "1"'), ("entry = 4", "entry = 4\nextra = 1")):
            with self.subTest(new=new):
                self.assertEqual(len(self.compare(DIALOGUE.replace(old, new)).diffs), 1)

    def test_offset_in_the_heading(self):
        self.path = "assets/text/endgame_text.md"
        text = git("show", f"{BASE}:{self.path}")
        toml = ('kind="text"\nbasis="x"\nfile="FDTXT.DAT"\nentry=33\nheading="Entry 33 — 第 1 章序章對話（第一幕，chapter_id 0x20）"\n'
                r"block='Page (?P<page>\d+)\s+\(offset (?P<offset>0x[0-9a-f]+), span (?P<span>\d+) bytes\)'")
        rule = Rule("x", 0, tomllib.loads(toml))
        self.assertEqual(run_rule(Doc(text), rule, FACTS).diffs, [])
        at = text.index("### Page 0", text.index("## Entry 33"))
        bad = text[:at] + re.sub(r"span \d+", "span 1", text[at:], count=1)
        self.assertEqual(len(run_rule(Doc(bad), rule, FACTS).diffs), 1)


class SpellTable(Case):
    path, rules = SPELLS, {"攻擊法術": ATTACK_SPELLS}
    toml = ATTACK_SPELLS

    def compare(self, toml=None):
        return run_rule(Doc.read(self.doc), Rule("x", 0, tomllib.loads(toml or self.toml)), FACTS)

    def test_no_difference_and_the_record_passes(self):
        o = self.compare()
        self.assertEqual((o.diffs, o.by_hand), ([], ["欄 命中率中樣式以外的文字"]))
        self.assertIn("14 筆 98 格", o.summary)
        self.assertEqual(self.fails(), [])

    def test_one_cell(self):
        self.edit("| 炎龍術 | 5 | 1  | 20 | 250 |", "| 炎龍術 | 5 | 1  | 20 | 260 |")
        self.assertEqual(len(self.compare().diffs), 1)
        self.assertRegex(self.compare().diffs[0], "第 2 筆欄 '基礎傷害'：文件 '260'，資料 250")

    def test_rows(self):
        self.edit("| 電擊術 | 4 | 1  |  4 |  40 |  36-39  | 85% |\n", "")
        self.assertRegex(" ".join(self.compare().diffs), "^L53: 缺第 4 筆$")
        self.setUp()
        row = "| 火炎術 | 5 | 0  |  2 |  50 |  45-49  | 90% |\n"
        self.edit(row, row * 2)
        self.assertRegex(" ".join(self.compare().diffs), "第 0 筆已在 L55 出現")

    def test_rule_that_cannot_be_applied(self):
        for old, new, want in (
                ('"範圍" = \'e.area\'\n', "", "沒有算法也沒有略過的理由"), ("e.area", "e.none", "算不出來"),
                ("spell_effect_table", "none_table", "Ghidra 沒有定義過型別的資料"), ('"MP"', '"NP"', "有 0 個"),
                ("e.mp_cost", "e.mp_cost == 2", "要是整數或文字"),
                ("'e.mp_cost'", "'cell[\"MP\"]'", "沒有用到遊戲資料"), ("indexes = '[*range(0x0D), 0x20]'", "indexes = '5'", "套用不了"),
                ('symbol = "data_fd2_battle_spell_effect_table"', 'file = "FD2.LE"\ncount = 36', "要寫 symbol"),
                ('symbol = "data_fd2_battle_spell_effect_table"', 'file = "TITEL.DAT"\ncount = 36', "沒有 TITEL.DAT"), ('heading = "1. 攻擊法術"', 'heading = "9"', "沒有標題"),
                ("[source]", "table = 2\n[source]", "沒有第 2 張")):
            with self.subTest(new=new):
                self.assertRegex(" ".join(self.compare(self.toml.replace(old, new, 1)).diffs), want)


    def test_command_reports_a_rule_it_cannot_read(self):
        """A toml block that cannot be read is an error of the command, not a rule left out."""
        run = lambda: subprocess.run([sys.executable, str(HERE / "table_compare" / "table_compare.py"),  # noqa: E731
                                      self.path, "--docs", str(self.docs), "--records", str(self.records)],
                                     capture_output=True, text=True, encoding="utf-8")
        r = run()
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        text = self.record.read_text(encoding="utf-8")
        rule = text[text.index("## 比對"):]
        self.record.write_text(text + "\n" + rule.replace("攻擊法術", "壞的", 1).replace(
            'heading = "', "heading = ", 1), encoding="utf-8", newline="\n")
        r = run()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("紀錄格式", r.stdout)
        # also when no other rule is left to run
        self.record.write_text(text.replace('heading = "', "heading = "), encoding="utf-8", newline="\n")
        r = run()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("紀錄格式", r.stdout)


class ItemTable(SpellTable):
    """The item effect table: composite cells, checked part by part."""
    path, rules, toml = ITEMS, {"道具": ITEM_EFFECTS}, ITEM_EFFECTS

    def test_no_difference_and_the_record_passes(self):
        o = self.compare()
        self.assertEqual(o.diffs, [])
        self.assertEqual(o.by_hand, ["欄 物品", "欄 功用與增值中樣式以外的文字"])
        self.assertEqual(self.fails(), [])

    def test_one_cell(self):
        self.edit("| 0B | 炎龍劍     | AP 400  HIT 120  DP 030", "| 0B | 炎龍劍     | AP 400  HIT 120  DP 031")
        self.assertEqual(len(self.compare().diffs), 1)
        self.assertIn("文件 '031'，資料 30", self.compare().diffs[0])
        self.assertTrue(any(f.startswith("比對 道具") for f in self.fails()))

    test_rows = test_rule_that_cannot_be_applied = test_command_reports_a_rule_it_cannot_read = None


class GameFileTable(unittest.TestCase):
    """A table of a game file: the header of the tile_event entry of each chapter in FDFIELD.DAT."""
    TOML = r'''
kind = "table"
basis = "field.h 的 struct chapter_battle_setup；handler_idx 0xFF 是空的欄位"
heading = "33 章 layout 統計"
[source]
file = "FDFIELD.DAT"
entry = "i * 3 + 1"
count = 33
fields = { shap = "+0 u8", chars = "+0x2 u8", hooks = "HOOKS" }
[columns]
"Chapter" = 'f"ch{i + 1}" if i < 30 else ("ending_map", "prologue_map_b", "prologue_map_a")[i - 30]'
"shap_id" = 'f"0x{e.shap:02X}"'
"char_count" = "e.chars"
'size ~ ^(\d+)' = "len(e.raw)"
"turn_hooks_active" = "sum(x != 0xFF for x in ACTIVE)"
'''
    TYPED = {"HOOKS": "+3 /fd2/field/chapter_turn_event[16]", "ACTIVE": "[h.handler_idx for h in e.hooks]"}
    SCALAR = {"HOOKS": "+3 u8[48]", "ACTIVE": "e.hooks[1::3]"}

    def compare(self, words, doc=None):
        toml = self.TOML
        for a, b in words.items():
            toml = toml.replace(a, b)
        doc = doc or git("show", f"{LAYOUT_BASE}:resource_info/fdfield.md")
        return run_rule(Doc(doc), Rule("x", 0, tomllib.loads(toml)), FACTS)

    def test_ghidra_types_and_scalars(self):
        for words in (self.TYPED, self.SCALAR):
            o = self.compare(words)
            self.assertEqual(o.diffs, [])
            self.assertIn("33 筆 165 格", o.summary)
        bad = git("show", f"{LAYOUT_BASE}:resource_info/fdfield.md").replace("| ch8 | 0x07 | 60 |", "| ch8 | 0x07 | 61 |")
        self.assertEqual(self.compare(self.TYPED, bad).diffs, ["L93: 第 7 筆欄 'char_count'：文件 '61'，資料 60"])

    def test_beyond_the_end(self):
        o = self.compare({**self.TYPED, "+3 /fd2": "+0x9000 /fd2"})
        self.assertEqual(len(o.diffs), 33)
        self.assertIn("超出資料的結尾", o.diffs[0])


class FunctionBodies(unittest.TestCase):
    """The body of a function may be several ranges, with code of other functions between them."""
    CASES = (("_cstart_", 0x3C964, True), ("_cstart_", 0x3CB90, True), ("_cstart_", 0x3C970, False),
             ("_cstart_", 0x3CB91, False), ("fd2_check_battle_end_condition", 0x20680, True),
             ("fd2_check_battle_end_condition", 0x20600, False),
             ("fd2_load_and_fade_in_cinematic_image", 0x1F503, True),      # a range before the entry point
             ("fd2_load_and_fade_in_cinematic_image", 0x1F81D, False))

    def test_address_in_a_text(self):
        for name, a, inside in self.CASES:
            if a == 0x3CB91:
                continue                               # code of another function: a library name may be used there
            with self.subTest(name=name, address=hex(a)):
                found = kb.refs.check("program_info/x.md", Doc(f"`{name}`（0x{a:X}）\n"), FACTS)
                self.assertEqual(found == [], inside, found)

    def test_address_in_an_evidence(self):
        for name, a, inside in self.CASES:
            with self.subTest(name=name, address=hex(a)):
                why = kb.check_evidence("ghidra", f"0x{a:X} {name}", BASE, FACTS, {})
                self.assertEqual(why is None, inside, why)

    def test_code_and_not_code(self):
        g = FACTS.ghidra
        for a, want in ((0x3CB90, True), (0x1F503, True), (0x50000, False)):
            with self.subTest(address=hex(a)):
                self.assertEqual(g.in_code(a), want)
        self.assertEqual(set(g.bodies), set(g.functions))


class DocumentedFormat(unittest.TestCase):
    """The examples in the documentation are what the tools accept."""

    def test_example_record(self):
        text = (REPO / "rebuild_info/records/_index.md").read_text(encoding="utf-8")
        example = re.search(r"(?ms)^````\n(# chapters/chapter_04\.md\n.*?)^````$", text).group(1)
        p = WORK / "example.md"
        p.write_text(example.replace("...\n", ""), encoding="utf-8", newline="\n")
        rec = read_record(p)
        self.assertEqual(rec.errors, [])
        self.assertEqual([len(s.claims) for s in rec.segments] + [len(rec.deleted)], [2, 2, 1])
        for c in [c for s in rec.segments for c in s.claims] + rec.deleted:
            for kind, where in c.evidence:
                self.assertIsNone(kb.check_evidence(kind, where, rec.commit, FACTS, rec.rules))

    def test_example_rules(self):
        for folder, path in (("table_compare", SPELLS), ("text_compare", CHAPTER)):
            toml = re.search(r"(?ms)^```toml\n(.*?)^```$", (HERE / folder / "_index.md").read_text(encoding="utf-8")).group(1)
            doc = Doc(git("show", f"{BASE}:{path}"))
            self.assertEqual(run_rule(doc, Rule("x", 0, tomllib.loads(toml)), FACTS).diffs, [])


class Scope(unittest.TestCase):
    def test_every_document_has_one_owner(self):
        out = io.StringIO()
        out.reconfigure = lambda **k: None
        with contextlib.redirect_stdout(out):
            self.assertEqual(kb.main(["scope"]), 0)
        tracked = [f for f in git("ls-files", "-z", "*.md").split("\0") if f]
        self.assertEqual([f for f in tracked if len(kb.owners(f)) != 1], [])

    def test_owners(self):
        for path, ticket in (("assets/_index.md", 39), ("resource_info/fdtxt.md", 39), ("program_info/ail.md", 42),
                             ("cut_content/_index.md", 43), ("chapters/chapter_01.md", 46), ("rebuild_info/link/_index.md", 47),
                             ("tools/_index.md", 47), ("tests/timing/_index.md", 47), ("ghidra_snapshot/_index.md", 47),
                             ("README.md", 48), ("docs/agents/domain.md", 48), ("docs/adr/0001-x.md", 48),
                             (".claude/skills/fd2-knowledge/SKILL.md", 48), (".claude/skills/fd2-knowledge/data/items.md", None),
                             ("rebuild_info/records/kb/README.md", None), (".scratch/a/b.md", None)):
            with self.subTest(path=path):
                self.assertEqual([t for t, _ in kb.owners(path)], [ticket])

    def test_a_new_folder_has_no_owner(self):
        self.assertEqual(kb.owners("new_folder/x.md"), [])


if __name__ == "__main__":
    unittest.main()
