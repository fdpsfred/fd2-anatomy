# 29: header 拆分：拆出 types 與 consts

Status: ready-for-agent
Blocked by: 28

## What to build

依子系統拆分型別與常數 header，建立總 header（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。屬於大範圍重構，以「先擴充、再遷移、最後收尾」進行：這一步只擴充，舊 header 改成只 include 新檔，所有 `.c` 不用改。

前置票：[28：第 1 階段：全集逐筆歸類（workflow）](28-phase1-classify-universe.md)

## Acceptance criteria

- [ ] 每個型別與常數屬於哪個子系統由判斷者決定；基本整數型別與跨子系統共用的型別放一份共用 header
- [ ] 總 header include 全部子系統 header
- [ ] FD2.EXE 完全不變，或只有名稱不同（依關卡跑 `hash_check.py`／`eqcheck.py`）

依據：[spec](../spec.md)。

## Comments

- 第 22 張交接：`tools/ghidra_align/` 以「定義型別的檔名主幹」決定 Ghidra category（`battle.h` 的型別要在 `/fd2/battle`），所以子系統 header 要以子系統資料夾命名，不同位置不能有同名而都定義型別的檔案（報 `src-ambiguous`）；共用 header 的檔名就是它的 category 名。struct 版面只在 `#pragma pack(1)` 之下計算，且不追蹤 include：每個定義 struct 的 header 要自己包 `#pragma pack(1)`／`#pragma pack()`。
- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 29 的 1 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。
