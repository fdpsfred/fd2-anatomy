# rewrite_run — 第 3 階段的派工、worktree 與兩條佇列

第 3 階段（逐函式改寫）以 workflow 派工。每個**單位**（一個函式，或必須一起處理的一組函式，以其中一個成員命名）由一個改寫者在自己的 git worktree 改寫、過關卡、送件；**合併佇列**一次合併一個回主線；**Ghidra 對齊佇列**再一次一個把 src/ 的決定寫進 Ghidra。兩條佇列都通過才算完成。關卡本身見 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 排單位、啟動或續跑 workflow、看懂它為什麼停、算耗時與 token | `workflow.md` |
| 送件、合併、對齊；處理佇列的拒絕或退回 | `queues.md` |
| 處理 agent 回報的問題、要求重看、改名、判斷單位是否完成 | `problems.md` |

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

中斷或停止派工之後，修正問題、重跑 `plan.py` 再啟動，就會從停下的地方接續。

## 檔案

| 檔案 | 內容 | 說明在 |
| --- | --- | --- |
| `plan.py` | 排出單位、所屬的票與工作包，寫出 workflow 的資料檔 | `workflow.md` |
| `rewrite.wf.js` | 第 3 階段的 workflow | `workflow.md` |
| `census.py` | 開跑前的普查：試跑每個單位的 Ghidra 對齊、查涵蓋名單 | `workflow.md` |
| `run_report.py` | 執行之後從 transcript 算 token、工作與等待時間 | `workflow.md` |
| `detached.py` | 以獨立的 process 執行建置、關卡與測試並等它結束 | `workflow.md` |
| `merge_queue.py` | worktree、送件、合併佇列、署名、耗時 | `queues.md` |
| `ghidra_sync.py`、`GhidraSync.java` | Ghidra 對齊佇列；Java 腳本的操作清單、模式與結果格式寫在它的開頭 | `queues.md` |
| `problems.py` | 問題回報、問題帳本、要求重看、結案檢查 | `problems.md` |
| `static_only.py` | 以完整案例集的涵蓋名單核對「只做靜態 review」清單 | `queues.md` |
| `rename.py` | 詞彙補充請求通過後，把改名轉錄到 src/、tests/、紀錄與 Ghidra | `problems.md` |
| `rename_log.py` | 讀寫改名紀錄與退出紀錄（供其他工具呼叫） | `problems.md` |
| `rewrite_common.py` | 共用：git、檔案鎖、trailer、完成的判定、耗時紀錄 | |

## 測試

```
python tools/rewrite_run/test_<名稱>.py [-k 類別]
```

輸出寫到 `workspace/rewrite_run/test/`，每次先清空。需要 DOSBox-X、Watcom 或 Ghidra 的測試以獨立的 process 執行。改了哪支工具就跑同名的測試；改 `rewrite.wf.js` 跑 `test_rewrite_wf.py`。

| 測試 | 需要 |
| --- | --- |
| `test_rewrite_wf.py`、`test_problems.py`、`test_run_report.py`、`test_census.py`、`test_static_only.py` | 不需要外部工具 |
| `test_detached.py` | 會啟動真實的 Windows 行程，約 12 秒 |
| `test_plan.py` | Ghidra，約 8 分鐘；`test_plan.py RegisterState Families Renamed` 只跑不需要 Ghidra 的部分 |
| `test_merge_queue.py` | `-k Unit` 不建置；`-k Queue` 在暫存的主線分支上實際建置與合併，需要 DOSBox-X、Watcom、Ghidra |
| `test_ghidra_sync.py` | `-k Ops` 不需要 Ghidra；`-k Live` 需要，寫入全部回滾 |
| `test_rename.py` | `-k Text` 不需要外部工具；`-k Live` 需要 DOSBox-X、Watcom、Ghidra，寫入全部回滾 |
