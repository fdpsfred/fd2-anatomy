# 原版的共用快取與重定位驗證

## 原版那一邊的共用快取

`emu`、`timing`、`func_io`、`state_snap` 原版那一邊的快照與模擬輸出與重建版無關，只產生一次，存在 `tools/shared_cache/`（所有 worktree 共用、不進 git）。任何一項指紋輸入改變就重新產生並存入，不必手動清除；重建版那一邊每次照常執行。

| 內容 | namespace | 何時重新產生 |
| --- | --- | --- |
| 戰場快照（每章兩張） | `battle_snap_original` | 原版執行的輸入改變（EXE、遊戲檔、存檔、排程、送鍵 TSR、DOSBox-X 與解碼程式，見 `tools/wgd/origcache.py`）；拍攝與檢查快照的程式改變（註解不算）；檢查所讀的原版符號換了位址 |
| 補拍的狀態快照 | `state_snap_original` | 同上，另加補拍規格的區塊（區塊外的說明文字不算）與原版任何函式的入口位址（改名不算） |
| 模擬輸出 | `emu_original`、`timing_original`、`funcio_original` | 快照的 RAM、工作檔的內容、Ghidra script 檔（包括註解）、Ghidra 或 Java 的版本改變 |

- 重拍的快照遊戲狀態相同，但不會逐 byte 相同（BIOS tick、堆疊、畫面緩衝、動畫計數），所以保存固定的一份，三個工具用同一組。取自快取的快照旁有 `cached_*.json` 記下出處。
- 拍攝原版時 DOSBox-X 的名額上限不能超過 4，否則報錯；拍攝期間輸入改變就不存入。
- 函式、案例與全域的名稱在保存的輸出中換成記號，讀出時換回這次的名稱，所以在 Ghidra 改名不會使輸出失效。
- Ghidra 有未存的修改時照樣執行與比對，但不存入：先存檔再跑，才不會每次重算。

報告的 `original` 記下原版輸出的來源：`cached`、`produced`（這次產生並存入）、`produced unsaved`（Ghidra 有未存的修改，沒有存入）、`run`（`--both`）。這次產生時輸出資料夾另有實際執行的 `.canonical.job` 與 `.canonical.tsv`。

## 重定位驗證

`layout.py` 以 code 物件中的 fixup 定出每個 LE 物件的執行時基底（必須全部一致，並與內容簽章找到的位置相同），再把整個 code 物件重定位後與快照逐 byte 比對。唯一允許不同的是 CRT 啟動時寫進 code 物件、由 `__GETDS` 讀回的資料段選擇子。失敗表示快照不是這支 EXE 的，或程式碼在執行中被改寫。

原版有三個物件（code、DGROUP、FAR_DATA），重建版兩個（FAR_DATA 併入 DGROUP），所以同名全域在兩邊的位址不同。堆疊上下限在兩邊名稱不同，對照表是 `emu.py` 的 `CRT_ALIAS`。
