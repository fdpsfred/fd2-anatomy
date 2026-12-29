# tools/kb_rollcall/checks.md

判斷者：agent
commit：f76f56e0c

## L3-3 1:fec78251b733

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查由 `check` 執行 | repo tools/kb_rollcall/kb_rollcall.py:184-258 | 保留 |  |

## L7-18 11:4e3f946913e0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄格式 | repo tools/kb_rollcall/kb_doc.py:210-308；repo tools/kb_rollcall/kb_rollcall.py:194-196 | 保留 |  |
| 涵蓋：每行恰好一段；程式碼區塊中的 `#` 是內容 | repo tools/kb_rollcall/kb_rollcall.py:224-235；repo tools/kb_rollcall/kb_doc.py:75-110 | 保留 |  |
| 現況：指紋相同，分兩種過期 | repo tools/kb_rollcall/kb_rollcall.py:209-223 | 修改 | 補上沒有指紋也不通過 |
| 證據位置存在；`src`、`repo` 依 commit；三種只看有沒有內容 | repo tools/kb_rollcall/kb_rollcall.py:69-138,244-245 | 修改 | 原寫「以紀錄寫的 commit 為準」；段落有自己的 commit 時以它為準，並補上不查內容的三種 |
| `infer` 要有「推論」二字 | repo tools/kb_rollcall/kb_rollcall.py:159-161 | 修改 | 原表漏列這一項 |
| 改成連結 | repo tools/kb_rollcall/kb_rollcall.py:162-169；repo tools/kb_rollcall/refs.py:295-299 | 保留 |  |
| 比對 | repo tools/kb_rollcall/kb_rollcall.py:170-181,237-243 | 修改 | 補上以 `compare` 為證據的段落至少要有一行在比對的範圍內 |
| 引用與引用例外 | repo tools/kb_rollcall/kb_rollcall.py:248-257 | 保留 |  |
| 文件不存在時的紀錄 | repo tools/kb_rollcall/kb_rollcall.py:203-206 | 修改 | 原文沒有寫 |

## L22-22 1:e3ee22966402

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查整份文件，`text` 比對涵蓋的行除外 | repo tools/kb_rollcall/kb_rollcall.py:248-250；repo tools/kb_rollcall/refs.py:80-101 | 保留 |  |

## L24-36 13:686ba5ee6446

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Markdown 連結 | repo tools/kb_rollcall/refs.py:18,127-145 | 修改 | 補上只有 `.md` 檢查標題、網址不檢查，以及程式碼中的不當成連結 |
| 頂層資料夾開頭的路徑 | repo tools/kb_rollcall/refs.py:43-60,120-125,147-169；repo tools/kb_rollcall/facts.py:155-158 | 修改 | `{a,b}` 是每一種都要符合，原文寫成全部樣式至少符合一個；補上刪節號也是萬用字元 |
| 反引號內的檔名 | repo tools/kb_rollcall/refs.py:22-23,170-184；repo tools/kb_rollcall/facts.py:160-179 | 修改 | 原寫「相對於文件或 `src/` 等處存在」；實際是符合 repo 任何路徑的結尾，而且只看列出的副檔名 |
| `檔案:行號` | repo tools/kb_rollcall/refs.py:38,186-193；run 把各種寫法的正文交給 `refs.check`：`btltab.c:12` 與 `tools/kb_rollcall/kb_rollcall.py:12` 報出，`kb_rollcall.py:12` 沒有報出 | 修改 | 補上只認得哪些檔案；原文讓人以為每一種都會檢查 |
| 四種前綴的名稱 | repo tools/kb_rollcall/refs.py:21,196-215；repo tools/kb_rollcall/facts.py:169-192 | 修改 | 補上資料夾名稱與 Python 檔名也算有 |
| `名稱 @ 0x位址` | repo tools/kb_rollcall/refs.py:26,217-224 | 保留 |  |
| 名稱與位址的各種寫法 | repo tools/kb_rollcall/refs.py:27-30,32,225-235 | 修改 | 補上不是 `fd2_` 開頭的名稱配上程式碼位址時不算錯，本體分成好幾段時要在其中一段，以及漏列的「在」「起點」「的」三種寫法與位址在前時限定的名稱前綴 |
| 表格同一列的名稱與位址 | repo tools/kb_rollcall/refs.py:243-258 | 保留 |  |
| 五位數與 `@` 位址 | repo tools/kb_rollcall/refs.py:31,33,236-242；repo tools/kb_rollcall/facts.py:107-118；ghidra 0x10000, 0x50000, 0x60000 | 修改 | 原寫「各區塊所在 64 KB 頁內」；程式比的是第一個區塊起點到最後一個區塊頁尾的連續範圍，區塊結尾的下一個位址也接受 |
| 函式本體以 Ghidra 的每一段範圍判斷 | repo tools/kb_rollcall/facts.py；repo tools/worklist/BodyRanges.java；ghidra 0x3C964, 0x3C9DE-0x3CB90 _cstart_；run `python tools/kb_rollcall/test_kb_rollcall.py`：45 項全部通過，含三個本體分段的函式在正文與證據中的位址 | 修改 | 補上本體分段的情形；程式原本把本體當成連續的一段，會誤報與誤放，已修正 |
| 名稱與檔案的寫法 | repo tools/kb_rollcall/refs.py:34-37,260-277；run 把各種寫法的正文交給 `refs.check`：`main`（`btltab.c`）沒有報出 | 修改 | 補上只檢查哪些前綴的名稱 |
| 遊戲檔的位移與筆數 | repo tools/kb_rollcall/refs.py:39-40,279-288；repo tools/kb_rollcall/facts.py:223-227；run 把各種寫法的正文交給 `refs.check`：三種位移寫法超出檔案大小時都報出 | 修改 | 補上漏列的 `+` 與 `@` 兩種寫法 |

## L38-40 2:85046cb42174

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 引用例外的用途 | repo tools/kb_rollcall/kb_doc.py:250-258；repo tools/kb_rollcall/kb_rollcall.py:250-257 | 保留 |  |
| 沒列出的寫法不檢查；`src`、`ghidra` 證據中的名稱會核對 | repo tools/kb_rollcall/kb_rollcall.py:75-114；repo tools/kb_rollcall/refs.py:217-277 | 保留 |  |

