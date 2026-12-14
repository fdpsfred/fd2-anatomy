# 101: 章名有兩套寫法，知識庫沒有說明兩者的關係

Status: resolved

## What to build

第 36 張第十五批中，`fd2_chapter_01_end` 的改寫者回報：`chapters/chapter_01.md` 與 `chapters/_index.md` 把第 1 章寫成「初試身手」，`assets/proper_nouns.md` 的 `CH01` 列（0x00）是「孤島」。改寫者依 `GLOSSARY.md` 的規則，把 src/ 標頭改成對照表的「孤島」。

已知的事實：

- `assets/proper_nouns.md` 的章節表標題寫明中文名是「場景副標」；`chapters/` 與 `.claude/skills/fd2-knowledge/data/chapters/` 用的是另一套章名（第 1 章「初試身手」）。兩套名稱各自的出處（遊戲內哪一段文字、或攻略）沒有查證。
- 還沒改寫的函式標頭（例如 `src/field/chinit.c` 的 `fd2_chapter_01_init`）與 Ghidra 的 plate 仍寫「初試身手」，會在各自的單位改寫時依對照表改掉。

要決定並寫進知識庫的事：

1. 兩套章名各自出自遊戲的哪裡（以遊戲檔的文字為準查證 30 章）。
2. `chapters/` 的標題要不要改用對照表的寫法，或兩者並列並說明關係；`assets/proper_nouns.md` 與 `chapters/_index.md` 至少一處要寫明另一套名稱的存在。

## Acceptance criteria

- [x] 30 章兩套名稱的出處都有遊戲檔的依據，寫進知識庫
- [x] `chapters/`、`assets/proper_nouns.md` 與 fd2-knowledge skill 的章名寫法一致，或文件說明兩者的關係

## Blocked by

無。不屬於第 36 張的驗收條件。

## Comments

### 處理結果（2026-12-14）

使用者的決定：兩套章名的差別來自攻略本與遊戲檔的寫法不同，以遊戲檔為準；fd2-knowledge skill 保留原樣不改。

查證：

- 以 `tools/proper_noun_inventory/extract_names.py` 讀真實的 `FDTXT.DAT`：entry 0 第 `chapter_id + 0x226` 頁是 30 章的場景副標，與 `assets/proper_nouns.md` 的章節表逐筆相同。
- `chapters/` 原本的章名與 skill（攻略本的轉錄）相同，和遊戲檔比只有三章不同：第 1 章「初試身手」對「孤島」、第 22 章「遠古呼喚」對「遠古的呼喚」、第 30 章「傳說的終章－結局」對「傳說的終章」。
- 這三個攻略本寫法在 `FDTXT.DAT` 全部 34 個 entry 的字模序列中都找不到（「－」連字模都沒有），60 個遊戲檔也沒有它們的 Big5 位元組。

改動：

- `chapters/chapter_01.md`、`chapter_22.md`、`chapter_30.md` 的標題與 `chapters/_index.md` 的內容總表改成遊戲檔的章名；`chapters/_index.md` 新增「章名的出處」，寫明出處、三章的對照，以及 skill 是攻略本轉錄、沿用攻略本章名。
- `assets/proper_nouns.md`（經 `tools/proper_noun_inventory/` 重新產生）：開頭說明章節中文名就是章名並指向上述段落；三章的列在「既有寫法」欄記下 src/ 還留著的攻略本寫法，備註寫明攻略本的章名。
- `GLOSSARY.md`「名稱表正名」補上章節。

沒有改的地方：src/ 標頭與 Ghidra plate 中的攻略本章名（`src/field/chinit.c` 第 1、22 章，`src/field/chend2.c` 第 22、30 章），由第 36 張各自的單位改寫時依對照表改掉。
