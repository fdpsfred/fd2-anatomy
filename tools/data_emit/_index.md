# tools/data_emit/ -- 把全域資料從 FD2.LE 寫進 src/ 時的紀錄（已完成階段）

寫入的階段已經結束。現在要查同樣的事，用下列工具：

| 要做的事 | 用 |
|---|---|
| 確認資料的內容仍與原版相同 | [`tools/code_compare/`](../code_compare/_index.md) 的 `vs-original`：比對建置出的 `FD2.EXE`，所以任何型別、enum 常數與指標表都能比 |
| 列出名稱或型別與 Ghidra 不同的全域 | [`tools/ghidra_align/`](../ghidra_align/_index.md) |

## 檔案

| 檔案 | 用途 |
|---|---|
| `data/data_routing.json` | 歷史紀錄，不隨 `src/` 更新：當時每筆資料的位址、長度、分類與預定放進的 `.c` 檔。許多名稱是舊名，要對到現在的資料時用位址，現況看 `src/` 與 Ghidra |
| `rename_global.py` | 把一個識別字在 `src/`、`tests/` 與知識庫文件中整字改名；不加 `--apply` 只列出各檔的次數，不改 Ghidra。用法 `python tools/data_emit/rename_global.py <舊名> <新名> [--apply]` |
