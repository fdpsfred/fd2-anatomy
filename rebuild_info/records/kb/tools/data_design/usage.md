# tools/data_design/usage.md

判斷者：agent
commit：0b0f442aa

## L3-3 1:e78d2b2d7165

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出都在 workspace/data_design/，先清空，--out 只能在 workspace/ 底下 | run 以 workspace/ 以外的 --out 執行 transcribe.py，拋出 ValueError；repo tools/data_design/renames.py:211-215,295-300；repo tools/data_design/plan.py:464-474；repo tools/data_design/transcribe.py:111-115 | 保留 |  |
| 哪些指令不需要 Ghidra | repo tools/data_design/renames.py:291-305；repo tools/data_design/unit.py:215-233,418-434,516-523；run 執行 renames.py 與 `unit.py done`，都不連 Ghidra | 保留 |  |

## L7-12 5:553a3516cd6c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種呼叫方式與旗標 | repo tools/data_design/transcribe.py:317-334 | 修改 | 原寫三行，且程式開頭的說明漏了 --settled |
| target 整筆是 src/ 寫法，中性寫法接在 note 之後 | repo tools/data_design/transcribe.py:157-200；repo rebuild_info/records/_index.md:36-48 | 修改 | 原文是一大段，內部步驟移除，只留使用者要知道的 |

## L14-18 5:89522ef7c09d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料物件紀錄讀 HEAD，逐筆歸類讀工作目錄，--unit 加讀該單位 | repo tools/data_design/unit.py:132-154；repo tools/data_design/transcribe.py:336-347；run `transcribe.py --unit consts_bgm_track`，正常完成 | 保留 |  |
| --write 的條件、寫回前比對、不能與 --unit、--settled 併用 | repo tools/data_design/transcribe.py:237-250,327-335,349-366；run 兩種併用各試一次，都以錯誤拒絕 | 保留 |  |
| --complete 要求每一筆 named_const | repo tools/data_design/transcribe.py:36-39,231-232；repo tools/rollcall/rollcall.py:621-630 | 保留 |  |
| --settled 的兩個條件與詞彙類別 | repo tools/data_design/transcribe.py:278-293；repo tools/data_rollcall/data_rollcall.py:90-92 | 保留 |  |

## L20-20 1:7597e5ac7cc0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只改兩欄；重跑不改變內容；退回的列不轉換 | repo tools/data_design/transcribe.py:140-142,186-194；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0，每筆都已寫成認領的寫法 | 保留 |  |

## L22-29 7:ea2e32fdbeb9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六種失敗與結束碼 1 | repo tools/data_design/transcribe.py:26-39,118-154,180-184,217-233,352-362 | 保留 |  |

## L31-31 1:6773b62f68bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出目錄與檔案 | repo tools/data_design/transcribe.py:46-48,217-234,338-343；run 執行後查看輸出目錄 | 保留 |  |

## L35-39 4:710f03731b23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標與指令 | repo tools/data_design/renames.py:291-297 | 保留 |  |
| 檢查的欄位、預設的 REV、快照與 src/ 的來源 | repo tools/data_design/renames.py:58-70,218-242,298-304；repo tools/data_rollcall/data_rollcall.py:87 | 修改 | 補上 Ghidra 改名後要先匯出並 commit 快照：HEAD 的快照從 git 讀 |

## L41-42 2:efb49beb0f78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 可改名的條件與 both.tsv | repo tools/data_design/renames.py:151-170,181-208 | 保留 |  |
| 不存在的識別字與檔案路徑的例外 | repo tools/data_design/renames.py:66-70,173-174,268-282 | 保留 |  |

## L44-46 2:203830521dfc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結束碼 1 的三種情形與輸出檔 | repo tools/data_design/renames.py:305-324；run `python tools/data_design/renames.py`，3.5 秒，沒有要改的取代、沒有殘留舊名 | 保留 |  |
| 名稱仍存在的改動看不出來 | repo tools/data_design/renames.py:22-26,268-282 | 保留 |  |

