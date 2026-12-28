# tools/ghidra_align/_index.md

判斷者：agent
commit：10bb091b7

## L3-3 1:057b26bcae4e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式層級比對的項目，遊戲函式的定義 | repo tools/ghidra_align/ghidra_align.py:1949-2044,2261-2265；repo tools/ghidra_align/AlignFacts.java:131-134 | 修改 | 原本沒提反編譯結果與程式中的 Error bookmark；程式兩者都檢查，補上 |
| 型別層級比對 struct、union、enum、整數常數、全域與資料位址的註解 | repo tools/ghidra_align/ghidra_align.py:1524-1800,2266-2276 | 保留 | |
| 名稱、型別與標頭以 src/ 為準，寫法規則見 src_conventions.md 與 ADR 0002 | repo rebuild_info/src_conventions.md；repo docs/adr/0002-enum-names-fixed-width-storage.md | 保留 | |
| 只比對與點名，不改 Ghidra 或 src/ | repo tools/ghidra_align/ghidra_align.py:53-85,2231-2321；repo tools/ghidra_align/AlignFacts.java:1-9 | 保留 | |

## L7-11 5:6fa63623d771

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種工作各讀哪一份 | repo tools/ghidra_align/kinds.md；repo tools/ghidra_align/src_side.md；repo rebuild_info/records/ghidra/_index.md | 修改 | 內容不變；檔名改成連結 |

## L15-22 8:624884c83c6c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不加旗標與 --list、--out：比對全部，--list 另外印出每一筆，--out 限 workspace/ 底下 | repo tools/ghidra_align/ghidra_align.py:64-72,2280-2321,2362-2379；run `python tools/ghidra_align/ghidra_align.py --list --out <workspace 下的目錄>`，632 個遊戲函式零差異，238 筆差異全是 global-no-src 並逐筆印出，exit 1，約 23 秒 | 修改 | 註解原寫「全部遊戲函式、型別與全域」；資料的註解也比對，補上 |
| --only 只比對列出的函式 | repo tools/ghidra_align/ghidra_align.py:2280-2286,2374；run `python tools/ghidra_align/ghidra_align.py --only main,fd2_tick_status_effects_and_show_messages --out <workspace 下的目錄>`，比對 2 個函式，零差異，exit 0 | 保留 | |
| --data 只比對全域標頭與資料位址的註解，幾秒完成 | repo tools/ghidra_align/ghidra_align.py:2342-2359；run `python tools/ghidra_align/ghidra_align.py --data --out <workspace 下的目錄>`，零差異，exit 0，約 4 秒 | 保留 | |
| --src-only 不需要 Ghidra，可加 --only | repo tools/ghidra_align/ghidra_align.py:2324-2339；run `python tools/ghidra_align/ghidra_align.py --src-only`，零差異，exit 0；run `python tools/ghidra_align/ghidra_align.py --src-only --only main,fd2_nope`，零差異，exit 0 | 保留 | |

## L24-29 6:42bce0267424

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 除了 --src-only 都需要 Ghidra，先清空輸出目錄再收集 | repo tools/ghidra_align/ghidra_align.py:37,53-85,2324-2339 | 保留 | |
| 有差異或紀錄錯誤時結束碼 1 | repo tools/ghidra_align/ghidra_align.py:2321,2339,2359 | 保留 | |
| 完整執行目前必定有 global-no-src，不是待修的差異 | repo tools/ghidra_align/ghidra_align.py:1663-1667；repo tools/data_rollcall/data_rollcall.py:100；run 完整執行的 238 個 global-no-src 標籤逐一對照 rebuild_info/records/data/ 的標籤表，每一個都有處置「對應」的列 | 修改 | 新增；原文只說有差異就是 1，讀者會以為完整執行應該要是 0 |
| --only 不比對型別、常數、全域與資料的註解，不檢查清單外函式的紀錄是否過期 | repo tools/ghidra_align/ghidra_align.py:1868-1890,2266-2276 | 修改 | 原本漏了資料的註解 |
| --only 有不是遊戲函式的名稱時以錯誤結束、不寫報告 | repo tools/ghidra_align/ghidra_align.py:2285-2287；run `python tools/ghidra_align/ghidra_align.py --only fd2_nope --out <workspace 下的目錄>`，RuntimeError: not game functions in Ghidra | 修改 | 新增的使用限制 |
| --data 不能與 --only、--src-only 合用 | repo tools/ghidra_align/ghidra_align.py:2372-2373；run `python tools/ghidra_align/ghidra_align.py --data --only main`，印出 --data takes neither --only nor --src-only | 修改 | 新增的使用限制 |
| --src-only 檢查的項目，不寫檔 | repo tools/ghidra_align/ghidra_align.py:2089-2157,2324-2339 | 保留 | |
| --src-only 略過 src/ 沒有定義的名稱 | repo tools/ghidra_align/ghidra_align.py:2097,2125,2147,2329；run `python tools/ghidra_align/ghidra_align.py --src-only --only main,fd2_nope`，不報錯，exit 0 | 修改 | 新增；拼錯名稱時會得到零差異 |
| 送件時以它檢查單位改寫的函式 | repo tools/rewrite_run/merge_queue.py:368-383,440 | 修改 | 原寫「第 3 階段的送件」；階段編號是流水帳，改成寫明由哪支程式執行 |
| src/ 程式碼的 hungarian-name 只有 --src-only 檢查，完整執行只檢查 Ghidra 的區域變數 | repo tools/ghidra_align/ghidra_align.py:1964-1968,2137-2157,2251-2277,2331 | 保留 | |

