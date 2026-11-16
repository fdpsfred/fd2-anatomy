# 29: header 拆分：拆出 types 與 consts

Status: resolved
Blocked by: 28

## What to build

依子系統拆分型別與常數 header，建立總 header（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。屬於大範圍重構，以「先擴充、再遷移、最後收尾」進行：這一步只擴充，舊 header 改成只 include 新檔，所有 `.c` 不用改。

前置票：[28：第 1 階段：全集逐筆歸類（workflow）](28-phase1-classify-universe.md)

## Acceptance criteria

- [x] 每個型別與常數屬於哪個子系統由判斷者決定；基本整數型別與跨子系統共用的型別放一份共用 header
- [x] 總 header include 全部子系統 header
- [x] FD2.EXE 完全不變，或只有名稱不同（依關卡跑 `hash_check.py`／`eqcheck.py`）

依據：[spec](../spec.md)。

## Comments

- 第 22 張交接：`tools/ghidra_align/` 以「定義型別的檔名主幹」決定 Ghidra category（`battle.h` 的型別要在 `/fd2/battle`），所以子系統 header 要以子系統資料夾命名，不同位置不能有同名而都定義型別的檔案（報 `src-ambiguous`）；共用 header 的檔名就是它的 category 名。struct 版面只在 `#pragma pack(1)` 之下計算，且不追蹤 include：每個定義 struct 的 header 要自己包 `#pragma pack(1)`／`#pragma pack()`。
- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 29 的 1 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。
- 完成：新 header 都放在建置的 include 目錄 `src/include/`（`-i=include`），檔名是子系統資料夾名；共用 header 是 `common.h`（category `/fd2/common`），總 header `fd2.h` include `common.h` 與 15 個子系統 header。`types.h` 只 include `common.h`、`table.h`、`gfx.h`，`consts.h` 只 include `common.h`、`table.h`；各 `.c` 的 include 不變；src/、tests/、tools/、知識庫與判斷者紀錄中指向 `types.h`／`consts.h` 的說明已改成型別或常數現在所在的新 header（`src/battle/battle.c`、`src/table/btltab3.c`、`tests/play/replay.c` 只改註解）。判斷者的歸屬決定與依據：
  - `common.h`：基本整數型別；`runtime_char`（10 個子系統的 `.c` 使用）與描述它的常數 `RUNTIME_CHAR_SIZE`、`INVENTORY_SLOT_COUNT`、`CHARFLAG_*`、`TEAM_*`、`SLOT_*`；`PORTRAIT_ID_MAX`（頭像編號遍及 13 個子系統）；`JOB_COUNT`／`JOB_ID_MAX` 與 `CHAPTER_COUNT`（職業與章節編號不屬於單一資料表）；`BIOS_*` 位址巨集（input、dialog、field、gfx、ui_menu 使用）。
  - `table.h`：`item_effect`、`spell_effect`、`enemy_data`、`character_base`、`character_growth`（只有 src/table 的表定義與 `fd2_get_*` 存取函式使用）與描述這些表與 src/table 其他表的常數：`ITEM_TYPE_*`、道具與法術的筆數與 ID 上限、四個角色表筆數、`CHAPTER_INTRO_COUNT`（`data_fd2_chapter_intro_metadata_table`，src/table/chtab3.c）、`ADDR_*`（7 張表都定義在 src/table）、5 個 dispatch 表大小（表定義在 src/table/chtab.c、btltab.c）。
  - `gfx.h`：`glyph_blit_state`（只有 src/gfx/blitspr.c 使用）。
  - 其餘 12 個子系統 header 目前沒有型別與常數，留給第 30 張放全域與原型。
- 驗證：正式建置後 `hash_check.py` 為 `PASS byte-identical-to-baseline`；`build_replay.py` 建置與關卡通過；`build_test.py` 29 項全過；`test_ghidra_align.py` 改成用新 header 與 category（`spell_effect` 在 `/fd2/table`，`uint8`、`runtime_char` 在 `/fd2/common`）後全過；英文檢查在 `src/include/` 沒有待處理項目。
- `phase1_followups.tsv` 第 325 則已依 asm 核對（0x52024 只有 0x1D7B2／0x1D7B7 引用；0x1D7E4 的 8 是 0x1D7F3 `IDIV` 的除數）：它是 static 全域，不是型別或常數，header 歸屬交第 30 張、具名方式交第 32 張，兩張的 Comments 已寫明。沒有使用者、部分數值與表長不符的舊常數照原樣搬移，交第 32 張處置（見該張 Comments）。
