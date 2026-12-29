# tools/program_analysis/

分析原版執行檔 `FD2.LE` 的工具：產生全部函式的呼叫圖與 pool 分類、辨識 Watcom 執行期程式庫（CRT）的函式，以及解析 LE 的 fixup 表。

| 檔案或資料夾 | 用途 |
| --- | --- |
| `build_call_graph.py` | 產生呼叫圖，並依名稱把每個函式歸入一個 pool |
| `test_build_call_graph.py` | `build_call_graph.py` 的測試，需要 Ghidra 開著 `FD2.LE` |
| [`crt_fid_match/`](crt_fid_match/_index.md) | 用 Ghidra 的 Function ID 辨識 CRT 函式，並產生程式庫函式的來源表 |
| [`crt_callee_match/`](crt_callee_match/_index.md) | 把函式與 Watcom 程式庫的目的檔逐 byte 比對，辨識 Function ID 沒有找到的 CRT 函式 |
| [`data_audit/`](data_audit/_index.md) | 解析 LE 執行檔的檔頭、物件表與 fixup 表，也供其他工具 import |
| [`function_audit/`](function_audit/_index.md) | 列出仍提到某個舊名稱的地方 |
| [`jump_table_audit/`](jump_table_audit/_index.md) | 比對程式庫函式的大小與目的檔 |
| [`realfile_groundtruth/`](realfile_groundtruth/_index.md) | 從真實遊戲檔印出部分資源與存檔的值 |

## 產生呼叫圖

```
python tools/program_analysis/build_call_graph.py [--out 資料夾]
```

- 需要 Ghidra 開著 `FD2.LE`（127.0.0.1:8089）。只讀取，不修改。
- 輸出是 `call_graph.json`、`call_graph.dot` 與 `call_graph.md`，預設寫到 `workspace/call_graph/`。欄位的意思與限制寫在 `call_graph.md`。
- pool 的定義與命名規則見 [`pool_classification.md`](../../rebuild_info/equivalence/pool_classification.md)。有函式的名稱不屬於任何 pool 時，程式會中止，不產生輸出。
