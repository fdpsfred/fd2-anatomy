# 待修的程式事項

第 47、48 張核對知識庫時發現、修正後會改變 `FD2.EXE` 的事項記在這裡，當下不修。兩張票都完成、清單固定之後，由編排者一起開票修正，長測試（完整案例集的整局差分等）只跑一次。使用者決定（2026-12-28）。

- **要記的**：修正後會改變 `FD2.EXE` 的一切，包括 `src/`、`libs/`、連結指示與建置選項。
- **不記、當下就修的**：不改變 `FD2.EXE` 的修正，例如文件、註解、改名、工具與測試。以 `tools/src_refine/hash_check.py` 與 baseline 相同為準；不同就還原，改記在這裡。
- **記之前先查清楚**：對照原版 asm 確認差異成立，不記猜測。無法確認的照實寫「待確認」與缺什麼證據。文件先照原版的行為寫對，並註明重建版目前不同。
- **可能造成當機或存檔損壞的**：照樣記下，另外立刻回報編排者。

| 編號 | 發現的票 | 位置（檔案與函式、原版位址） | 原版的行為 | 重建版的行為 | 證據 | 影響 | 建議的修法 | 要跑的關卡 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 47（matched_function_sources.md） | `src/crt/crt.c` 的四個函式與 `src/include/crt.h` 的宣告：`crt_equivalent_atexit_default_stub`（0x36DE3）、`crt_equivalent_fpe_default_handler`（0x3D26E）、`crt_equivalent_matherr_default_thunk`（0x4D340）、`crt_equivalent_matherr_default_return_zero`（0x4D8EA） | 這四個就是 Watcom 程式庫模組的內容，只有一份：`exit.obj` 的 `__null_int23_exit`、`crwdata.obj` 中 `__FPE_handler`（0x5283C）的初值（1 byte 的 RET）、`__mtherr.obj` 的 `__matherr`、`matherr.obj` 的 `matherr` | 已經連入這四個程式庫模組，另外多出 `crt.c` 的四份，沒有任何地方呼叫或引用 | 9.5a 的 CLIB3S.LIB、MATH387S.LIB 目的檔與 FD2.LE 對應位址的 byte 相同；重建版 wlink map 中 `__null_int23_exit`、`crwdata` 的 1 byte `_TEXT`、`__matherr`、`matherr` 都在，`crt_equivalent_*` 標 `*`／`+`（沒有外部引用） | 行為相同，只多幾個 byte 的死碼；原版沒有這四份 | 刪掉 `src/crt/crt.c` 與 `crt.h` 的宣告，Ghidra 的四個函式改用程式庫的原名，一併改 `tools/code_emit/data/routing.json`、`tools/program_analysis/build_call_graph.py`、`tools/fd2_build/wlink_map.py`、`tools/program_analysis/crt_fid_match/` 產生 `matched_function_sources.md` 的資料與知識庫中的名稱（其餘使用處以 `git grep crt_equivalent_` 找齊，例如 `tests/testglob.c`、`tools/fd2_build/test_wlink_map.py`、`rebuild_info/crt/lookup_9.5a.json`） | 建置、更新 baseline、機器碼比對、完整案例集，`test_crt_modules.py`、`test_wlink_map.py`；其餘依 `rebuild_info/verification.md` |

## 會讓原版結果的快取全部失效的工具修正

不改變 `FD2.EXE`，但改了要重新執行原版的長測試（`tools/wgd/origcache.py` 的內容指紋包含這些程式），所以和上表一起修，長測試只跑一次。

- `tools/wgd/snapshot.py` 的 `StateReader.read`：`data_fd2_battle_tile_map_ptr` 是 1（`BATTLE_TILE_MAP_DIALOG_ONLY`，在戰場外顯示對話時設定，`src/dialog/dialog.c`）時，把低位記憶體當成地圖讀。應讀成空的。依據是讀程式，沒有重現。

## 修正票做完後要刪的工具

修正時還要用，修完、關卡都通過後在同一張票刪掉，並更新引用它們的 `_index.md`。

- 工具自己的測試（`tools/` 下的 `test_*.py`、`tools/wgd/testdata/settle/`、`tools/src_ghidra_refine/`）。只有測試借用的 `tests/emu/` 與 `tests/test_workspace_out.py` 一併處理。先確認保留的文件沒有拿某支測試當依據。
- `tools/data_design/` 的 `ghidra_apply.py`、`GhidraApply.java`、`test_ghidra_apply.py`：修正沒有大量更改型別時用不到，少量修改直接在 Ghidra 做，再以 `tools/ghidra_align/` 檢查。
