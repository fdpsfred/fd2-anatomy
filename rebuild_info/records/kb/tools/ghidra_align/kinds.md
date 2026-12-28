# tools/ghidra_align/kinds.md

判斷者：agent
commit：7658b2e1a

## L3-7 3:0b993773caa8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| src/ 的解析寫在 src_side.md | repo tools/ghidra_align/src_side.md | 修改 | 意思不變；檔名改成連結 |
| 比對型別時先展開 Ghidra 的 typedef | repo tools/ghidra_align/ghidra_align.py:161-163,244-272 | 保留 | |
| 全部遊戲函式檢查 Ghidra 這一邊的項目，有 src/ 定義的再比對 | repo tools/ghidra_align/ghidra_align.py:1949-1992；repo tools/ghidra_align/AlignFacts.java:131-134 | 保留 | |

## L9-32 24:c507d743d6ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| no-src | repo tools/ghidra_align/ghidra_align.py:1987-1992,1880-1891 | 保留 | |
| src-ambiguous：原型不同、標頭不只一份、呼叫慣例關鍵字不同 | repo tools/ghidra_align/ghidra_align.py:1993-1999,2010-2014 | 保留 | |
| src-unparsed：型別解不出、參數沒有名稱 | repo tools/ghidra_align/ghidra_align.py:2003-2005,2027-2029 | 保留 | |
| pragma-aux：不只宣告 modify | repo tools/ghidra_align/ghidra_align.py:1934-1946,2007-2008 | 保留 | |
| cc、varargs、custom-storage | repo tools/ghidra_align/ghidra_align.py:2009-2022；repo tools/ghidra_align/AlignFacts.java:137-139 | 保留 | |
| return-type、param-type、param-count、param-name | repo tools/ghidra_align/ghidra_align.py:2023-2033 | 保留 | |
| return-undefined、param-undefined，含沒有指向型別的指標 | repo tools/ghidra_align/ghidra_align.py:1957-1963；repo tools/ghidra_align/AlignFacts.java:408-416,437 | 保留 | |
| param-auto-name | repo tools/ghidra_align/ghidra_align.py:1898,1959-1961 | 保留 | |
| proto-type：比回傳型別、參數型別（含 enum 註解）、可變參數，不比參數名稱 | repo tools/ghidra_align/ghidra_align.py:2050-2051,2089-2104 | 保留 | |
| enum-width 的比對範圍 | repo tools/ghidra_align/ghidra_align.py:2054-2081,2105-2114 | 修改 | 原寫「在 src/ 別處」；程式只看函式的定義與原型、struct 與 union 欄位、全域，不看函式內的區域變數，補上範圍 |
| header-missing：共用的註解只算開頭寫的那個函式的標頭 | repo tools/ghidra_align/ghidra_align.py:2035-2037,2118-2134,691-695 | 修改 | 原寫共用的註解不是其中任何一個函式的標頭；程式只看註解是否以函式名稱開頭，所以開頭寫的那個函式有標頭 |
| hungarian-name | repo tools/ghidra_align/ghidra_align.py:1964-1968,2137-2157 | 保留 | |
| plate 接受的兩種文字、Callers 的格式、行尾空白與結尾空行不計、列出第一個不同的行 | repo tools/ghidra_align/ghidra_align.py:1910-1931,2038-2043；repo tools/ghidra_align/AlignFacts.java:147-153 | 保留 | |
| register-live-in、stack-live-in | repo tools/ghidra_align/ghidra_align.py:1969-1980；repo tools/ghidra_align/test_ghidra_align.py:436-443 | 保留 | |
| local-auto 與例子 | repo tools/ghidra_align/ghidra_align.py:1973-1982；repo tools/ghidra_align/AlignFacts.java:167-188；repo tools/ghidra_align/test_ghidra_align.py:424-434 | 保留 | |
| db-local-auto、decompile-error | repo tools/ghidra_align/ghidra_align.py:1964-1972；repo tools/ghidra_align/AlignFacts.java:144-166 | 保留 | |
| flow-override | repo tools/ghidra_align/ghidra_align.py:1983-1985；repo tools/ghidra_align/AlignFacts.java:154-158 | 保留 | |
| error-bookmark，函式外的名稱是 `-`，--only 只報清單內函式的 | repo tools/ghidra_align/ghidra_align.py:2261-2265；repo tools/ghidra_align/AlignFacts.java:196-202 | 保留 | |

## L34-36 2:6efdba9ae280

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 的簽章和定義比，原型由 proto-type 比；呼叫慣例連原型的關鍵字一起看 | repo tools/ghidra_align/ghidra_align.py:2000-2033,2089-2104 | 修改 | 原寫「只和 src/ 的定義比」；呼叫慣例會把原型上的關鍵字合併進來判斷，補上這個例外 |
| 三個反編譯項目只看名稱沒有提交到資料庫的變數 | repo tools/ghidra_align/ghidra_align.py:1973-1975；repo tools/ghidra_align/AlignFacts.java:181-183 | 修改 | 原本只有 local-auto 寫明；另外兩項的條件相同，補上 |
| 條件式跳躍上的 CALL_RETURN 沒有呼叫參考，不列入目標的 Callers | ghidra 0x22AEF fd2_apply_status_effect_with_anim；ghidra 0x1DF58 fd2_animate_floating_damage_queue；repo tools/ghidra_align/AlignFacts.java:149-153；run 查 Ghidra 的交叉參考：帶 CALL_RETURN 的 JNZ（0x22AEF）到 0x1DF58 的參考類型是 CONDITIONAL_JUMP，收集到的呼叫者清單沒有這個函式 | 保留 | |

