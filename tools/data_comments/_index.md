# data_comments — 資料註解的改寫

把 src/ 全域的標頭與 Ghidra 資料位址的註解逐則改寫成 [`rebuild_info/src_conventions.md`](../../rebuild_info/src_conventions.md)「資料的註解」的樣子：每個單位一個撰寫者、一個審核者，全部審核完才寫進 Ghidra。平時只要比對，用 `tools/ghidra_align/ghidra_align.py --data`。

| 檔案 | 內容 |
| --- | --- |
| `data_comments.py` | 分單位、產生證據檔、檢查判斷者寫的內容、完成一個單位、套用到 Ghidra |
| `data_comments.wf.js` | 派工的 Workflow（撰寫、審核） |
| `DataRefs.java` | 收集每筆資料的引用，只讀 |
| `DataCommentApply.java` | 依操作清單寫註解，全有或全無，不存檔 |
| `test_data_comments.py` | 測試，不改動 Ghidra |

## 步驟

1. `plan`：分單位並寫證據檔。`s` 單位是 src/ 的全域，一個檔案只屬於一個單位；`g` 單位是 src/ 沒有同名定義的資料，以及指令位址上含流程字樣的註解。單位在一輪工作中固定，`units.json` 已存在時拒絕執行。
2. 以 Workflow 執行 `data_comments.wf.js`，`args` 是 `{units: [{id, kind, items}], lines: [署名行]}`。審核者最後執行 `done`：檢查通過才 commit 這個單位的 src/ 檔案（只能改註解）。
3. `status` 看剩下的單位；`apply --trial` 試跑，`apply` 把已完成的單位寫進 Ghidra。
4. Ghidra 存檔、重新匯出快照，並過 `rebuild_info/verification.md`「只改註解」的關卡。

中間檔與判斷者的答案在 `workspace/data_comments/`。指令的說明見 `python tools/data_comments/data_comments.py --help`。
