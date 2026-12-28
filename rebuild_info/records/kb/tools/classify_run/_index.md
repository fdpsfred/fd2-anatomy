# tools/classify_run/_index.md

判斷者：agent
commit：23cb72da4

## L3-3 1:83e77f42a2b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐筆歸類是什麼、紀錄放在哪裡 | repo tools/classify_run/unit.py:64-65,117-137；repo rebuild_info/records/_index.md | 保留 | |
| 一個單位派給一個判斷者，各自 commit；全部單位都已 commit，不再派工 | run `python tools/classify_run/unit.py done`，517 個單位；run `python tools/classify_run/plan.py --out workspace/kb47_classify_plan`，exit 0，509 個單位、已 commit 517、待做 0，多出的 8 個是退出紀錄列出的單位；repo tools/classify_run/plan.py:103-110 | 修改 | 原寫成仍在進行的派工流程，沒有說明已完成 |
| 程式仍被其他工具引用，不能刪除 | repo tools/rewrite_run/plan.py:56-72,448-450；repo tools/rewrite_run/rewrite_common.py:14-16,84-88；repo tools/data_design/unit.py:73-76,293,483,488 | 修改 | 新增；這是一次性流程工具，判斷要不要刪的結果是保留 plan.py 與 unit.py，刪除 classify.wf.js（理由見「刪除」） |
| 不寫也不修改紀錄，Ghidra 只讀 | repo tools/classify_run/unit.py:95-109,148-160,221-265；repo tools/classify_run/plan.py:62-116 | 保留 | |

## L5-9 5:3d7b57f35ed1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| plan() 點名、併共用尾段、排單位與順序、找出已 commit 的單位；由 tools/rewrite_run/plan.py 使用 | repo tools/classify_run/plan.py:44-50,62-116；repo tools/rewrite_run/plan.py:448-450 | 修改 | 原寫「每次啟動 workflow 前執行」；該 workflow 已沒有單位可派，現在的使用者是 rewrite_run |
| unit.py 的內容與使用者：檔案鎖、單位名稱規則、commit 署名 | repo tools/classify_run/unit.py:52,56-61,187-218；repo tools/rewrite_run/rewrite_common.py:84-88；repo tools/rewrite_run/merge_queue.py:132；repo tools/data_design/unit.py:293,483,488；repo tools/src_ghidra_refine/proto_asmalign_build.py:63-73 | 修改 | 補上被誰引用；原來看不出現在還有誰在用 |
| 兩份測試 | repo tools/classify_run/test_plan.py:1-8；repo tools/classify_run/test_unit.py:1-10 | 保留 | |

## L11-11 1:e7bb9c5d615d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄改動後的檢查是整批點名，見 verification.md | repo rebuild_info/verification.md:274-284 | 修改 | 新增；避免把單位檢查當成驗證關卡 |

## L15-15 1:48f41878f79e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由 rewrite_run 呼叫，也可以直接執行；參數、輸出與停下來的情形寫在檔案開頭與函式說明 | repo tools/classify_run/plan.py:1-24,62-83,119-128；repo tools/rewrite_run/plan.py:448-450；run `python tools/classify_run/plan.py --out workspace/kb47_classify_plan`，exit 0，509 個單位、已 commit 517、待做 0；commit 087471f37 | 修改 | 原來在 _index.md 詳列內部步驟；併組、改名與退出紀錄的規則移到（或已在）檔案開頭的說明。工具原本直接執行時點名一定失敗，已改成和整批點名用同樣的選項 |

## L19-26 7:01d885e390c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個子命令的寫法與必要參數 | repo tools/classify_run/unit.py:281-310；run todo、check、commit、done 都執行過；run 缺 --unit、--members 或缺 --n、--total 時 exit 2 | 保留 | |
| done 只讀 git 歷史，其餘需要 Ghidra，約 30 秒，會排隊 | repo tools/classify_run/unit.py:86-92,268-278,296-299；repo tools/rollcall/rollcall.py:118；run `check` 與 `todo` 各 25～40 秒 | 修改 | 補上 done 不需要 Ghidra 與排隊 |

