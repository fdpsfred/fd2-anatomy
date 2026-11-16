# 30: header 拆分：拆出 globals 與 protos

Status: ready-for-agent
Blocked by: 29

## What to build

依子系統拆分全域與原型 header，做法同實作票 29（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。

前置票：[29：header 拆分：拆出 types 與 consts](29-header-split-types-consts.md)

## Acceptance criteria

- [ ] 每個全域與函式屬於哪個子系統由判斷者決定
- [ ] 舊 header 改成只 include 新檔
- [ ] FD2.EXE 完全不變，或只有名稱不同

依據：[spec](../spec.md)。

## Comments

- 第 29 張交接：新 header 都在 `src/include/`：共用 header `common.h`、每個子系統一份 `<子系統資料夾名>.h`（目前只有 `table.h`、`gfx.h` 有內容，其餘只有 include guard 與 `#include "common.h"`），總 header `fd2.h` include 全部。`types.h`、`consts.h` 已改成只 include 新檔；本張把全域與原型搬進同一批子系統 header。`tools/ghidra_align/test_ghidra_align.py` 仍直接改寫 `include/globals.h`、`include/protos.h` 的內容來做測試（`edit_src("include/globals.h", …)` 等），搬移後要改成全域與原型所在的新檔。
- 第 29 張交接（`phase1_followups.tsv` 第 325 則，已依 asm 核對）：`data_fd2_battle_spell_bit_mask_lookup_table`（0x52024）在 `src/spell/spellsel.c` 是 `static const` 陣列、不在任何 header；全程式只有 `fd2_grant_spell_to_char` 的 0x1D7B2（取位址）與 0x1D7B7（讀）引用它。本張決定它是否要宣告在 `spell.h`（決定會影響第 32 張的 `named_const` `target` 能否以反引號引用它）。
