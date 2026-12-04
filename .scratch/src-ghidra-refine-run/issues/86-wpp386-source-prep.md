# 86: 改用 WPP386（一）：src/ 與測試改成 WPP386 接受的寫法

Status: resolved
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

- [x] 以現行的 WCC386 建置：`hash_check.py` 通過；`crt/crt.c` 搬動定義若改變函式順序，改以機器碼比對確認只有位置不同，過關後更新 baseline
- [x] 單元測試建置（`tools/code_emit/build_test.py`）與 replay 建置通過
- [x] 在暫存區以 WPP386（flat）編譯 src/ 與 tests/ 的每個 `.c`（`ail/dllload.c` 除外）：0 錯誤、0 警告
- [x] `tools/compiler_id/` 的測試通過，知識庫與 `_index.md` 同步

## Comments

- 完成。各項的結果：
  - **src/**：`cpp_fixes.json` 的 42 處（17 個檔）已寫進 src/。`crt/crt.c` 的 `crt_equivalent_matherr_default_return_zero` 連同它的標頭註解搬到 `crt_equivalent_matherr_default_thunk` 之前，並在 `crt.h` 補宣告。`fd2.h` 定義 `FD2_EXTERN_C_BEGIN`／`FD2_EXTERN_C_END`（C 編譯器下是空的）並包住全部子系統 header；7 張函式指標表的定義各以這兩行包住。
  - **`ailv3.h`**：`gen_ailv3_h.py` 仍是它的來源（改動前重新產生的結果與 `libs/ailv3/ailv3.h` 相同），所以改產生器再重新產生；103 個原型拿掉 `__cdecl`。`rebuild_info/ail/calling_convention.md` 同步。
  - **`tests/testglob.c`**：16 個 `AIL_*` 替身拿掉 `__cdecl`、函式指標表包進 `FD2_EXTERN_C_BEGIN`／`END`、補 `#include <string.h>`。
  - **`tools/compiler_id/`**：`fixes.py`、`data/cpp_fixes.json` 刪除；`compile.py` 的 tag 只剩 `S`（`compile.py src --versions 0ABC` 取代 `fixed`，`options` 直接編譯 src/），`asmdecl.py` 改用 `compile.copy_src()`。新增 `wppcheck.py`：把 src/ 與 tests/ 複製到暫存區，以 WPP386、正式建置旗標去掉 `-ms`（flat）編譯每個 `.c`（`ail/dllload.c` 除外；含 `FD2_REPLAY`、`FD2_PORTABLE_C` 區段的檔另外各加編一次），由 `test_compiler_id.py` 的 `Dosbox` 測試固定「零錯誤、零警告」。
  - **規定**：`rebuild_info/src_conventions.md` 新增「C++ 編譯器接受的寫法」一節。
- 驗收的實跑結果（編譯器仍是 WCC386）：
  - 建置 0 警告、組語逐條比對 7 個函式 PASS。`FD2.EXE` 的 sha256 改變（`crt.c` 的兩個函式在 `_TEXT` 中互換位置：`fd2.map` 中 `…return_zero` 由 `…thunk` 之後變成之前）；`code_compare.py compare base` 對 972e776a 是 `ALL SAME`（1312 個函式、資料與 LE 標頭都相同）。baseline 已更新，之後 `hash_check.py` 與 `eqcheck.py`（STRICT）通過。靜態 review 點名 `failures 0`。
  - `build_test.py`：`gate_pass` true、30 個測試通過、0 失敗、0 警告。`build_replay.py`：`FD2RP.EXE` 0 警告、0 未定義，組語逐條比對 PASS。
  - `wppcheck.py`：77 次編譯（src/ 63 個檔、加 `-DFD2_REPLAY` 4 個、加 `-DFD2_PORTABLE_C` 3 個、tests/ 7 個）全部沒有錯誤與警告。
  - `test_compiler_id.py`：`Unit` 39 個、`Dosbox` 10 個全部通過。
- 沒有留下待辦項目。