## L28-33 6:b53550fd6a44

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| todo 寫出的兩個檔與欄位 | repo tools/classify_run/unit.py:148-160；run `unit.py todo` 對 fd2_debug_print_ans_and_length，3 個 key、3 條堆疊位址複製，欄名相符 | 保留 | |
| check 只點名成員的紀錄，檢查缺檔與多餘的檔，印出紀錄數與待決數，失敗 exit 1 | repo tools/classify_run/unit.py:95-137,163-179；run `unit.py check` 對 fd2_debug_print_ans_and_length，records 3、pending 0、exit 0 | 保留 | |
| commit 先檢查，只 commit 成員的檔案並附 trailer，別人 stage 的檔案不進去 | repo tools/classify_run/unit.py:221-265；run 在暫存的 git repository 以 --repo 執行：commit 只含兩個紀錄檔，trailer 正確，另外 stage 的檔案仍留在 index | 保留 | |
| done 列出有 trailer 的單位，包括退出的 | repo tools/classify_run/unit.py:268-278；run `python tools/classify_run/unit.py done`，517 個，含退出紀錄的 fd2_delay_ms 等 8 個 | 修改 | 補上包括已退出的單位 |

## L35-38 4:9c6de7661868

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出位置、每次先清空、--work 與 --repo | repo tools/classify_run/unit.py:48,86-92,290-295；run `unit.py done --work tools`，exit 1，訊息說必須在 workspace 底下 | 保留 | |
| check 與 commit 點名時加上 --overlap | repo tools/classify_run/unit.py:95-109；run `unit.py check` 對有重疊紀錄的 fd2_show_miss_indicator，exit 0；run `python tools/classify_run/test_unit.py`，19 項 OK；commit 087471f37 | 修改 | 工具原本不加，有重疊紀錄的成員一定失敗 |
| 拒絕已 commit 的單位；--redo；unchanged 時 exit 0 | repo tools/classify_run/unit.py:241-252；run 在暫存的 git repository：再 commit 一次 exit 1「already committed」，加 --redo 而紀錄沒變時印出 unchanged、exit 0，改過一筆 note 後加 --redo 只 commit 那一個檔 | 保留 | |
| 署名與 tools/rewrite_run/ 共用，沒有設定就拒絕；data_design 也一樣 | repo tools/classify_run/unit.py:56-61,232；repo tools/data_design/unit.py:483；repo tools/rewrite_run/rewrite_common.py:195-230；commit 087471f37 | 修改 | 原本寫死舊的模型名稱與 session 連結 |

## L42-47 5:ce2722238bcc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個指令；測試需要 Ghidra，輸出在 workspace/classify_run/test/，commit 只進自建的 repository | repo tools/classify_run/test_plan.py:21,35-39；repo tools/classify_run/test_unit.py:26,56-62,193-201；run `python tools/classify_run/test_plan.py`，exit 0，6 項 OK；run `python tools/classify_run/test_unit.py`，exit 0，19 項 OK | 保留 | |
| test_unit.py 開始時清空整個測試目錄，兩支不要同時跑 | repo tools/classify_run/test_unit.py:26,57；repo tools/classify_run/test_plan.py:21 | 修改 | 原寫兩支都「每次先清空」；test_unit.py 清的目錄包含 test_plan.py 的輸出 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| classify.wf.js 的說明：參數、排程、重看、focus、dry 模式、暫存檔位置 | run `git grep classify.wf`，資料夾以外沒有程式或文件引用；run `python tools/classify_run/unit.py done`，全部單位已 commit；repo tools/rollcall/checks.md:47-49 | 刪除 | 一次性的派工腳本，檔案已刪除（commit 631082835）：沒有單位可派，它要求判斷者用中性寫法寫 target，不符合現在 `--transcribed` 的要求 |
| plan.py 的逐步流程與每種停下來的情形 | repo tools/classify_run/plan.py:1-24,62-69；repo tools/rewrite_run/workflow.md | 刪除 | 內部步驟；規則在 plan.py 開頭的說明，使用者會遇到的情形在 rewrite_run 的 workflow.md |
| commit 訊息的完整格式、鎖的做法 | repo tools/classify_run/unit.py:187-265 | 刪除 | 內部細節，看程式即可 |
| 兩支測試逐項驗證什麼 | repo tools/classify_run/test_plan.py:41-114；repo tools/classify_run/test_unit.py:91-331 | 刪除 | `_index.md` 不寫測試內容；其中 classify.wf.js 的 dry 模式測試在測試檔中不存在 |
