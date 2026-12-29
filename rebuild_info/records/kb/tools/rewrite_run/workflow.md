# tools/rewrite_run/workflow.md

判斷者：agent
commit：c4349225f

## L3-5 2:14df2be5834d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 佇列與問題的說明在另外兩份文件 | repo tools/rewrite_run/queues.md；repo tools/rewrite_run/problems.md | 修改 | 檔名改成 Markdown 連結 |
| 全部單位都已完成；只有 `revisit` 會讓單位再排進來，沒有時不派工就結束 | run `python tools/rewrite_run/plan.py`，496 個單位，已合併 496、已對齊 496；run `python tools/rewrite_run/problems.py check`，結束碼 0；run 以這次排出的資料用測試模式執行 `rewrite.wf.js`，dispatched 0、stopped 為空；repo tools/rewrite_run/rewrite_common.py:129-172 | 修改 | 新增；原來讀起來像是還有單位等著派工 |

## L9-19 8:1b63866979ae

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與參數 | repo tools/rewrite_run/plan.py；run `python tools/rewrite_run/plan.py --out <workspace 底下的資料夾>`，結束碼 0 | 修改 | 加上 `--names` |
| 每次啟動前重跑，需要 Ghidra，約 16 分鐘 | repo tools/rewrite_run/plan.py；run `python tools/rewrite_run/plan.py --out <workspace 底下的資料夾>`，976 秒 | 修改 | 原寫約 8 分鐘；實測約 16 分鐘（同時有其他工作在跑），大部分時間花在逐一寫工作包 |
| 輸出位置，每次先清空，`--out` 只能在 workspace/ 底下 | repo tools/rewrite_run/plan.py | 修改 | 補上 `--out` 的限制 |
| `units.wf.js` 的內容 | repo tools/rewrite_run/plan.py:456-460,492-499 | 修改 | 補上成員；「票」改成欄名 `ticket` |
| 工作包的內容；錯誤寫法的出現位置要以 `--names` 提供清單才有 | repo tools/rewrite_run/plan.py；repo tools/rewrite_run/rewrite.wf.js；repo tools/proper_noun_occurrences/rules.md | 修改 | 對照表的「既有寫法」欄已刪除，清單改由使用的人提供 |
| `unassigned.tsv` 的內容，有列時結束碼 1 | repo tools/rewrite_run/plan.py:470-472,488-489,515-518 | 保留 | |
| `ticket` 的三個代號與判斷順序 | repo tools/rewrite_run/plan.py:89-90,98-116；repo tools/rewrite_run/test_plan.py:370-386 | 修改 | 原寫「屬於第 63 張」等；票已做完，讀者需要知道的是這三個值代表哪一類單位，因為 workflow 的 `tickets` 參數要填它們 |

## L21-26 5:8e7e47d0042f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 點名失敗、已 commit 的單位不在工作清單、退出紀錄的單位仍在清單，都會停下 | repo tools/classify_run/plan.py:77-79,103-110；repo tools/rewrite_run/rename_log.py:80-86 | 修改 | 補上最後一種情形；「成員不再是遊戲函式」改成「函式」。原寫「列出每一處不符」，點名與兩份清單會全部列出，其餘檢查遇到第一類就停，所以不寫「每一處」 |
| 暫存器共用狀態紀錄的檢查，同一組併成一個單位 | repo tools/rewrite_run/plan.py:121-178,447-457 | 修改 | 只把「第 63 張」改成「類別 63」 |
| 族的兩份清單的檢查 | repo tools/rewrite_run/plan.py:222-248,458-459 | 修改 | 只把「第 63 張」改成「類別 63」 |
| 已合併而還有成員沒有組語版時停下 | repo tools/rewrite_run/plan.py:181-201,487；repo tests/asm_align/functions.tsv | 修改 | 補上由哪一份名單判斷有沒有組語版 |

## L30-41 11:494522d2f0c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 啟動前先設定署名並重跑 `plan.py` | repo tools/rewrite_run/rewrite.wf.js:4；repo tools/rewrite_run/rewrite_common.py:221-231 | 修改 | 署名改成連結 |
| `plan`、`tickets`、`only`、`limit`、`concurrency` | repo tools/rewrite_run/rewrite.wf.js:13-14,24-30,41-42,473-492；run 測試模式 `tickets: [63]`、`limit: 3`，45 個單位派出 3 個 | 修改 | `tickets` 改成指向上一節的代號 |
| `milestone` | repo tools/rewrite_run/rewrite.wf.js:15,28,73,463-481 | 修改 | 原寫「每合併多少個單位」；程式比的是合併總數的倍數 |
| `halt`、`model`、`effort` | repo tools/rewrite_run/rewrite.wf.js:16-18,32-36,116-120,248 | 保留 | |
| `dry` | repo tools/rewrite_run/rewrite.wf.js:19-23,210-242 | 保留 | 腳本開頭漏列 `align_down` 與 `overturn` 兩個欄位，已補上 |

