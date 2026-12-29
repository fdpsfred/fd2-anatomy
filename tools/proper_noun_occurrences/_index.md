# proper_noun_occurrences — 專有名詞錯誤寫法的出現位置

列出專有名詞的每種錯誤寫法在 src/、Ghidra 與知識庫的每一處。錯誤寫法的清單要由使用的人另外提供：對照表 [`assets/proper_nouns.md`](../../assets/proper_nouns.md) 只有正確的名稱與識別字，把要找的寫法加上「src／知識庫既有寫法」欄，存成另一個檔再以 `--names` 指定，格式見 [`rules.md`](rules.md)「寫法從哪裡來」。輸出只當證據：同一個字串可能是別的名詞的正確寫法，或根本不是名詞，所以由判斷者逐處決定改或不改，不整批取代。腳本不改 src/、Ghidra 或知識庫。

| 檔案 | 內容 |
| --- | --- |
| [`rules.md`](rules.md) | 清單的格式、比對規則、搜尋範圍、輸出檔的欄位 |
| `proper_noun_occurrences.py` | 主程式：讀清單、掃描 src/ 與知識庫、經 `tools/english_check/` 收集 Ghidra 的文字並比對，寫出報告 |
| `test_proper_noun_occurrences.py` | 測試，需要 Ghidra |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。Ghidra script 經 [`tools/ghidra_slot/`](../ghidra_slot/_index.md) 排隊執行。

```
python tools/proper_noun_occurrences/proper_noun_occurrences.py --names FILE            # 輸出到 workspace/proper_noun_occurrences/
python tools/proper_noun_occurrences/proper_noun_occurrences.py --names FILE --out DIR  # 輸出到 workspace/ 底下的其他目錄（相對路徑以 repo 根目錄為準）
```

- 結果：`occurrences.tsv` 每一處一列，`forms.tsv` 每種寫法一列，欄位見 [`rules.md`](rules.md)「輸出」。
- 印出的摘要是寫法數與列出它們的清單列數、哪裡都沒出現的寫法數，以及 src/、Ghidra、知識庫各自的出現處數、出現過的寫法數與各 `match` 類別的處數。
- 結束碼：src/ 或知識庫有檔案不是 UTF-8 時印出 `error:` 並以 1 結束，其他檔案的結果照樣寫出；清單的格式不對，或 Ghidra 的文字沒有收集完整時拋例外；其餘是 0，找到幾處不影響結束碼。
- 每次執行都先清空輸出目錄再重新收集。輸出目錄必須在 `workspace/` 底下。預設的輸出目錄包含測試的輸出目錄，所以測試執行時不要同時以預設目錄執行。

## 測試

```
python tools/proper_noun_occurrences/test_proper_noun_occurrences.py
```

需要 Ghidra 開著 FD2.LE，而且 `ghidra_snapshot/` 是目前 Ghidra 內容的匯出。輸出寫到 `workspace/proper_noun_occurrences/test/`，每次先清空。