## L50-54 4:96bb140dc821

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標、用途、預設輸出、約兩分鐘 | repo tools/data_design/plan.py:3,88,552-556；run `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，結束碼 0，未涵蓋的紀錄、Ghidra 項目、uint32 全域都是 0 | 修改 | `--only` 與它產生的 workflow 資料檔已從工具移除，指令列去掉這個旗標 |
| unit.py 的三個指令要先有它的輸出 | repo tools/data_design/unit.py:189-195,215-222,296-306 | 保留 |  |
| 單位清單的欄位與種子種類 | repo tools/data_design/plan.py:5-22,94-98 | 修改 | 種子的細節改指向 plan.py 開頭的說明，不重複 |

## L56-58 3:0d87ee984bfc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| key 清單的欄位與唯一性 | repo tools/data_design/plan.py:148-175 | 保留 |  |
| 停下的情形 | repo tools/data_design/plan.py:119-145,468-473 | 保留 |  |
| 最後一段的三個筆數 | repo tools/data_design/plan.py:574-576；run `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，結束碼 0，未涵蓋的紀錄、Ghidra 項目、uint32 全域都是 0 | 保留 |  |

## L62-69 7:d83426860946

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個指令與旗標 | repo tools/data_design/unit.py:499-528；run `unit.py done` 與 `unit.py check`，正常執行 | 保留 |  |
| --plan 的預設 | repo tools/data_design/unit.py:89,510 | 保留 |  |

## L71-75 5:5e1eaec72198

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| expand 寫回並在有錯時結束碼 1 | repo tools/data_design/unit.py:215-233 | 修改 | 原文沒有寫有錯時仍會改寫紀錄檔 |
| check 的範圍與兩個階段 | repo tools/data_design/unit.py:79-88,296-358；run `python tools/data_design/unit.py check --unit runtime_char`，結束碼 1，127 筆失敗，決定表找不到成員 | 保留 |  |
| commit 的步驟與 --redo | repo tools/data_design/unit.py:403-415,437-496 | 保留 |  |
| commit 前要先設定署名行 | repo tools/data_design/unit.py:461；repo tools/classify_run/unit.py:56-61；repo tools/rewrite_run/queues.md:14,75 | 修改 | 原文沒有寫；`cmd_commit` 在檢查之前就呼叫 `attribution`，沒有設定時拒絕 |
| done | repo tools/data_design/unit.py:418-434,516-519 | 保留 |  |
| --also | repo tools/data_design/unit.py:111-125,511-513 | 保留 |  |

## L77-79 2:84bc59102da8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 已 commit 單位的 check 失敗不代表紀錄錯，以紀錄對應為準 | run `python tools/data_design/unit.py check --unit runtime_char`，結束碼 1，127 筆失敗，決定表找不到成員；run `python tools/data_design/transcribe.py --complete --settled`，約 1 分鐘，failures 0、not settled 0；run `python tools/data_rollcall/data_rollcall.py --complete`，零失敗；repo tools/data_design/decisions.py:77-139,173-185 | 保留 |  |
| 不要對舊的決定表執行 expand | run 以 decisions.py 的 expand 在記憶體中展開 runtime_char：1321 列只剩 1121 列，有 126 個錯誤；repo tools/data_design/unit.py:227-228 | 修改 | 原文沒有這個警告；照原文執行會刪掉 200 列認領 |
| 事實快取與單一收集 | repo tools/data_design/unit.py:264-293 | 保留 |  |

## L83-92 8:7b67bab692a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標 | repo tools/data_design/ghidra_apply.py:645-655；run `python tools/data_design/ghidra_apply.py --unit consts_bgm_track --dry --hand-done`，5 秒，0 項操作，印出 0 changes: Ghidra already is in the target state，結束碼 0 | 保留 |  |
| 型別的範圍、位置與 enum 大小 | repo tools/data_design/ghidra_apply.py:129-134,160-196,254-277；repo tools/data_design/GhidraApply.java:355-358 | 保留 |  |
| 標籤、引用、拆開與全域 | repo tools/data_design/ghidra_apply.py:381-463；repo tools/data_design/GhidraApply.java:612-756 | 修改 | 原文把拆開寫在全域一項 |
| 函式簽章與呼叫慣例檢查 | repo tools/data_design/ghidra_apply.py:473-503；repo tools/data_design/GhidraApply.java:783-827 | 保留 |  |

## L94-94 1:64637fd2dafd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先試跑再真正套用、回滾、不存檔、可重跑 | repo tools/data_design/ghidra_apply.py:561-599；repo tools/data_design/GhidraApply.java:5-13,100-142；run `python tools/data_design/ghidra_apply.py --unit consts_bgm_track --dry --hand-done`，5 秒，0 項操作，印出 0 changes: Ghidra already is in the target state，結束碼 0 | 保留 |  |
| 不要與其他 transaction 同時執行 | repo tools/data_design/unit.py:390-394；commit a4e3a9c58 | 修改 | 原文寫在 workflow 的說明中 |

