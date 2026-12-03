# 84: 音效程式庫的 `DLLLOAD.C` 模組集中成一個 C 檔並改用原廠名稱（`MEM_*`、`VMM_*`、`DLL_*`、`FILE_*`）

Status: ready-for-agent
Blocked by: (none)

## What to build

[第 83 張](83-dpmi-cdecl-declaration.md)確認原版 `0x36107`～`0x36AE6` 的 18 個函式是音效程式庫（AIL 3）隨附、另外編譯的支援模組 `DLLLOAD.C`，不是遊戲原始碼（依據、出處與對照表見 `rebuild_info/original_compiler.md`「沒有堆疊探測的函式」）。重建版目前把這個模組切成四塊、用了三種命名：

| 位址 | 目前的名稱 | 原廠名稱 | 目前定義在 |
|---|---|---|---|
| `0x36107` | `crt_equivalent_lx_chunk_read` | `DLL_read`（static） | `src/crt/crt.c` |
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
| `0x36344` | `crt_equivalent_lx_header_reader` | `DLL_size` | `src/crt/crt.c` |
| `0x3647B` | `crt_equivalent_lx_module_loader` | `DLL_load` | `src/crt/crt.c` |
| `0x368FA` | `AIL_get_last_error_code` | `FILE_error` | `ailv3.lib` |
| `0x36900` | `AIL_internal_filesize_path` | `FILE_size` | `ailv3.lib` |
| `0x36955` | `AIL_internal_load_file_to_memory` | `FILE_read` | `ailv3.lib` |
| `0x36A02` | `AIL_internal_write_buffer_to_file_create` | `FILE_write` | `ailv3.lib` |
| `0x36A71` | `AIL_internal_write_buffer_to_file_truncate` | `FILE_append` | `ailv3.lib` |

模組的兩個全域 `MEM_alloc`、`MEM_free`（`MEM_use_malloc`／`MEM_use_free` 交換的掛鉤指標，現在是 `data_ail_alloc_fnptr`、`data_ail_free_fnptr`）與 static 的 `disk_err` 也在原廠名稱之列；`disk_err` 對到哪個資料符號要在本票確認。

使用者的決定：

1. 這些函式要用正確的（原廠）名稱。
2. 18 個函式全部以 C 留在 src/，集中成一個標明是程式庫模組的檔（對應原廠的 `DLLLOAD.C`），整檔以原版的設定編譯（關掉堆疊探測、`cdecl` 的宣告、`-4s`）；不放進 `ailv3.lib`。理由：原廠本來就以原始碼提供這個模組，而 `ailv3.lib` 是從執行檔切出來的機器碼，放進去只會變得不可讀。

要做的事：

1. **逐一確認對照**。開工前對每個函式確認參數個數與行為對得上原廠原型。第 83 張只逐條讀過 `0x361CC`～`0x36343` 的 6 個；其餘 12 個目前的依據是模組內的順序與 Ghidra 簽章的參數個數。`MEM_free_lock` 在 AIL 3.0x 是 `(ptr, size)` 兩個參數（3.6 改成一個），原版是兩個參數的版本。
2. **集中成一個檔**。新檔的位置與檔名（例如 `src/ail/dllload.c` 或沿用 `src/util/`）、對應的 header、`tools/fd2_build/build_fd2.py` 的 `FILE_CF`（`-4s` 從 `util/dpmi.c` 移到新檔）在本票決定。函式在檔內的順序照原版的位址順序。
   - 已是 C 的 11 個搬進新檔：`util/dpmi.c` 的 6 個（已與原版逐 byte 相同）、`util/misc.c` 的 2 個、`crt/crt.c` 的 3 個。
   - `ailv3.lib` 內的 7 個（`MEM_alloc_lock`、`MEM_free_lock`、`FILE_error`、`FILE_size`、`FILE_read`、`FILE_write`、`FILE_append`）改寫成 C，從 `ailv3.lib` 移出；程式庫以 `tools/ail_extract/` 的流程重新產生，不能直接改檔（`ailv3.lib` 目前也以舊名引用 6 個 `fd2_dpmi_*`）。`fd2common.lib` 的內容與去留一併檢討。
   - 每個函式以 `tools/compiler_id/noprobe.py dist` 的做法量與原版的距離，目標是全部為 0；做不到的記下原因。`fd2_ail_set_free_fnptr` 在 src/ 還帶著原版沒有的堆疊探測（`util/misc.c` 的 `#pragma on (check_stack)` 寫在它之前），搬進新檔後應該消失。兩個 `MEM_use_*` 在 `-3s` 與 `-4s` 下的輸出相同；三個 `DLL_*` 與 7 個改寫的函式在 `-4s` 下是否與原版相同還沒有量過。
