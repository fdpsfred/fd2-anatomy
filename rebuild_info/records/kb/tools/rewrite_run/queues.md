# tools/rewrite_run/queues.md

判斷者：agent
commit：90e028f01

## L5-18 13:7a58c4848c73

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| worktree add／remove／procs 的指令與旗標 | repo tools/rewrite_run/merge_queue.py:773-778,811-822 | 修改 | remove 補上原來沒列的 `--mainline` |
| submit、merge 的指令與旗標 | repo tools/rewrite_run/merge_queue.py:779-793,823-833；commit 869b35f78 | 修改 | submit 補上原來沒列的 `--mainline` |
| times、attribution 的指令 | repo tools/rewrite_run/merge_queue.py:794-810,834-837；run `python tools/rewrite_run/merge_queue.py times --by unit`、`times --by step`、`attribution show`，結束碼都是 0 | 保留 |  |
| done 的旗標與輸出 | repo tools/rewrite_run/merge_queue.py:796-798,838；repo tools/rewrite_run/rewrite_common.py:129-174；run `python tools/rewrite_run/merge_queue.py done`，結束碼 0，印出單位名稱 | 修改 | 補上原來沒列的 `--main-dir`、`--mainline`，並補一句它列出什麼（原來沒有說明） |

## L22-24 3:4fa6d6c5b0c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| add 的分支、預設位置、磁碟下限 | repo tools/rewrite_run/merge_queue.py:101-107,127-142 | 保留 |  |
| remove 收回 worktree 與分支，未合併要 --force | repo tools/rewrite_run/merge_queue.py:145-157；run `python tools/rewrite_run/merge_queue.py worktree remove --unit fd2_no_such`，結束碼 0，沒有這個分支時不做事 | 保留 |  |
| procs 列出哪些行程、結束碼 | repo tools/rewrite_run/merge_queue.py:163-208,814-819；run `python tools/rewrite_run/merge_queue.py worktree procs --unit fd2_no_such`，0 個、結束碼 0 | 修改 | 原寫「在這個 worktree 執行的行程」；工具判斷的是命令列有沒有指到這個 worktree，不是工作目錄 |
| rebase 之前與回傳之前要確認結束碼 0，不要強制結束 | repo tools/rewrite_run/rewrite.wf.js:140；repo tools/rewrite_run/merge_queue.py:199-202 | 保留 |  |

## L28-35 6:d328031096b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 要先 commit；建置、比對、寫出 submission.json；拒絕時印出原因 | repo tools/rewrite_run/merge_queue.py:384-469 | 保留 |  |
| --behavior-fix、--gates-rerun | repo tools/rewrite_run/merge_queue.py:391-394,460-468,537-539 | 保留 |  |
| --static-only 的兩種理由 | repo tools/rewrite_run/merge_queue.py:86,395-400；repo rebuild_info/verification.md:252 | 修改 | `case` 原寫「案例集沒有走到」；函式可以有案例進入而只有改變的區塊沒走到，改成「沒有走到改變的區塊」 |
| --layer2-pending 的適用條件 | repo tools/rewrite_run/merge_queue.py:307-334,449-459；repo rebuild_info/verification.md:336-343 | 修改 | 只把關卡文件的項目改成連結與正確的節名 |
| 計數規格與模擬規格在快速通道也要有 | repo tools/rewrite_run/merge_queue.py:329-342,413-433；repo rebuild_info/verification.md:213,349-351 | 修改 | 原來沒有說是哪些函式、缺了會怎樣；補上「單位改寫的」「缺少時拒絕收件」，例外連到關卡文件 |
| worktree 不能改 baseline，hash_check 與 eqcheck 比的是所接的主線 commit | repo tools/rewrite_run/merge_queue.py:405-408,649-666；repo tools/src_refine/hash_check.py:22；repo rebuild_info/verification.md:447-448 | 保留 |  |

## L39-55 12:1a3ebabd69f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一次一個、送件必須是 HEAD、主線前進時 rebase 並重新建置比對、結束碼 | repo tools/rewrite_run/merge_queue.py:542-606,828-833 | 保留 |  |
| merged 做了什麼 | repo tools/rewrite_run/merge_queue.py:608-636,702-746；commit 869b35f78 | 保留 |  |
| conflict 時分支的狀態 | repo tools/rewrite_run/merge_queue.py:479-494,596-599；repo tools/rewrite_run/rewrite.wf.js:361-363 | 修改 | 原寫「維持送件時的樣子」；合併途中主線又前進時，分支可能已經接過一次主線，所以改成「rebase 之前的樣子」 |
| build、full_path 與明細檔 returned.json | repo tools/rewrite_run/merge_queue.py:497-534 | 保留 |  |
| rerun 的條件與處理 | repo tools/rewrite_run/merge_queue.py:240-243,515-534；repo rebuild_info/verification.md:260 | 修改 | 條件漏寫資料物件紀錄；「關卡第 2 項」改成節名 |
| 錯誤結束時主線是否已快轉、再執行一次會補完 | repo tools/rewrite_run/merge_queue.py:556-575,608-619,663,669-683,711-718 | 修改 | 原來只列兩種訊息；`cases.py merge-lists` 與 `golden_cov.py merge` 失敗也在快轉之後，訊息沒有那兩種開頭 |
| 四個檔設成兩邊新增的列都保留 | repo .gitattributes:8-11 | 保留 |  |
| 三種 trailer | repo tools/rewrite_run/merge_queue.py:537-539,624-627；repo tools/rewrite_run/rewrite_common.py:33；commit 869b35f78 | 保留 |  |

