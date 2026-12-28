# rewrite_run — 逐函式改寫的派工、worktree 與兩條佇列

逐函式改寫以 workflow 派工。每個**單位**（一個函式，或必須一起處理的一組函式）由改寫者在單位自己的 git worktree 改寫、過關卡、送件；**合併佇列**一次合併一個回主線；**Ghidra 對齊佇列**再一次一個把 src/ 的決定寫進 Ghidra。兩條佇列都通過才算完成。單位以排單位時其中一個成員的名稱命名，成員改名後單位名稱不變。關卡本身見 [`verification.md`「改動 src/ 後的驗證關卡」](../../rebuild_info/verification.md#改動-src-後的驗證關卡)。

全部單位都已完成，之後只有[要求重看](problems.md#problemspy)的單位會再派工。不在改寫流程中的工作仍會用到的是：

- `rename.py`：遊戲識別字改名。
- `ghidra_sync.py apply`：直接改了已對齊函式的標頭註解、簽章或參數名稱之後，把改動寫進 Ghidra（步驟見 [`verification.md`「不經合併佇列的改動」](../../rebuild_info/verification.md#不經合併佇列的改動)）。
- `static_only.py check`：重產區塊涵蓋名單之後，核對「只做靜態 review」清單。
- `detached.py`：以獨立的 process 執行耗時的建置、關卡與測試。
- `rename_log.py`：`tools/rollcall/`、`tools/data_rollcall/` 與 `tools/classify_run/` 用它讀改名紀錄，`tools/classify_run/` 另外用它讀退出紀錄。
- `merge_queue.py attribution set`：`tools/classify_run/unit.py` 與 `tools/data_design/unit.py` 的 `commit` 用它設定的[署名](queues.md#署名)，沒有設定就拒絕。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 排單位、啟動或續跑 workflow、看懂它為什麼停、算耗時與 token、以獨立的 process 執行指令 | [`workflow.md`](workflow.md) |
| 送件、合併、對齊；處理佇列的拒絕或退回；核對「只做靜態 review」清單 | [`queues.md`](queues.md) |
| 處理 agent 回報的問題、要求重看、改名、判斷單位是否完成 | [`problems.md`](problems.md) |

## 一次執行的順序

在主工作目錄，Ghidra 開著 FD2.LE：

```
python tools/rewrite_run/merge_queue.py attribution set --line "Key: value" [--line ...]
python tools/rewrite_run/plan.py
（以 Workflow 執行 rewrite.wf.js，參數見 workflow.md）
python tools/rewrite_run/problems.py reports
python tools/rewrite_run/problems.py kb
python tools/rewrite_run/run_report.py <這次執行的 transcript 目錄>
```

中斷或停止派工之後，修正問題、重跑 `plan.py` 再啟動，就會從停下的地方接續；換了 session 要重設署名。有單位在 Ghidra 對齊時被放棄的話，下一次啟動要先單獨做它，見 [`workflow.md`「停止派工」](workflow.md#停止派工)。

## 檔案

| 檔案 | 內容 | 說明在 |
| --- | --- | --- |
| `plan.py` | 排出單位、所屬的類別與工作包，寫出 workflow 的資料檔 | `workflow.md` |
| `rewrite.wf.js` | 逐函式改寫的 workflow | `workflow.md` |
| `census.py` | 派工前的普查：試跑還沒對齊的單位的 Ghidra 對齊、查涵蓋名單 | `workflow.md` |
| `run_report.py` | 執行之後從 transcript 算 token、工作與等待時間 | `workflow.md` |
| `detached.py` | 以獨立的 process 執行建置、關卡與測試並等它結束 | `workflow.md` |
| `merge_queue.py` | worktree、送件、合併佇列、署名、耗時 | `queues.md` |
| `ghidra_sync.py`、`GhidraSync.java` | Ghidra 對齊佇列；Java 腳本的操作清單、模式與結果格式寫在它的開頭 | `queues.md` |
| `static_only.py` | 以完整案例集的涵蓋名單核對「只做靜態 review」清單，增刪清單的列 | `queues.md` |
| `problems.py` | 問題回報、問題帳本、要求重看、結案檢查 | `problems.md` |
| `rename.py` | 詞彙補充請求通過後，把改名轉錄到 src/、tests/、紀錄與 Ghidra | `problems.md` |
| `rename_log.py` | 讀寫改名紀錄、讀退出紀錄（供其他工具呼叫） | `problems.md` |
| `rewrite_common.py` | 共用：git、檔案鎖、trailer、完成的判定、署名、待補第 2 層清單、耗時紀錄 | 檔案內的註解 |

## 測試

```
python tools/rewrite_run/test_<名稱>.py [-k 類別]
```

各測試把輸出寫到 `workspace/rewrite_run/test/` 底下自己的資料夾，用之前先清空，所以同一支不要同時跑兩份。需要 DOSBox-X、Watcom 或 Ghidra 的測試以 [`detached.py`](workflow.md#detachedpy) 執行。改了哪支工具就跑同名的測試；下列檔案沒有同名的測試：

- `rewrite.wf.js`：`test_rewrite_wf.py`。
- `GhidraSync.java`：`test_ghidra_sync.py` 與 `test_rename.py`。
- `rename_log.py`、`rewrite_common.py`：`test_problems.py`。

| 測試 | 需要 |
| --- | --- |
| `test_problems.py`、`test_run_report.py`、`test_census.py`、`test_static_only.py` | 不需要外部工具 |
| `test_rewrite_wf.py` | Python 套件 `mini-racer` |
| `test_detached.py` | 不需要外部工具；會啟動真實的 Windows 行程 |
| `test_plan.py` | Ghidra，約 13～16 分鐘；`test_plan.py RegisterState Families Renamed` 只跑不需要 Ghidra 的部分 |
| `test_merge_queue.py` | `-k Unit` 不建置；`-k Queue` 在暫存的主線分支上實際建置與合併，需要 DOSBox-X、Watcom、Ghidra |
| `test_ghidra_sync.py` | `-k Ops` 不需要 Ghidra；其餘的類別需要，`-k Live` 的寫入全部回滾 |
| `test_rename.py` | `-k Text` 不需要外部工具；`-k Live` 需要 DOSBox-X、Watcom、Ghidra，寫入全部回滾 |
