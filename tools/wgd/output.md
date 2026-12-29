# 單一案例的執行、輸出與判定

## 執行

```
python tools/wgd/wgd.py diff --case C --sav S --sched F [--exe E --map M]
python tools/wgd/wgd.py run  --case C --tag T --sav S --sched F [--exe E --map M]
python tools/wgd/wgd.py compare --case C --a T1 --b T2 [--keep-snapshots]
```

- 案例表中的案例用 `cases.py`（[`cases.md`](cases.md)）；`wgd.py` 用在還沒加進案例表的排程或除錯，原版每次都實際執行，不使用原版結果快取。
- `run` 跑一邊，不給 `--exe` 就是原版。`diff` 跑兩邊再比對，不給 `--exe` 時先從目前的 src/ 建置重建版。`--exe` 與 `--map` 必須一起給，而且屬於同一次建置。
- `run` 與 `diff` 另有 `--cycles`（預設 `"fixed 20000"`，必須是 `fixed`）、`--no-turbo`、`--timeout`（每一邊的牆鐘秒數，預設 300 秒加每鍵 0.5 秒，排隊等 DOSBox-X 名額的時間不算）。
- `compare` 比對同一個案例資料夾中兩個 tag 的結果，兩邊的按鍵排程必須相同，否則報錯。
- `diff` 與 `compare` 在沒有不一致時結束碼是 0，否則是 1。不判定的檢查點不算不一致，所以也要看印出的判定數（`judged`）。`run` 不比對，即使逾時或提早結束也以 0 結束，要看印出的結束方式與檢查點狀態。

## 輸出

每次執行寫到 `workspace/wgd/<案例>/<tag>/`，開跑時清空。`run` 與 `settle_check.py run-original` 的 tag 由 `--tag` 指定，`blockcov.py timing` 用 `time_reference`（參考建置）與 `time_blockcov`；其他指令中原版是 `orig`，正式建置是 `rebuild`，`cases.py` 的 `--cov` 是 `cov`，`blockcov.py verify` 是 `blockcov`。跑過的重建版 EXE 與 map 留在 `<tag>_exe/`。

| 檔案 | 內容 |
| --- | --- |
| `run.json` | 設定；`ended`：`done`（讀完全部鍵，之後又過了至少 500 tick）、`exited`（在那之前 DOSBox-X 就自己結束）、`timeout`；`done_tick`：最後一個鍵被讀走的 BIOS tick，也就是案例長度，沒有拍到讀完全部鍵之後的快照時是 `null`；每張快照的已讀鍵數、tick、純量與區塊摘要 |
| `checkpoints.json` | 每個檢查點的判定（`status`）、結尾狀態相同的快照張數（`settled_snaps`）與 tick 範圍（`ticks`）、靜置窗口（`window`：起點與送鍵的 tick，排程結尾沒有下一鍵，送鍵是 `null`）、不算的快照張數（`late_snaps`）、代表快照（`rep`）、完整狀態（`state`）。沒有快照可用的檢查點只有判定 |
| `cached.json` | 有這個檔表示這一邊取自原版結果快取，沒有快照與 `keylog.bin` |
| `blocks.json` | 只有區塊涵蓋率版：執行過的區塊（[`blockcov.md`](blockcov.md)） |
| `keylog.bin` | 鍵盤緩衝區的紀錄，以 `keyinj.deliveries` 解碼；只記前 6000 筆 |
| `snap/kNNNNN.sav`、`snap/last.sav` | 檢查點 k（已讀 k 個鍵）的代表快照；最後一張可讀的快照 |

比對結果寫到 `workspace/wgd/<案例>/compare_<a>_<b>.json`，`excepted` 列出每個檢查點套用的例外紀錄。

## 狀態與檢查點

**比對的狀態**，定義在 `snapshot.py` 的 `SCALARS`、`DERIVED`、`BLOCKS`：

