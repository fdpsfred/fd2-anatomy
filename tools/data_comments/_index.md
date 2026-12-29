# data_comments — 資料註解的改寫

把 src/ 全域的標頭與 Ghidra 資料位址的註解逐則改寫成 [`rebuild_info/src_conventions.md`](../../rebuild_info/src_conventions.md)「資料的註解」的樣子：每個單位由一個 agent 撰寫、另一個 agent 審核。只要比對、不改寫時，用 [`tools/ghidra_align/ghidra_align.py --data`](../ghidra_align/_index.md)。

| 檔案 | 內容 |
| --- | --- |
| `data_comments.py` | 分單位、產生證據檔、檢查判斷者寫的內容、完成一個單位、套用到 Ghidra |
| `data_comments.wf.js` | 派工的 Workflow（撰寫、審核） |
| `DataRefs.java` | 收集每筆資料的引用，只讀 |
| `DataCommentApply.java` | 依操作清單寫註解，全有或全無，不存檔 |
| `test_data_comments.py` | 測試，不改動 Ghidra |

## 步驟

需要 Ghidra 開著 FD2.LE。指令都是 `python tools/data_comments/data_comments.py <指令>`。

1. `plan`：分單位、寫證據檔，並印出每個單位要判斷的筆數。`s` 單位是 src/ 的全域，一個檔案只屬於一個單位；`g` 單位是 src/ 沒有同名定義的資料、其他不在指令上的註解，以及指令位址上（函式入口除外）用詞不合規則的註解。
2. 以 Workflow 執行 `data_comments.wf.js`，`args` 是 `{units: [{id, kind, items}], lines: [署名行]}`：`kind` 是 `src`（`s` 單位）或 `ghidra`（`g` 單位），`items` 是 `plan` 印出的筆數，`lines` 是加在 commit 訊息末尾的行。撰寫者與審核者用 `check <單位>` 檢查；審核者以 `done <單位>` 完成一個單位，這個指令會把該單位改到的 src/ 檔案 commit。
3. `status` 列出剩下的單位。全部完成後，先以 `apply --trial` 試跑，再以 `apply` 寫進 Ghidra。`apply` 只寫已完成的單位，不會因為還有單位沒完成而停下；寫入的位址上，PLATE 以外的註解除了 loader 的 fixup 註解都會刪除。
4. Ghidra 存檔、[重新匯出快照](../ghidra_snapshot/_index.md)，並通過 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)「只改註解、排版」的關卡。

單位、證據檔與判斷者的答案在 `workspace/data_comments/`。其中已有 `units.json` 時 `plan` 不執行；要開始新的一批，先確認上一批已經套用，再刪掉整個資料夾，否則舊的答案與完成標記會被當成新單位的。`plan` 另外把 Ghidra 的標籤與註解收集到 `workspace/ghidra_align_data/`，`check`、`done`、`apply` 會讀它，一批做完之前不要刪。
