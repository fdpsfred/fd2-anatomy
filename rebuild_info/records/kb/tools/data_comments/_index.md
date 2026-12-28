# tools/data_comments/_index.md

判斷者：agent
commit：0c7e5693d

## L3-3 1:c42f74d201a1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改寫的對象是 src/ 全域的標頭與 Ghidra 資料位址的註解，規則見「資料的註解」 | repo tools/data_comments/data_comments.py:70-105；repo rebuild_info/src_conventions.md:27-39 | 保留 | |
| 每個單位一個 agent 撰寫、另一個審核 | repo tools/data_comments/data_comments.wf.js:53-78 | 修改 | 原接著寫「全部審核完才寫進 Ghidra」；`apply` 只看各單位有沒有完成標記，沒有完成的單位略過而不會停下，所以改成在步驟 3 說明 |
| 只要比對時用 ghidra_align.py --data | repo tools/ghidra_align/ghidra_align.py:2342-2359 | 保留 | |

## L5-11 7:bb89379923e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| data_comments.py 分單位、產生證據檔、檢查、完成單位、套用 | repo tools/data_comments/data_comments.py:108-214,253-300,336-361,383-396 | 保留 | |
| data_comments.wf.js 派撰寫與審核 | repo tools/data_comments/data_comments.wf.js:1-79 | 保留 | |
| DataRefs.java 收集每筆資料的引用，只讀 | repo tools/data_comments/DataRefs.java:12-43 | 保留 | |
| DataCommentApply.java 依操作清單寫註解，全有或全無，不存檔 | repo tools/data_comments/DataCommentApply.java:17-52 | 保留 | |
| 測試不改動 Ghidra | run `python tools/data_comments/test_data_comments.py`，8 項 OK；repo tools/data_comments/test_data_comments.py:53-76；repo tools/data_comments/DataCommentApply.java:27-49 | 保留 | |

## L15-15 1:f77b475d3f03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE；指令的共同寫法 | repo tools/data_comments/data_comments.py:43-53,399-421；run `python tools/data_comments/data_comments.py --help`，只列出六個子指令的名稱，沒有說明，exit 0 | 修改 | 原在文末寫「指令的說明見 `--help`」；`--help` 沒有各指令的說明，改成在步驟中寫明每個指令做什麼 |

## L17-17 1:cd0f789493a2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| plan 分單位、寫證據檔，印出每個單位要判斷的筆數 | repo tools/data_comments/data_comments.py:162-211；run 以另一個輸出目錄執行 `plan`，寫出 units.json 與每個單位的證據檔，每行印出單位、筆數與要判斷的筆數，exit 0 | 修改 | 補上印出筆數，派工的 items 要用它 |
| s 單位是 src/ 的全域，一個檔案只屬於一個單位 | repo tools/data_comments/data_comments.py:108-134；run 檢查 `plan` 產生的 units.json，每個 src/ 檔案都只出現在一個單位 | 保留 | |
| g 單位的內容 | repo tools/data_comments/data_comments.py:70-105；repo tools/ghidra_align/ghidra_align.py:1698-1722 | 修改 | 原寫「指令位址上含流程字樣的註解」；檢查的還有帶型別前綴的名稱與已不存在的名稱，而且不在指令上的其他註解（例如沒有標籤的位址）也列入 |

## L18-18 1:9d7c162b3e5f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Workflow 的 args | repo tools/data_comments/data_comments.wf.js:6,21,52-54 | 修改 | 補上 kind 的兩個值、items 是哪個數字、署名行用在 commit 訊息末尾 |
| check 檢查一個單位 | repo tools/data_comments/data_comments.py:253-300,419-421；run 以另一個輸出目錄對 `plan` 產生的 19 個 s 單位逐一執行 `check`，沒有問題的印出 ok 且 exit 0，有錯的列出錯誤且 exit 1 | 修改 | 新增；原文沒有提到這個指令 |
| 審核者以 done 完成一個單位，並 commit 該單位的 src/ 檔案 | repo tools/data_comments/data_comments.py:336-360；repo tools/data_comments/data_comments.wf.js:71；run `git log --oneline --grep='（單位 s'`，19 個 commit 都是它產生的 | 修改 | 補上 done 會自動 commit，執行前需要知道 |

## L19-19 1:e564f8f8020d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| status 列出剩下的單位 | repo tools/data_comments/data_comments.py:363-367；run `python tools/data_comments/data_comments.py status`，印出 done 35/35 與空的剩餘清單，exit 0 | 保留 | |
| apply --trial 試跑，apply 寫入；只寫已完成的單位 | repo tools/data_comments/data_comments.py:372-396；repo tools/data_comments/DataCommentApply.java:23-49；commit dac93c31f | 修改 | 補上有單位沒完成時不會停下 |
| 寫入的位址上，PLATE 以外的註解除了 loader 的 fixup 註解都會刪除 | repo tools/data_comments/DataCommentApply.java:38-44 | 修改 | 新增；會刪掉既有註解，使用前需要知道 |

## L20-20 1:a88161d56109

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 存檔、重新匯出快照 | repo tools/data_comments/DataCommentApply.java:8-9；repo tools/ghidra_snapshot/_index.md；commit dac93c31f | 修改 | 內容不變；加上匯出做法的連結 |
| 通過「只改註解、排版」的關卡 | repo rebuild_info/verification.md:193,197-204 | 修改 | 原寫「只改註解」，改成該節的實際標題並加連結 |

## L22-22 1:3d1ebda7924f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位、證據檔與答案在 workspace/data_comments/ | repo tools/data_comments/data_comments.py:35,206-207,216-223 | 保留 | |
| 已有 units.json 時 plan 不執行 | repo tools/data_comments/data_comments.py:163-164；run 以同一個輸出目錄再執行一次 `plan`，印出 units.json exists 的訊息，exit 1 | 修改 | 新增的使用限制 |
| 新的一批要刪掉整個資料夾，否則沿用舊的答案與完成標記 | repo tools/data_comments/data_comments.py:220-223,357-358,363-366,383-386 | 修改 | 新增；單位編號每次都從 01 起算，答案與完成標記只以編號為檔名，`plan` 不清除它們 |
| plan 把標籤與註解收集到 workspace/ghidra_align_data/，check、done、apply 會讀 | repo tools/data_comments/data_comments.py:165-166,235-237,254,339,387 | 修改 | 新增；原文只寫了一個中間檔位置 |