- 純量：亂數種子、章節（`chapter_id`，從 0 起算）、戰鬥結束碼、回合、play-active 旗標；隊伍人數、金錢、地形 HUD／速度／BGM／音效旗標、戰場單位數；游標世界座標與畫面座標、視窗原點、AI 的物理／魔法／道具最佳分數。
- `RUNCHAR_ALLOC`：runtime_char 指標所指堆積區塊的可用長度，指標為 0 時是 0。標題畫面會把這個指標換成另一塊較小的配置而不改戰場單位數（`fd2_title_attract_and_main_menu`，0x1FA5C～0x1FA80），所以要靠它分辨，例如戰敗後回到標題時（[`rebuild_info/verification.md`](../../rebuild_info/verification.md)「戰敗後的標題主選單」）。
- 堆積區塊：`RUNCHAR`（戰場單位數 × 0x50，不超過 `RUNCHAR_ALLOC`）、`ROSTER`（隊伍名單）、`CONSUMED`（章節事件狀態：拾取點是否已取、事件是否已觸發與進行到第幾步，第 29 章另存一個單位編號）、`TILEEVT`（章節戰場設定：回合事件、地圖格事件、拾取物與出場單位）、`TILEMAP`（地圖尺寸與每格的資料）。指標為 0 時是空的；`TILEMAP` 的指標是 1（不在戰場上顯示對話，`BATTLE_TILE_MAP_DIALOG_ONLY`）時也是空的。

不比對畫面、聲音與執行速度。

**檢查點的判定**（`decode.judge`，兩邊相同）：

| 狀態 | 意思 |
| --- | --- |
| `settled` | 送鍵之前的快照中，結尾至少兩張狀態相同，而且第一張在靜置窗口前半、最後一張在後半 |
| `unsettled` | 到達了，但不符合上面的條件：窗口內狀態還在變（例如敵方回合），或算得上的快照太少 |
| `unsampled` | 走過了但沒有拍到可讀的快照 |
| `undecoded` | 拍到了快照，但沒有一張讀得出遊戲狀態 |
| `missing` | 沒有到達：當掉、卡住、提早結束或超過牆鐘上限 |

- 靜置窗口從前一鍵被讀走開始，到下一鍵送進緩衝區為止；第一個鍵之前的窗口從送鍵 TSR 安裝時（tick 0）開始，排程結尾的窗口是 500 tick。同一個 tick 的快照只算一張。拍在送鍵那一 tick 或之後的快照不算，因為遊戲可能已經對那個鍵反應。
- `unsettled` 或 `unsampled` 偏多時，多半是機器負載太重使快照變稀疏，或靜置太短（[`rebuild_info/verification.md`](../../rebuild_info/verification.md)「靜置窗口的長度」、「同時執行數」）。

**比對**：依檢查點順序，只判定兩邊都 `settled` 的檢查點，其他列為 `not judged`；任一邊是 `missing` 或 `undecoded` 就算不一致。遇到第一個不一致就列出該檢查點所有不同的欄位並停止，之後的檢查點不看。純量列兩邊的值；區塊列兩邊的長度、不同的 byte 數與第一個不同的位移，`RUNCHAR` 另列第幾個單位的哪個位移。

**例外紀錄**：不算遊戲狀態的差異，由判斷者依 asm 決定，寫進 `rebuild_info/records/exceptions/` 的「整局差分」表（格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md)）。兩邊的狀態都符合條件的檢查點才不比對該列寫的欄位，或區塊中該列寫的那些 byte；條件也可以限定案例。

## 快照保存

執行後只留每個檢查點的代表快照與 `last.sav`。比對之後每邊只留最後一個一致與第一個不一致的檢查點的代表快照；第一個不一致的檢查點在某一邊沒有快照時，那一邊另外留下 `last.sav`；沒有不一致就全部刪除。`compare --keep-snapshots` 不刪，`diff` 沒有這個選項。狀態已存在 `checkpoints.json`，刪掉快照後仍可再比對。
