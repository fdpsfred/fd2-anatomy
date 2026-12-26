"""Tests of the media check: the list in cut_content/media/_index.md, the files next to it and what the entries
show and name agree. Pictures, sounds and texts come from the real game files.

    python tools/cut_content/test_media.py [-k NAME]
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import media  # noqa: E402
import convert  # noqa: E402  (tools/media_convert/, put on the path by media)

LIST = """# 素材

| 檔案 | 產生的參數 | 內容 |
| --- | --- | --- |
| `battle_assets/c067-arm.png` | `FDOTHER.DAT 0x05 0x3A` | 手臂 |
"""
THEME = """# 刪減與未用：戰鬥與畫面素材

## 殘留內容

### C067 畫著彎起手臂的小圖示

分類：殘留內容｜`FDOTHER.DAT`

- **是什麼**：甲。
- **素材**：FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖，彎起的手臂）。

  ![彎起的手臂](media/battle_assets/c067-arm.png)
"""


class Folder(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("media/_index.md", LIST)
        self.write("battle_assets.md", THEME)
        self.write("media/battle_assets/c067-arm.png", convert.convert("FDOTHER.DAT", 0x05, 0x3A).data)

    def write(self, path: str, content: str | bytes) -> Path:
        f = self.root / "cut_content" / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        return f

    def assertNames(self, *words: str):
        """One problem for each of the words, in this order, and no other."""
        found = media.media_problems(self.root)
        self.assertEqual(len(found), len(words), found)
        for f, w in zip(found, words):
            self.assertIn(w, f)


class Files(Folder):
    def test_every_listed_file_exists_and_every_file_is_listed(self):
        self.assertNames()
        self.write("media/battle_assets/c001-extra.png", b"x")
        self.assertNames("c001-extra.png")
        (self.root / "cut_content/media/battle_assets/c067-arm.png").unlink()
        self.assertNames("c001-extra.png", "c067-arm.png")

    def test_every_file_is_what_the_converter_makes_now(self):
        self.write("media/battle_assets/c067-arm.png", convert.convert("FDOTHER.DAT", 0x05, 0x39).data)
        self.assertNames("c067-arm.png")

    def test_a_line_of_the_list_has_to_make_something(self):
        self.write("media/_index.md", LIST.replace("0x05 0x3A", "0x05 0x999"))
        self.assertNames("0x999", "素材沒有寫", "0x3a")
        self.write("media/_index.md", LIST.replace("0x05 0x3A", "0x05 --wrong"))
        self.assertNames("c067-arm.png", "0x3a")
        self.write("media/_index.md", LIST.replace("0x05 0x3A", "--over 3"))
        self.assertNames("c067-arm.png", "0x3a")
        self.write("media/_index.md", LIST.replace("0x05 0x3A", "0x1F 0"))          # a sound
        self.assertNames(".wav", "素材沒有寫", "0x3a")


class Shown(Folder):
    """Which entry shows a file."""

    def test_the_entry_in_the_name_of_a_file_shows_it(self):
        self.write("battle_assets.md", THEME.replace("  ![彎起的手臂](media/battle_assets/c067-arm.png)\n", ""))
        self.assertNames("c067-arm.png", "0x3a")
        other = "\n### C068 別的條目\n\n- **素材**：FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）。\n\n  ![手臂](media/battle_assets/c067-arm.png)\n"
        self.write("battle_assets.md", THEME.replace("](media/battle_assets/c067-arm.png)", "](_index.md)") + other)
        self.assertNames("c067-arm.png", "0x3a")

    def test_what_an_entry_shows_is_in_the_list(self):
        self.write("battle_assets.md", THEME + "\n[音效](media/battle_assets/c067-Arm.png)\n")
        self.assertNames("c067-Arm.png")

    def test_an_example_in_a_code_block_shows_nothing(self):
        self.write("_index.md", "# 刪減與未用\n\n```markdown\n![名稱](media/a/b.png)\n```\n")
        self.assertNames()
        self.write("battle_assets.md", THEME.replace("  ![彎起的手臂](media/battle_assets/c067-arm.png)",
                                                     "```\n![彎起的手臂](media/battle_assets/c067-arm.png)\n```"))
        self.assertNames("c067-arm.png", "0x3a")

    def test_a_file_stands_in_the_list_once(self):
        self.write("media/_index.md", LIST.replace("| `battle", "| `battle_assets/c067-arm.png` | `FDOTHER.DAT 0x05 0x3B` | 武器 |\n| `battle"))
        self.assertNames("c067-arm.png")


class Named(Folder):
    """What the 素材 point of an entry names, and what the entry shows."""

    def point(self, text: str, picture: str = "media/battle_assets/c067-arm.png"):
        self.write("battle_assets.md", THEME.replace("FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖，彎起的手臂）", text)
                   .replace("media/battle_assets/c067-arm.png", picture))

    def test_a_picture_the_point_names_is_shown(self):
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A、0x3B 格（圖）")
        self.assertNames("FDOTHER.DAT 0x5 0x3b")
        self.point("FDOTHER.DAT 第 0x05 筆第 0x38～0x3A 格（圖）")
        self.assertNames("FDOTHER.DAT 0x5 0x38", "FDOTHER.DAT 0x5 0x39")

    def test_every_picture_shows_something_the_point_names(self):
        self.write("media/_index.md", LIST + "| `battle_assets/c067-other.png` | `FDOTHER.DAT 0x05 0x3B` | 武器 |\n")
        self.write("media/battle_assets/c067-other.png", convert.convert("FDOTHER.DAT", 0x05, 0x3B).data)
        both = "media/battle_assets/c067-arm.png) ![武器](media/battle_assets/c067-other.png"
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A、0x3B 格（圖）", both)
        self.assertNames()
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）", both)
        self.assertNames("c067-other.png")

    def test_an_entry_with_a_picture_has_the_point(self):
        self.write("battle_assets.md", THEME.replace("**素材**：", "**素材：**"))
        self.assertNames("C067：附了圖或音效，素材沒有寫是哪一項")

    def test_the_point_names_everything_a_picture_shows(self):
        self.write("media/_index.md", LIST.replace("0x05 0x3A", "0x05 0x3A-0x3C"))
        self.write("media/battle_assets/c067-arm.png", convert.convert("FDOTHER.DAT", 0x05, (0x3A, 0x3B, 0x3C)).data)
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A～0x3C 格（圖）")
        self.assertNames()
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A～0x3B 格（圖）")
        self.assertNames("FDOTHER.DAT 0x5 0x3c")

    def test_a_picture_needs_items_in_the_point_or_a_table(self):
        self.point("第三個短響")
        self.assertNames("C067")
        self.point("上表的圖磚\n\n  | 圖 |\n  | --- |\n  | 手臂 |")
        self.assertNames()

    def test_words_in_brackets_can_stand_between_the_numbers(self):
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A（手臂）、0x3B（武器） 格（圖）")
        self.assertNames("FDOTHER.DAT 0x5 0x3b")

    def test_what_has_nothing_to_show_needs_no_picture(self):
        shown = "FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）。"
        self.point(shown + "FIGANI.DAT 第 171～173 筆是空的；FDICON.B24 形態 0x27 與 0x39 全是透明的；"
                           "顏色是 FDOTHER.DAT 第 0x00 筆（調色盤）第 0x10～0x17 色；TAI.DAT 第 11 筆（圖，透明）")
        self.assertNames()
        self.point(shown + "FDICON.B24 形態 0x43；FIGANI.DAT 第 21 筆")      # which icon, which frame?
        self.assertNames("FDICON.B24 0x43", "FIGANI.DAT 0x15")
        self.point(shown + "FIGANI.DAT 第 21 筆第 99 格；FDOTHER.DAT 第 0x99 筆")
        self.assertNames("FIGANI.DAT 0x15 0x63", "FDOTHER.DAT 0x99")

    def test_a_text_the_point_names_stands_in_the_entry_or_in_a_document_it_links(self):
        shown = "FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）；FDTXT.DAT 第 31 筆第 5 頁（文字）"
        self.point(shown)
        self.assertNames("FDTXT.DAT 0x1f 0x5")
        self.point(shown + "：『‥‥索爾‥‥永遠再見了，你要好好保重‥‥』")
        self.assertNames()
        self.write("../assets/text/endgame_text.md", "[悠妮]\n『‥‥索爾‥‥永遠再見了，\n[LINE_ADVANCE]\n　你要好好保重‥‥』\n[END]\n")
        self.point(shown + "，見 [`endgame_text.md`](../assets/text/endgame_text.md#entry-31)")
        self.assertNames()
        self.point(shown + "，見 [`endgame_text.md`](../assets/text/none.md)")
        self.assertNames("FDTXT.DAT 0x1f 0x5")

    def test_a_linked_document_counts_only_for_the_page_it_stands_beside(self):
        self.write("../assets/text/endgame_text.md", "『‥‥索爾‥‥永遠再見了，你要好好保重‥‥』")
        shown = "FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）；FDTXT.DAT 第 31 筆第 5 頁（文字"
        link = "全文見 [`endgame_text.md`](../assets/text/endgame_text.md)"
        self.point(f"{shown}，{link}）；FDTXT.DAT 第 0 筆第 0x1D8 頁")
        self.assertNames()
        self.point(f"{shown}）；FDTXT.DAT 第 0 筆第 0x1D8 頁，{link}")
        self.assertNames("FDTXT.DAT 0x1f 0x5")

    def test_a_text_can_stand_in_a_code_block(self):
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）；FDTXT.DAT 第 31 筆第 5 頁（文字）。\n\n"
                   "```text\n『‥‥索爾‥‥永遠再見了，\n　你要好好保重‥‥』\n```\n\n補充")
        self.assertNames()

    def test_an_empty_page_has_no_text_to_stand_anywhere(self):
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）；FDTXT.DAT 第 0 筆第 0x1D8 頁（文字，空白的名稱頁）")
        self.assertNames()
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）；FDTXT.DAT 第 0 筆第 9999 頁")
        self.assertNames("FDTXT.DAT 0x0 0x270f")

    def test_an_item_needs_the_entry_it_is_in(self):
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）；FIGANI.DAT 第 3 格")
        self.assertNames("第 3 格")

    def test_a_number_without_a_file_is_a_problem(self):
        shown = "FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）"
        self.point("第 0x33 筆第 3 個取樣；形態 0x30；" + shown)
        self.assertNames("第 0x33 筆", "第 3 個取樣", "形態 0x30")

    def test_a_number_the_check_cannot_read_is_a_problem(self):
        shown = "FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖，第 9 張）。"
        self.point(shown + "第 1 列是手臂，第 28 章用第 0x10～0x17 色")
        self.assertNames()
        self.point(shown + "TAI.DAT 第 44 張；第0x33筆第2個取樣；TAI.DAT 第 38 及 40 筆；FDMUS.DAT 第 3 首")
        self.assertNames("第 44 張", "第0x33筆", "第2個", "第 38 及", "第 3 首")

    def test_a_range_runs_upwards(self):
        self.point("FDOTHER.DAT 第 0x05 筆第 0x3A 格（圖）；FDTXT.DAT 第 0 筆第 0x105～0x101 頁")
        self.assertNames("第 0x105～0x101 頁")

    def test_a_number_can_start_with_zeros(self):
        self.point("FDOTHER.DAT 第 0005 筆第 0x3A 格（圖）；第 2 關打第 1 次，第 3 名；第 4 幕")
        self.assertNames()


class CommandLine(Folder):
    def run_tool(self, *args: str) -> tuple[int, str]:
        done = subprocess.run([sys.executable, str(HERE / "media.py"), *args, "--root", str(self.root)],
                              capture_output=True, encoding="utf-8")
        return done.returncode, done.stdout + done.stderr

    def test_make_writes_what_check_accepts(self):
        f = self.root / "cut_content/media/battle_assets/c067-arm.png"
        want = f.read_bytes()
        f.write_bytes(b"old")
        self.assertEqual(self.run_tool("check")[0], 1)
        self.assertEqual(self.run_tool("make")[0], 0)
        self.assertEqual(f.read_bytes(), want)
        f.unlink()
        f.parent.rmdir()
        self.assertEqual(self.run_tool("make", "battle_assets/c067-arm.png")[0], 0)
        self.assertEqual(f.read_bytes(), want)
        self.assertEqual(self.run_tool("check")[0], 0)
        code, said = self.run_tool("make", "battle_assets/none.png")
        self.assertEqual((code, "none.png" in said, "Traceback" in said), (2, True, False))


if __name__ == "__main__":
    unittest.main()
