# tools/classify_run/_index.md

判斷者：agent
commit：4b2fb4777

## L3-3 1:83e77f42a2b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐筆歸類是什麼、紀錄放在哪裡 | repo tools/classify_run/unit.py:58-59,111-131；repo rebuild_info/records/_index.md | 保留 | |
| 一個單位派給一個判斷者，各自 commit；全部單位都已 commit，不再派工 | run `python tools/classify_run/unit.py done`，517 個單位；run 以 Python 呼叫 `plan(…, after_vocabulary=True)`，509 個單位全部已 commit，另外 8 個已 commit 的單位都在退出紀錄中 | 修改 | 原寫成仍在進行的派工流程，沒有說明已完成 |
| 程式仍被其他工具引用，不能刪除 | repo tools/rewrite_run/plan.py:56-72,448-450；repo tools/rewrite_run/rewrite_common.py:14-16,84-88；repo tools/data_design/unit.py:73-76,101 | 修改 | 新增；這是一次性流程工具，判斷要不要刪的結果是保留 plan.py 與 unit.py，刪除 classify.wf.js（理由見「刪除」） |
| 不寫也不修改紀錄，Ghidra 只讀 | repo tools/classify_run/unit.py:89-103,142-154,215-258；repo tools/classify_run/plan.py:64-120 | 保留 | |

## L5-9 5:31e7cf4ff6ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| plan() 點名、併共用尾段、排單位與順序、找出已 commit 的單位；由 tools/rewrite_run/plan.py 使用 | repo tools/classify_run/plan.py:46-52,64-120；repo tools/rewrite_run/plan.py:448-450 | 修改 | 原寫「每次啟動 workflow 前執行」；該 workflow 已沒有單位可派，現在的使用者是 rewrite_run |
| unit.py 的內容與使用者：檔案鎖、單位名稱規則、commit 署名 | repo tools/classify_run/unit.py:52-55,181-212；repo tools/rewrite_run/rewrite_common.py:84-88；repo tools/rewrite_run/merge_queue.py:132；repo tools/data_design/unit.py:101,294,488 | 修改 | 補上被誰引用；原來看不出現在還有誰在用 |
| 兩份測試 | repo tools/classify_run/test_plan.py:1-8；repo tools/classify_run/test_unit.py:1-10 | 保留 | |

## L11-11 1:e7bb9c5d615d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄改動後的檢查是整批點名，見 verification.md | repo rebuild_info/verification.md:274-284 | 修改 | 新增；避免把單位檢查當成驗證關卡 |

## L15-17 2:f804a0061997

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| rewrite_run 以 after_vocabulary=True 呼叫；參數、輸出與停下來的情形寫在檔案開頭與函式說明 | repo tools/classify_run/plan.py:1-30,64-75；run 以 Python 呼叫 `plan(…, after_vocabulary=True)`，約 77 秒，工作清單檢查全部通過，寫出 units.wf.js | 修改 | 原來在 _index.md 詳列內部步驟；併組、改名與退出紀錄的規則移到（或已在）檔案開頭的說明 |
| 直接執行會以 exit 1 停在點名，原因是命令列不加 --overlap | run `python tools/classify_run/plan.py --out workspace/kb47_classify_plan`，exit 1，5 筆「closed facts are not recorded」；repo tools/classify_run/plan.py:80-83,123-127；repo tools/rollcall/checks.md:37-45 | 修改 | 原來說每次派工前執行這個指令；實跑已不能通過，紀錄本身沒有錯，是命令列用了資料定義修正之前的點名方式 |

## L21-28 7:01d885e390c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個子命令的寫法與必要參數 | repo tools/classify_run/unit.py:274-303；run todo、check、commit、done 都執行過；run 缺 --unit、--members 或缺 --n、--total 時 exit 2 | 保留 | |
| done 只讀 git 歷史，其餘需要 Ghidra，約 30 秒，會排隊 | repo tools/classify_run/unit.py:80-86,261-271,289-292；repo tools/rollcall/rollcall.py:118；run `check` 與 `todo` 各 25～40 秒 | 修改 | 補上 done 不需要 Ghidra 與排隊 |

