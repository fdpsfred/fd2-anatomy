# tools/english_check/_index.md

判斷者：agent
commit：90e028f01

## L3-5 2:d1f4f5db2934

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出 src/ 與 Ghidra 中英文以外的文字，用來檢查英文規定 | repo tools/english_check/english_check.py:1-16；repo rebuild_info/src_conventions.md:10 | 修改 | 原來一句話把規定、判定與流程寫在一起；規定的內容只留連結 |
| 註解中整段等於中文名的放行，字串與字元常數只列出，其餘待處理 | repo tools/english_check/english_check.py:517-543 | 保留 | |
| 待處理的由判斷者改成英文，或提補充請求加進對照表 | repo rebuild_info/src_conventions.md:10 | 保留 | |
| 腳本不改 src/、Ghidra 或對照表 | repo tools/english_check/english_check.py:570-615；repo tools/english_check/TextFacts.java:69-337 | 保留 | |
| 拼音、音譯與沒有寫成中文原名的名詞抓不到，由靜態 review 負責；全部重判用 `list_text.py` | repo tools/english_check/english_check.py:82-83；repo rebuild_info/src_conventions.md:10；repo rebuild_info/records/language/non_english_text.md:3-7 | 保留 | |

## L7-15 9:9439b4e1ac2a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `rules.md` 的內容 | repo tools/english_check/english_check.py:47-627 | 修改 | 新增的一列：判定規則、範圍、收集的文字與報告欄位原來都寫在索引裡，搬到 `rules.md` |
| `english_check.py`：讀對照表、掃描 src/、收集 Ghidra 的文字、判定並寫報告 | repo tools/english_check/english_check.py:570-615 | 修改 | 結束碼移到「檢查」一節 |
| `TextFacts.java`：列出使用者可編輯的文字與指令位址範圍，只讀 | repo tools/english_check/TextFacts.java:75-148 | 保留 | |
| `list_text.py`：列出每一個名稱與註解，不判斷 | repo tools/english_check/list_text.py:28-93 | 修改 | 輸出的細節移到「全部名稱與註解的清單」一節，不重複 |
| `test_english_check.py` 測試主程式與 `TextFacts.java`，需要 Ghidra | repo tools/english_check/test_english_check.py:515-522 | 保留 | |
| `PlantTexts.java`：暫時寫入目前沒有的幾種文字，收集後回滾 | repo tools/english_check/PlantTexts.java:18-56；repo tools/english_check/test_english_check.py:568-587 | 保留 | |
| `test_list_text.py` 不需要 Ghidra | repo tools/english_check/test_list_text.py:29-66 | 保留 | |

## L19-28 9:9df0a3bb8b9f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE，MCP 在 127.0.0.1:8089 | repo tools/english_check/english_check.py:44-45,288-296 | 保留 | |
| Ghidra script 經 `tools/ghidra_slot/` 排隊 | repo tools/english_check/english_check.py:295 | 修改 | 原來沒寫；別人的腳本在跑時會等待 |
| 不加選項、`--list`、`--out`、`--scope data`、`--scope code` | run `english_check.py --list --out workspace/<目錄>`，以及再加 `--scope data`、`--scope code`，三次都是 exit 0、待處理 0 | 保留 | |
| 預設輸出到 `workspace/english_check/`，相對路徑以 repo 根目錄為準 | repo tools/english_check/english_check.py:40-41,299-306,620-621 | 保留 | |
| `--only A,B`，可與 `--scope` 併用 | run `english_check.py --only fd2_battle_reset_tile_transient_state,main` 與只給前者再加 `--scope code`，都是 exit 0，`--only nope` 則拋 ValueError | 保留 | |

## L30-32 3:a5f047ee8bd7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結束碼 0 與 1 的條件 | repo tools/english_check/english_check.py:597-615 | 修改 | 原來寫在檔案表中 |
| `segments.tsv` 是全部，`pending.tsv` 是範圍內待處理的 | repo tools/english_check/english_check.py:597-602 | 保留 | |
| 每次先清空輸出目錄再重新收集，目錄必須在 `workspace/` 底下 | repo tools/english_check/english_check.py:299-324；run `english_check.py --out src/x`，拋 ValueError | 保留 | |
| 測試執行時不要同時以預設目錄執行檢查 | repo tools/english_check/english_check.py:41,304；repo tools/english_check/test_english_check.py:24 | 修改 | 新增的注意事項：測試的輸出目錄在預設輸出目錄之內，檢查一開始就會把它清掉 |

## L36-46 8:8dfcfa507bde

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令、預設目錄與 `--out` | repo tools/english_check/list_text.py:20,82-93；run `list_text.py --out workspace/<目錄>`，exit 0，寫出 `names.tsv`、`comments.tsv` | 保留 | |
| 需要 Ghidra，先清空輸出目錄 | repo tools/english_check/list_text.py:85-87 | 修改 | 原來沒寫 |
| 兩欄、tab 分隔、沒有欄名列，相同的文字只列第一個位置 | repo tools/english_check/list_text.py:28-32,76-90 | 保留 | |
| `names.tsv` 的內容 | repo tools/english_check/list_text.py:35-39,60-64,66-72 | 修改 | 原寫「Ghidra 的每個名稱」；實際是註解以外的每一筆文字，也包括 program option 的值。補上檔名不含副檔名、只讀 `.c` 與 `.h` 的內容 |
| `comments.tsv` 的內容 | repo tools/english_check/list_text.py:21-22,48-65,69-79 | 修改 | 補上 plate 先去掉 `Callers:` 清單再比 |
| 不列 LE loader 產生的標籤、註解與 `/_le` 底下的型別 | repo tools/english_check/list_text.py:23,66-68；run 讀出 `texts.tsv`，`/_le` 底下有型別 8015 筆、欄位 47732 筆 | 修改 | 原來只寫標籤與註解，程式也略過 `/_le` 底下的型別與欄位 |

## L50-55 5:d9961cad9c12

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `test_english_check.py` 需要 Ghidra，而且快照要是目前內容的匯出 | repo tools/english_check/test_english_check.py:515-550,593-686 | 修改 | 補上快照的條件：測試把收集的文字與 `ghidra_snapshot/` 逐項比較，Ghidra 改了而沒有重新匯出就會失敗 |
| 輸出目錄與清空的方式，兩支測試不要同時執行 | repo tools/english_check/test_english_check.py:24,859-861；repo tools/english_check/test_list_text.py:16-26 | 修改 | 原寫每次先清空；整個目錄只由 `test_english_check.py` 清空，另一支只清自己的子目錄，同時跑會被清掉 |
| 兩支測試的指令 | run `python tools/english_check/test_english_check.py`，36 項全部通過、exit 0，約 105 秒，再執行 `python tools/english_check/test_list_text.py`，3 項全部通過、exit 0 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 英文規定由兩個階段分工，以及兩個階段各自的完成條件 | run `english_check.py --out workspace/<目錄>`，不加選項已是 exit 0 | 刪除 | 工作流程的階段敘述，已過時；兩個範圍的定義留在 `rules.md` |
| 只讀自己剛寫入的資料 | repo tools/english_check/test_english_check.py:46-70,225-247 | 刪除 | 不正確：測試也讀 `ghidra_snapshot/`、`src/` 與對照表 |
| `PlantTexts.java` 對 FD2.LE 的寫入全部回滾（測試一節） | repo tools/english_check/PlantTexts.java:53-55 | 刪除 | 與檔案表重複，留在檔案表 |