## L33-33 1:8eec5c782a89

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個預設輸出目錄與 report.tsv 的欄位 | repo tools/ghidra_align/ghidra_align.py:33,2231-2236,2375 | 保留 | |
| scope 的四種值 | repo tools/ghidra_align/ghidra_align.py:1528,1651,1740,1766,1907,2198-2199 | 修改 | 補上 type 也包含 header 註解中的舊名，data 也包含 src/ 全域的標頭 |
| where 的內容 | repo tools/ghidra_align/ghidra_align.py:1904,1953-1954,1605,1663-1666,1769,2264 | 修改 | 原寫只有函式入口與標籤位址；資料的註解寫註解的位址，error-bookmark 寫 bookmark 的位址，補上 |
| 其餘檔案的欄位與型別描述見 AlignFacts.java 開頭 | repo tools/ghidra_align/AlignFacts.java:13-81 | 保留 | |

## L37-41 4:ffa9568bb6a7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄的位置與格式，錯誤以 RECORD-ERROR 印出 | repo rebuild_info/records/ghidra/_index.md；repo tools/ghidra_align/ghidra_align.py:35,2318-2319 | 修改 | 內容不變；檔名改成連結 |
| 格式與依據的錯誤種類 | repo tools/ghidra_align/ghidra_align.py:1810-1852,1866-1868,1883-1885 | 保留 | |
| flow_overrides.tsv 過期的條件 | repo tools/ghidra_align/ghidra_align.py:1869-1879 | 保留 | |
| no_src.tsv 過期的條件 | repo tools/ghidra_align/ghidra_align.py:1887-1891 | 保留 | |

## L45-51 7:f4fd4cd4ec4d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| ghidra_align.py 的內容，哪些工具使用它的解析 | repo tools/rewrite_run/ghidra_sync.py:62-63；repo tools/data_design/plan.py:82-83；repo tools/data_design/ghidra_apply.py:65-66；repo tools/english_check/english_check.py:32-33；repo tools/data_comments/data_comments.py:28-30 | 修改 | 原本漏了 tools/data_comments/ |
| AlignFacts.java 只讀不改 | repo tools/ghidra_align/AlignFacts.java:1-2 | 保留 | |
| 其餘檔案 | repo tools/ghidra_align/kinds.md；repo tools/ghidra_align/src_side.md；repo tools/ghidra_align/test_ghidra_align.py | 修改 | 清單原本缺 kinds.md 與 src_side.md |

## L55-59 4:87b06254980f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| SrcParsing 與 TypeParsing 不需要 Ghidra，其他類別需要 | repo tools/ghidra_align/test_ghidra_align.py:98-104,246-255,683-932,976-988,1123-1125,1467-1600,1619-1628 | 保留 | |
| 輸出位置與 test_<雜湊>/ | repo tools/ghidra_align/test_ghidra_align.py:28-30,98-102 | 修改 | 原寫「每次先清空」；清空整個資料夾的只有 RealFacts，其他類別各清自己的子資料夾，改寫成重跑時清掉舊的 |
| 測試中不要執行沒有 --out 的完整比對或 --only | repo tools/ghidra_align/ghidra_align.py:33,64-73,2364；repo tools/ghidra_align/test_ghidra_align.py:30 | 修改 | 新增；測試的輸出在 workspace/ghidra_align/ 底下，預設的執行會清空整個資料夾 |
