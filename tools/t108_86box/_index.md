# tools/t108_86box/

在 86Box 上檢查圓形亮光特效當機原因的工具，當機的說明見 [playtest_bugs.md 的 F 類](../../rebuild_info/build_test/playtest_bugs.md#f-數學函式的呼叫形式圓形亮光特效在-86box-的-macos-版上當機)。輸出到 `workspace/t108_86box/`。

| 檔案 | 用途 |
|---|---|
| `build.py` | 產生下面「輸出」的全部檔案，約一分鐘。需要 DOSBox-X、Watcom 與 repo 的 git 歷史（遊戲的原始碼取自修正前的 commit `395221d7c`） |
| `ftst_fault.py` | 不用 86Box，以 CPU 模擬程式庫 unicorn 比較原版與 A、B 的畫圓函式：`FTST` 正確時每一列的長度，以及 `FTST` 結果錯誤時的長度（`count`）。先執行 `build.py`；需要 Python 套件 unicorn 與 capstone |
| `check.c` | 檢查程式的主體，結果印在畫面上並附加到 `CHECK.TXT` |
| `check_i.c`、`check_n.c` | 檢查程式呼叫 `sqrt` 的兩種形式：經過 `IF@DSQRT`、呼叫具名的 `sqrt` |
| `test_build.py` | 以上兩支腳本的測試；會重新執行 `build.py`，覆蓋 `workspace/t108_86box/` 的輸出 |

```
python tools/t108_86box/build.py
python tools/t108_86box/ftst_fault.py
python tools/t108_86box/test_build.py
```

## 輸出

檔名中的 A 沒有連結 387 模擬器，B 有。

| 檔案 | 內容 |
|---|---|
| `CHECKA.EXE`、`CHECKB.EXE` | 檢查程式 |
| `RUN.BAT` | 刪除舊的 `CHECK.TXT` 後依序執行兩個檢查程式 |
| `GAMEA.EXE`、`GAMEB.EXE` | 修正前的遊戲，畫圓時呼叫 `IF@DSQRT` |

把這些檔案複製到有 `DOS4GW.EXE` 的遊戲資料夾，在那裡執行；`GAMEA.EXE`、`GAMEB.EXE` 還會讀遊戲的資料檔。
`CHECKA.EXE` 當掉而沒有執行到第二個時，重新開機後單獨執行 `CHECKB.EXE`，不要再執行 `RUN.BAT`，它會刪掉前一次的結果。

## 判讀 `CHECK.TXT`

- `FTST`、`sqrt`、`circle row` 每一項都先以 1.0、再以無限大（`scratch=infinity`）當作先前留在浮點暫存器的值。正確的浮點單元兩種都不會錯。
- `FTST scratch=infinity` 的 `wrong` 不是 0、`last status` 是 4500：這台 86Box 有 `FTST` 的缺陷。`wrong` 預期接近 20000，這是由 86Box 的原始碼得到的推論，沒有在 86Box 上量過。
- `sqrt IF@D` 有錯而 `sqrt named` 是 0：缺陷只影響經過 `IF@DSQRT` 的呼叫，也就是只影響修正前的重建版；原版與現在的重建版都呼叫具名的 `sqrt`。
- `sqrt IF@D` 是 0 不代表沒有缺陷，因為暫存器的值可能在呼叫途中被 86Box 改掉。
- A 與 B 的結果相同：與 387 模擬器無關。
- 檔案停在 `next:` 那一行：遊戲的畫圓函式在這裡當掉。
