# tools/rewrite_run/_index.md

判斷者：agent
commit：0b0f442aa

## L3-3 1:8c30edb8b97f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 workflow 派工；改寫者在單位自己的 worktree 改寫、過關卡、送件；兩條佇列各一次一個；都通過才算完成 | repo tools/rewrite_run/rewrite.wf.js:1-11；repo tools/rewrite_run/merge_queue.py:14-17,40-43；repo tools/rewrite_run/ghidra_sync.py:7-9；repo rebuild_info/verification.md:222-224,510 | 修改 | 「第 3 階段」是工作過程的名稱，改成「逐函式改寫」（標題與檔案表也一樣）；原寫「由一個改寫者」，同一個單位中途可以換人接續，所以改成「由改寫者」 |
| 單位以排單位時一個成員的名稱命名，成員改名後單位名稱不變 | repo tools/worklist/worklist.py:151-170,309,361；repo tools/classify_run/plan.py:95-103；repo tools/rewrite_run/rename_log.py:105-112 | 修改 | 原來只寫「以其中一個成員命名」；補上改名後不變，否則會找不到 worktree 與工作包 |
| 關卡見 verification.md | repo rebuild_info/verification.md:177 | 保留 | 改成 Markdown 連結 |

## L5-12 7:20ec6f719df5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部單位都已完成，之後只有要求重看的單位會再派工 | run `python tools/rewrite_run/problems.py check`，印出沒有未修正的問題與待重看的單位，結束碼 0；run `python tools/rewrite_run/ghidra_sync.py done`，列出全部已對齊的單位，結束碼 0；commit 51c38f442；repo tools/rewrite_run/rewrite_common.py:129-175 | 修改 | 新增；原來讀起來像是改寫還在進行 |
| 改名仍用 `rename.py` | commit fba2ca86b；commit 87b9b4433；repo tools/rewrite_run/rename.py:1-41 | 修改 | 新增；這兩次改名都在最後一個單位合併（869b35f78）之後，改名紀錄各有加列 |
| 直接改到已對齊的函式時用 `ghidra_sync.py apply` | repo rebuild_info/verification.md:586-599；repo tools/rewrite_run/ghidra_sync.py:421-478；run `python tools/rewrite_run/ghidra_sync.py apply --unit fd2_wait_one_bios_tick --members fd2_wait_one_bios_tick --dry`，印出 `dry run: nothing applied`，結束碼 0 | 修改 | 新增；步驟只連到正本 |
| 重產區塊涵蓋名單之後用 `static_only.py check` | repo tools/rewrite_run/static_only.py:9-25,118-147；repo rebuild_info/verification.md:520,529 | 修改 | 新增；名單在里程碑重產，里程碑不只用在改寫流程 |
| `detached.py` 是一般用途 | repo tools/rewrite_run/detached.py:1-24 | 修改 | 新增；它執行任何指令，不讀單位或佇列 |
| `merge_queue.py attribution set` 設定的署名也供兩支 `unit.py` 的 `commit` 使用 | repo tools/classify_run/unit.py；repo tools/data_design/unit.py；repo tools/rewrite_run/rewrite_common.py | 修改 | 新增；原來沒有列出 |
| `rename_log.py` 供 `tools/rollcall/`、`tools/data_rollcall/` 與 `tools/classify_run/` 使用，只有最後一個讀退出紀錄 | repo tools/rollcall/rollcall.py:70-71；repo tools/data_rollcall/data_rollcall.py；repo tools/classify_run/plan.py:39,93-106 | 修改 | 新增；這支檔案不能隨改寫流程結束而刪除 |

## L16-20 5:212604ac6e49

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三份文件各自涵蓋的工作 | repo tools/rewrite_run/workflow.md；repo tools/rewrite_run/queues.md；repo tools/rewrite_run/problems.md | 修改 | 檔名改成連結；補上 `detached.py` 與「只做靜態 review」清單在哪一份 |

## L24-35 10:dfcc2c37ae36

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 在主工作目錄、需要 Ghidra；署名與 `plan.py` 在啟動之前 | repo tools/rewrite_run/rewrite.wf.js:4；repo tools/rewrite_run/plan.py:5-7；repo tools/rewrite_run/rewrite_common.py:221-231 | 保留 | |
| 五條指令的語法 | repo tools/rewrite_run/merge_queue.py:801-803；repo tools/rewrite_run/plan.py:501-513；repo tools/rewrite_run/problems.py:274-298；repo tools/rewrite_run/run_report.py:326-332；run `python tools/rewrite_run/problems.py reports` 與 `python tools/rewrite_run/merge_queue.py attribution show`，結束碼 0 | 保留 | |
| 中斷後重跑 `plan.py` 就能接續；換 session 要重設署名；對齊被放棄的單位要先做 | repo tools/rewrite_run/plan.py:471-484；repo tools/rewrite_run/rewrite_common.py:189-199；repo tools/rewrite_run/workflow.md:43-69 | 修改 | 補上兩個例外；原來讀起來像是重跑就一定能接續 |

