# key_timing — 整局計時的逐鍵比對

原版 `FD2.EXE` 與重建版吃同一個存檔與同一份按鍵排程（`tools/wgd/` 的案例），固定 7800 cycles，逐鍵比較遊戲的處理時間，列出時間不同的鍵。它只提供證據：不同的鍵由判斷者歸因到函式。遊戲狀態是否一致由 `tools/wgd/` 驗證，這裡只看時間。

## 指令

```
python tools/key_timing/key_timing.py diff 案例 ... [--sides orig,rebuild] [--jobs 4]
python tools/key_timing/key_timing.py diff 案例 ... --sides orig,orig2      # 原版跑兩次，確認量測可重現
python tools/key_timing/key_timing.py run 案例 --tag T [--exe E]            # 單獨跑一邊，不給 --exe 是原版
python tools/key_timing/key_timing.py compare 案例 --a T1 --b T2
python tools/key_timing/key_timing.py slowest 案例 [--tag orig] [--count 20]
```

- 案例名稱取自 `tests/wgd/cases.tsv`。`diff` 含 `rebuild` 時先從目前的 src/ 建置。
- `--cycles` 預設 `"fixed 7800"`：cycles 越低，指令數的差別越容易跨過 tick 邊界而被看見。
- `diff`、`compare` 的結束碼：0 沒有鍵不同、1 有鍵不同、2 無法比較（有鍵沒讀完，或兩次執行的排程、cycles 不同）。
- 同時執行數受 `tools/dosbox_slots/` 的名額限制。需要 DOSBox-X、Watcom 與 LLVM。

## 量的是什麼

第 k 個鍵的等待時間（`wait`）是它第一次送進鍵盤緩衝區到被讀走的 BIOS tick 數。送鍵 TSR 在前一鍵被讀走後隔固定延遲就送下一鍵，所以這段時間是遊戲**處理第 k-1 鍵**、直到再次讀鍵所花的時間，扣掉排程的延遲。鍵被遊戲清掉而重送時，從第一次送出算起。

判讀時要知道：

- **單位是 tick。** 沒有跨過 tick 邊界的差別看不到；差 1 tick 也可能只是很小的差別剛好跨過邊界，兩個方向都會出現。
- **會影響後面的鍵。** 處理時間的差別不是整數個 tick 時，下一次等 tick 之前的鍵相位也跟著移動，所以緊接在後的鍵可能多差 1 tick，原因卻在前一個鍵。
- **延遲會吸收差別。** 前一鍵的處理在延遲之內做完，等待時間就一樣。排程的靜置（`+500`）前那一鍵因此量不到。
- **不同的鍵不等於那個鍵的處理變慢。** 鍵在 tick 邊界送進緩衝區，而等待按鍵的迴圈先看緩衝區、再看 tick（tick 變了就重畫），或每圈都重畫。鍵落在這兩個檢查的哪一邊、落在重畫的哪一段，決定它被讀走之前有沒有多畫一格。這個相位不會重新對齊，所以之前任何地方差一條指令，都足以讓後面某些鍵翻轉。重建版只在開機時多執行一條 `NOP`，與未改的重建版相比，在 `ch01_macro_1`、`ch02_macro_2`、`ch26_macro_1`、`ch30_macro_2` 就有 125 個鍵不同；同樣四個案例原版對重建版是 103 個。
- **判斷有沒有真的變慢**，看差的方向與大小：翻轉的差是 1 tick（少數處理中等過很多次 tick 的鍵會差 2 tick）、快慢兩個方向都有、整局長度幾乎不變。處理真的變慢時，同一種操作每次都往同一個方向差，差的總和隨鍵數累積。
- 鍵的編號從 0 起算。

## 輸出

寫到 `workspace/key_timing/<案例>/`。畫面上依排程的行列出不同的鍵，最後一行是總數。

| 檔案 | 內容 |
| --- | --- |
| `keys_<a>_<b>.tsv` | 每鍵一列：編號、排程的行號、`handled`（這段時間在處理的鍵，即前一鍵）、鍵名、延遲、兩邊的等待與差、兩邊被讀走的 tick |
| `keys_<a>_<b>.json` | 總鍵數、不同的鍵數、較慢與較快的鍵數、差的總和、兩邊的長度、不同的鍵的編號 |
| `<tag>/run.json` | 設定、結束方式、每個鍵被讀走的 tick |
| `<tag>/dosbox.log` | DOSBox-X 的 log，含 `readlog.S` 回報的每一行 |

## 可重現的條件

同一支 EXE、存檔與排程，每次執行的每個鍵都相同，條件是：

- cycles 固定，兩邊用同一個 DOSBox-X 與同一份設定。
- **執行中不拍 save-state。** 拍一張就可能讓之後的模擬時間偏移，在後面的鍵上差 1 tick，而拍的時點依主機時鐘，每次不同。所以這個工具不用 autosave，也不用 `tools/wgd/` 的執行結果；讀鍵的 tick 由 `readlog.S` 寫到 E9h 埠，DOSBox-X 把它記進 log。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `key_timing.py` | 執行、比對與命令列。排程、送鍵與遊戲目錄的準備用 `tools/wgd/` 的模組 |
| `readlog.S` | 常駐程式：每個鍵被讀走時回報 tick；在 `KEYINJ.COM` 之前載入 |
| `test_key_timing.py` | 測試 |

## 測試

`python tools/key_timing/test_key_timing.py [-k Unit]`，全部約 1 分鐘，輸出在 `workspace/key_timing_test/`，每次先清空。`-k Unit` 不需要 DOSBox-X。
