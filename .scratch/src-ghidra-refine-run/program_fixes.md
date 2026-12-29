# 待修的程式事項

第 47、48 張核對知識庫時發現、修正後會改變 `FD2.EXE` 的事項記在這裡，當下不修。兩張票都已完成、清單已固定，由編排者一起開票修正，長測試（完整案例集的整局差分等）只跑一次。使用者決定（2026-12-28）。

- **要記的**：修正後會改變 `FD2.EXE` 的一切，包括 `src/`、`libs/`、連結指示與建置選項。
- **不記、當下就修的**：不改變 `FD2.EXE` 的修正，例如文件、註解、改名、工具與測試。以 `tools/src_refine/hash_check.py` 與 baseline 相同為準；不同就還原，改記在這裡。
- **記之前先查清楚**：對照原版 asm 確認差異成立，不記猜測。無法確認的照實寫「待確認」與缺什麼證據。文件先照原版的行為寫對，並註明重建版目前不同。
- **可能造成當機或存檔損壞的**：照樣記下，另外立刻回報編排者。

第 110 張已修正下面兩節的全部事項（2026-12-29），每一則的結果寫在各節末尾。

| 編號 | 發現的票 | 位置（檔案與函式、原版位址） | 原版的行為 | 重建版的行為 | 證據 | 影響 | 建議的修法 | 要跑的關卡 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 47（matched_function_sources.md） | `src/crt/crt.c` 的四個函式與 `src/include/crt.h` 的宣告：`crt_equivalent_atexit_default_stub`（0x36DE3）、`crt_equivalent_fpe_default_handler`（0x3D26E）、`crt_equivalent_matherr_default_thunk`（0x4D340）、`crt_equivalent_matherr_default_return_zero`（0x4D8EA） | 這四個就是 Watcom 程式庫模組的內容，只有一份：`exit.obj` 的 `__null_int23_exit`、`crwdata.obj` 中 `__FPE_handler`（0x5283C）的初值（1 byte 的 RET）、`__mtherr.obj` 的 `__matherr`、`matherr.obj` 的 `matherr` | 已經連入這四個程式庫模組，另外多出 `crt.c` 的四份，除了 `crt_equivalent_matherr_default_thunk` 跳到 `crt_equivalent_matherr_default_return_zero`，沒有其他引用 | 9.5a 的 CLIB3S.LIB、MATH387S.LIB 目的檔與 FD2.LE 對應位址的 byte 相同；重建版 wlink map 中 `__null_int23_exit`、`crwdata` 的 1 byte `_TEXT`、`__matherr`、`matherr` 都在，`crt_equivalent_*` 標 `*`／`+`（沒有外部引用） | 行為相同，只多幾個 byte 的死碼；原版沒有這四份 | 刪掉 `src/crt/crt.c` 與 `crt.h` 的宣告，Ghidra 的四個函式改用程式庫的原名，一併改 `tools/code_emit/data/routing.json`、`tools/program_analysis/build_call_graph.py`、`tools/fd2_build/wlink_map.py`、`tools/program_analysis/crt_fid_match/` 產生 `matched_function_sources.md` 的資料與知識庫中的名稱（其餘使用處以 `git grep crt_equivalent_` 找齊，例如 `rebuild_info/src_map.md`、`tools/fd2_build/test_wlink_map.py`、`rebuild_info/crt/lookup_9.5a.json`） | 建置、更新 baseline、機器碼比對、完整案例集，`test_crt_modules.py`、`test_wlink_map.py`；其餘依 `rebuild_info/verification.md` |

- 第 1 則**已修正**（第 110 張）：四個函式與 `crt.h` 已刪除，`FD2.EXE` 中對應的程式庫模組各一份，Ghidra 改用程式庫的原名（0x3D26E 在目的檔中沒有公開名稱，用 `crt_fpe_default_handler`）。`FD2.EXE` 的 sha256 由 `7b5f8ae9…` 變成 `625c5fac…`，其他函式的機器碼與全部資料相同，143 個案例全部一致。

## 會讓原版結果的快取全部失效的工具修正

不改變 `FD2.EXE`，但改了要重新執行原版的長測試（`tools/wgd/origcache.py` 的內容指紋包含這些程式），所以和上表一起修，長測試只跑一次。

- `tools/wgd/snapshot.py` 的 `StateReader.read`：`data_fd2_battle_tile_map_ptr` 是 1（`BATTLE_TILE_MAP_DIALOG_ONLY`，在戰場外顯示對話時設定，`src/dialog/dialog.c`）時，把低位記憶體當成地圖讀。修法：這個值是 1 時與 0 一樣讀成空的；`tools/fd2_diff/extract_state.py` 有同樣的讀法，一起改。已重現：把一份原版戰場快照的指標改成 1 再執行現行的 `read`，讀出 193,924 bytes 的低位記憶體當地圖，正常是 2,308 bytes。目前快取的檢查點沒有一筆的指標是 1，所以既有的比對結果不受影響。關卡：`tools/wgd/` 的測試，再重新收集原版的快取並跑完整案例集。
- **已修正**（第 110 張）：兩支工具在指標是 1 時都讀成空的，`tools/wgd/test_wgd.py` 有測試；`tests/play/replay.c` 的 `dump_mem` 有同樣的讀法，一起改了。原版快取已重新收集，與舊快取比對，3530 個穩定的檢查點狀態全部相同。
