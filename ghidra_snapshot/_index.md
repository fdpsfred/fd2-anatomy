# ghidra_snapshot — Ghidra 分析狀態的文字快照

本資料夾除了本檔，全部是匯出工具 [`tools/ghidra_snapshot/`](../tools/ghidra_snapshot/_index.md) 的輸出，不要手動編輯。改過 Ghidra 之後要重新匯出。

| 檔案 | 內容 |
| --- | --- |
| `program.txt` | 程式識別、memory block 與各檔的筆數 |
| `functions.txt` | 函式與簽章 |
| `comments.txt` | 註解 |
| `data_types.txt` | 型別定義 |
| `labels.txt` | 標籤 |
| `data.txt` | defined data |
| `bookmarks.txt` | bookmark |

欄位格式、不列出的內容、匯出方式與匯出時機見匯出工具的 [`_index.md`](../tools/ghidra_snapshot/_index.md)；採用文字快照的理由見 [ADR 0004](../docs/adr/0004-ghidra-state-as-versioned-text.md)。