3. **改名**。Ghidra（函式與模組的全域，plate 中的舊名同步，快照重新匯出）、src/ 與呼叫端、重新產生的程式庫。參數名稱是否一併改成原廠的（`n_paras`、`protected_ptr`、`segment_far_ptr`、`selector`、`p1`、`p2`、`start`、`size`、`fn`，區域變數 `inregs`、`outregs`、`success`）在本票決定。
4. **驗證**。依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」；7 個改寫的函式由程式庫的機器碼換成編譯的 C，屬於改到 code，走完整路徑。
5. **同步**。知識庫、判斷者紀錄（`records/functions/`、`records/review/`、`records/classify/`、`records/data/`）、`tools/compiler_id/data/no_probe.tsv`、`tests/asm_align/functions.tsv`、區塊涵蓋與 golden 函式名單、`program_info/util.md`、`rebuild_info/ail/`、`rebuild_info/crt/` 的對照表、`rebuild_info/src_map.md`。這些函式不再是 `fd2_` 開頭的遊戲函式，各工具的遊戲函式清單（判定、派工計畫、退出紀錄 `phase3_retired.tsv`）照第 82 張處理 `delay` 的方式處理；第 3 階段（第 35、36 張）中屬於這些函式的單位與 `phase1_followups.tsv` 的項目一併處理。

可用的對照資料（都不是 AIL 3.0x 的 SDK；3.0x 的程式庫檔與 `DLLLOAD.C` 沒有找到）：

- `DLL.H` 的兩份拷貝（Thief 2、MiG Alley 的原始碼釋出）與 Master of Orion 2 除錯資訊中 `dllload.c` 模組的名稱、參數與區域變數，網址在 `rebuild_info/original_compiler.md`。
- 較舊版本的 `DLLLOAD.C` 與 `DLL.H` 原始碼有兩份：AIL/32 1.05（<https://github.com/FoxAhead/IDA-Projects/tree/master/Ascendancy/Miles%20AIL%20and%20VFX/AIL2/RELEASE.105>）與 VFX 1.15（同一個 repo 的 `vfx119/VFX_115`，另有 `DLLLOAD.OBJ`）。它們早於加入 `MEM_alloc_DOS`、`VMM_*` 的版本，但可以拿來對照 `DLL_read`、`DLL_size`、`DLL_load`、`FILE_*` 的寫法。這兩份還沒有讀過。
- 後來的版本（MSS 6.5c）把這個檔改名為 `MEMFILE.C`，原始碼在 <https://github.com/sigmaco/milesss-v6.5c/blob/master/dos/MEMFILE.C>，可以對照 7 個要改寫的函式；它比原版晚七年，寫法不一定相同。
- 還沒展開的地方：FoxAhead 那個 repo 的 `AIL2/A214_D2`～`A214_D4`、`milesss-v6.5c` 的 `include` 與 `doc`、ke5fx.com 與 archive.org。

## Acceptance criteria

- [ ] 18 個函式逐一確認與原廠原型相符，結果記在 Comments；對不上的維持現狀並說明
- [ ] 18 個函式都以 C 定義在同一個標明是程式庫模組的檔，以原版的設定編譯；`ailv3.lib` 已重新產生、不再含那 7 個函式；逐函式與原版的距離記在 Comments
- [ ] Ghidra、src/、重新產生的程式庫、知識庫與各名單都用原廠名稱，沒有殘留的舊名
- [ ] 改動通過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」，baseline 已更新；Ghidra 沒有 error bookmark，快照已重新匯出

依據：第 83 張 Comments 的使用者決定，以及其後的使用者決定（全部以 C 留在 src/、集中成一個檔）。
