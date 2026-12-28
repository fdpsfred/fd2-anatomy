# key_timing — 整局計時的逐鍵比對

原版 `FD2.EXE` 與重建版吃同一個存檔與同一份按鍵排程（[`tools/wgd/`](../wgd/_index.md) 的案例），以固定的 7800 cycles 執行，逐鍵比較遊戲的處理時間，列出時間不同的鍵。它只提供證據：不同的鍵由判斷者歸因，什麼時候做、歸因到什麼程度見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md) 的「整局計時」。遊戲狀態是否一致由 `tools/wgd/` 驗證，這裡只看時間。

| 檔案 | 內容 |
| --- | --- |
| [`measurement.md`](measurement.md) | 量的是什麼、判讀時要注意的事、輸出檔的欄位、結果可重現的條件。看結果之前先讀 |
| `key_timing.py` | 執行、比對與命令列。排程、送鍵與遊戲目錄的準備用 `tools/wgd/` 的模組 |
| `readlog.S` | 常駐程式：每個鍵被讀走時回報 tick；在 `KEYINJ.COM` 之前載入 |
| `test_key_timing.py` | 測試 |

## 指令

```
python tools/key_timing/key_timing.py diff 案例 ... [--sides orig,rebuild] [--jobs 4]
python tools/key_timing/key_timing.py diff 案例 ... --sides orig,orig2      # 原版跑兩次，確認量測可重現
python tools/key_timing/key_timing.py run 案例 --tag T [--exe E]            # 單獨跑一邊，不給 --exe 是原版
python tools/key_timing/key_timing.py compare 案例 --a T1 --b T2
python tools/key_timing/key_timing.py slowest 案例 [--tag orig] [--count 20]
```

- 案例名稱取自 `tests/wgd/cases.tsv`。`diff` 含 `rebuild` 時先從目前的 src/ 建置；給三邊時，後兩邊各自與第一邊比較。
- `compare`、`slowest` 只讀既有的執行結果；`T1`、`T2` 是 `run` 的 `--tag`，或 `diff` 的 `orig`、`orig2`、`rebuild`。同一個案例以同一個 tag 再跑一次會蓋掉前一次的結果。
- `diff`、`run` 可以用 `--cycles` 改 cycles，要寫成 `"fixed N"`，預設 `"fixed 7800"`。cycles 越低，指令數的差別越容易跨過 tick 邊界而被看見。
- `diff`、`compare` 的結束碼：0 沒有鍵不同、1 有鍵不同、2 無法比較（找不到執行結果、有鍵沒讀完、某一邊執行失敗、執行後改過排程、兩次執行的排程、存檔或 cycles 不同、案例名稱不存在，或重建版建置失敗），原因會印出來。`run` 讀完全部的鍵是 0，沒讀完或案例名稱不存在是 2。`slowest` 找不到可用的結果時是 2。
- `diff` 與 `run` 需要 DOSBox-X 與 LLVM，含 `rebuild` 時還需要 Watcom；每個指令與測試（包括 `-k Unit`）都要有 Python 套件 `capstone` 與 `keystone-engine`，因為一載入就用到。同時執行數另外受 [`tools/dosbox_slots/`](../dosbox_slots/_index.md) 的名額限制。

## 測試

```
python tools/key_timing/test_key_timing.py [-k Unit]
```

全部的測試需要 DOSBox-X、Watcom 與 LLVM，輸出在 `workspace/key_timing_test/`，開始時先清空；`-k Unit` 都不需要這三項。
