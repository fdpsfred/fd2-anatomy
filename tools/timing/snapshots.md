# 計時快照

`tools/timing`、`tools/func_io`、`tools/emu` 共用 `tools/emu/battlesnap.py` 拍的戰場快照。

## 計時快照

每章每邊執行一次 `tests/saves/battle/chNN.sav`，留下兩張：

- `idle`：讀檔之後，戰場第一次等待指令，畫面上沒有移動範圍。`tools/emu` 的規格只用這一張。
- `range`：再按 `Esc`（游標移到下一個可行動的我方單位）與 `Enter` 之後，移動範圍顯示中；範圍內的地圖圖塊改由 `fd2_tile_blit_24x24_remap` 繪製。

快照要判定為穩定、通過重定位驗證（[`tools/emu/original_cache.md`](../emu/original_cache.md#重定位驗證)）與狀態檢查才寫出，兩張缺一不可。狀態檢查：章節、第 1 回合、play-active、已讀鍵數、戰場地圖與圖塊圖形指標，以及地圖中帶移動範圍標記的格數（待命時為 0，顯示範圍時大於 0）。

`count` 與 `func_io.py run` 每次使用前重做狀態檢查，並要求讀出的狀態與拍攝時的紀錄相同、拍攝用的 EXE 等於該邊現在的 EXE；重定位驗證只在拍攝時做。`emu.py run` 對戰場快照只核對 EXE。被拒絕時（訊息含 `taken with another EXE` 或 `does not hold its state`）用同一個工具重新 `snap`。

## 邊

| 邊 | 內容 |
| --- | --- |
| `orig` | 原版；快照取自共用快取，沒有才拍（[`tools/emu/original_cache.md`](../emu/original_cache.md)） |
| `rebuild` | 目前 src/ 的正式建置：手寫組語函式是組語版，跑組語逐條比對關卡 |
| `c` | 同一份 src/ 加 `-DFD2_PORTABLE_C`：手寫組語函式是可攜 C 版，不跑關卡 |
| `名稱=EXE,MAP` | 自己給的建置 |

- `名稱=EXE,MAP` 本身有逗號，所以各邊改以 `;` 分隔：`--sides "orig;old=舊.EXE,舊.map"`；`timing.py` 與 `state_snap.py` 至少要寫兩邊，`func_io.py` 可以只寫這一邊。這種寫法只用在拍攝（`snap` 與 `state_snap.py take`），之後的 `count`、`run` 只寫名稱：`--sides orig,old`。
- `tools/emu` 只有 `orig` 與 `rebuild` 兩邊，自己給的建置用 `--exe` 與 `--map`（[`tools/emu/_index.md`](../emu/_index.md)）。
- 寫了 `rebuild` 或 `c` 時，每次 `snap` 都重新建置那一邊。原版以外各邊的 EXE 與 map 複製到快照目錄的 `<邊>/`，之後的 `count`、`run` 用的就是它們；同名的邊換了 EXE 再拍時，這一邊的舊快照整批刪除，用到的章都要重拍。

## 輸出

- 快照寫在 `workspace/timing/snap/<邊>/<狀態>_chNN.ram.gz`（客體 RAM，位移等於線性位址）與 `.json`（物件配置、重定位驗證的結果、狀態檢查讀出的值、EXE 的 SHA-1、`tools/wgd` 讀出的遊戲狀態）。
- `tools/func_io` 與 `tools/emu` 各有自己的快照目錄（`workspace/func_io/snap/`、`workspace/emu/snap/`），要用它們自己的 `snap` 拍。
- 補拍的狀態快照在 [`tools/state_snap/`](../state_snap/_index.md) 的目錄，EXE 必須與使用它的工具同一邊的相同：改了 src/ 之後，那個工具的 `snap` 與 `state_snap.py take` 都要重做。
