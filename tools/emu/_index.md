# emu — 函式級模擬差分

第 2 層驗證：同一個函式從原版與重建版各自的戰場起點快照出發，以同一份符號化的規格在 Ghidra 的模擬器中大量執行，比對回傳值、遊戲資料的寫入與讀到的輸入。哪些函式要做、輸入怎麼取，由判斷者依 asm 決定（`rebuild_info/records/emulation/`）。關卡的規定見 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 寫模擬規格、選替身 | `spec.md` |
| 看懂比對結果、處理不通過、知道比對的盲點 | `compare.md` |
| 了解原版快照與輸出何時重新產生；重定位驗證失敗 | `original_cache.md` |
| 戰場快照的內容與狀態檢查 | `tools/timing/snapshots.md`「計時快照」 |
| 從戰場以外的狀態出發，補拍快照 | `tools/state_snap/_index.md` |

## 指令

```
python tools/emu/emu.py snap [--chapters 1-30] [--sides orig,rebuild] [--exe E --map M] [--jobs 4]
python tools/emu/emu.py run 函式 [--spec 檔案.md] [--chapters 2,5] [--mutate-rebuild 名稱+位移=HEX] [--both]
```

- `snap`：重建版預設從目前的 src/ 建置，`--exe` 與 `--map` 要一起給。EXE 與 map 複製到 `workspace/emu/snap/rebuild/`，換了 EXE 時舊的重建版快照整批刪除。同一章兩邊的遊戲狀態必須完全相同，否則失敗。改了 src/ 要重新 `snap`，只用補拍快照的規格也要先 `snap` 一次。
- `run`：`--spec` 預設是 `rebuild_info/records/emulation/<函式>.md`。`--chapters` 取代規格中的全部起始快照，包括補拍的。`--mutate-rebuild` 只在重建版那邊額外寫入，用來確認比對抓得到差異。`--both` 原版也執行、不讀也不寫快取。結束碼 0 為通過。

兩個指令都需要開著 FD2.LE 的 Ghidra。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `emu.py` | 命令列；規格的解析、工作檔、比對 |
| `EmuRun.java` | Ghidra script（只讀）：模擬器；工作檔與輸出的格式寫在它的開頭 |
| `EmuSymbols.java` | Ghidra script（只讀）：匯出 FD2.LE 的函式、已定義資料與標籤 |
| `symbols.py` | 一邊的符號表：原版取自 Ghidra，重建版取自 wlink map |
| `layout.py` | LE 物件在快照中的執行時基底與重定位驗證 |
| `battlesnap.py` | 戰場快照的拍攝、狀態檢查與原版快照的快取，`timing`、`func_io` 共用 |
| `origout.py` | 原版模擬輸出的快取，`timing`、`func_io` 共用 |
| `test_emu.py`、`test_original_cache.py`、`test_battlesnap.py` | 測試；第二個測 `battlesnap.py` 與 `origout.py` 的快取，第三個測重建版的 EXE 與 map 存放（幾秒，不需要外部工具） |

## 測試

- `python tools/emu/test_emu.py`：建置重建版並拍 CH02，需要 DOSBox-X、Watcom、LLVM（送鍵 TSR）與開著 FD2.LE 的 Ghidra；輸出在 `workspace/emu/test/`，每次先清空，約 26 分鐘。`tests/emu/` 是它的驗收規格。
- `python tools/emu/test_original_cache.py -k Unit`：不需要 DOSBox-X 與 Ghidra，約 10 秒。不加 `-k Unit` 另跑實跑（需要 DOSBox-X、LLVM、Ghidra），約 2 分鐘。
