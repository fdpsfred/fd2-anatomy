# tools/data_design/_index.md

判斷者：agent
commit：0b0f442aa

## L3-3 1:8b0b3c320024

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料物件的定義與紀錄位置 | repo rebuild_info/records/_index.md:149-170；repo tools/data_design/plan.py:5-9 | 保留 |  |
| 工具只產生證據、轉換、檢查與套用，不決定寫法 | repo tools/data_design/unit.py:9-12；repo tools/data_design/transcribe.py:6-20；repo tools/data_design/ghidra_apply.py:5-10 | 修改 | 原來把工具分成「改動後的檢查」與「派工設計的流程」兩類；設計流程的工具已刪除，只剩前一類 |

## L7-14 6:6db2ba2b87d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改動後兩個檢查都要以結束碼 0 結束 | repo rebuild_info/verification.md:292-307；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0；run `python tools/data_design/renames.py`，3.5 秒，沒有要改的取代、沒有殘留舊名 | 保留 |  |
| 前者需要 Ghidra，後者不需要；執行時間 | repo tools/data_design/transcribe.py:29-32,317-367；repo tools/data_design/renames.py:291-305；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0；run `python tools/data_design/renames.py`，3.5 秒，沒有要改的取代、沒有殘留舊名 | 保留 |  |

## L16-26 11:0fe516ad20bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| usage.md 的內容 | repo tools/data_design/_index.md；run 逐節重讀 usage.md，表列的項目都在 | 修改 | 原來全部寫在 _index.md；依規範移到 usage.md |
| transcribe.py 的用途 | repo tools/data_design/transcribe.py:6-20,157-200；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0 | 保留 |  |
| renames.py 的用途 | repo tools/data_design/renames.py:1-40；run `python tools/data_design/renames.py`，3.5 秒，沒有要改的取代、沒有殘留舊名 | 保留 |  |
| ghidra_apply.py 與 GhidraApply.java 的用途 | repo tools/data_design/ghidra_apply.py:5-30；repo tools/data_design/GhidraApply.java:1-13 | 保留 |  |
| unit.py 的用途，事實快取由 transcribe.py 與 plan.py 共用 | repo tools/data_design/unit.py:13-45,264-293；repo tools/data_design/transcribe.py:336-347；repo tools/data_design/plan.py:475-477 | 修改 | 原寫事實依 Ghidra 狀態共用，沒有說哪些工具使用 |
| decisions.py 的用途 | repo tools/data_design/decisions.py:1-31；repo tools/data_design/unit.py:215-233,335-338 | 保留 |  |
| plan.py 的用途，unit.py 讀它的輸出 | repo tools/data_design/plan.py:1-67；repo tools/data_design/unit.py:180-194,220-226,303-305 | 保留 |  |
| GhidraState.java 印出的內容，tools/emu/ 也使用 | repo tools/data_design/GhidraState.java:1-7,24-69；repo tools/emu/origout.py:24-44 | 保留 |  |
| 測試檔四份 | run `python tools/data_design/test_data_design.py`，25 項全部通過，結束碼 0，1831 秒；run `python tools/data_design/test_ghidra_apply.py`，23 項全部通過，結束碼 0，2878 秒；run `python tools/data_design/test_transcribe.py`，25 項全部通過，結束碼 0，797 秒；run `python tools/data_design/test_renames.py`，11 項全部通過，結束碼 0，18 秒；repo tools/data_design/test_transcribe.py:1-16；repo tools/data_design/test_renames.py:1-8；repo tools/data_design/test_ghidra_apply.py:1-11；repo tools/data_design/test_data_design.py:1-7 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2 階段的流程、單位清單種子表與候選規則 | repo tools/data_design/plan.py:1-67；run `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，約 2 分鐘，166 個單位都是 committed，未涵蓋的紀錄、Ghidra 項目、uint32 全域都是 0 | 刪除 | 流程已完成；種子與輸出檔欄位在 plan.py 開頭的說明 |
| 四份測試逐項驗證的內容 | repo tools/data_design/test_data_design.py:1-7 | 刪除 | _index.md 不寫測試內容 |
| 「設計流程的工具」一節的 draft_units.py：依事實替沒有歸屬的紀錄排出單位清單的草稿 | run `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，結束碼 0，未涵蓋的紀錄、Ghidra 項目、uint32 全域都是 0；run git grep 工具名稱，除了 test_data_design.py，沒有程式匯入或執行它 | 刪除 | 工具已刪除：全部單位都已設計並 commit，沒有未涵蓋的紀錄要排單位 |
| 「設計流程的工具」一節的 assign_releases.py：依退回列的去處更新各單位的 key 清單 | run `python tools/data_design/transcribe.py --complete --settled`，failures 0、not settled 0；run git grep 工具名稱，除了 test_data_design.py，沒有程式匯入或執行它 | 刪除 | 工具已刪除：退回的紀錄都已由去處的單位認領；它單獨執行也因為載入 tools/classify_run/ 的同名模組而失敗 |
| 「設計流程的工具」一節的 design.wf.js：派工設計、審核、套用的 workflow | run `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，結束碼 0，未涵蓋的紀錄、Ghidra 項目、uint32 全域都是 0；run git grep 工具名稱，除了 test_data_design.py，沒有程式匯入或執行它 | 刪除 | 工具已刪除：沒有單位要再派工 |
| 「設計流程的工具」一節的 apply.py：套用者的起點檢查、EXE 比對與 Ghidra 比對 | repo rebuild_info/verification.md:292-307；run git grep 工具名稱，除了 test_data_design.py，沒有程式匯入或執行它 | 刪除 | 工具已刪除：只由 design.wf.js 的套用者使用；改了 src/ 之後的驗證依驗證關卡 |
| 「設計流程的工具」一節的 consistency.py、consistency.wf.js：跨單位的寫法一致性、退回紀錄的去處、header 命名格式 | run 刪除前執行一次，退回失敗 0、命名格式問題 0，可疑群組 5 個，四個改正紀錄後重算不再出現，另一個（form_id 0x12 是米堤的角色編號，也是可轉職形態的個數）意義不同；commit 5784a7dbf；repo rebuild_info/verification.md；repo rebuild_info/src_conventions.md | 刪除 | 工具已刪除：設計結束時的檢查，最後列出的可疑群組都已判斷並改正。header 命名格式的檢查沒有搬到別的工具，因為它不屬於驗證關卡的任何一關；命名規則仍寫在 src_conventions.md |
| 「設計流程的工具」一節的 fix_off32_purge.py、PurgeFixupLabels.java：檢查並刪除屬於封閉事實的 `fix_off32_` 標籤 | run 刪除前以檢查模式執行，結束碼 0，沒有這種標籤；repo tools/data_rollcall/data_rollcall.py:439-443,629-631；commit b74430088 | 刪除 | 工具已刪除：這種標籤已清完；data_rollcall.py 仍會檢查，再出現時以 Ghidra MCP 的 delete_label 刪除 |
