# 109: 兩個讀取 EFLAGS 的函式移進 AIL 程式庫

Status: resolved
Blocked by: 106

## What to build

`crt_equivalent_get_eflags_thunk`（0x37F86，5 byte 的 `JMP`）與它跳到的 `crt_equivalent_get_eflags`（0x3ED58，`PUSHFD; POP EAX; CLI; RET`）在原版夾在 AIL 函式之間，分別落在 `AIL_internal_init_globals_once` 與 `AIL_internal_register_state_globals` 鎖定的範圍內；呼叫者是 AIL 的中斷處理。重建版由 `src/crt/crt.c` 定義（第 84 張），連結在遊戲的程式碼中，不在任何鎖定範圍內。這是[第 107 張](107-ail-data-in-code-segment.md)之後只剩的函式鎖定差異。

使用者決定（2026-12-28）：移進 `ailv3.lib`，取代第 84 張對這兩個函式的決定。

## Acceptance criteria

- [x] 先確認這兩個函式屬於哪個原廠模組（AIL 的組語、編譯器產生，或 CRT）與依據；判斷不出來就照實寫。名稱與歸類不符時，Ghidra、`src/` 的引用、`rebuild_info/crt/`、`rebuild_info/ail/` 一起改
- [x] 兩個函式由 `tools/ail_extract` 的流程從原版抽出、照原版順序放在程式庫中，`src/crt/crt.c` 不再定義它們；`src_pool.py` 與獨立測試程式配合更新。遊戲沒有其他呼叫者，或列出並處理
- [x] `verify_lib.py` 對新程式庫與連結後的 `FD2.EXE` 都是 0 差異，兩個函式的 byte、順序與參照也在比對範圍內
- [x] `VMM_lock_range`／`VMM_lock` 的全部呼叫重新對照，鎖定的函式與原版一致；`rebuild_info/ail/inventory.md` 的那一則差異已刪除
- [x] `run_test.py` 與 `sound_run.py` 通過，中斷中執行到移入的函式
- [x] 依 `rebuild_info/verification.md` 過完適用的全部關卡，包括完整案例集的整局差分；更新 baseline，記下新舊雜湊；例外紀錄逐則重查
- [x] 使用者追加（2026-12-28）：鎖定的內容要與原版完全相同，不多不少。先把差異一次找齊修完、靜態比對歸零，才跑整局差分等長測試
- [x] 原版每一個 `VMM_lock_range`、`VMM_lock`、`VMM_unlock_range`、`VMM_unlock` 呼叫逐一列表：起點與終點落在哪個符號的哪個位移、長度、範圍內依序的每個函式與資料、對齊空白；重建版逐項相同。程式庫以外的呼叫者核對起點與長度的算法
- [x] `AIL_internal_register_mix_globals` 對 0x538A0 到 0x538C0 的鎖定，最後一個 byte 所屬的變數也與原版相同；做不到就寫明原因與證據並單獨回報。不加假資料、不改 vendor 內容、不寫死位址
- [x] 上述比對是 `verify_lib.py --exe` 的關卡，有差異就以非 0 結束，並寫進 `rebuild_info/verification.md` 中改到 AIL 程式庫或連結排列時適用的關卡
- [x] `ailv3.lib` 與原版其他已知而未處理的差異完整列出；與鎖定範圍有關的在這張票修完，無關的附影響與建議
- [x] 文件寫明 DPMI 以 4 KB 分頁為單位鎖定的影響與兩邊的實際情形
- [x] 提到「由 src/ 定義」的文件、紀錄與工具說明都已更新

依據：[spec](../spec.md)。

## Comments

- 歸屬：兩個函式是 AIL 的 `AIL_disable_interrupts`（0x37F86）與它的本體 `AIL_internal_disable_interrupts_inner`（0x3ED58）。依據是 AIL 3.03 的 `AIL.H` 宣告次序與原版位址次序一致、前後沒有模組邊界的填充，且 Watcom 9.5a 的程式庫與目的檔都沒有這串指令。原廠的檔名與本體的原名查不到，本體的名稱是我們取的。同一份標頭另外更正了八個名稱（`AIL_lock`、`AIL_unlock`、`AIL_restore_interrupts`、`AIL_background` 與各自的本體），並拆出 `AIL_internal_install_timer_isr`（0x3E92C）。遊戲沒有呼叫這兩個函式。
- 鎖定範圍：`ailv3.lib` 改成依原版的六個模組切成目的檔，每個目的檔有自己的 `_TEXT`、`CONST`、`_DATA`、`_BSS`；連結設定加上兩個 `reference`，mixer 範圍的最後一個 byte 因此與原版一樣屬於 `math2err`。`verify_lib.py --exe` 逐項比對 80 個鎖定與解鎖呼叫，0 差異，沒有未列入的呼叫；列表由它印出。DPMI 分頁的影響見 `rebuild_info/ail/inventory.md`「鎖定的記憶體」。
- 另外修正兩筆歸屬：0x51840 的字元分類表是 CRT 的 `_IsTable`，改為外部引用；0x5417C 的緩衝區是 32 byte，後面的 0x5419C、0x5419D 是 CRT 的 `__nheap_clean`、`__fheap_clean`。
- 剩下的差異有兩項，已決定不處理，理由見 `rebuild_info/ail/inventory.md`「ailv3.lib build artifact」：資料與 8 的倍數的相對位置；模組之間 CRT 程式碼的次序與大小。
- 關卡：遊戲函式機器碼相同（只有 `fd2_pathfind_check_destination_save_path` 之後的對齊填充不同）；整局差分正式建置 143/143 案例一致（檢查點 3530/3533，3 個原版判定不出），區塊涵蓋率版跑挑出的 1 個案例，5/5 一致，改變的區塊有執行到；golden 5/5；單元測試 30/30；點名 failures 0；`run_test.py`、`sound_run.py` 通過，兩邊的計時器中斷都執行到移入的函式。
- 雜湊：舊 `9421496d9cad5ba6e3ff356f3cf8f69c6a191ddbdb993f00256fffb7067baca8`，新 `7b5f8ae9b4d2f41f8d3370a8b987b2d495979b238a1ff936df3b1b32cf1c5e47`。
- 例外紀錄全部仍成立，兩則更新了重建版的位址；`rebuild_info/records/runtime/P1-132.md` 重測，三種環境的終點與不同的 byte 數都不變。
- `tools/src_refine/data/src_info*.json` 仍是舊名稱：那是歷史快照，沒有工具讀它，不改。
