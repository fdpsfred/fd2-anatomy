# tools/ghidra_align/src_side.md

判斷者：agent
commit：11365b0c2

## L3-3 1:491f7a8e08e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掃描全部 .c、.h 的最上層，#if 的各分支都讀，不追蹤 include | repo tools/ghidra_align/ghidra_align.py:564-634,770-784；run 以自訂的 src/ 呼叫 parse_src：#if 1 與 #else 兩邊的全域都收到 | 保留 | |
| 沒有本體的 object-like 巨集略過，只要有一份定義沒有本體就算 | repo tools/ghidra_align/ghidra_align.py:553-561,572-573；src src/include/fd2.h:14-17 | 修改 | 意思不變；原句把兩個條件擠在一起，拆成兩句 |

## L7-11 5:c3ccf9fa5cc8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式定義只看 fd2_ 開頭的函式與 main | repo tools/ghidra_align/ghidra_align.py:785-792 | 修改 | 原文沒有寫範圍，補上 |
| 同名多個定義的原型必須完全相同，否則 src-ambiguous；例子是組語版與可攜 C 版 | repo tools/ghidra_align/ghidra_align.py:1993-1996；src src/battle/battle.c:78-78,102-102 fd2_advance_rng_state | 修改 | 補上「完全相同」包括參數名稱與呼叫慣例的關鍵字 |
| src/ 有而 Ghidra 沒有同名函式的只印出名稱，不算差異 | repo tools/ghidra_align/ghidra_align.py:2280-2298,2231-2236 | 修改 | 原寫「只列在報告裡」；程式只在完整執行時印到畫面，report.tsv 沒有這一項 |
| 標頭是上一個函式定義之後、函式名稱之前最後一個以函式名稱開頭的區塊註解 | repo tools/ghidra_align/ghidra_align.py:682-700；run 以自訂的 src/ 呼叫 parse_src：同一函式前有兩段以名稱開頭的註解時取後一段 | 修改 | 原寫「上一個定義結束到這個定義之間」；上一個定義只指函式，終點是函式名稱 |
| 標頭內文的正規化 | repo tools/ghidra_align/ghidra_align.py:407-427；run 以自訂的 src/ 呼叫 parse_src：有 `*` 的行保留其後的縮排，沒有 `*` 的行縮排全部去掉，首尾的 `------`、`======` 行去掉 | 修改 | 補上沒有以 `*` 開頭的行會去掉全部縮排；原文沒有說 |
| 同名的多個定義只能有一份標頭 | repo tools/ghidra_align/ghidra_align.py:1997-1999,2118-2134 | 修改 | 補上違反時報哪個 kind |
| typedef 展開、基本型別的描述、陣列參數當成指標 | repo tools/ghidra_align/ghidra_align.py:289-302,439-458,498-525,703-740；src src/include/common.h:11-11 | 保留 | |
| typedef struct tag {…} X 之後的 struct tag 就是 struct:X | repo tools/ghidra_align/ghidra_align.py:446-447,718-720；run 以自訂的 src/ 呼叫 parse_src：`struct tg *` 解成 `ptr(struct:X)` | 保留 | |
| 三種解不出的型別報 src-unparsed，不再比型別 | repo tools/ghidra_align/ghidra_align.py:451-455,504-505,2003-2005,2023-2033 | 保留 | |
| enum 註解標在最底層的整數，經過指標與陣列；不能標的情形 | repo tools/ghidra_align/ghidra_align.py:461-479；run 以自訂的 src/ 呼叫 parse_src：`char` 欄位加註解得到 unparsed | 修改 | 補上標在 plain char、非整數型別或一個宣告有兩個註解時報 src-unparsed |
| Ghidra 大小 N 的 enum 對應 N byte 整數加註解，號性不比 | repo tools/ghidra_align/ghidra_align.py:244-272 | 保留 | |
| 呼叫慣例取定義或原型的關鍵字，不同報 src-ambiguous，沒有時依編譯旗標 | repo tools/ghidra_align/ghidra_align.py:304,743-754,2009-2018；repo tools/fd2_build/build_fd2.py:92 | 保留 | |
| 只帶 modify 的 #pragma aux 不改變呼叫慣例，其他報 pragma-aux | repo tools/ghidra_align/ghidra_align.py:1934-1946,2007-2009；run 以七種寫法呼叫 pragma_changes_cc：modify、modify exact 為否，value、aborts、繼承、別名、內嵌程式碼為是 | 修改 | 原文像是只有列出的幾種會報；程式對 modify 以外的任何內容（例如 aborts）都報，改成「其他內容（例如…）」，並補上此時不再比呼叫慣例 |

