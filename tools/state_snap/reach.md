# 涵蓋量測

`python tools/state_snap/reach.py [--chapters 1-30]` 在原版的戰場快照上實跑，列出每個時序敏感與計算類函式（依 `rebuild_info/records/functions/`）有沒有被進入，沒有進入的要補拍快照或直接呼叫。需要開著 FD2.LE 的 Ghidra；原版快照由它自己取得。只產生證據，不判定通過與否。

- 驅動是兩種快照各自停著的迴圈每個 tick 的工作（`reach.py` 的 `REACH`，附 asm 依據），另加 `tests/timing/` 中只用戰場快照的計數規格。
- 「進入」表示執行到函式的入口，不表示它的每條路徑都走過。
- 「原版到不了」由 `NoCallers.java` 判定：從程式入口點與資料中的指標沿參照圖走不到，而且整個記憶體都找不到它的入口位址。

輸出在 `workspace/state_snap/reach/`：`reach.tsv` 與 `reach.json`（每個函式一列：種類、哪些來源進入它、是否原版到不了、呼叫者）、`found.json`（來源、函式、進入它的快照）、`no_callers.tsv`。
