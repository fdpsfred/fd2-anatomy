# tools/proper_noun_occurrences/_index.md

判斷者：agent
commit：97fe92807

## L3-3 1:bab19ee66686

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出錯誤寫法的每一處；清單由使用的人以 `--names` 提供 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py；repo assets/proper_nouns.md | 修改 | 對照表已刪除「既有寫法」欄，工具沒有內建的清單 |
| 輸出只當證據，由判斷者逐處決定，不整批取代 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py | 保留 | |
| 腳本不改 src/、Ghidra 或知識庫 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py；repo tools/english_check/TextFacts.java:69-337 | 保留 | |

## L5-9 5:5483408c34d0

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `rules.md` 的內容 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py | 修改 | 新增的一列：格子格式、比對規則、搜尋範圍與輸出欄位原來都寫在索引裡，搬到 `rules.md` |
| 主程式讀清單、掃描、經 `tools/english_check/` 收集 Ghidra 文字並比對、寫出報告 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py | 修改 | 清單由參數指定 |
| 測試需要 Ghidra | repo tools/proper_noun_occurrences/test_proper_noun_occurrences.py | 保留 | |

## L13-18 5:b0addf860619

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE，MCP 在 127.0.0.1:8089，經 `tools/ghidra_slot/` 排隊 | repo tools/english_check/english_check.py:43-44,287-295,308-323；repo tools/proper_noun_occurrences/proper_noun_occurrences.py:423-425 | 修改 | 補上排隊：別人的腳本在跑時會等待 |
| 預設輸出到 `workspace/proper_noun_occurrences/`；`--out` 的相對路徑以 repo 根目錄為準 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py；repo tools/english_check/english_check.py:298-305；run `proper_noun_occurrences.py --out workspace/<目錄>`，exit 0，寫到 repo 根目錄下的該目錄；run `python tools/proper_noun_occurrences/proper_noun_occurrences.py`，exit 0，寫到預設目錄 | 保留 | |

## L20-23 4:9809f8ded2f3

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個結果檔各一列代表什麼 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:427-433 | 保留 | |
| 印出的摘要 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:434-444；run `proper_noun_occurrences.py --out workspace/<目錄>`，印出寫法數、對照表列數、沒有出現的寫法數與三邊的處數 | 修改 | 補上漏寫的對照表列數 |
| 檔案不是 UTF-8 時印出 `error:` 並以 1 結束，其他檔案照樣寫出 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:301-307,319-322,358-362,442-445 | 修改 | 原來只寫「有讀不了的檔案就以 exit 1 結束」；程式只處理編碼不是 UTF-8 的情形 |
| 清單格式不對或 Ghidra 文字沒有收集完整時拋例外；找到幾處不影響結束碼 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py；repo tools/english_check/english_check.py；run `python tools/proper_noun_occurrences/test_proper_noun_occurrences.py`，20 項通過 | 保留 | |
| 每次先清空輸出目錄再重新收集，目錄必須在 `workspace/` 底下 | repo tools/english_check/english_check.py:298-311；repo tools/proper_noun_occurrences/proper_noun_occurrences.py:415,423-425；run `proper_noun_occurrences.py --out ../outside_x`，拋 ValueError | 保留 | |
| 測試執行時不要同時以預設目錄執行 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:30,415；repo tools/proper_noun_occurrences/test_proper_noun_occurrences.py:26 | 修改 | 新增的注意事項：測試的輸出目錄在預設輸出目錄之內，主程式一開始就會把它清掉 |

## L27-31 4:1ebd354fd26a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra，而且快照要是目前內容的匯出 | repo tools/proper_noun_occurrences/test_proper_noun_occurrences.py；repo tools/english_check/test_english_check.py:46-60；run `python tools/proper_noun_occurrences/test_proper_noun_occurrences.py`，22 項通過 | 修改 | 補上快照的條件：測試把註解與函式名稱的出現處和 `ghidra_snapshot/` 比較 |
| 輸出目錄每次先清空 | repo tools/proper_noun_occurrences/test_proper_noun_occurrences.py:23,502-504 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 解析、比對、掃描、報告、實跑五類測試各驗證了什麼 | repo tools/proper_noun_occurrences/test_proper_noun_occurrences.py:62-489 | 刪除 | 索引不寫測試內容，看測試程式即可 |
| 測試只讀自己剛寫入的資料 | repo tools/proper_noun_occurrences/test_proper_noun_occurrences.py:99,422-430,442-452,472-483 | 刪除 | 不正確：測試也讀 `src/`、知識庫、對照表與 `ghidra_snapshot/` |
