# tools/ghidra_slot/usage.md

判斷者：agent
commit：cf616e4d9

## L3-3 1:c023e2e049ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令寫在 _index.md | repo tools/ghidra_slot/_index.md | 保留 | |

## L7-14 7:b5649cbaa598

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範例：先取名額再送出（第 7 到 10 行） | repo tools/asm_align/asm_align.py:318；repo tools/ghidra_slot/ghidra_slot.py:250-252 | 保留 | |
| slot 的行為與工具名的限制 | repo tools/ghidra_slot/ghidra_slot.py:56,195-242；run `slot("a b")` 丟出 ValueError | 修改 | 原來沒寫工具名可用哪些字元；補上 |
| for_endpoint 只有兩個送腳本的端點才取名額 | repo tools/ghidra_slot/ghidra_slot.py:255-260；run `for_endpoint("save_program", "x")` 回傳空的 context，`run_script_inline` 回傳名額 | 保留 | |
| 送出與讀完回應都要在 with 之內 | repo tools/emu/emu.py:120-121；repo tools/ghidra_slot/ghidra_slot.py:229-242 | 修改 | 補上：回應在腳本結束時才來，提早離開就會提早釋放名額 |

## L16-18 2:aa7cf81c2833

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| held、read_waits、summarize | repo tools/ghidra_slot/ghidra_slot.py:141-148,169-189 | 保留 | |
| 只能在 Windows 執行 | repo tools/ghidra_slot/ghidra_slot.py:58-61 | 修改 | 原來沒寫；補上 |

## L22-27 6:0458a787f6a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一個名額，slot.lock 在快取位置，所有 worktree 共用 | repo tools/ghidra_slot/ghidra_slot.py:48-54,68-82；repo tools/shared_cache/shared_cache.py:71-74；run `python tools/ghidra_slot/ghidra_slot.py status`，資料夾在 repo 之外的快取位置 | 保留 | |
| 先到先得，排隊檔以到達時間命名，每 0.25 秒檢查 | repo tools/ghidra_slot/ghidra_slot.py:55,97-104,136-138,208-218；run 名額被持有時依序加入三個程序，取得的順序與加入的順序相同 | 保留 | |
| 持有者或等待者異常結束 | repo tools/ghidra_slot/ghidra_slot.py:74-82,115-133；run 結束一個持有者後 `held()` 是 False，結束一個排在最前面的等待者後，後面的照常取得，排隊檔都已刪除 | 保留 | |
| 同一執行緒可以再進入；其他執行緒等它離開之後才加入排隊 | repo tools/ghidra_slot/ghidra_slot.py:63-65,203-227；run 另一個執行緒等待時排隊資料夾是空的，它最後排在後到的三個程序之後 | 修改 | 原寫其他執行緒「照樣排隊」；實際上先等程序內的鎖，還沒有排隊檔，所以不是先到先得 |
| 逾時在取得名額之後起算 | repo tools/emu/emu.py:120；repo tools/asm_align/asm_align.py:318；run 逐一看 `tools/` 中取名額的呼叫，名額都寫在 `urlopen` 之前 | 保留 | |
| 名額釋放不會停止已經送出的腳本 | run 送一支等待 10 秒的腳本，2 秒後用戶端逾時，接著送的腳本花了 9.1 秒，另一次在 3 秒後強制結束送出的程序，接著送的腳本花了 9.3 秒（單獨約 1 秒） | 修改 | 原來沒寫這項限制；補上，否則會以為取得名額就不會在 Ghidra 內等待 |

## L31-33 2:5333230b9a96

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個自己開 URL 送腳本的 Python 檔都經過名額 | run 自己寫的 AST 掃描全部 `.py`：寫了端點又有 `urlopen` 的檔案都有取名額的呼叫，只有 `tools/data_design/ghidra_apply.py` 沒有 `urlopen` | 保留 | |
| 測試的掃描條件 | repo tools/ghidra_slot/test_ghidra_slot.py:182-218 | 保留 | |
| 端點交給別的模組送出的檔案不必自己取名額 | repo tools/data_design/ghidra_apply.py:539；repo tools/data_design/unit.py:389；repo tools/ghidra_slot/test_ghidra_slot.py:208-209 | 修改 | 原來沒寫這種情形；補上 |
| agent 經 Ghidra MCP 執行的腳本不經過名額，只適合很短的腳本 | repo tools/ghidra_slot/ghidra_slot.py:27-28；run 兩支腳本同時送出時，後一支在 Ghidra 內等前一支結束 | 修改 | 原寫「它們很短」，那只是假設；改成使用上的限制 |

## L37-51 12:4201dba1e766

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 釋放時加一列，Tab 分隔，第一列是欄名 | repo tools/ghidra_slot/ghidra_slot.py:150-166,229-248 | 保留 | |
| 七個欄位的內容 | repo tools/ghidra_slot/ghidra_slot.py:53,205,220-222,244-248；run 等同一程序另一個執行緒 3.9 秒後取得的那一列，`wait_s` 是 3.941 | 修改 | 補上 `wait_s` 包含等同一個程序的其他執行緒 |
| 再進入不另外記錄，被強制結束的持有者不留列 | repo tools/ghidra_slot/ghidra_slot.py:207,220,229-242；run 再進入與被結束的持有者都沒有列，以例外離開的有一列 | 保留 | |
| 寫不進去時只印訊息 | repo tools/ghidra_slot/ghidra_slot.py:237-240 | 修改 | 原來沒寫；補上 |
| waits 的彙總欄位與 --by、--since | repo tools/ghidra_slot/ghidra_slot.py:169-189,263-278；run `python tools/ghidra_slot/ghidra_slot.py waits`，exit 0 | 保留 | |
| run_report.py 用這份紀錄 | repo tools/rewrite_run/run_report.py:220-237,342 | 修改 | 原寫「第 3 階段一次執行的等待」；刪去階段編號 |
