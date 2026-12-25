# 103: Ghidra 中函式庫部分的整理

Status: resolved
Blocked by: 76

## What to build

只改 Ghidra 與對應的紀錄，不影響 src/ 與 `FD2.EXE`：

1. 清單檔 `vendor_ghidra_findings.md`（處理完已刪除）的 93 筆：AIL、Watcom CRT、EMU387 的誤導標籤、被切碎或標成單一指標的表、被反組譯成指令的跳躍表與常數、併在一起的兩個函式、錯誤的簽章。逐筆依 asm 修正。
2. 函式庫函式的 plate 仍有流程字樣（`emit_action`、`link_vendor_lib`、`Pool:` 等，約 490 行，以 `ghidra_snapshot/comments.txt` 統計）。依 asm 與程式庫文件改寫成只說明函式的內容；`english_check.py` 完整範圍剩下的 3 則（0x37D24、0x38113、0x3F959）也在其中。
3. `ghidra_align.py` 的 7 筆 `global-type`：七張函式指標表在 Ghidra 是沒有型別的指標，src/ 是有原型的函式指標。

## Acceptance criteria

- [x] 清單每一筆都有決定：已修正，或保留並寫明理由
- [x] 函式 plate 沒有流程字樣；`python tools/english_check/english_check.py` 完整範圍結束碼 0
- [x] `ghidra_align.py` 沒有 `global-type`
- [x] 沒有 error bookmark，快照與改動同一個 commit；改到標籤或函式邊界時，`rebuild_info/records/` 對應的列與點名同步
- [x] 處理完後刪除清單檔

## Comments

### 結論

93 筆都依 asm 處理：誤導的標籤改名、被切碎的表併成有型別的陣列、被當成資料的指令與被當成指令的表各自改正、併在一起的函式拆開、錯誤的簽章修正。函式庫函式的 plate 只說明內容，沒有流程字樣。`FD2.EXE` 與 baseline 逐 byte 相同。

`ghidra_align.py` 沒有 `global-type`，函式差異 0；剩下 238 筆 `global-no-src` 不在本票範圍，結束碼因此仍是 1。

### 保留不改的項目

| 項目 | 理由 |
| --- | --- |
| `crt_equivalent_atexit_default_stub`（0x36DE3） | src/crt/crt.c 定義的函式，改名會動到 src/；用途寫在 plate |
| `crt_equivalent_get_eflags*`（0x37F86、0x3ED58） | 同上 |
| 0x4ABD5 的 FLDPI 常數錯誤 | Watcom `EMU387.LIB` 本身的缺陷，重建版連結同一個程式庫，行為相同 |
| `data_ail_startup_asctime_buffer`（0x5417C）保留 `char[36]` | 縮小型別會改變 `ailv3.lib` 的資料切分，使 `FD2.EXE` 改變；超出的 4 byte 是 CRT 的變數，寫在紀錄中 |

`AIL_internal_init_runtime_defaults` 的本體保留兩段（0x3E92C～0x3EA19 只由它以 `JMP` 進入）：切成兩個函式會改變 `ailv3.lib` 的排列，使 `FD2.EXE` 改變。

### 連帶修改

- `tools/ail_extract/` 的符號與 `libs/ailv3/` 依新名稱與簽章重新產生。
- `test_coverage.py`、`test_english_check.py` 各有一個測試以 Ghidra 的錯誤定義或中文殘留當樣本，現在已沒有這種樣本，改為自行造出。