## L96-103 7:89b6f718e6f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 含函式型別的項目 | repo tools/data_design/ghidra_apply.py:199-236 | 保留 |  |
| 以值使用的型別改大小 | repo tools/data_design/GhidraApply.java:332-353 | 保留 |  |
| 參數與回傳大小不同 | repo tools/data_design/GhidraApply.java:797-817 | 保留 |  |
| 算不出值的 enum、bitfield 與非 pack(1) 的版面 | repo tools/data_design/ghidra_apply.py:136-157；repo tools/ghidra_align/ghidra_align.py:870-873,1465-1475 | 保留 |  |
| 註明在不同寬度整數上的 enum | repo tools/data_design/ghidra_apply.py:262-277 | 修改 | 原文沒有寫；`type_ops` 列為做不到 |
| 多個標籤 | repo tools/data_design/GhidraApply.java:636-650 | 保留 |  |
| header 已移除的型別、參數改名、欄位註解 | repo tools/data_design/ghidra_apply.py:473-503,517-520；repo tools/data_design/GhidraApply.java:14-35 | 保留 |  |

## L105-112 7:5a178b02d80d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| --hand-done 的條件 | repo tools/data_design/ghidra_apply.py:309-328,627-640 | 保留 |  |
| note 的內容 | repo tools/data_design/GhidraApply.java:355-392,466-479,742-748；repo tools/data_design/ghidra_apply.py:516-520 | 保留 |  |
| note 也列出 header 已移除的型別 | repo tools/data_design/ghidra_apply.py:515-520 | 修改 | 原文沒有寫；由 `build` 加入 |
| 四個結束碼 | repo tools/data_design/ghidra_apply.py:561-599,627-638；run `python tools/data_design/ghidra_apply.py --unit consts_bgm_track --dry --hand-done`，5 秒，0 項操作，印出 0 changes: Ghidra already is in the target state，結束碼 0 | 保留 |  |

## L114-114 1:734b93a03b0a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出目錄 | repo tools/data_design/ghidra_apply.py:70,602-615 | 保留 |  |

## L118-127 9:d6b3209cd7ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個指令都能執行並通過 | run `python tools/data_design/test_data_design.py`，25 項全部通過，結束碼 0，1831 秒；run `python tools/data_design/test_ghidra_apply.py`，23 項全部通過，結束碼 0，2878 秒；run `python tools/data_design/test_transcribe.py`，25 項全部通過，結束碼 0，797 秒；run `python tools/data_design/test_renames.py`，11 項全部通過，結束碼 0，18 秒 | 保留 |  |
| 需要 Ghidra 的三份與條件 | repo tools/data_design/test_data_design.py:1-7,142-158；repo tools/data_design/test_ghidra_apply.py:1-11,561-565；repo tools/data_design/test_transcribe.py:1-16；repo tools/data_design/test_renames.py:1-8 | 修改 | 原寫三份都不能有未存的修改；只有 test_ghidra_apply.py 會檢查這一點。原來列出的各測試驗證內容已刪除 |
| 執行時間 | run `python tools/data_design/test_data_design.py`，25 項全部通過，結束碼 0，1831 秒；run `python tools/data_design/test_ghidra_apply.py`，23 項全部通過，結束碼 0，2878 秒；run `python tools/data_design/test_transcribe.py`，25 項全部通過，結束碼 0，797 秒；run `python tools/data_design/test_renames.py`，11 項全部通過，結束碼 0，18 秒 | 修改 | 原文沒有寫；前三份都要十分鐘以上，執行的人需要知道 |
| 不改 Ghidra 的內容與判斷者紀錄 | repo tools/data_design/test_data_design.py:5-6；repo tools/data_design/test_ghidra_apply.py:5-9；repo tools/data_design/test_transcribe.py:5-8；repo tools/data_design/test_renames.py:5-7 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| plan.py 的 `--only` 只決定 `units.wf.js` 放哪些單位 | commit 6677d87aa | 刪除 | 只有已刪除的設計 workflow 讀這個檔，旗標與檔案都從工具移除 |
| test_data_design.py 會執行正式建置，並需要 mini-racer | commit 6677d87aa | 刪除 | 這些測試測的是已刪除的套用關卡與 workflow，跟著工具刪除 |
