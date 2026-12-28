# 原版的共用快取與重定位驗證

## 原版那一邊的共用快取

`emu`、`timing`、`func_io`、`state_snap` 原版那一邊的快照與模擬輸出與重建版無關，只產生一次，經 [`tools/shared_cache/`](../shared_cache/usage.md) 存在 repo 外、所有 worktree 共用的快取。任何一項指紋輸入改變就重新產生並存入，不必手動清除；重建版那一邊每次照常執行。

| 內容 | namespace | 何時重新產生 |
| --- | --- | --- |
| 戰場快照（每章兩張） | `battle_snap_original` | 原版執行的輸入改變：EXE、遊戲檔、存檔、按鍵排程、送鍵 TSR 與組譯它的 LLVM、DOSBox-X 與它的設定、解碼程式，以及解碼時從 `src/` 取得的全域位址、寬度與配置長度（見 `tools/wgd/origcache.py`）；拍攝與檢查快照的程式改變（註解不算）；狀態檢查所讀的原版全域或 `__GETDS` 換了位址，或全域在 `src/include/` 的寬度改變 |
| 補拍的狀態快照 | `state_snap_original` | 原版執行的輸入與拍攝、檢查的程式同上；補拍規格的區塊改變（區塊內的註解也算，區塊外的說明文字不算）；規格提到的全域、函式與堆疊上下限換了位址，或原版任何函式的入口位址改變（規格沒有提到的函式改名不算） |
| 模擬輸出 | `emu_original`、`timing_original`、`funcio_original` | 快照的 RAM、工作檔的內容（不含快照與輸出的路徑；引用的檔案看內容）、Ghidra script 檔（包括註解）、Ghidra 或 Java 的版本改變 |

- 重拍的快照不會逐 byte 相同：BIOS tick、堆疊、畫面緩衝與動畫計數會不同。判定為穩定的快照，`tools/wgd` 讀出的遊戲狀態仍然相同；標成 `unsettled` 的補拍快照連亂數種子都可能不同。所以保存固定的一份，讓使用同一張快照的工具都從同一份出發。取自快取的快照旁有 `cached_chNN.json`（補拍的是 `cached_<快照名稱>.json`）記下出處。
- 快取沒有、需要拍攝原版時，DOSBox-X 的名額上限不能超過 4，否則報錯；拍攝期間輸入改變就不存入。
- 函式、案例與全域的名稱在保存的輸出中換成記號，讀出時換回這次的名稱，所以在 Ghidra 改名不會使輸出失效。
- 快取沒有、需要產生模擬輸出時，如果 Ghidra 有未存的修改，或執行期間 Ghidra 的內容有改變，照樣執行與比對，但不存入。先存檔再跑，才不會每次重算。

報告的 `original` 記下原版模擬輸出的來源（`timing` 每張快照各記一項）：`cached`、`produced`（這次產生並存入）、`produced unsaved`（因為 Ghidra 的修改而沒有存入）、`run`（`--both`）。這次產生時（`produced` 與 `produced unsaved`），輸出資料夾另有實際執行的 `.canonical.job` 與它的輸出 `.canonical.tsv`。

## 重定位驗證

`layout.py` 以 code 物件中的 fixup 定出每個 LE 物件的執行時基底（必須全部一致，並與內容簽章找到的位置相同），再把整個 code 物件重定位後與快照逐 byte 比對。唯一允許不同的是 CRT 啟動時寫進 code 物件、由 `__GETDS` 讀回的資料段選擇子（2 byte；原版在 0x3C9D8，由 `_cstart_` 的 0x3CABA 寫入）。失敗表示快照不是這支 EXE 的，或程式碼在執行中被改寫。

原版有三個物件：程式碼、DGROUP，以及放不屬於 DGROUP 的遊戲資料的 object 3（見 [`le_layout.md`](../../rebuild_info/link/le_layout.md)）。重建版只有程式碼與 DGROUP 兩個，遊戲資料全部在 DGROUP。兩邊的配置不同，同名全域的位址也就不同，所以一律以名稱對應。堆疊上下限在兩邊名稱不同，對照表是 `emu.py` 的 `CRT_ALIAS`（`state_snap.py` 用自己的 `STACK`）。
