# emu — 函式級模擬差分

驗證關卡的第 2 層：同一個函式從原版與重建版各自的快照出發，以同一份符號化的規格在 Ghidra 的模擬器中大量執行，比對回傳值、遊戲資料的寫入、替身的呼叫順序與讀到的輸入。要跑哪些函式、關卡怎麼過，見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)「改動 src/ 後的驗證關卡」；關卡用的規格由判斷者依 asm 寫在 [`rebuild_info/records/emulation/`](../../rebuild_info/records/emulation/_index.md)。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 寫模擬規格、選替身 | [`spec.md`](spec.md) |
| 看懂比對結果、處理不通過、知道比對的盲點 | [`compare.md`](compare.md) |
| 了解原版快照與輸出何時重新產生；重定位驗證失敗 | [`original_cache.md`](original_cache.md) |
| 戰場快照的內容與狀態檢查 | [`tools/timing/snapshots.md`](../timing/snapshots.md)「計時快照」 |
| 從戰場快照以外的狀態出發，補拍快照 | [`tools/state_snap/_index.md`](../state_snap/_index.md) |

## 指令

```
python tools/emu/emu.py snap [--chapters 1-30] [--sides orig,rebuild] [--exe E --map M] [--jobs 4]
python tools/emu/emu.py run 函式 [--spec 檔案.md] [--chapters 2,5] [--mutate-rebuild 名稱+位移=HEX] [--both]
```

- `snap`：拍戰場快照，寫到 `workspace/emu/snap/`。預設拍 30 章的兩邊，同時執行 4 個 DOSBox-X（`--jobs`）。重建版從目前的 src/ 建置，要用現成的建置時以 `--exe` 與 `--map` 一起指定。同一章兩邊的遊戲狀態必須完全相同，否則失敗。
- EXE 與 map 複製到 `workspace/emu/snap/rebuild/`，之後的 `run` 用的就是它們，不會檢查 src/ 是否又改過，所以改了 src/ 要重新 `snap`。換了 EXE 時舊的重建版快照整批刪除，用到的章都要重拍。只用補拍快照的規格也要先 `snap` 一次，才有這份 EXE。
- `run`：`--spec` 預設是 `rebuild_info/records/emulation/<函式>.md`。`--chapters` 取代規格中的全部起始快照，包括補拍的。`--mutate-rebuild` 只在重建版那邊額外寫入，用來確認比對抓得到差異，可以重複給。`--both` 原版也執行，不讀也不寫快取。輸出的位置見 [`compare.md`](compare.md)「不通過時」。
- 兩個指令都以結束碼 0 為通過，都需要開著 FD2.LE 的 Ghidra。`snap` 另需 DOSBox-X、LLVM（組譯送鍵 TSR），沒有給 `--exe` 時還需要 Watcom。Python 套件需要 `capstone`。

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
| `test_emu.py` | 測試：符號、重定位、快照使用前的檢查、規格、比對與實際模擬；驗收規格在 [`tests/emu/`](../../tests/emu/_index.md) |
| `test_original_cache.py` | 測試：`battlesnap.py` 與 `origout.py` 的快取 |
| `test_battlesnap.py` | 測試：`battlesnap.py` 怎麼存放重建版的 EXE 與 map |

## 測試

三支測試的輸出各在 `workspace/emu/` 底下自己的資料夾，開始時先清空，同一支不要同時跑兩份。

```
python tools/emu/test_emu.py
python tools/emu/test_original_cache.py [-k Unit]
python tools/emu/test_battlesnap.py
```

- `test_emu.py`：每次都建置重建版並拍 CH02，加 `-k` 也一樣；需要 DOSBox-X、Watcom、LLVM 與開著 FD2.LE 的 Ghidra，全部約 30 分鐘。
- `test_original_cache.py`：加 `-k Unit` 時不執行 DOSBox-X、不需要 Ghidra，但仍要裝有 DOSBox-X 與 LLVM，因為快取的指紋要讀它們的版本，約 10 秒。不加時另外實際拍一次原版，需要開著 FD2.LE 的 Ghidra，約 2 分鐘。
- `test_battlesnap.py`：不需要外部工具，幾秒。
