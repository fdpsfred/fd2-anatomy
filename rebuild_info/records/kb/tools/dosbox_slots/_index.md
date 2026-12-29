# tools/dosbox_slots/_index.md

判斷者：agent
commit：ba4f583b5

## L3-3 1:20e8f2840ee4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 所有 worktree 合起來最多執行上限個，預設 4，超過的排隊 | repo tools/dosbox_slots/dosbox_slots.py:50,74-87,348-366；run `python tools/dosbox_slots/dosbox_slots.py status`，limit 4、held none，快取位置在 repo 外 | 保留 | |
| 先取得名額再啟動；例外只有 exempt.tsv 的腳本 | repo tools/dosbox_slots/dosbox_slots.py:379-395；run 以 `test_dosbox_slots.py` 的 `direct_launchers()` 掃描目前的 repo，直接啟動的 6 個檔案與 exempt.tsv 的 6 列完全相同 | 修改 | 原寫「名額機制以外不啟動 DOSBox-X」，與同一份文件的豁免清單矛盾；補上例外 |

## L5-5 1:cb74c9a9c840

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 機器的核心數 | run PowerShell `Get-CimInstance Win32_Processor`，NumberOfCores 4、NumberOfLogicalProcessors 8 | 修改 | 原寫「8 核機器」；實際是 4 核心、8 執行緒 |
| 同時 8 個時每個執行慢 3.9 倍、總吞吐量約一半；快照變稀疏、判定不出來；有案例超過牆鐘上限 | commit f5e4a905b；run 核算 8 ÷ 3.9 ≈ 2.05，是同時 4 個的一半，與「慢 3.9 倍」以同時 4 個為基準相符 | 保留 | |

## L7-12 6:dba701995742

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| usage.md 的內容 | repo tools/dosbox_slots/dosbox_slots.py:28-482 | 修改 | 介面、啟動點、規則、等待紀錄與檢查規則原來都寫在 _index.md；依「_index.md 只寫用途與指引」移到新增的 usage.md |
| dosbox_slots.py 的用途 | repo tools/dosbox_slots/dosbox_slots.py:1-28 | 保留 | |
| exempt.tsv 的內容與收錄條件 | repo tools/dosbox_slots/exempt.tsv:1-6；run 以 `git grep` 查這 5 支腳本的引用者，建置、測試與差分的工具都沒有呼叫它們 | 保留 | |
| test_dosbox_slots.py 是測試 | repo tools/dosbox_slots/test_dosbox_slots.py:1-13 | 修改 | 原來在表格裡列出每個測試類別驗證什麼；依規範刪去，執行的條件移到「跑法」 |

## L16-24 9:e93326a495b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| status（第 17 行） | repo tools/dosbox_slots/dosbox_slots.py:465-466；run `python tools/dosbox_slots/dosbox_slots.py status`，exit 0，印出上限、被持有的名額與快取位置 | 保留 | |
| limit（第 18 行） | repo tools/dosbox_slots/dosbox_slots.py:467-470；run `python tools/dosbox_slots/dosbox_slots.py limit 4`（`FD2_CACHE` 指到暫存目錄），印出 4 並寫入 limit.txt，不給數字時只印出 4 | 保留 | |
| waits（第 19 行） | repo tools/dosbox_slots/dosbox_slots.py:471-479；run `python tools/dosbox_slots/dosbox_slots.py waits`，exit 0，依 worktree 與工具各印一列 | 保留 | |
| waits --by tool --since（第 20 行） | repo tools/dosbox_slots/dosbox_slots.py:456-459,471-479；run `python tools/dosbox_slots/dosbox_slots.py waits --by tool --since 2026-12-01T00:00:00`，exit 0，依工具各印一列 | 保留 | |

## L26-26 1:ee97687a01b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 DOSBox-X 與 Watcom，不能有其他 DOSBox-X | repo tools/dosbox_slots/test_dosbox_slots.py:4-9,406-411,476-509；run `python tools/dosbox_slots/test_dosbox_slots.py`，26 項中 1 項失敗：兩個 worktree 的那一項把當時另一個測試的 DOSBox-X 也算進去；沒有在獨占時重跑 | 保留 | |
| tools/ 有未 commit 的改動時，兩個 worktree 的那一項失敗 | repo tools/dosbox_slots/test_dosbox_slots.py:512-526 | 修改 | 原只寫「檢查已 commit 的 HEAD」；補上有未 commit 的改動時直接失敗 |
| 名額與等待紀錄放在暫存的快取目錄 | repo tools/dosbox_slots/test_dosbox_slots.py:159-167 | 保留 | |
| 啟動點的測試覆寫 replay 建置與單元測試的輸出 | repo tools/dosbox_slots/test_dosbox_slots.py:484-500；repo tools/fd2_play/build_replay.py:41-42；repo tools/code_emit/build_test.py:43-44 | 修改 | 原來沒有寫，只說不動真正的名額；補上會覆寫共用輸出的注意事項 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「測試涵蓋」一節：每個測試類別驗證了什麼 | repo tools/dosbox_slots/test_dosbox_slots.py:177-545 | 刪除 | 依規範 _index.md 不寫測試內容。其中「範圍中的啟動點都經由名額啟動」也不正確：測試的 `SLOT_USERS` 只列 7 個啟動點，沒有 compiler_id、ail、t108_86box |
