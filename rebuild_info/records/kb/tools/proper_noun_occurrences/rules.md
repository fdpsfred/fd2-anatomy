# tools/proper_noun_occurrences/rules.md

判斷者：agent
commit：97fe92807

## L3-3 1:0cfaa04bc402

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的範圍 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py | 修改 | 新文件：內容從 `tools/proper_noun_occurrences/_index.md` 搬來，以下的「原寫」都指搬移前的索引 |

## L7-17 7:3a6cde385761

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清單的格式：表格的欄與對照表相同，另加「既有寫法」欄；空白表示沒有要找的寫法 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py；repo tools/proper_noun_occurrences/test_proper_noun_occurrences.py；repo assets/proper_nouns.md | 修改 | 原寫讀 `assets/proper_nouns.md` 的這一欄；欄已刪除，格式的說明搬到這裡 |
| 來源只能是 `src`、`KB` 或帶副檔名的檔案路徑 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:109-110,136-138,164-166；run 以 `parse_existing` 解析 `foo: Sol`（拋 ValueError）與 `a.md: Sol`（來源是 a.md） | 修改 | 補上「帶副檔名」 |
| 寫法的限制 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:162-166；run 以 `parse_existing` 解析 `src: /x`、`src: x(y)`，都拋 ValueError | 保留 | |
| 識別字欄的格式 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:100-102 | 修改 | 原寫「大寫識別字」，補上數字與底線 |
| 不符合、欄數不符、找不到表格都拋例外 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:75-77,85-86,101-105,125,132,155-166 | 修改 | 補上欄數與找不到表格兩種 |
| 來源與位置不限制搜尋範圍 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:416-426；run `python tools/proper_noun_occurrences/test_proper_noun_occurrences.py`，名稱表的位置只寫一兩個檔案，結果列出的每一處仍與搜尋 src/、Ghidra、知識庫全部內容的結果相同 | 保留 | |
| 出現在多列的寫法合併，`entries` 列出全部的列 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:396-402,416-418 | 保留 | |

## L21-31 10:1d38c18a2ad9

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 精確比對逐字相同 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:213-222 | 保留 | |
| 變體的條件、切詞與詞之間的分隔；中文寫法沒有變體 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py；run 以 `Matcher` 找 `Kanaan3`，`kanaan_3`、`KANAAN_3`、`Kanaan-3` 都對到，另外找 `orc leader`，兩個空白的 `Orc  leader` 不算 | 修改 | 補上字母與數字的交界也切開，以及哪些字元組成的寫法才有變體 |
| 詞的邊界，複數不算 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:192-210；run 以 `Matcher` 找 `Kanaan`、`Foo`，`Kanaans` 不算，`barFoo`、`中Foo文` 算 | 保留 | |
| 同一段文字只列一次，三種類別的順序與同類取最先出現的寫法 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:260-284 | 修改 | 原來只對 `variant` 寫取最先出現的寫法，`ident` 也是這樣 |
| 起點或終點不同的對到各自列出 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:273-284；run 以 `Matcher` 找 `Kanaan3` 與 `Kanaan`，`kanaan_3` 的位置列出兩筆 | 修改 | 原寫只提起點相同、長度不同；起點不同而重疊的也各自列出 |
| 逐行比對，跨行找不到 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:328-333,365-371,381-383 | 保留 | |
| 清單放在搜尋範圍內時，「既有寫法」欄不算，其他欄照樣搜尋 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py | 修改 | 原寫「對照表本身」 |

## L35-44 9:110d9a70bbd6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| src：每個檔案的內容，C 區域的分法與英文檢查相同，其他是 `text` | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:310-335；repo tools/english_check/english_check.py:148-187 | 修改 | 補上不搜尋檔名；區域的分法改成連到 `english_check/rules.md` |
| ghidra：每一筆使用者可編輯的文字，kind 照該筆文字 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:375-384,423-426；repo tools/english_check/TextFacts.java:69-337 | 修改 | 文字種類的說明已在 `english_check/rules.md`，原來連到該工具的 `_index.md` |
| kb：根目錄與十個資料夾的 `.md`，ADR 的 kind 是 `adr` | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:34-40,338-343,364；run 列出 `kb_files()`，資料夾與表中相同 | 修改 | 原寫「規劃票第 1 節的知識庫範圍」；改為直接列出資料夾，並寫明含 `records/` |
| `stage` 的意思 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:9-10,390 | 修改 | 原來只寫第幾階段，沒有說明是什麼工作 |
| 不搜尋的 `.md` 的例子 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:39-40,338-343；repo docs/README.md；repo ghidra_snapshot/_index.md；run 列出 `kb_files()`，沒有這些檔案 | 修改 | 原來列的是暫存與過時的資料夾和網頁；改列確實屬於本專案說明文件而沒有搜尋的 |
| src/ 的字串與字元常數照樣列出 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:328-333 | 保留 | |
| 檔案必須是 UTF-8，CRLF 視同 LF | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:301-307 | 保留 | |

## L48-66 16:8d020499d657

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編碼、換行、分隔與跳脫 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:405-407；repo tools/english_check/english_check.py:545-546 | 保留 | |
| 重複執行逐 byte 相同 | run `proper_noun_occurrences.py --out workspace/<目錄>` 對兩個目錄各執行一次，`diff -r` 沒有差異 | 保留 | |
| 排列順序 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:281-284,316-317,343,375-384,426 | 保留 | |
| `forms.tsv` 的欄位與順序 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:393,396-402,430-433 | 保留 | |
| `ghidra/` 下的兩個檔案，比對只用 `texts.tsv` | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:423-426；repo tools/english_check/english_check.py:308-323；run `proper_noun_occurrences.py --out workspace/<目錄>`，兩個檔案都寫出 | 修改 | 原來漏寫 `code.tsv` |
| `occurrences.tsv` 各欄的意思 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py；run `proper_noun_occurrences.py --out workspace/<目錄>`，`entries` 是「法術 0x15 `CURE_PARALYSIS`」這種寫法 | 修改 | 原來擠在一格裡，拆成表；補上多列的連接方式 |
