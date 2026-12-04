# 86: 改用 WPP386（一）：src/ 與測試改成 WPP386 接受的寫法

Status: ready-for-agent
Blocked by: (none)

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 1 項與第 5 項第 1 步。編譯器還是 WCC386，這張票只改寫法，`FD2.EXE` 的內容不該改變。

1. `tools/compiler_id/data/cpp_fixes.json` 記錄的 42 處（17 個檔）照記錄的改法寫進 src/。
2. `libs/ailv3/ailv3.h` 拿掉 `__cdecl` 關鍵字、保留 `#pragma aux`（規劃的 T2、T3）；產生它的 `tools/ail_extract/gen_ailv3_h.py` 若仍是它的來源就一起改。
3. `src/include/fd2.h` 以 `#ifdef __cplusplus`／`extern "C"` 包住全部子系統 header；`table/anitab.c`、`table/btltab.c`、`table/chtab.c` 的 7 張函式指標表的定義包進 `extern "C"`（T4）；`crt_equivalent_matherr_default_return_zero` 在 `crt.h` 補宣告（T6）。
4. `tests/testglob.c` 的三類 WPP386 錯誤修正（T13）：`AIL_*` 替身拿掉 `__cdecl`、函式指標表的定義包進 `extern "C"`、補 `#include <string.h>`。
5. `cpp_fixes.json`、`fixes.py` 不再需要：`tools/compiler_id/compile.py` 的來源 `F` 併回 `S`，相關測試與 `_index.md` 同步。
6. `rebuild_info/src_conventions.md` 記下新的寫法規定：`extern "C"` 的位置、函式指標表的定義、檔名維持 `.c`、只保證 WPP386 可編譯。

## Acceptance criteria

- [ ] 以現行的 WCC386 建置：`hash_check.py` 通過；`crt/crt.c` 搬動定義若改變函式順序，改以機器碼比對確認只有位置不同，過關後更新 baseline
- [ ] 單元測試建置（`tools/code_emit/build_test.py`）與 replay 建置通過
- [ ] 在暫存區以 WPP386（flat）編譯 src/ 與 tests/ 的每個 `.c`（`ail/dllload.c` 除外）：0 錯誤、0 警告
- [ ] `tools/compiler_id/` 的測試通過，知識庫與 `_index.md` 同步
