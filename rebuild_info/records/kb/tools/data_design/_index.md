# tools/data_design/_index.md

判斷者：agent
commit：f76f56e0c

## L3-3 1:f69169c210fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料物件的定義與紀錄位置 | repo rebuild_info/records/_index.md:149-170；repo tools/data_design/plan.py:5-8 | 保留 |  |
| 工具分成改動後仍要執行的檢查與設計流程 | run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0；run `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，約 2 分鐘，166 個單位都是 committed，未涵蓋的紀錄、Ghidra 項目、uint32 全域都是 0 | 修改 | 原寫成仍在進行的「第 2 階段」派工流程；流程已完成，步驟留在各檔開頭的說明 |
| 工具不決定寫法 | repo tools/data_design/unit.py:8-12；repo tools/data_design/transcribe.py:6-20；repo tools/data_design/ghidra_apply.py:5-10 | 保留 |  |

## L7-14 6:6db2ba2b87d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改動後兩個檢查都要以結束碼 0 結束 | repo rebuild_info/verification.md:285-300；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0；run `python tools/data_design/renames.py`，3.5 秒，沒有要改的取代、沒有殘留舊名 | 保留 |  |
| 前者需要 Ghidra，後者不需要；執行時間 | repo tools/data_design/transcribe.py:29-32,317-367；repo tools/data_design/renames.py:291-305；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0；run `python tools/data_design/renames.py`，3.5 秒，沒有要改的取代、沒有殘留舊名 | 保留 |  |

## L16-26 11:63da9ece4044

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| usage.md 的內容 | repo tools/data_design/_index.md；run 逐節重讀 usage.md，表列的項目都在 | 修改 | 原來全部寫在 _index.md；依規範移到 usage.md |
| transcribe.py 的用途 | repo tools/data_design/transcribe.py:6-20,157-200；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0 | 保留 |  |
| renames.py 的用途 | repo tools/data_design/renames.py:1-40；run `python tools/data_design/renames.py`，3.5 秒，沒有要改的取代、沒有殘留舊名 | 保留 |  |
| ghidra_apply.py 與 GhidraApply.java 的用途 | repo tools/data_design/ghidra_apply.py:5-30；repo tools/data_design/GhidraApply.java:1-13 | 保留 |  |
| unit.py 的用途，事實快取由其他工具共用 | repo tools/data_design/unit.py:12-44,286-315；repo tools/data_design/transcribe.py:336-347；repo tools/data_design/plan.py:473-475；repo tools/data_design/consistency.py:239-246 | 保留 |  |
| decisions.py 的用途 | repo tools/data_design/decisions.py:1-31；repo tools/data_design/unit.py:216-234,357-360 | 保留 |  |
| plan.py 的用途，unit.py 讀它的輸出 | repo tools/data_design/plan.py:1-60；repo tools/data_design/unit.py:181-195,221-227,325-327 | 保留 |  |
| GhidraState.java 印出的內容，tools/emu/ 也使用 | repo tools/data_design/GhidraState.java:1-7,24-69；repo tools/emu/origout.py:24-44 | 保留 |  |
| 測試檔四份 | repo tools/data_design/test_transcribe.py:1-16；repo tools/data_design/test_renames.py:1-8；repo tools/data_design/test_ghidra_apply.py:1-11；repo tools/data_design/test_data_design.py:1-11 | 保留 |  |

## L30-30 1:4f8c1a58b7eb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部單位都已設計並 commit，沒有待認領的紀錄 | run `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，約 2 分鐘，166 個單位都是 committed，未涵蓋的紀錄、Ghidra 項目、uint32 全域都是 0；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0 | 修改 | 原文沒有說明流程已完成 |
| 用法寫在各檔開頭 | repo tools/data_design/draft_units.py:1-47；repo tools/data_design/design.wf.js:1-33；repo tools/data_design/apply.py:1-48；repo tools/data_design/assign_releases.py:1-29；repo tools/data_design/consistency.py:1-36；repo tools/data_design/consistency.wf.js:1-13；repo tools/data_design/fix_off32_purge.py:1-21 | 保留 |  |

## L32-39 8:133fe7c17adf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| draft_units.py 排出單位清單的草稿 | repo tools/data_design/draft_units.py:1-47；run 對目前的單位清單執行，結束碼 0，加上草稿後未涵蓋的三項都是 0 | 保留 |  |
| design.wf.js 的流程與單一套用者 | repo tools/data_design/design.wf.js:1-33 | 保留 |  |
| apply.py 的四個動作 | repo tools/data_design/apply.py:1-48,225-350 | 保留 |  |
| assign_releases.py 更新 key 清單 | repo tools/data_design/assign_releases.py:1-29,98-144 | 保留 |  |
| consistency.py 列出可疑群組、退回紀錄的去處、命名格式 | repo tools/data_design/consistency.py:1-36；run 執行一次，退回失敗 0、命名格式問題 0 | 保留 |  |
| consistency.wf.js 為每個群組派一位判斷者 | repo tools/data_design/consistency.wf.js:1-13 | 保留 |  |
| fix_off32_purge.py 與 PurgeFixupLabels.java 檢查並刪除封閉事實標籤 | repo tools/data_design/fix_off32_purge.py:1-21；repo tools/data_design/PurgeFixupLabels.java:1-22；run `python tools/data_design/fix_off32_purge.py`，結束碼 0，目前沒有這種標籤；commit b74430088 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2 階段的流程、單位清單種子表與候選規則 | repo tools/data_design/plan.py:1-60；run `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，約 2 分鐘，166 個單位都是 committed，未涵蓋的紀錄、Ghidra 項目、uint32 全域都是 0 | 刪除 | 流程已完成；種子與輸出檔欄位在 plan.py 開頭的說明 |
| draft_units.py 的切段規則 | repo tools/data_design/draft_units.py:1-47 | 刪除 | 內部規則，該檔開頭已有相同說明 |
| 每一批的流程六個步驟（含 carry、redo、只差前置單位的處理） | repo tools/data_design/design.wf.js:12-33 | 刪除 | 單位都已 commit；workflow 的參數寫在該檔開頭 |
| 收尾時 consistency.py exit 0 | run `python tools/data_design/consistency.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，結束碼 1，5 個可疑群組未裁決 | 刪除 | 不成立：之後改過的寫法形成新的群組；這不是要維持的條件 |
| assign_releases.py、apply.py、consistency.py、fix_off32_purge.py 各一節的詳細說明 | repo tools/data_design/assign_releases.py:1-29；repo tools/data_design/apply.py:1-48；repo tools/data_design/consistency.py:1-36；repo tools/data_design/fix_off32_purge.py:1-21 | 刪除 | 與各檔開頭的說明重複 |
| design.wf.js 各角色的規則、dry 模式 | repo tools/data_design/design.wf.js:12-33 | 刪除 | 內部步驟，寫在該檔 |
| 四份測試逐項驗證的內容 | repo tools/data_design/test_data_design.py:1-11 | 刪除 | _index.md 不寫測試內容 |