## L30-35 6:b53550fd6a44

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| todo 寫出的兩個檔與欄位 | repo tools/classify_run/unit.py:142-154；run `unit.py todo` 對 fd2_debug_print_ans_and_length，3 個 key、3 條堆疊位址複製，欄名相符 | 保留 | |
| check 只點名成員的紀錄，檢查缺檔與多餘的檔，印出紀錄數與待決數，失敗 exit 1 | repo tools/classify_run/unit.py:89-131,157-173；run `unit.py check` 對 fd2_debug_print_ans_and_length，records 3、pending 0、exit 0 | 保留 | |
| commit 先檢查，只 commit 成員的檔案並附 trailer，別人 stage 的檔案不進去 | repo tools/classify_run/unit.py:215-258；run 在暫存的 git repository 以 --repo 執行：commit 只含兩個紀錄檔，trailer 正確，另外 stage 的檔案仍留在 index | 保留 | |
| done 列出有 trailer 的單位，包括退出的 | repo tools/classify_run/unit.py:261-271；run `python tools/classify_run/unit.py done`，517 個，含退出紀錄的 fd2_delay_ms 等 8 個 | 修改 | 補上包括已退出的單位 |

## L37-40 4:5e0eae11ee39

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出位置、每次先清空、--work 與 --repo | repo tools/classify_run/unit.py:48,80-86,283-288；run `unit.py done --work tools`，exit 1，訊息說必須在 workspace 底下 | 保留 | |
| check 與 commit 不加 --overlap，有重疊紀錄的成員會失敗 | repo tools/classify_run/unit.py:89-103；run `unit.py check` 對 fd2_show_miss_indicator，exit 1，M:0001e1ee:R 是封閉事實 | 修改 | 新增；原來沒有說明這個限制 |
| 拒絕已 commit 的單位；--redo；unchanged 時 exit 0 | repo tools/classify_run/unit.py:234-246；run 在暫存的 git repository：再 commit 一次 exit 1「already committed」，加 --redo 而紀錄沒變時印出 unchanged、exit 0，改過一筆 note 後加 --redo 只 commit 那一個檔 | 保留 | |
| 署名寫死在 ATTRIBUTION，data_design 也用，執行前要改 | repo tools/classify_run/unit.py:54-55,230-232；repo tools/data_design/unit.py:101,503 | 修改 | 新增；原文只說訊息有共同作者行，沒有說它是固定的舊模型名稱與 session 連結 |

## L44-49 5:ce2722238bcc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試需要 Ghidra，輸出在 workspace/classify_run/test/，commit 只進自建的 repository | repo tools/classify_run/test_plan.py:22,33-39；repo tools/classify_run/test_unit.py:25,53-59,180-188 | 保留 | |
| test_unit.py 開始時清空整個測試目錄，兩支不要同時跑 | repo tools/classify_run/test_unit.py:25,55；repo tools/classify_run/test_plan.py:22 | 修改 | 原寫兩支都「每次先清空」；test_unit.py 清的目錄包含 test_plan.py 的輸出 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| classify.wf.js 的說明：參數、排程、重看、focus、dry 模式、暫存檔位置 | run `git grep classify.wf`，資料夾以外沒有程式或文件引用；run `python tools/classify_run/plan.py --out workspace/kb47_classify_plan`，exit 1，所以依說明已無法啟動；run `python tools/classify_run/unit.py done`，全部單位已 commit；repo tools/rollcall/checks.md:47-49 | 刪除 | 一次性的派工腳本，建議連檔案一起刪除：沒有單位可派，它要求判斷者用中性寫法寫 target，也不符合現在 `--transcribed` 的要求 |
| plan.py 的逐步流程與每種停下來的情形 | repo tools/classify_run/plan.py:1-30,64-75；repo tools/rewrite_run/workflow.md | 刪除 | 內部步驟；規則在 plan.py 開頭的說明，使用者會遇到的情形在 rewrite_run 的 workflow.md |
| commit 訊息的完整格式、鎖的做法 | repo tools/classify_run/unit.py:181-258 | 刪除 | 內部細節，看程式即可 |
| 兩支測試逐項驗證什麼 | repo tools/classify_run/test_plan.py:41-114；repo tools/classify_run/test_unit.py:86-317 | 刪除 | `_index.md` 不寫測試內容；其中 classify.wf.js 的 dry 模式測試在測試檔中不存在 |