## L45-48 4:b32813a9e052

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依層級由葉往根，caller 不等 callee | repo tools/rewrite_run/rewrite.wf.js:460,482-494；repo tools/worklist/_index.md:54 | 保留 | |
| 已完成的跳過、已合併的排進對齊、做到一半的接續 | repo tools/rewrite_run/rewrite.wf.js:457-460,137,140；repo tools/rewrite_run/rewrite.wf.js:157 | 保留 | |
| 交接次數、重派一次、第 6 次 `ghidra_down` 放棄 | repo tools/rewrite_run/rewrite.wf.js:276-315,419-437；run 測試模式：交接 6 次的單位做完，7 次的被放棄 | 修改 | 補上 `ghidra_down` 的上限 |
| 唯讀呼叫與詞彙補充請求 | repo tools/rewrite_run/rewrite.wf.js:141-142,295-305 | 修改 | 補上唯一的例外：已通過的請求紀錄明文授權的 header 改動 |

## L52-55 4:1d41bd21eaa3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 合併不等對齊；退回的交回改寫者；合併以錯誤結束就放棄 | repo tools/rewrite_run/rewrite.wf.js:328-366,442-445 | 修改 | 補上合併以錯誤結束的情形 |
| 對齊者不改 src/ | repo tools/rewrite_run/rewrite.wf.js:173-181 | 保留 | |
| 每個請求一位審核者，先於對齊，與合併輪流；header 的授權改動 | repo tools/rewrite_run/rewrite.wf.js:81-87,183-194,332,368-384 | 修改 | 補上請求先於等待對齊的單位 |
| 審核推翻意義時的處理 | repo tools/rewrite_run/rewrite.wf.js:190,319-326,396-408,431 | 保留 | |
| 等著記錄「不需要改動」的單位被翻案時不記錄，直接重新派工 | commit 087471f37；repo tools/rewrite_run/rewrite_common.py:155-166；run test_rewrite_wf.py，32 項 OK，拿掉這個處理時對應的測試失敗 | 修改 | 腳本原本不會再派它，已修正 |

## L59-68 6:5dd5a6a3f5ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 什麼算一個問題 | repo tools/rewrite_run/rewrite.wf.js:114-126,251-254 | 保留 | |
| 停止後的收尾與 `stopped` | repo tools/rewrite_run/rewrite.wf.js:279,313-315,482-497 | 保留 | |
| 對齊被放棄時不再對齊也不再審核，下次先以 `only` 指名 | repo tools/rewrite_run/rewrite.wf.js:67-70,372,414,433-437,457-460；run 測試模式：第一個單位對齊失敗，其餘兩個是 stopped | 修改 | 補上後面已合併的單位在回傳中也標成 `stopped` |
| 對齊被放棄、里程碑失敗或 Ghidra 重啟失敗停止派工 | repo tools/rewrite_run/rewrite.wf.js；commit 087471f37 | 修改 | 補上這三種不看 `halt`，以及重啟失敗後合併、重看確認、審核與對齊都不再執行：`callAgain` 與對齊的迴圈都以 `ghidraDead` 為條件 |

## L72-76 3:3ae6dcd620b6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重看的派工、`verified` 與還沒合併過的單位 | repo tools/rewrite_run/rewrite.wf.js:37,137,165-171,291-294,338-349；repo tools/rewrite_run/plan.py:383-387 | 保留 | |
| 里程碑的時機，通過才繼續 | repo tools/rewrite_run/rewrite.wf.js:196-199,463-481；repo rebuild_info/verification.md | 修改 | 里程碑改成連結 |
| 實際的合併數通常超過倍數 | repo tools/rewrite_run/rewrite.wf.js:464-472；run 測試模式：全部 496 個單位從頭做，`milestone` 100，里程碑在合併數 296、312、496 時執行 | 修改 | 新增；等待期間合併的單位也計入 |

## L80-82 2:e5c661d1b851

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 任何 agent 回報時，等對齊做完再檢查與重啟，只重啟一次 | commit 087471f37；run test_rewrite_wf.py，32 項 OK | 修改 | 腳本原本只處理改寫者與對齊者 |
| 恢復後再派一次，每一步最多 6 次；重啟失敗時標成 `stopped` | commit 087471f37 | 修改 | 新增；審核、合併、重看確認、里程碑原本被當成退回、放棄或失敗 |

