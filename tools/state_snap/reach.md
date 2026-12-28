# 涵蓋量測

`python tools/state_snap/reach.py [--chapters 1-30]` 從原版的戰場快照出發，在模擬器上實跑，列出每個時序敏感與計算類函式（依 `rebuild_info/records/functions/`）有沒有被進入。沒有進入的函式要補拍快照（[`spec.md`](spec.md)）或直接呼叫；原版到不了的只能直接呼叫。它只產生證據，不判定通過與否。

需要的環境：開著 FD2.LE 的 Ghidra、Python 套件 `capstone`，以及裝有 DOSBox-X 與 LLVM。原版快照由它自己從共用快取取得，沒有才以 DOSBox-X 拍（[`tools/emu/original_cache.md`](../emu/original_cache.md)）。

- 實跑的內容有兩部分。第一部分是兩種快照（`idle`、`range`）各自停著的等待迴圈在一個 tick 內做的工作，寫在 `reach.py` 的 `REACH`，附 asm 依據。第二部分是 `tests/timing/` 中只用戰場快照的每一份計數規格。
- `--chapters` 只決定第一部分用哪些章；計數規格一律全部執行，章號依規格自己寫的。原版的計數輸出也存進共用快取；快取沒有時每一份都要在模擬器上重跑，只給一章也可能要將近兩小時。
- 「進入」表示執行到函式的入口，不表示它的每條路徑都走過。計數規格中以 `stub` 或 `marker` 列出的函式，在那一份規格中不算進入。
- 「原版到不了」由 `NoCallers.java` 判定：從程式入口點與資料中的指標沿參照圖走不到，而且載入後的整個記憶體都找不到它的入口位址。

輸出在 `workspace/state_snap/reach/`：

| 檔案 | 內容 |
| --- | --- |
| `reach.tsv`、`reach.json` | 每個函式一列：種類、哪些來源進入它（括號內是快照張數）、是否原版到不了、呼叫者 |
| `found.json` | 來源、函式、進入它的快照 |
| `no_callers.tsv` | `NoCallers.java` 的輸出，格式寫在它的開頭 |
| `orig_symbols.tsv` | 原版的符號與位址，取自 Ghidra |
| `frame_<狀態>/`、`spec_<規格>/` | 每次實跑的原始計數輸出 |

來源的寫法是 `frame:<狀態>`（第一部分）與 `spec:<規格>`（第二部分）。
