# 84: 音效程式庫的 `DLLLOAD.C` 模組改用原廠名稱（`MEM_*`、`VMM_*`、`DLL_*`、`FILE_*`）

Status: ready-for-agent
Blocked by: (none)

## What to build

[第 83 張](83-dpmi-cdecl-declaration.md)確認原版 `0x36107`～`0x36AE6` 的 18 個函式是音效程式庫（AIL 3）隨附、另外編譯的支援模組 `DLLLOAD.C`（依據見 `rebuild_info/original_compiler.md`「沒有堆疊探測的函式」的對照表與出處）。使用者決定這些函式要用正確的名稱。

逐一的對照（原廠名稱與原型取自 `DLL.H`；順序與另一款同年代遊戲除錯資訊中 `dllload.c` 模組的順序完全相同）：

| 位址 | 目前的名稱 | 原廠名稱 | 定義在 |
|---|---|---|---|
| `0x36107` | `crt_equivalent_lx_chunk_read` | `DLL_read`（static） | 程式庫 |
| `0x3615E` | `fd2_ail_set_alloc_fnptr` | `MEM_use_malloc` | `src/util/misc.c` |
| `0x3616E` | `fd2_ail_set_free_fnptr` | `MEM_use_free` | `src/util/misc.c` |
| `0x3617E` | `AIL_internal_alloc_and_commit` | `MEM_alloc_lock` | `ailv3.lib` |
| `0x361A5` | `AIL_internal_decommit_and_free` | `MEM_free_lock` | `ailv3.lib` |
| `0x361CC` | `fd2_dpmi_alloc_dos_memory` | `MEM_alloc_DOS` | `src/util/dpmi.c` |
| `0x36255` | `fd2_dpmi_free_dos_memory` | `MEM_free_DOS` | `src/util/dpmi.c` |
| `0x36284` | `fd2_dpmi_lock_region` | `VMM_lock_range` | `src/util/dpmi.c` |
| `0x362F1` | `fd2_dpmi_unlock_region` | `VMM_unlock_range` | `src/util/dpmi.c` |
| `0x36316` | `fd2_dpmi_lock_size` | `VMM_lock` | `src/util/dpmi.c` |
| `0x3632D` | `fd2_dpmi_unlock_size` | `VMM_unlock` | `src/util/dpmi.c` |
| `0x36344` | `crt_equivalent_lx_header_reader` | `DLL_size` | 程式庫 |
| `0x3647B` | `crt_equivalent_lx_module_loader` | `DLL_load` | 程式庫 |
| `0x368FA` | `AIL_get_last_error_code` | `FILE_error` | `ailv3.lib` |
| `0x36900` | `AIL_internal_filesize_path` | `FILE_size` | `ailv3.lib` |
| `0x36955` | `AIL_internal_load_file_to_memory` | `FILE_read` | `ailv3.lib` |
| `0x36A02` | `AIL_internal_write_buffer_to_file_create` | `FILE_write` | `ailv3.lib` |
| `0x36A71` | `AIL_internal_write_buffer_to_file_truncate` | `FILE_append` | `ailv3.lib` |

模組的兩個全域 `MEM_alloc`、`MEM_free`（`MEM_use_malloc`／`MEM_use_free` 交換的掛鉤指標）與 static 的 `disk_err` 也在原廠名稱之列，對到 Ghidra 的哪個資料符號要在本票確認。

要做的事：

1. 開工前逐一確認上表：每個函式的參數個數與行為對得上原廠原型（第 83 張只逐條讀過 `0x361CC`～`0x36343` 的 6 個；其餘 12 個目前的依據是模組內的順序與 Ghidra 簽章的參數個數）。`MEM_free_lock` 在 AIL 3.0x 是兩個參數 `(ptr, size)`，3.6 改成一個，原版是兩個參數的版本。
2. Ghidra 改名（函式與模組的全域），plate 中的舊名同步，快照重新匯出。
3. `ailv3.lib` 內以舊名引用這 6 個 `fd2_dpmi_*`（外部符號），也以舊名定義 `AIL_internal_*`；程式庫與 `ailv3.h`、`fd2common.lib` 要以 `tools/ail_extract/` 的流程重新產生，不能直接改檔。
4. src/ 改名（`util/dpmi.c`、`util/misc.c`、`util.h` 與呼叫端），依 `rebuild_info/verification.md` 過關（預期只有符號名稱與 fixup 順序改變）。參數名稱是否一併改成原廠的（`n_paras`、`protected_ptr`、`segment_far_ptr`、`selector`、`p1`、`p2`、`start`、`size`）在本票決定。
5. 知識庫、判斷者紀錄（`records/functions/`、`records/review/`、`records/classify/`、`records/data/`）、`tools/compiler_id/data/no_probe.tsv`、`tests/asm_align/functions.tsv`、區塊涵蓋與 golden 函式名單、`program_info/util.md`、`rebuild_info/ail/`、`rebuild_info/crt/` 的對照表同步。這些函式不再是 `fd2_` 開頭的遊戲函式，各工具的遊戲函式清單（判定、派工計畫、退出紀錄 `phase3_retired.tsv`）要照第 82 張處理 `delay` 的方式處理。

可用的對照資料（都不是 AIL 3.0x 的 SDK；3.0x 的程式庫檔與 `DLLLOAD.C` 沒有找到）：

- 較舊版本的 `DLLLOAD.C` 與 `DLL.H` 原始碼有兩份：AIL/32 1.05（<https://github.com/FoxAhead/IDA-Projects/tree/master/Ascendancy/Miles%20AIL%20and%20VFX/AIL2/RELEASE.105>）與 VFX 1.15（同一個 repo 的 `vfx119/VFX_115`，另有 `DLLLOAD.OBJ`）。它們早於加入 `MEM_alloc_DOS`、`VMM_*` 的版本，但可以拿來逐一確認 `DLL_read`、`DLL_size`、`DLL_load`、`FILE_*`。這兩份還沒有讀過。
- 還沒展開的地方：同一個 repo 的 `AIL2/A214_D2`～`A214_D4`、`milesss-v6.5c` 的 `include` 與 `doc`、ke5fx.com 與 archive.org。

另外兩件要在本票處理的事：

- `fd2_ail_set_free_fnptr`（`MEM_use_free`）在 src/ 還帶著原版沒有的堆疊探測：`util/misc.c` 的 `#pragma on (check_stack)` 寫在它之前，與原版差 `PUSH 4`／`CALL __CHK` 兩條。
- `MEM_use_malloc`、`MEM_use_free` 現在定義在 `util/misc.c`（`-3s`），其餘 6 個在 `util/dpmi.c`（`-4s`）。這兩個函式在兩種旗標下的輸出相同，但它們與那 6 個是同一個模組，是否搬進同一個檔在本票決定。

## Acceptance criteria

- [ ] 18 個函式逐一確認與原廠原型相符，結果記在 Comments；對不上的維持現狀並說明
- [ ] Ghidra、src/、重新產生的程式庫、知識庫與各名單都用原廠名稱，沒有殘留的舊名
- [ ] 改動通過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」，baseline 已更新；Ghidra 沒有 error bookmark，快照已重新匯出

依據：第 83 張 Comments 的使用者決定。