## L40-62 22:2410b766765e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以名稱找任何 category 的同名型別 | repo tools/ghidra_align/ghidra_align.py:1503-1517,1560-1570；repo tools/ghidra_align/AlignFacts.java:234-244 | 修改 | 原寫「任何 category」；收集時排除 loader 建立的 /_le，補上 |
| /fd2 以外沒有對應的型別不單獨點名，在使用處報差異 | repo tools/ghidra_align/ghidra_align.py:1607-1611,244-262 | 保留 | |
| src-ambiguous 的四種情形 | repo tools/ghidra_align/ghidra_align.py:1530-1546,1625-1628,1670-1677 | 保留 | |
| src-unparsed | repo tools/ghidra_align/ghidra_align.py:1549-1559,1654-1655,1691-1692 | 保留 | |
| type-missing、type-duplicate、type-category、type-kind | repo tools/ghidra_align/ghidra_align.py:1560-1571,1612-1616 | 保留 | |
| struct-size、field-missing、field-extra、field-name、field-type | repo tools/ghidra_align/ghidra_align.py:1586-1605；repo tools/ghidra_align/AlignFacts.java:259-264 | 保留 | |
| enum-member-missing、enum-member-extra、enum-value | repo tools/ghidra_align/ghidra_align.py:1572-1583 | 保留 | |
| typedef-type；函式型別只比名稱與 category | repo tools/ghidra_align/ghidra_align.py:1607-1623,703-724 | 修改 | 原寫只有 function definition 如此；指向函式的 typedef 也跳過內容比對，補上 |
| ghidra-only-type | repo tools/ghidra_align/ghidra_align.py:1608-1623 | 保留 | |
| enum-undefined、enum-width（每個 enum 一筆） | repo tools/ghidra_align/ghidra_align.py:1630-1633,2084-2086,2203-2210 | 保留 | |
| stale-name 的範圍與不算的寫法 | repo tools/ghidra_align/ghidra_align.py:2160-2200 | 保留 | |
| define-int；依 ADR 0002；別名不算 | repo tools/ghidra_align/ghidra_align.py:1635-1643；repo docs/adr/0002-enum-names-fixed-width-storage.md | 保留 | |
| global-no-src、global-no-ghidra；別名不比 | repo tools/ghidra_align/ghidra_align.py；run `python tools/ghidra_align/test_ghidra_align.py MappedLabels InjectedTypes RealTypeFacts`，42 項 OK | 修改 | 補上：src/ 以 #define 寫成別名的名稱兩項都不比；有「對應」處置的標籤不報 global-no-src |
| global-duplicate、global-undefined、global-mid-data | repo tools/ghidra_align/ghidra_align.py:1682-1690；repo tools/ghidra_align/AlignFacts.java:283-303 | 保留 | |
| global-type；string 不等於 char[N] | repo tools/ghidra_align/ghidra_align.py:1691-1694；repo tools/ghidra_align/AlignFacts.java:436-451 | 保留 | |

## L64-64 1:d130c12499e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 處置為「對應」、位址與名稱都相同的標籤不報 global-no-src，其餘照樣列出；紀錄由 data_rollcall 點名 | repo tools/ghidra_align/ghidra_align.py；repo tools/data_rollcall/data_rollcall.py；repo rebuild_info/records/data/object2_00051ee5.md；run `python tools/ghidra_align/test_ghidra_align.py MappedLabels InjectedTypes RealTypeFacts`，42 項 OK；run `python tools/ghidra_align/ghidra_align.py --out <workspace 下的目錄>`，238 個標籤列為「recorded as written another way in src/」，零差異，exit 0 | 修改 | 新增；工具原本不讀這些紀錄，會把它們全部列成差異 |

## L68-81 13:a80cefb2cf83

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| scope 是 data；規則的正本 | repo tools/ghidra_align/ghidra_align.py:1735-1740,1765-1766；repo rebuild_info/src_conventions.md | 保留 | |
| 函式入口以外都檢查用詞，其他只檢查不在指令上的位址，fixup 註解不算 | repo tools/ghidra_align/ghidra_align.py:1768-1778；repo tools/ghidra_align/AlignFacts.java:327-345 | 保留 | |
| global-header | repo tools/ghidra_align/ghidra_align.py:1725-1740 | 保留 | |
| comment-missing、comment-differs、comment-title | repo tools/ghidra_align/ghidra_align.py:1779-1799 | 保留 | |
| comment-kind、comment-not-at-start、comment-no-label | repo tools/ghidra_align/ghidra_align.py:1771-1778 | 保留 | |
| comment-not-wanted 依標籤名判斷 | repo tools/ghidra_align/ghidra_align.py:1707-1708,1786-1789 | 修改 | 原本沒說怎麼認出字串與對齊空白；程式只看標籤名，src/ 有同名定義的除外，補上 |
| comment-process-word | repo tools/ghidra_align/ghidra_align.py:1698-1705,1715 | 修改 | 意思不變；補上字樣清單所在的檔案 |
| comment-hungarian | repo tools/ghidra_align/ghidra_align.py:1716-1717,1761,2139 | 保留 | |
| comment-stale-name 與樣式寫法 | repo tools/ghidra_align/ghidra_align.py:1706,1718-1721,1743-1761 | 保留 | |
