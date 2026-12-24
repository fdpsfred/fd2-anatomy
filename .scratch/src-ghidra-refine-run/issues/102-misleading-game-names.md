# 102: 名稱與內容不符的遊戲全域與函式

Status: ready-for-agent
Blocked by: 76

## What to build

第 76 張依 asm 改寫資料註解時，發現一批全域、函式、struct 與 enum 常數的名稱和實際內容不符（例如 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx` 不含任何目標數）。清單是 [misleading_game_names.md](../misleading_game_names.md)，60 筆（有幾個名稱重複出現），每筆附 asm 位址。標頭註解已經寫對，只有名稱還沒改。

逐筆由判斷者依 asm 決定改名或保留（保留要寫理由），改名走詞彙補充請求（`rebuild_info/records/requests/`），以 `python tools/rewrite_run/rename.py` 套用到 src/、紀錄、測試與 Ghidra。只有 Ghidra 標籤、src/ 是區域陣列的項目，標籤改成與 src/ 的區域陣列一致的意思。改名不改變機器碼，`FD2.EXE` 要等於 baseline。

知識庫翻新（第 42 張起）之前完成，文件才不必改兩次。

## Acceptance criteria

- [ ] 清單每一筆都有決定：已改名，或保留並寫明理由
- [ ] `FD2.EXE` 等於 baseline；`ghidra_align.py --data` 與 `data_rollcall.py` 零差異；Ghidra 沒有 error bookmark，快照與改動同一個 commit
- [ ] 處理完後刪除清單檔