## L39-52 14:efddc78f0faf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案清單與資料夾相同 | run 列出 `tools/rewrite_run/` 的檔案並逐一對照，沒有漏列或多列 | 保留 | |
| `plan.py`、`rewrite.wf.js`、`census.py`、`run_report.py`、`detached.py` 的用途 | repo tools/rewrite_run/plan.py:1-47；repo tools/rewrite_run/rewrite.wf.js:1-11；repo tools/rewrite_run/census.py:1-18；repo tools/rewrite_run/run_report.py:1-18；repo tools/rewrite_run/detached.py:1-24 | 修改 | 「所屬的票」改成「所屬的類別」；`census.py` 只查還沒對齊的單位，原寫「每個單位」 |
| `merge_queue.py`、`ghidra_sync.py`、`GhidraSync.java`、`static_only.py` 的用途；Java 腳本的格式寫在它的開頭 | repo tools/rewrite_run/merge_queue.py:1-59；repo tools/rewrite_run/ghidra_sync.py:1-45；repo tools/rewrite_run/GhidraSync.java:1-30；repo tools/rewrite_run/static_only.py:1-25 | 修改 | `static_only.py` 補上可以增刪清單的列 |
| `problems.py`、`rename.py`、`rename_log.py`、`rewrite_common.py` 的用途 | repo tools/rewrite_run/problems.py:1-47；repo tools/rewrite_run/rename.py:1-41；repo tools/rewrite_run/rename_log.py:1-24,80-94；repo tools/rewrite_run/rewrite_common.py:22-75,78-128,189-231,234-291 | 修改 | 退出紀錄只有讀的函式，由人手寫，原寫「讀寫」；`rewrite_common.py` 補上署名與待補第 2 層清單，說明欄原來是空的 |

## L56-64 7:579fd62bb898

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令與 `-k` | repo tools/rewrite_run/test_rename.py:1-15；repo tools/rewrite_run/test_merge_queue.py:1-22 | 保留 | |
| 輸出位置；用之前先清空自己的資料夾 | repo tools/rewrite_run/test_detached.py:15,25-29；repo tools/rewrite_run/test_ghidra_sync.py:28,369-375；repo tools/rewrite_run/test_merge_queue.py:36-39,155-157,423-434；repo tools/rewrite_run/test_problems.py:21-37；repo tools/rewrite_run/test_run_report.py:24,38-40；repo tools/rewrite_run/test_static_only.py:24,50-52；repo tools/rewrite_run/test_census.py:20,54-56 | 修改 | 原寫每次清空整個 `test/`；實際上各清各的資料夾 |
| 需要外部工具的測試以獨立的 process 執行 | repo tools/rewrite_run/detached.py:6-9 | 修改 | 補上用 `detached.py` 執行 |
| 改了哪支工具跑哪個測試 | repo tools/rewrite_run/test_rewrite_wf.py:19-22；repo tools/rewrite_run/test_ghidra_sync.py:1-11；repo tools/rewrite_run/test_rename.py:157-205；repo tools/rewrite_run/test_problems.py:195-260；run `python tools/rewrite_run/test_rewrite_wf.py`、`test_ghidra_sync.py`、`test_rename.py`、`test_problems.py`，都是 OK，沒有略過的測試 | 修改 | 補上沒有同名測試的 `GhidraSync.java`、`rename_log.py`、`rewrite_common.py` |

## L66-74 9:81efaed19dce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不需要外部工具的四支測試 | repo tools/rewrite_run/test_problems.py:1-60；repo tools/rewrite_run/test_run_report.py:1-24；repo tools/rewrite_run/test_census.py:1-85；repo tools/rewrite_run/test_static_only.py:1-85；run 四支依序執行，分別是 13、10、4、5 項，全部 OK | 保留 | |
| `test_rewrite_wf.py` 需要 Python 套件 | repo tools/rewrite_run/test_rewrite_wf.py:19-36；run `python tools/rewrite_run/test_rewrite_wf.py`，32 項 OK | 修改 | 原寫不需要外部工具；它以 `py_mini_racer` 執行 JavaScript，沒有裝 `mini-racer` 就不能跑 |
| `test_detached.py` 會啟動真實的 Windows 行程 | repo tools/rewrite_run/test_detached.py:20-22,41-110；run `python tools/rewrite_run/test_detached.py`，8 項 OK | 修改 | 刪掉「約 12 秒」；實際跑約 22 秒，對使用者沒有影響 |
| `test_plan.py` 需要 Ghidra，約 13～16 分鐘；三個類別不需要 | repo tools/rewrite_run/test_plan.py:1-13,107-280；run `python tools/rewrite_run/test_plan.py`，21 項 OK，754 秒；run `python tools/rewrite_run/plan.py`，976 秒（同時有其他工作在跑） | 修改 | 原寫約 8 分鐘；它完整執行一次 `plan.py`，所以時間與 `plan.py` 相同，依同時有沒有別的工作而不同 |
| `test_merge_queue.py` 的兩個類別 | repo tools/rewrite_run/test_merge_queue.py:1-22,49-78,406-447；run `python tools/rewrite_run/test_merge_queue.py`，在主 repo 整支執行，20 項 OK、結束碼 0，2209 秒 | 保留 | |
| `test_ghidra_sync.py` 只有 `-k Ops` 不需要 Ghidra；`Live` 的寫入全部回滾 | repo tools/rewrite_run/test_ghidra_sync.py:91-98,276-280,369-385；run `python tools/rewrite_run/test_ghidra_sync.py`，17 項 OK，結束時前後兩份快照相同 | 修改 | 補上第三個類別 `TypesAndGlobals`，它也要讀 Ghidra，原來沒有提到 |
| `test_rename.py` 的兩個類別 | repo tools/rewrite_run/test_rename.py:1-15,36-50,157-228；run `python tools/rewrite_run/test_rename.py`，7 項 OK，結束時前後兩份快照相同 | 保留 | |