## L59-71 10:5fe7602c15a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| check 指令 | repo tools/rewrite_run/static_only.py:87-101；run `python tools/rewrite_run/static_only.py check --out FILE`，listed 232、三類都是 0、結束碼 0 | 保留 |  |
| add、drop 指令 | repo tools/rewrite_run/static_only.py:102-125；commit 648de95e2；commit b1c82a816 | 保留 |  |
| 快速通道的函式不會自己上清單 | commit 298ab27e8；repo tools/rewrite_run/static_only.py:11-14 | 保留 |  |
| MISSING、COVERED、UNKNOWN 的意思與處理 | repo tools/rewrite_run/static_only.py:54-85 | 修改 | 原來 MISSING、COVERED 沒說條件，UNKNOWN 只寫「src/ 沒有的函式」；沒有靜態 review 紀錄的也算。補上指紋不同時不判斷 |
| --out 的內容 | repo tools/rewrite_run/static_only.py:43,133-147；run `python tools/rewrite_run/static_only.py check --out FILE`，欄位相同，指紋不同的列是 `?` | 保留 |  |

## L75-75 1:00f0aed40987

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 誰設定、存在哪裡、每個 --line 一行 | repo tools/rewrite_run/rewrite_common.py:195-233；repo tools/rewrite_run/merge_queue.py:799-810 | 保留 |  |
| 沒有設定時在改動之前就拒絕；用在合併、對齊、問題帳本 | repo tools/rewrite_run/merge_queue.py:548；repo tools/rewrite_run/ghidra_sync.py:494；repo tools/rewrite_run/problems.py:136-160 | 保留 |  |

## L79-79 1:78384f3d77f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 彙總的內容與 run_report.py | repo tools/rewrite_run/rewrite_common.py:236-291；repo tools/rewrite_run/run_report.py:1；run `python tools/rewrite_run/merge_queue.py times --by step`，列出 submit、merge、ghidra 各步驟與等鎖的次數與秒數 | 保留 |  |

## L83-91 7:c0a49dd47e59

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| apply、finish 的指令與旗標 | repo tools/rewrite_run/ghidra_sync.py:570-596；commit 51c38f442 | 保留 |  |
| done 的輸出 | repo tools/rewrite_run/ghidra_sync.py:584-586；repo tools/rewrite_run/rewrite_common.py:129-174；run `python tools/rewrite_run/ghidra_sync.py done`，結束碼 0 | 修改 | 原來沒有說明它列出什麼，補一句 |
| 在主工作目錄、一次一個單位、先 apply 再 finish | repo tools/rewrite_run/ghidra_sync.py:418-424,512-516,588-592 | 修改 | 補上還需要 `plan.py` 的輸出，沒有時 apply 與 finish 都會停下 |

## L95-109 12:6ea733f78036

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 試跑、單一 transaction、不存檔、--dry、等自動分析 | repo tools/rewrite_run/ghidra_sync.py:101-131,427-470；repo tools/rewrite_run/GhidraSync.java:6-15 | 保留 |  |
| LEFT、CARRIED、REMINDER、left 各行 | repo tools/rewrite_run/ghidra_sync.py:147-181,347-371,401-446,471-478 | 保留 |  |
| PROBLEM 的結束碼 | repo tools/rewrite_run/ghidra_sync.py:454-470 | 修改 | 原來只寫試跑被拒；寫入失敗而回滾時也印 PROBLEM，結束碼是 1 |
| REQUEST 的來源 | repo tools/rewrite_run/ghidra_sync.py:374-382 | 修改 | 原寫「已通過的」請求紀錄；工具只看提出者與那句話，不檢查是否通過 |
| GLOBAL 與不列出的標籤 | repo tools/rewrite_run/ghidra_sync.py:276-308,481-482；repo rebuild_info/records/_index.md:188 | 保留 |  |
| 結束碼 1 的意思 | repo tools/rewrite_run/ghidra_sync.py:464-470,478-485 | 保留 |  |
| enum 大小不同時的處理 | repo tools/rewrite_run/GhidraSync.java:222-227；repo tools/rewrite_run/ghidra_sync.py:347-359；repo rebuild_info/src_conventions.md:81-83 | 修改 | 原寫「也會被拒」；被拒的是那一個成員，列在 LEFT，其餘照寫。規則改成連結 |

## L113-122 8:06dac3b6646f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 零差異才匯出、存檔、commit；拒絕的情形 | repo tools/rewrite_run/ghidra_sync.py:487-543 | 修改 | 補上沒有設定署名也會拒絕 |
| --n、--total、--summary 的用途 | repo tools/rewrite_run/ghidra_sync.py:489-490,545-546；commit 51c38f442 | 修改 | 原來沒有說明，補一句 |
| commit 包含哪些檔 | repo tools/rewrite_run/ghidra_sync.py:385-388,543-549；repo tools/rewrite_run/rewrite_common.py:69-70,100-106 | 修改 | `functions/<函式>.md` 改成完整路徑 |
