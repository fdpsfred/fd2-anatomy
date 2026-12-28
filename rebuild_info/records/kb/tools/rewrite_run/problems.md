# tools/rewrite_run/problems.md

判斷者：agent
commit：3d0dad371

## L5-17 12:4829510bf7bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 九個子命令與旗標 | repo tools/rewrite_run/problems.py:274-324；run 九個子命令都在一個自建的小 repo 執行過（以 `problems.main` 呼叫，回報、署名與 repo 都換成測試用的），行為與說明相同；run `python tools/rewrite_run/test_problems.py`，13 項 OK、結束碼 0 | 保留 |  |
| `reports`、`check`、`affected` 對本專案的執行 | run `python tools/rewrite_run/problems.py reports`，印出全部回報；run `python tools/rewrite_run/problems.py check`，印 `no open problem, no unit to look at again`，結束碼 0；run `python tools/rewrite_run/problems.py affected --fix dda01231f1` 每個單位一行，有 `yes`、`no`、`unknown` 三種 | 保留 |  |
| 哪些可以在任何 worktree 執行；`--unit`、`--role` 各是一個詞 | repo tools/rewrite_run/problems.py:83-104,302-304 | 修改 | 原寫只有 `report` 可以；`reports` 讀的也是共用快取。補上兩個旗標只收一個詞 |
| 哪些指令自己 commit、要先設定署名 | repo tools/rewrite_run/problems.py:136-160,220-264；repo tools/rewrite_run/rewrite_common.py:221-230 | 修改 | 原寫「會改帳本的指令」；`kb` 改的是待修正清單，不是帳本，也會 commit，改成逐一列出 |

## L19-23 5:2af0971070b7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種範圍的意思 | repo tools/rewrite_run/problems.py:13-19,67；repo tools/rewrite_run/rewrite.wf.js:133-134 | 保留 |  |
| `process` 與停止派工 | repo tools/rewrite_run/rewrite.wf.js:110,252-255 | 修改 | 原寫「workflow 因此停止派工」；workflow 看的是 agent 回傳中的範圍，不是 `report` 寫的檔，而且門檻由 `halt` 決定，改成這樣寫並連到 workflow.md |
| `add` 印出編號，`fix` 記下修正的 commit | repo tools/rewrite_run/problems.py:144-160,307-310；run 在小 repo 執行 `add` 印出 1，再 `fix` | 保留 |  |
| `affected` 列出的內容；要重看哪些由判斷者決定 | repo tools/rewrite_run/problems.py:163-189,311-313；repo rebuild_info/verification.md:537-538 | 修改 | 原來只說 `yes`、`no`、`unknown`；補上每一行的其他欄，並寫明看的是最新一次合併所接的主線 commit |
| `revisit` 只收單位名稱，成員名被拒並指出所屬單位，未合併的也可以 | repo tools/rewrite_run/problems.py:203-230；run 在小 repo 以成員名執行，印出 `not a unit: f1 (a member of u1)`；repo tools/rewrite_run/test_problems.py:139-150 | 保留 |  |
| 重跑 plan.py 之後問題寫進工作包 | repo tools/rewrite_run/plan.py:383-387,471-484 | 保留 |  |
| `verified` 記下依據，要改的重新走兩條佇列 | repo tools/rewrite_run/problems.py:233-243；run 在小 repo 執行 `verified` 之後 `check` 回到結束碼 0；repo rebuild_info/verification.md:539-540 | 保留 |  |

## L25-29 3:d497a6920aa0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每次結束後執行 `kb`，抄到哪個檔並 commit | repo tools/rewrite_run/problems.py:64,251-264；run 在小 repo 連續執行兩次，印出 1 與 0，第二次沒有 commit；repo rebuild_info/verification.md:532-535 | 修改 | 原寫「由知識庫翻新的票處理」；那是當時的工作安排，正文不寫票，改成說明輸出與沒有新回報時的行為 |
| `check` 的三種情形與結束碼 | repo tools/rewrite_run/problems.py:267-271,320-323；run 在小 repo 有未修正的問題、有待重看的單位時結束碼都是 1，處理完是 0；repo tools/rewrite_run/test_problems.py:118-137 | 保留 |  |
| 流程結案時的要求 | repo rebuild_info/verification.md | 改成連結 | 原寫「第 3 階段結案時要是 0」；結案條件的正本在 verification.md，階段名稱不寫進正文 |
| 帳本與重看依據的檔案，由工具寫 | repo tools/rewrite_run/problems.py:60-65,118-141 | 保留 |  |

## L33-37 4:8750cf09a3c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只看主線歷史的 trailer | repo tools/rewrite_run/rewrite_common.py:114-174 | 保留 |  |
| 已合併、已對齊的條件 | repo tools/rewrite_run/rewrite_common.py:129-137,163-166；repo tools/rewrite_run/test_problems.py:75-116,172-181 | 保留 |  |
| 重看要求何時算處理過；已在佇列中的送件不算 | repo tools/rewrite_run/rewrite_common.py:132-135,155-162；repo tools/rewrite_run/test_problems.py:95-115 | 保留 |  |

## L41-58 12:9cae257bef58

