# Ghidra 連續執行時的記憶體成長

Type: task
Status: open
Blocked by: (none)

## Question

[現行關卡每一項的實際耗時](01-current-gate-cost.md) 量到：Ghidra script 連續執行時 javaw 的記憶體會長大，曾在約 3 GB 被系統以記憶體不足中止。[差分的執行粒度與重建版快照的重拍時機](06-per-function-vs-batch.md) 決定不以定時重開 Ghidra 處理，要查清楚原因：

- 這台電腦 16 GB 記憶體、pagefile 1 GB；Ghidra 沒有設 `GHIDRA_MAXMEM`，Java 預設最大 heap 約為實體記憶體的四分之一（約 4 GB）。成長是「heap 還沒到上限、Java 不急著回收」，還是 Ghidra 中確實有東西累積不釋放？
- 查法：以 `GHIDRA_MAXMEM`（只改設定）給較小的上限，連續多次執行第 3 階段每個函式都會跑的 Ghidra 檢查（`rollcall.py`、`ghidra_align.py --only`、`english_check.py`、`proper_noun_occurrences.py`）與匯出快照，記錄每次 GC 後的 heap 用量。持平就定下上限值並寫進 Ghidra 的啟動做法；持續上升就找出是哪個 script 或 MCP 呼叫造成累積並從根本修正。
- 同時要考慮第 3 階段同時有 4 個 DOSBox-X 與建置在跑時，系統剩下的記憶體夠不夠容納 Ghidra 的上限。