## L15-21 7:b38743ddcca8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有 typedef 用 typedef 名稱，沒有用 tag | repo tools/ghidra_align/ghidra_align.py:1095-1120 | 保留 | |
| 同名的多個定義必須相同 | repo tools/ghidra_align/ghidra_align.py:1542-1546 | 修改 | 補上比哪些項目：種類、category、packing、註解以外的內容 |
| category 是 /fd2/ 加檔名主幹，與資料夾無關 | repo tools/ghidra_align/ghidra_align.py:1009-1016 | 保留 | |
| 主幹相同的檔案都定義型別時報 src-ambiguous | repo tools/ghidra_align/ghidra_align.py:1530-1538；run 以自訂的 a/k.h 與 b/k.c 呼叫 compare_types：報 src-ambiguous | 修改 | 原寫「同名檔案」；比的是主幹，.c 與 .h 也算相同 |
| 只計算 pack(1) 的 struct 與 union，從 -zp<n> 開始追蹤 #pragma pack | repo tools/ghidra_align/ghidra_align.py:537-550,757-767,1451-1484；repo tools/fd2_build/build_fd2.py:92 | 保留 | |
| 不計算的欄位種類；指向未定義 struct tag 的指標算 4 byte | repo tools/ghidra_align/ghidra_align.py:1388-1405,1424-1449,1466-1484,1549-1559；run 以自訂的 struct 逐一呼叫 layout：未定義 typedef 的指標、enum 欄位、bitfield、巢狀定義、未定義型別都算不出，`struct nope *` 算出 4 byte | 修改 | 原寫指向未定義型別的指標都不計算；指向未定義 `struct tag` 的指標其實算得出，只有未定義的 typedef 名稱不行 |
| struct 欄位與全域的 enum 註解寫在宣告之內或分號後同一行 | repo tools/ghidra_align/ghidra_align.py:528-534,1122-1130,1424-1433；run 以自訂的 struct 呼叫 fields：宣告內與分號後同一行有效，前一行與同一行的宣告前面無效 | 修改 | 原寫只有「前一行的註解不算」；寫在同一行、宣告前面的也不算，補上 |
| 全域是 data_fd2_ 開頭的最上層變數；extern 與定義型別相同；大小取定義或初始值 | repo tools/ghidra_align/ghidra_align.py:1122-1153,1271-1284,1656-1678；run 以自訂的 src/ 呼叫 parse_src：`{1,2,3}` 與 `"ab"` 都得到 3 個元素 | 保留 | |
| data_fd2_ 開頭的巨集是別名，不比對 | repo tools/ghidra_align/ghidra_align.py:1653,1662-1664；src src/include/input.h:67-68；run 以帶參數的 data_fd2_ 巨集呼叫 compare_globals：沒有差異 | 修改 | 原寫 object-like 巨集；程式不分有沒有參數，都略過 |
| 全域的標頭 | repo tools/ghidra_align/ghidra_align.py:1032-1043,1152-1153 | 保留 | |
| 常數運算式支援的項目 | repo tools/ghidra_align/ghidra_align.py:868-980,1288-1314,1360-1381；run 以自訂的 enum 呼叫 enum_values：字元、轉型、sizeof、offsetof、?:、同值的重複巨集都算出，值不同的重複巨集算不出 | 修改 | 補上一元運算子有哪四種 |
| plain char 是無號 | repo tools/ghidra_align/ghidra_align.py:841-848；repo tools/fd2_build/build_fd2.py:92；run 以自訂的 enum 呼叫 enum_values：`(char)200` 是 200 | 保留 | |
| 算不出值的 enum 成員報 src-unparsed | repo tools/ghidra_align/ghidra_align.py:1349-1358,1551-1555 | 保留 | |