commit：f0a938c02

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種用法與旗標 | repo tools/rewrite_run/rename.py:226-241；run 在小 repo 以 `rename.main` 執行 `--ghidra skip`，結束碼 0，沒有給名稱時印出用法並以 2 結束 | 保留 |  |
| 預設 `apply`、`skip`、`probe` 與 `--repo` 的作用 | repo tools/rewrite_run/rename.py:190-209,231-236；repo tools/rewrite_run/GhidraSync.java:11-13,87-110；run `python tools/rewrite_run/test_rename.py`（整支，包括要用 Ghidra 與建置的 Live），7 項 OK、結束碼 0 | 修改 | 原來只寫 `skip` 不動 Ghidra、`probe` 是測試用；補上預設值、`--probe-out` 必填、`probe` 只回滾 Ghidra 而檔案仍然會改，以及 `--repo` |
| `--list` 的格式與 `text` | repo tools/rewrite_run/rename.py:194,212-223；repo tools/rewrite_run/test_rename.py:121-143 | 保留 |  |
| `--list` 有一個被拒就全部不改 | repo tools/rewrite_run/rename.py:96-118,181-209；repo tools/rewrite_run/test_rename.py:127-133 | 修改 | 原寫「全有或全無」；檢查不過時確實一個都不改，但檔案改了之後 Ghidra 那一步仍可能失敗，檔案不會自動還原 |
| 由誰、在什麼時候執行 | repo tools/rewrite_run/rewrite.wf.js:192；commit 87b9b4433 | 修改 | 原寫一律由審核者在 Ghidra 對齊佇列的時段執行；沒有 workflow 在跑時的改名也用它，所以限定為 workflow 執行中 |
| 取代的範圍、改名紀錄、請求紀錄維持原文 | repo tools/rewrite_run/rename.py:54-68,96-130,157-168；repo tools/rewrite_run/GhidraSync.java:333-394；run 在小 repo 執行後，`src/`、`tests/`、紀錄與改名紀錄都改了；run `python tools/rewrite_run/test_rename.py`（整支，包括要用 Ghidra 與建置的 Live），7 項 OK、結束碼 0 | 修改 | 補上兩種函式名單（區塊涵蓋名單、golden 函式名單）也會改 |
| 四種紀錄與 `tests/emu/` 的規格一併改檔名 | repo tools/rewrite_run/rename.py:54-55,113-125；repo tools/rewrite_run/test_rename.py:73-81；commit 087471f37；run `python tools/rewrite_run/test_rename.py`（整支，包括要用 Ghidra 與建置的 Live），7 項 OK、結束碼 0 | 修改 | 工具原本不改 `tests/emu/` 的檔名，也不列出 |
| 核對紀錄的檔名一併改 | repo tools/rewrite_run/rename.py；run `python tools/rewrite_run/test_rename.py` 中搬 tests/emu/ 規格的一項，規格與它在 `records/kb/` 的核對紀錄都改名 | 修改 | 原來沒有寫 |
| 結束碼 2 的情形 | repo tools/rewrite_run/rename.py:82-84,99-118,181-187,200-202,242-244；repo tools/rewrite_run/GhidraSync.java:369；run 在小 repo 測新名已有人用、目標檔已存在，都是 2 而且檔案不變 | 修改 | 只在列舉前加「例如」：名稱不合法、同一個名稱給兩次、清單格式錯也是 2 |
| 結束碼 1 的情形 | repo tools/rewrite_run/rename.py:197-209,245-247；run 在小 repo 把 Ghidra 的位址換成連不上的埠，拋例外而且檔案不變 | 修改 | 原寫一定是檔案改了之後才失敗；先試跑 Ghidra，連不上時在改檔案之前就以例外結束 |
| `left` 的意思與處理 | repo tools/rewrite_run/rename.py:133-154,254-255；repo tools/rewrite_run/test_rename.py:83-104；repo tools/rewrite_run/rewrite.wf.js:192 | 保留 |  |
| 不存檔、不 commit，之後的步驟 | repo tools/rewrite_run/rename.py:171-209；repo tools/rewrite_run/GhidraSync.java:14；repo tools/rewrite_run/rewrite.wf.js:192；repo tools/data_design/_index.md:5-14；repo tools/rollcall/_index.md | 修改 | 補上重新建置；點名原來也指到 `tools/data_design/_index.md`，那裡沒有寫點名，改連到 `tools/rollcall/_index.md` |

## L62-66 4:212448eda654

commit：f0a938c02

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案、欄位、順序、由 rename.py 加列 | repo tools/rewrite_run/rename_log.py:30-31,89-94；repo tools/rewrite_run/rename.py:126-129 | 保留 |  |
| 單位維持原來的名稱，成員名單是新名 | repo tools/rewrite_run/rename_log.py:8-9,105-111；repo tools/classify_run/plan.py:91-101；repo tools/rewrite_run/rewrite.wf.js:192 | 保留 |  |
| 點名時換回 checkout 的寫法；合併時換成新名 | repo tools/rollcall/rollcall.py:152-154；repo tools/data_rollcall/data_rollcall.py:129-132；repo tools/rewrite_run/rename_log.py:134-161；repo tools/rewrite_run/merge_queue.py:688-733；run `python tools/rewrite_run/test_problems.py`，13 項 OK，其中一項測換回舊名 | 修改 | 補上資料點名 `tools/data_rollcall/`，它收集自己的事實之後也做同樣的轉換 |
| 依順序對應、只能在結尾加列 | repo tools/rewrite_run/rename_log.py:97-122 | 保留 |  |
| 紀錄對不上時拒絕 | repo tools/rewrite_run/rename_log.py:114-145；repo tools/rewrite_run/test_problems.py:255-265 | 修改 | 原寫「worktree 的紀錄不是主線紀錄的開頭時」拒絕；worktree 只是比主線多幾列時不拒絕，兩邊各有對方沒有的列才拒絕 |

## L70-70 1:c9285c775de8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 記什麼、欄位、與改動放在同一個 commit | repo tools/rewrite_run/rename_log.py:16-20,65-86；commit 100d7817c；commit 4bd278733 | 保留 |  |
| `plan.py` 停下的兩種情形 | repo tools/classify_run/plan.py:106-114；repo tools/rewrite_run/plan.py:446-449 | 保留 |  |
