# 31: header 拆分：收尾

Status: ready-for-agent
Blocked by: 30

## What to build

各 `.c` 改成只 include 總 header，刪除舊的四個 header（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。

前置票：[30：header 拆分：拆出 globals 與 protos](30-header-split-globals-protos.md)

## Acceptance criteria

- [ ] 沒有任何檔案再 include 舊 header，舊 header 已刪除
- [ ] 每個 struct 已加位移與大小的編譯期斷言，能編譯
- [ ] FD2.EXE 完全不變，或只有名稱不同

依據：[spec](../spec.md)。

## Comments

- 第 26 張交接：寫法規則在 `rebuild_info/src_conventions.md`。斷言的寫法（陣列大小形式 `char a[offsetof(s, f) == 6 ? 1 : -1];`）只實測過「條件成立時能編譯、不產生程式碼」，還沒實測「條件不成立時 9.5a 會編譯失敗」；本張加斷言時要故意寫一個錯的位移與一個錯的大小，以正式旗標編譯確認兩者都失敗，再把 `rebuild_info/equivalence/watcom_abi.md`「型別版面與常數的 codegen」與 `rebuild_info/src_conventions.md`「struct 版面」中「條件不成立時是否編譯失敗尚未實測」改成實測結果。
- 第 30 張交接：全域與原型都已搬進子系統 header，`globals.h`、`protos.h`、`types.h`、`consts.h` 都只 include 新檔；`src/include/crtcomp.h`（沒有任何檔案 include、內容與權威原型矛盾）已刪除。刪舊 header 時要一併處理：(1) `tests/` 的 `testglob.c`、`battle/btlrng.c`、`play/capture.c`、`play/replay.c`、`save/savecsum.c`、`table/table.c` 仍 include 舊 header；(2) `tools/src_ghidra_refine/proto_asmalign_build.py` 產生的 src 複本寫入 `#include "types.h"`…`"protos.h"`；(3) 已完成階段的 workflow 腳本 `tools/code_emit/coland.wf.js`、`emit_review.wf.js`、`tools/data_emit/data_emit.wf.js`、`tools/src_refine/src_refine.wf.js` 的提示仍要 agent 改 globals.h／protos.h，要改寫成子系統 header 或在 _index 註明不再執行。另外：子系統 header 的全域與原型同在一檔，所以 include 任何一個子系統 header 就會看到該子系統的原型（`audio.h` 也帶進 `ailv3.h`）；`tests/testglob.c` 的假函式已改成與真原型、`ailv3.h` 一致，之後新增假函式也必須與原型一致。調整宣告順序會讓同一模組內未初始化全域換位（關卡是 eqcheck `PASS[RELOC]`，見 `rebuild_info/verification.md` 關卡表）。
