# 84: 音效程式庫的 `DLLLOAD.C` 模組集中成一個 C 檔並改用原廠名稱（`MEM_*`、`VMM_*`、`DLL_*`、`FILE_*`）

Status: resolved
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

- [x] 18 個函式逐一確認與原廠原型相符，結果記在 Comments；對不上的維持現狀並說明
- [x] 18 個函式都以 C 定義在同一個標明是程式庫模組的檔，以原版的設定編譯；`ailv3.lib` 已重新產生、不再含那 7 個函式；逐函式與原版的距離記在 Comments
- [x] Ghidra、src/、重新產生的程式庫、知識庫與各名單都用原廠名稱，沒有殘留的舊名
- [x] 改動通過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」，baseline 已更新；Ghidra 沒有 error bookmark，快照已重新匯出

依據：第 83 張 Comments 的使用者決定，以及其後的使用者決定（全部以 C 留在 src/、集中成一個檔）。

## Comments

- **逐一確認對照**：18 個函式的原版 asm 逐條讀過，參數個數與行為都與 `DLL.H` 的原型相符，沒有對不上的。對照的原始碼是 AIL/32 1.05 的 `DLLLOAD.C`／`DLL.H`（`DLL_*`、`FILE_*`）與 MSS 6.5c 的 `MEMFILE.C`（記憶體函式）。原版（3.0x）相對於 1.05 的差別：配置改經 `MEM_alloc`／`MEM_free`；`DLL_size` 每個物件加 15 byte；`DLL_load` 只對第一個以外的物件做段落對齊，對齊量取自輸出區塊位址的低 4 位元。`MEM_free_lock` 是 `(ptr, size)` 兩個參數的版本。`disk_err` 是 `0x52754`（只有 `FILE_*` 的 5 個函式引用）。
- **集中成一個檔**：`src/ail/dllload.c`（新的子系統 `ail`），宣告在 `src/include/ail.h`；函式依原版的位址順序。`src/util/dpmi.c` 刪除，`util/misc.c` 的 2 個、`crt/crt.c` 的 3 個搬走，`ailv3.lib` 內的 7 個改寫成 C。參數與區域變數一併改成原廠的名稱（`n_paras`、`protected_ptr`、`segment_far_ptr`、`selector`、`p1`、`p2`、`start`、`size`、`fn`、`inregs`、`outregs`、`success` 等；含大寫的 `LX_hdr`、`LX_offset` 依 src 的命名規則寫成小寫）。`DLL_read` 照原廠寫成 static。宣告用 `#pragma aux <函式> modify [eax ebx ecx edx];`，不用 `cdecl` 關鍵字（改變符號名稱；加 `"*"` 改回來時編譯結果不同，14 個函式、距離總和 366）。
- **與原版的距離**（`python tools/compiler_id/dllload.py`，新工具，量法與 `noprobe.py dist` 相同）：WCC386 9.5a 加 `-4s` 時 18 個函式全部是 0，byte 數也全部相同（87／16／16／39／39／137／47／109／37／23／23／311／1151／6／85／173／111／118）。9.5b、9.5c、`-5s` 相同；9.5 只有 `MEM_alloc_DOS` 差 4；`-3s` 時 13 個不同、總和 286。7 個由程式庫機器碼改成編譯 C 的函式，機器碼比對判為「內容相同、只是改名」。
- **原廠的記憶體模型是 `-mf`，重建版沒有採用**（請使用者過目這個取捨）：原版把 `cword` 的兩份初值放在程式碼段、模組第一個函式之前（`0x360FF`、`0x36103`），WCC386 加 `-mf` 的輸出正是這個擺法（距離仍全為 0）。重建版只加 `-4s`：加 `-mf` 時區塊涵蓋率版的檢查（`tools/wgd/blockcov.py`）會拒絕建置，因為它把程式碼段中遊戲函式視窗內的每個 byte 都當成程式碼。兩份初值在重建版位於資料段，讀取它們的指令相同、行為不變。要採用 `-mf` 得先讓驗證工具認得程式碼段裡的資料；依據與實測寫在 `rebuild_info/original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」。
- **`ailv3.lib` 重新產生**（`tools/ail_extract/` 的流程，從目前的 Ghidra）：421 個函式（原本 428），不含這個模組；程式庫對模組的引用都是外部符號。rel32 判定檔 1393 筆（去掉 7 個函式自己的 15 筆；指向這個模組的判定改成新增的 `AIL_to_src`，取代 `AIL_to_fd2common`）。**與本票無關、但重新產生時一併生效的差別**：Ghidra 的 AIL 資料標籤在上次產生程式庫之後改過（字串改從真正的起點定義等），所以新程式庫不再含字串之間的對齊填充（21 處、1～3 byte）與 `0x53730` 的 64 byte（那是 CRT 387 模擬器的緩衝區，先前被算進 AIL 的一筆資料）；逐 byte 比對新舊涵蓋範圍，少掉的只有這些與本模組的 12 byte。流程的修正：snippet 6 補收 `ail_*` 標籤（否則 `ail_mix_pitch_int` 的 8 byte 會漏掉）、`dump_ghidra_supplements.py` 改成可以直接執行、`test_dump_ail_set.py` 的 T4 改成容許 size 0 的標籤並檢查它落在某筆資料之內（原本的檢查對既有的清單就不成立）。
- **`fd2common.lib` 退場**：它的 8 個函式現在都是 src/ 的 C（6 個在這個模組、2 個 `crt_equivalent_get_eflags*` 在 `crt/crt.c`），流程不再產生它；由 src/ 定義而程式庫引用的符號列在 `tools/ail_extract/src_pool.py`。獨立的音效測試（`run_test.py`）與 `tools/snd_kbd_diag/run_sfxdiag.py` 改成編譯這兩個 C 檔；`run_test.py --build-only` 實跑 `BUILD_OK`。**沒有做的**：實際播放的獨立測試（`run_test.py` 不加 `--build-only`、`run_sfxdiag.py`）需要非 silent 的 DOSBox-X 與音效裝置，沒有跑；`bin_to_omf.py --mode per-item`（備用模式）沒有實跑。
- **改名**：Ghidra 的 18 個函式、`disk_err`／`MEM_alloc`／`MEM_free`、`"LX"` 字串標籤（`data_dllload_string_lx_module_magic_502f0`）已改；簽章、參數名、plate 與 src/ 一致（`MEM_use_malloc`、`MEM_use_free` 的函式指標參數在 Ghidra 寫成 `void *`）；型別在 `/fd2/ail`（`dpmi_function` 由 `/fd2/util` 移來，新增 6 個 enum、3 個 struct）；其他註解中的舊名已換掉。沒有 error bookmark，已存檔並重新匯出快照。
- **驗證**（直接在主線 checkout，`base` 是 `e4b0a51f`，完整路徑）：
  - 建置與組語逐條比對通過（`tests/asm_align/functions.tsv` 去掉 7 列 `not_asm`，名單只剩 `asm` 列）。機器碼比對：51 個函式不同、另 94 個引用了內容不同的資料區段；逐一看過，差異只有呼叫與資料目標的名稱、模組連結順序造成的相鄰符號與位移（字串常數相對 `__nullarea` 移了 4 byte、CRT 的 `memcpy`／`outp` 邊界），以及程式庫資料的重新排列；LE 標頭沒有不同。
  - 靜態 review 點名 `failures 0`；資料點名（`data_rollcall.py --complete`）`failures 0`。
  - 整局差分：6 個案例、101 個檢查點全部一致。第一次執行時我同時跑了其他工具，3 個案例超過牆鐘上限；沒有其他負載時重跑全部完成。沒有被任何案例執行到的區塊只有靜態 review（工具列出的清單在 `workspace/wgd/changed_blocks.json`；這些函式的 src/ 沒有改，差別只在連結位置）。
  - golden 5 個場景都通過（含傷害公式 oracle）；單元測試依範圍判定要跑，30 項通過。受影響的計算類函式 2 個（`fd2_play_spell_cast_sequence`、`fd2_recalculate_combat_stats`）都還沒有第 2 層規格；受影響的時序敏感函式 9 個，沒有任何一個被既有的計時規格涵蓋；沒有手寫組語函式受影響。
  - baseline 已更新。
- **同步**：
  - 判斷者紀錄：8 個不再是遊戲函式的單位，`records/functions/`（8）、`review/`（7）、`classify/`（8）的紀錄與 `static_only.tsv` 的 4 列刪除；資料物件紀錄 `params_util_dpmi`、`rest_util_dpmi`（全部的 key 都屬於這些函式）刪除，`params_library`、`object2_00052539`、`object2_00050004` 改成新名稱與新位置；`data_units.tsv` 去掉兩列。
  - `tools/compiler_id/data/no_probe.tsv` 去掉 8 列（91 個：68 手寫組語、23 編譯器片段），`compiler_no_probe` 這個判定不再使用、從工具移除；`original_compiler.md`、`equivalence/rules.md` 的計數同步。
  - 區塊涵蓋與 golden 函式名單共 148 份去掉 6 列 `fd2_dpmi_*`；`tools/code_emit/data/routing.json` 改成 18 筆指向 `ail/dllload.c`（657 筆），`routing.md` 順手修掉既有的兩處計數落差。
  - `tools/program_analysis/build_call_graph.py` 的 `categorise()` 認得這個模組的名稱（`ail` pool、由 src/ 產生）。
  - 知識庫：新增 `program_info/ail.md`；`program_info/util.md`、`rebuild_info/` 的 `original_compiler.md`、`src_map.md`、`ail/`、`crt/`、`link/` 等與各工具的 `_index.md` 同步。
  - 退出紀錄 `phase3_retired.tsv` 加 7 個單位（8 個函式；`fd2_dpmi_unlock_region` 是 `fd2_dpmi_lock_region` 這個單位的成員），`plan.py` 重跑通過（496 個單位）；`phase1_followups.tsv` 中這些單位掛在第 36 張的 7 則（第 62、63、64、102、561、573、574 則）已由本票的寫法解決，改掛本票。第 65 則（第 47 張，`watcom_abi.md` 對 `cdecl` 保存 `EBX` 的說法）不屬於本票，維持原狀。

