# fd2_diff — 執行原版並讀出遊戲狀態

在 DOSBox-X 中執行未修改的原版 `FD2.EXE`，保留途中的每張快照，並從快照讀出遊戲狀態。要看原版在某個存檔與按鍵之下的行為時用。逐檢查點比對原版與重建版的是 [`tools/wgd/`](../wgd/_index.md)；原理見 [`verification.md`](../../rebuild_info/verification.md)「原版 runtime 差分」。

| 檔案 | 用途 |
| --- | --- |
| `run_original.py` | 以指定的存檔與按鍵排程執行原版，保留全部快照與每張快照的畫面 |
| `extract_state.py` | 從一張原版快照讀出戰鬥的狀態全域，可以與 golden 場景的狀態並排；它的模組也讀得出堆積區塊 |
| `verify_battle_saves.py` | 讓原版與重建版各自載入 `tests/saves/battle/` 的同一份存檔，比對載入後的狀態 |
| `make_pro_obj.py` | 產生涵蓋率版 replay 建置用的 `__PRO` 目的檔；平常由 `tools/fd2_play/build_replay.py --cov` 使用，不必單獨執行 |
| `test_run_original.py` | `run_original.py` 的結束碼與 `verify_battle_saves.py` 的 `--dir` 路徑的測試，不需要 DOSBox-X |

## 用法

```
python tools/fd2_diff/run_original.py --sav tests/saves/battle/ch01.sav --out ch01 --sched 排程檔
python tools/fd2_diff/extract_state.py --sav workspace/fd2_diff/run/ch01/snap/NNN.sav [--golden 場景] [--idx 0]
python tools/fd2_diff/verify_battle_saves.py [--only 1,8] [--dir tests/saves/battle]
python tools/fd2_diff/test_run_original.py
```

- `run_original.py`：排程的語法見 [`tools/wgd/schedules.md`](../wgd/schedules.md)。輸出在 `workspace/fd2_diff/run/<--out 的名稱>/`：`snap/` 是快照（`.sav`）與灰階畫面（`.png`），`run.json` 是設定與每張快照的資訊。`--cycles` 預設 `"fixed 20000"`；`--no-turbo` 以一般速度執行；`--timeout` 是中止前等待的秒數；`--keep` 在遊戲結束後不關 DOSBox-X，但按鍵全部讀完再過 500 tick 仍會結束。結束碼 0 是排程執行完，或 DOSBox-X 在那之前就自己結束（`run.json` 的 `ended` 分別是 `done`、`exited`）；2 是沒有快照；3 是到了時間上限按鍵還沒有讀完（加了 `--keep` 時是 0）。
- `extract_state.py` 讀不到亂數種子，顯示 `n/a`；遊戲還沒有載入時拍的快照讀不出來，會印出 `DGROUP CONST anchor not found` 並以 1 結束。
- `verify_battle_saves.py`：`--only` 用章號，不給就是資料夾中的全部存檔。比對的項目寫在程式開頭，輸出在 `workspace/fd2_diff/battle_saves/`。全部一致時結束碼是 0，否則是 1。重建版那一邊用 replay 建置，改過 `src/` 時先執行 `python tools/fd2_play/build_replay.py`。
- 執行遊戲的兩支需要 DOSBox-X 與 LLVM（組譯送鍵 TSR）。