## L84-86 2:79d296d7c584

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳的欄位 | repo tools/rewrite_run/rewrite.wf.js:91-95,250,498-505 | 修改 | 補上 `merged`、`aligned`、`total` |
| 不能讀時鐘或取亂數；label 由 `run_report.py` 解析 | repo tools/rewrite_run/rewrite.wf.js:44-47；repo tools/rewrite_run/run_report.py:40-67；repo tools/rewrite_run/test_rewrite_wf.py:16-17,177-180 | 保留 | |

## L90-94 4:d43bc67779bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令、三個輸出檔與印出的表 | repo tools/rewrite_run/run_report.py:326-359；run `python tools/rewrite_run/run_report.py <transcript 目錄> --out DIR`，讀一次 14 個 agent、4 個單位的執行，結束碼 0，寫出三個 tsv | 修改 | 補上三個讀取紀錄的選項、`steps.tsv` 的內容與合計列 |
| transcript 目錄的位置與內容；不認得的 label 拒絕 | repo tools/rewrite_run/run_report.py:57-67,106-143；run 對另一支 workflow 的 transcript 執行，以 not a rewrite.wf.js label 結束 | 修改 | 原來沒有寫目錄在哪裡 |
| 等待的種類與同一個 checkout 占著名額的情形 | repo tools/rewrite_run/run_report.py:42-53,192-233,250-307 | 保留 | |
| 等待時間的來源 | repo tools/rewrite_run/run_report.py:330-344；repo tools/rewrite_run/rewrite_common.py:236-238 | 修改 | 新增 |

## L98-104 5:6d326e319333

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與選項 | repo tools/rewrite_run/census.py:124-141；run `python tools/rewrite_run/census.py --out DIR` 與加上 `--skip-ghidra`，都是結束碼 0、0 個單位；run `python tools/rewrite_run/census.py --only nosuch`，結束碼 1 | 修改 | 補上每個選項的意思，以及全部單位已對齊時結果是空的。刪掉「全部單位約一小時」：找不到量測的紀錄，現在也沒有單位可以重量 |
| 試跑每個還沒對齊的單位，數案例與場景 | repo tools/rewrite_run/census.py:78-96,139-161；repo tests/wgd/blocks；repo tests/play/functions | 修改 | 原寫「0 的成員」；只做靜態 review 的條件是沒有整局差分案例進入，golden 不能代替 |
| 不改 Ghidra：試跑的寫入回滾 | repo tools/rewrite_run/ghidra_sync.py:3-12；repo tools/rewrite_run/GhidraSync.java | 保留 | |
| 輸出檔與先後，只列事實 | repo tools/rewrite_run/census.py:99-114,141-167；run `python tools/rewrite_run/census.py --out DIR`，產生 summary.txt、units.tsv、members.tsv 與 detail/ | 保留 | |

## L108-117 8:f0c738f154b1

commit：0b0f442aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置、關卡與測試以它執行；`run` 的行為；`exit=` 列；`++` | repo tools/rewrite_run/detached.py:36-76,79-92,116-146；repo tools/rewrite_run/rewrite.wf.js:158；run 結束碼 3 的指令，`run` 以 3 結束、LOG 最後一行 exit=3；run 三個指令以 `++` 相接而第二個以 4 結束，第三個沒有執行，結束碼 4；run `python tools/rewrite_run/test_detached.py`，OK；repo tools/rewrite_run/test_detached.py:54-59 | 保留 | 指令的最後一行沒有換行時，結束碼也會寫在自己的一行 |
| 結束碼 124 與 `wait` | repo tools/rewrite_run/detached.py:30,100-113,127,143-145；run `--timeout 2` 執行 6 秒的指令，結束碼 124，再以 `wait` 等到 0 | 保留 | |
| 結束碼 125 只有 `run` 查得出來 | repo tools/rewrite_run/detached.py:100-113,134-142；run 引號不成對的指令，`run` 結束碼 125，之後 `wait --timeout 7` 結束碼 124 | 修改 | 補上 `wait` 沒有行程編號，不會回 125 |
| 環境變數不會傳給指令 | repo tools/rewrite_run/detached.py:32-33,70-72；run 先在 shell 匯出一個變數，再以 `run` 印出它，得到 None | 修改 | 新增；以環境變數改變工具行為的人會以為有生效 |
