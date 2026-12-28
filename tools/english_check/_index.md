# english_check — 英文檢查

列出 src/ 與 Ghidra 中每一段英文以外的文字，檢查英文規定（[`rebuild_info/src_conventions.md`](../../rebuild_info/src_conventions.md)「真相來源與語言」）是否成立。註解中整段等於 [`assets/proper_nouns.md`](../../assets/proper_nouns.md) 某個中文名的文字放行，src/ 的字串與字元常數只列出，其餘列為待處理，由判斷者改成英文，或是對照表漏收的遊戲名詞時，提補充請求加進對照表。腳本只列出與比對，不改 src/、Ghidra 或對照表。

腳本抓不到兩種情形：用英文字母寫的非英文（拼音、音譯），以及註解中沒有寫成中文原名的遊戲名詞。它們由靜態 review 負責；要全部重判時以 `list_text.py` 列出清單，判斷準則與結論見 [`rebuild_info/records/language/non_english_text.md`](../../rebuild_info/records/language/non_english_text.md)。

| 檔案 | 內容 |
| --- | --- |
| [`rules.md`](rules.md) | 判定規則、`--scope` 與 `--only` 的範圍、src/ 與 Ghidra 各收集哪些文字、報告的欄位 |
| `english_check.py` | 檢查的主程式：讀對照表、掃描 src/、收集 Ghidra 的文字、判定並寫出報告 |
| `TextFacts.java` | Ghidra script：列出 FD2.LE 中每一筆使用者可編輯的文字與指令涵蓋的位址範圍；只讀不改 |
| `list_text.py` | 列出 src/ 與 Ghidra 的每一個名稱與每一則註解，供判斷者逐筆判斷；本身不判斷 |
| `test_english_check.py` | `english_check.py` 與 `TextFacts.java` 的測試，需要 Ghidra |
| `PlantTexts.java` | 上述測試使用的 Ghidra script：暫時寫入 FD2.LE 目前沒有的幾種文字，收集後全部回滾 |
| `test_list_text.py` | `list_text.py` 的測試，不需要 Ghidra |

## 檢查

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。Ghidra script 經 [`tools/ghidra_slot/`](../ghidra_slot/_index.md) 排隊執行。

```
python tools/english_check/english_check.py              # 輸出到 workspace/english_check/
python tools/english_check/english_check.py --list       # 另外印出每一段待處理
python tools/english_check/english_check.py --out DIR    # 輸出到 workspace/ 底下的其他目錄（相對路徑以 repo 根目錄為準）
python tools/english_check/english_check.py --scope data # 只檢查 header 與資料
python tools/english_check/english_check.py --scope code # 只檢查函式
python tools/english_check/english_check.py --only A,B   # 只檢查這些遊戲函式，可與 --scope 併用
```

- 結束碼：檢查的範圍內沒有待處理的段落，而且 src/ 的每個檔案都讀得了，才是 0；否則是 1。
- 結果：`segments.tsv` 是全部段落，`pending.tsv` 是檢查範圍內待處理的段落；欄位見 [`rules.md`](rules.md)「報告」。
- 每次執行都先清空輸出目錄再重新收集。輸出目錄必須在 `workspace/` 底下。預設的輸出目錄包含測試的輸出目錄，所以測試執行時不要同時以預設目錄執行檢查。

## 全部名稱與註解的清單

```
python tools/english_check/list_text.py            # 輸出到 workspace/english_check_list/
python tools/english_check/list_text.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

同樣需要 Ghidra，也先清空輸出目錄。兩個檔案都是「文字、第一個位置」兩欄（tab 分隔，沒有欄名列），相同的文字只列一次：

- `names.tsv`：src/ 的檔名（不含副檔名）與資料夾名、`.c` 與 `.h` 的程式碼與字串（包括寫在字串裡的內嵌組語）中的每個識別字，以及 Ghidra 中註解以外的每一筆文字。
- `comments.tsv`：每則註解併成一行；連續的 `//` 行是一則。Ghidra 的 plate 去掉 `Callers:` 清單後再比，與 src/ 相同的 Ghidra 註解不重複列。

LE loader 產生的 fixup 標籤、註解與型別（`/_le` 底下）不列。

## 測試

```
python tools/english_check/test_english_check.py
python tools/english_check/test_list_text.py
```

前者需要 Ghidra 開著 FD2.LE，而且 `ghidra_snapshot/` 是目前 Ghidra 內容的匯出。兩者的輸出都寫到 `workspace/english_check/test/`；前者開始時清空整個目錄，所以不要同時執行。
