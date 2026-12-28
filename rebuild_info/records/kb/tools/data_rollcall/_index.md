# tools/data_rollcall/_index.md

判斷者：agent
commit：cd4e526ec

## L3-3 1:28e80fae0fc0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 點名資料標籤、沒有名稱的位址、沒有 fixup 支持的引用、資料定義缺陷，以及認領與全域型別 | repo tools/data_rollcall/data_rollcall.py:514-660 | 修改 | 原來漏了檢查 10、11 的認領與全域型別，並寫成「詞彙設計階段的完成條件」；階段說明刪掉 |
| 只檢查有沒有、格式與是否照做，不判斷也不改紀錄，Ghidra 只讀 | repo tools/data_rollcall/data_rollcall.py:13-16,335-414；repo tools/data_evidence/DataFacts.java:1-5,69-180 | 保留 | |
| 紀錄格式在 records/_index.md 的兩節 | repo rebuild_info/records/_index.md:149-281 | 保留 | 改成 Markdown 連結 |

## L5-9 5:738827866cdd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| data_rollcall.py 收集事實、檢查、寫報告與清單，也被 data_design 等工具引用 | repo tools/data_rollcall/data_rollcall.py:123-147,703-728；repo tools/data_design/unit.py:65,337；repo tools/data_design/plan.py:483；repo tools/rewrite_run/ghidra_sync.py:67 | 修改 | 收集的步驟是內部細節，刪掉；補上被其他工具引用 |
| 對象、缺陷與檢查寫在 checks.md | repo tools/data_rollcall/data_rollcall.py:18-54 | 修改 | 原來「點名的對象」「資料定義缺陷」「與逐筆歸類紀錄的重疊」「檢查」四節都在索引裡，搬到新的 checks.md |
| test_data_rollcall.py 是測試 | repo tools/data_rollcall/test_data_rollcall.py:1-22 | 保留 | |

## L13-18 5:c7fef4c4c7d3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 在 127.0.0.1:8089 | repo tools/data_evidence/data_evidence.py:63-71；repo tools/universe/universe.py | 保留 | |
| 需要 Watcom 的 H 資料夾 | repo tools/rollcall/rollcall.py:243-247,268-277；repo tools/data_rollcall/data_rollcall.py:649 | 修改 | 原來沒寫；檢查 10 每次都要讀 Watcom 的 header，找不到就停止 |
| 完整點名的指令 | run `python tools/data_rollcall/data_rollcall.py --complete --out workspace/kb47_data_rollcall/a`，exit 0，failures 0（只差輸出目錄） | 修改 | 原來第一個指令不加選項，`--complete` 另外列成設計的完成條件；設計已完成，改以完整點名為主要指令 |
| 指定紀錄與輸出目錄的指令 | run `python tools/data_rollcall/data_rollcall.py --records rebuild_info/records --out workspace/kb47_data_rollcall/b`，exit 0，failures 0 | 保留 | |

## L20-24 5:20c387c63584

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| --complete 對檢查 10、11 的作用，要讀得到基準 commit | repo tools/data_rollcall/data_rollcall.py:267-289,326-331,507-510；run 在紀錄複本把一筆認領改成退回、刪掉一個 uint32 全域的「對應」列，加 --complete 時分別在檢查 10、11 失敗 | 修改 | 改成選項表；補上要讀得到基準 commit |
| --records、--out 的預設值；--out 必須在 workspace/ 底下 | repo tools/data_rollcall/data_rollcall.py:75-77,714-723；run `python tools/data_rollcall/data_rollcall.py --out tools/data_rollcall/zz`，ValueError、exit 1，沒有建立資料夾 | 保留 | |

## L26-28 3:16c6b6ccafd4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先清空輸出目錄再重新收集 | repo tools/data_rollcall/data_rollcall.py:123-130 | 保留 | 收集到哪個子資料夾見輸出表 |
| 報告印出，失敗時 exit 1 | repo tools/data_rollcall/data_rollcall.py:724-728 | 保留 | |
| 約一分鐘，會排隊 | repo tools/data_evidence/data_evidence.py:70；run `python tools/data_rollcall/data_rollcall.py --complete --out workspace/kb47_data_rollcall/a`，55 秒（指定目錄的另一次 71 秒） | 修改 | 原寫約 30 秒，實測較久；補上排隊 |

## L32-44 11:751de3dc1b30

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編碼、換行與分隔 | repo tools/data_rollcall/data_rollcall.py:703-711；repo tools/data_evidence/data_evidence.py:406-417 | 保留 | |
| 沒有改變時重複執行的輸出逐 byte 相同 | run `diff -r workspace/kb47_data_rollcall/a workspace/kb47_data_rollcall/b`，沒有差異 | 修改 | 原來只列 Ghidra 與紀錄；src/ 也是輸入，補上 |
| report.txt 的內容 | repo tools/data_rollcall/data_rollcall.py:666-700 | 修改 | 意思不變，縮短 |
| failures.txt 沒有失敗時是空檔 | repo tools/data_rollcall/data_rollcall.py:706；run 讀實際輸出，0 byte | 修改 | 補上空檔的說明 |
| destinations.tsv 與 defects.tsv 的欄與內容 | repo tools/data_rollcall/data_rollcall.py:116-117,538-603,627-637；run 讀實際輸出的欄名，相同 | 保留 | |
| 三個子資料夾 | repo tools/data_rollcall/data_rollcall.py:123-130,141-147,529,708-711；run 列出實際輸出的檔案，相同 | 保留 | |
| 測試以這個表核對兩個清單的欄名 | repo tools/data_rollcall/test_data_rollcall.py:321-325 | 修改 | 新增；改表格會讓測試失敗，要讓改文件的人知道 |

## L48-52 4:b23ec5caf6ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令 | repo tools/data_rollcall/test_data_rollcall.py:1-22,981-982 | 保留 | |
| 需要真實遊戲檔、Ghidra 與快照相同 | repo tools/data_rollcall/test_data_rollcall.py:44-47,127,358-405 | 修改 | 補上遊戲檔 |
| rebuild_info/records/ 有未 commit 的改動就停止，含 kb/ | repo tools/data_rollcall/test_data_rollcall.py:113-118 | 修改 | 意思不變；特別點出 kb/，因為核對知識庫時最容易遇到 |
| 不改 Ghidra | repo tools/data_rollcall/test_data_rollcall.py:138-157 | 保留 | |
| 輸出目錄會被預設執行清掉 | repo tools/data_rollcall/test_data_rollcall.py:44；repo tools/data_rollcall/data_rollcall.py:76,123-130 | 修改 | 新增；測試目錄在預設輸出目錄之內 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試各項內容的條列（真實紀錄、交叉比對、注入錯誤、審核、認領、全域型別） | repo tools/data_rollcall/test_data_rollcall.py:269-978 | 刪除 | 原在「測試」；索引不寫測試驗證了什麼，內容在測試程式中 |
| 輸出不沿用暫存區資料的子資料夾細節與 `tools/rollcall/` 自己重新收集什麼 | repo tools/data_rollcall/data_rollcall.py:123-130 | 刪除 | 原在「檔案」與「執行」；內部步驟，輸出表已列出子資料夾 |
