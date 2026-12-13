# 101: 章名有兩套寫法，知識庫沒有說明兩者的關係

Status: needs-triage

## What to build

第 36 張第十五批中，`fd2_chapter_01_end` 的改寫者回報：`chapters/chapter_01.md` 與 `chapters/_index.md` 把第 1 章寫成「初試身手」，`assets/proper_nouns.md` 的 `CH01` 列（0x00）是「孤島」。改寫者依 `GLOSSARY.md` 的規則，把 src/ 標頭改成對照表的「孤島」。

已知的事實：

- `assets/proper_nouns.md` 的章節表標題寫明中文名是「場景副標」；`chapters/` 與 `.claude/skills/fd2-knowledge/data/chapters/` 用的是另一套章名（第 1 章「初試身手」）。兩套名稱各自的出處（遊戲內哪一段文字、或攻略）沒有查證。
- 還沒改寫的函式標頭（例如 `src/field/chinit.c` 的 `fd2_chapter_01_init`）與 Ghidra 的 plate 仍寫「初試身手」，會在各自的單位改寫時依對照表改掉。

要決定並寫進知識庫的事：

1. 兩套章名各自出自遊戲的哪裡（以遊戲檔的文字為準查證 30 章）。
2. `chapters/` 的標題要不要改用對照表的寫法，或兩者並列並說明關係；`assets/proper_nouns.md` 與 `chapters/_index.md` 至少一處要寫明另一套名稱的存在。

## Acceptance criteria

- [ ] 30 章兩套名稱的出處都有遊戲檔的依據，寫進知識庫
- [ ] `chapters/`、`assets/proper_nouns.md` 與 fd2-knowledge skill 的章名寫法一致，或文件說明兩者的關係

## Blocked by

無。不屬於第 36 張的驗收條件。
