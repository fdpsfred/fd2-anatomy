# ghidra_slot 的用法與規則

指令見 [`_index.md`](_index.md)。

## 新增送腳本給 Ghidra 的工具

```python
with ghidra_slot.slot("工具名"), urllib.request.urlopen(req, timeout=300) as r:   # 先排隊，取得名額後才送出
    ...
```

- `slot(工具名)` 回傳名額，`with` 進入時排隊取得、離開時釋放。工具名寫進等待紀錄，只能用英文字母、數字、`_`、`.`、`-`，而且不能以 `.` 或 `-` 開頭。
- `for_endpoint(端點, 工具名)` 給同時也呼叫其他端點的共用函式使用：只有端點是 `run_ghidra_script` 或 `run_script_inline` 時才取名額。
- 送出請求與讀完回應都要在 `with` 之內。

其他函式：`held()` 回傳名額目前是否有人持有；`read_waits()`、`summarize()` 讀取與彙總等待紀錄。

這支模組只能在 Windows 執行。

## 規則

- **名額**：只有一個，是快取位置（`tools/shared_cache/` 的 `cache_root()`）底下 `ghidra_slot/slot.lock` 的檔案鎖。所有 worktree 用同一個快取位置，所以排同一個隊。
- **先到先得**：每個等待者在 `ghidra_slot/queue/` 有一個以到達時間命名、自己鎖住的檔案，每 0.25 秒檢查一次，前面沒有還活著的等待者時才去取名額。
- **異常結束**：檔案鎖由作業系統在持有的程序結束時解除，被中止或當掉都一樣。等待者當掉時它的排隊檔也解鎖，由後面的等待者刪除。
- **同一個程序**：持有名額的執行緒可以再進入（持有期間再送一支腳本），不會卡住自己。同一個程序的其他執行緒要等它離開之後才加入排隊，所以會排在這段期間到達的其他程序後面。
- **逾時**：各工具的 HTTP 逾時在取得名額之後才起算。
- **名額釋放不會停止腳本**：工具的 HTTP 逾時或工具被中止時名額就釋放，但已經送出的腳本仍在 Ghidra 中跑完。下一個取得名額的工具要在 Ghidra 內等它結束，這段時間會算進自己的逾時。

## 適用範圍

repo 中每個自己開 URL 送腳本的 Python 檔都要經過名額。測試掃描全部已追蹤與未追蹤的 `.py`（不含 `legacy/` 與被忽略的檔案）：程式中的字串常數寫了這兩個端點之一（docstring 不算），檔案又出現 `urlopen`，就必須有 `ghidra_slot.slot(` 或 `ghidra_slot.for_endpoint(`。端點交給別的模組送出的檔案不必自己取名額，由送出的那個模組取。

agent 經 Ghidra MCP 執行的腳本不經過名額，所以只適合很短的腳本：排在它後面的工具是在 Ghidra 內等待，這段時間會算進工具的逾時。

## 等待紀錄

每次釋放名額時在 `<快取>/ghidra_slot/waits.tsv` 加一列（Tab 分隔，第一列是欄名）：

| 欄 | 內容 |
|---|---|
| `acquired` | 取得名額的本地時間，ISO 8601 到秒 |
| `worktree` | 取得名額的 checkout 根目錄（`ghidra_slot.py` 所在 repo 的絕對路徑） |
| `tool` | 工具名 |
| `wait_s` | 等待的秒數，包含等同一個程序的其他執行緒 |
| `held_s` | 持有的秒數 |
| `slot` | 固定是 `ghidra` |
| `pid` | 取得名額的程序 |

持有期間再進入的不另外記錄；被強制結束的持有者不留列。紀錄寫不進去時只在 stderr 印出訊息，不讓已經跑完的腳本變成失敗。

`waits` 依 `--by` 指定的欄（`tool` 或 `worktree`，預設 `tool`）彙總取得次數、等待總秒數、最長等待與持有總秒數；`--since` 只算某個本地時間之後取得的。`tools/rewrite_run/run_report.py` 用這份紀錄算出每個 agent 與單位等 Ghidra 的時間。
