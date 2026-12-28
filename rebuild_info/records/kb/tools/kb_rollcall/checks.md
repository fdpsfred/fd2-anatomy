# tools/kb_rollcall/checks.md

判斷者：agent
commit：f76f56e0c

## L3-3 1:fec78251b733

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查由 `check` 執行 | repo tools/kb_rollcall/kb_rollcall.py:184-258 | 保留 |  |

## L7-18 11:ac96331d60d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄格式 | repo tools/kb_rollcall/kb_doc.py:210-308；repo tools/kb_rollcall/kb_rollcall.py:194-196 | 保留 |  |
| 涵蓋：每行恰好一段；程式碼區塊中的 `#` 是內容 | repo tools/kb_rollcall/kb_rollcall.py:224-235；repo tools/kb_rollcall/kb_doc.py:75-110 | 保留 |  |
| 現況：指紋相同，分兩種過期 | repo tools/kb_rollcall/kb_rollcall.py:209-223 | 修改 | 補上沒有指紋也不通過 |
| 證據位置存在；`src`、`repo` 依 commit；三種只看有沒有內容 | repo tools/kb_rollcall/kb_rollcall.py:69-138,244-245 | 修改 | 原寫「以紀錄寫的 commit 為準」；段落有自己的 commit 時以它為準，並補上不查內容的三種 |
| `infer` 要有「推論」二字 | repo tools/kb_rollcall/kb_rollcall.py:159-161 | 修改 | 原表漏列這一項 |
| 改成連結 | repo tools/kb_rollcall/kb_rollcall.py:162-169；repo tools/kb_rollcall/refs.py:295-299 | 保留 |  |
| 比對 | repo tools/kb_rollcall/kb_rollcall.py:170-181,237-243 | 保留 |  |
| 引用與引用例外 | repo tools/kb_rollcall/kb_rollcall.py:248-257 | 保留 |  |
| 文件不存在時的紀錄 | repo tools/kb_rollcall/kb_rollcall.py:203-206 | 修改 | 原文沒有寫 |

## L22-22 1:e3ee22966402

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查整份文件，`text` 比對涵蓋的行除外 | repo tools/kb_rollcall/kb_rollcall.py:248-250；repo tools/kb_rollcall/refs.py:80-101 | 保留 |  |

## L24-36 13:4ae9a6fb42cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Markdown 連結 | repo tools/kb_rollcall/refs.py:18,127-145 | 修改 | 補上只有 `.md` 檢查標題、網址不檢查 |
| 頂層資料夾開頭的路徑 | repo tools/kb_rollcall/refs.py:43-60,120-125,147-169；repo tools/kb_rollcall/facts.py:155-158 | 修改 | `{a,b}` 是每一種都要符合，原文寫成全部樣式至少符合一個 |
| 反引號內的檔名 | repo tools/kb_rollcall/refs.py:22-23,170-184；repo tools/kb_rollcall/facts.py:160-179 | 修改 | 原寫「相對於文件或 `src/` 等處存在」；實際是符合 repo 任何路徑的結尾，而且只看列出的副檔名 |
| `檔案:行號` | repo tools/kb_rollcall/refs.py:38,189-193 | 保留 |  |
| 四種前綴的名稱 | repo tools/kb_rollcall/refs.py:21,196-215；repo tools/kb_rollcall/facts.py:169-192 | 修改 | 補上資料夾名稱與 Python 檔名也算有 |
| `名稱 @ 0x位址` | repo tools/kb_rollcall/refs.py:26,217-224 | 保留 |  |
| 名稱與位址的各種寫法 | repo tools/kb_rollcall/refs.py:27-30,32,225-235 | 修改 | 補上不是 `fd2_` 開頭的名稱配上程式碼位址時不算錯 |
| 表格同一列的名稱與位址 | repo tools/kb_rollcall/refs.py:243-258 | 保留 |  |
| 五位數與 `@` 位址 | repo tools/kb_rollcall/refs.py:31,33,236-242；repo tools/kb_rollcall/facts.py:107-118；ghidra 0x10000, 0x50000, 0x60000 | 修改 | 原寫「各區塊所在 64 KB 頁內」；程式比的是第一個區塊起點到最後一個區塊頁尾的連續範圍，區塊結尾的下一個位址也接受 |
| 名稱與檔案的寫法 | repo tools/kb_rollcall/refs.py:34-37,260-277 | 保留 |  |
| 遊戲檔的位移與筆數 | repo tools/kb_rollcall/refs.py:39-40,279-288；repo tools/kb_rollcall/facts.py:223-227 | 保留 |  |

## L38-43 4:f431589ed618

commit：1812be058

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式本體以進入點加大小計算 | repo tools/kb_rollcall/facts.py:76-81,110-114；repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:163 | 修改 | 原文沒有寫這個限制 |
| 本體分段時會誤報，也會誤放；證據中的名稱也一樣 | repo tools/kb_rollcall/kb_rollcall.py:107-113；repo tools/kb_rollcall/refs.py:225-235；ghidra 0x3C964, 0x3C9DE-0x3CB90；run 以唯讀 Ghidra 腳本列出每個函式的本體，`_cstart_` 是 0x3C964～0x3C965 與 0x3C9DE～0x3CB90 兩段，大小合計 0x1B5；run 對 `_cstart_` 呼叫 `refs.check` 與 `check_evidence`：0x3CB18 通過，0x3CB19 與 0x3CB90 不通過，不屬於它的 0x3C970 通過 | 修改 | 原文沒有寫這個限制 |
| 誤報時的處理 | repo tools/kb_rollcall/kb_rollcall.py:111,248-254 | 修改 | 原文沒有寫 |

## L45-47 2:85046cb42174

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 引用例外的用途 | repo tools/kb_rollcall/kb_doc.py:250-258；repo tools/kb_rollcall/kb_rollcall.py:250-257 | 保留 |  |
| 沒列出的寫法不檢查；`src`、`ghidra` 證據中的名稱會核對 | repo tools/kb_rollcall/kb_rollcall.py:75-114；repo tools/kb_rollcall/refs.py:217-277 | 保留 |  |

