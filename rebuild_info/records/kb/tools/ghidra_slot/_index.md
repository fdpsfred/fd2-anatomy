# tools/ghidra_slot/_index.md

判斷者：agent
commit：cf616e4d9

## L3-3 1:0c54f94cf15f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 一次只跑一支腳本，兩個端點都一樣 | run 持有名額時先送一支只等待 10 秒的腳本，1 秒後再送一支不做事的腳本（單獨約 1 秒）：先 `run_ghidra_script` 後 `run_script_inline` 時第二支花 12.0 秒，反過來時 11.3 秒，都等到第一支結束 | 修改 | 刪去「2 秒的查詢花了 157 秒」的單次實測數字，它只是佐證；現在的說法已用兩個端點重測 |
| 直接送出時 HTTP 逾時會算進排隊，使另一個 worktree 的建置關卡逾時 | commit fae48fa88；repo tools/asm_align/asm_align.py:318 | 保留 | |
| 送出之前先取得名額，等待另外記錄 | repo tools/ghidra_slot/ghidra_slot.py:203-248；repo tools/emu/emu.py:120 | 保留 | |

## L5-9 5:6998ac0d09ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| usage.md 的內容 | repo tools/ghidra_slot/ghidra_slot.py:51-280 | 修改 | 程式介面、規則、適用範圍與等待紀錄的欄位原來都寫在 _index.md；依「_index.md 只寫用途與指引」移到新增的 usage.md |
| ghidra_slot.py 是名額機制與命令列 | repo tools/ghidra_slot/ghidra_slot.py:192-280 | 保留 | |
| test_ghidra_slot.py 是測試 | repo tools/ghidra_slot/test_ghidra_slot.py:1-17 | 保留 | |

## L13-20 8:0c0560f533ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| status（第 14 行） | repo tools/ghidra_slot/ghidra_slot.py:271-273；run `python tools/ghidra_slot/ghidra_slot.py status`，exit 0，有人使用時印 held、閒置的暫存快取印 free，後面是資料夾 | 修改 | 原來只列出指令名稱，沒有完整的指令與說明 |
| waits（第 15 行） | repo tools/ghidra_slot/ghidra_slot.py:268-278；run `python tools/ghidra_slot/ghidra_slot.py waits`，exit 0，每個工具一列，欄為 taken、total_wait_s、max_wait_s、total_held_s | 修改 | 同上 |
| waits --by worktree --since（第 16 行） | repo tools/ghidra_slot/ghidra_slot.py:268-269；run `python tools/ghidra_slot/ghidra_slot.py waits --by worktree --since 2026-12-27`，exit 0，每個 checkout 一列，`--by slot` 被拒絕，exit 2 | 修改 | 同上 |
| Unit 不需要 Ghidra（第 17 行） | repo tools/ghidra_slot/test_ghidra_slot.py:60-77；run `python tools/ghidra_slot/test_ghidra_slot.py -k Unit`，8 項 OK，exit 0，10 秒 | 保留 | |
| Scan 不需要 Ghidra，檢查送腳本的工具都經過名額（第 18 行） | repo tools/ghidra_slot/test_ghidra_slot.py:196-237；run `python tools/ghidra_slot/test_ghidra_slot.py -k Scan`，2 項 OK，exit 0，4 秒 | 保留 | |
| 全部，另含需要 Ghidra 的 Live（第 19 行） | repo tools/ghidra_slot/test_ghidra_slot.py:240-284；run `python tools/ghidra_slot/test_ghidra_slot.py`，11 項 OK（Unit 8、Scan 2、Live 1），exit 0，86 秒 | 保留 | |

## L22-22 1:3619c4ffd7bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出寫到 workspace/ghidra_slot/test/，不要同時跑兩份 | repo tools/ghidra_slot/test_ghidra_slot.py:35,61-64,221-222,246-248 | 修改 | 補上不要同時跑兩份：每項測試先清空固定位置的資料夾 |
| Unit 用自己的暫存快取目錄 | repo tools/ghidra_slot/test_ghidra_slot.py:61-77 | 修改 | 原寫 Unit 與 Scan 都各用自己的暫存快取目錄；Scan 只讀 repo 的檔案，不用快取 |
| Live 占用真正的名額 40 多秒，並在真正的等待紀錄留下資料列 | repo tools/ghidra_slot/test_ghidra_slot.py:15-16,255-278；run 讀真正的 waits.tsv：過去 5 次執行的 `test_busy` 各持有 41 到 46 秒 | 修改 | 原來沒寫會動到真正的名額與紀錄；補上 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「測試」一節：Unit、Scan、Live 各驗證什麼 | repo tools/ghidra_slot/test_ghidra_slot.py:60-284 | 刪除 | 依規範 _index.md 不寫測試內容；測試檔的 docstring 已有摘要 |
| Live 以 WMI 開獨立的 process 執行 | repo tools/ghidra_slot/test_ghidra_slot.py:240-288 | 刪除 | 測試本身不要求這樣執行，這是工作環境的做法，不是這支工具的限制 |
| 「第 3 階段一次執行」的等待由 run_report.py 計算 | repo tools/rewrite_run/run_report.py:220-237 | 刪除 | 階段編號是流水帳；這份紀錄的用途改寫在 usage.md |
