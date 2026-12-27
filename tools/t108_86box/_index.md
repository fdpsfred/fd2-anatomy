# tools/t108_86box/

產生白光柱特效當機（`rebuild_info/build_test/playtest_bugs.md` F 類）在 86Box 上的檢查檔，輸出到 `workspace/t108_86box/`。

| 檔案 | 用途 |
|---|---|
| `build.py` | 產生下面「輸出」的全部檔案；A 沒有連結 387 模擬器，B 有。約一分鐘 |
| `ftst_fault.py` | 不用 86Box，比較原版與 A、B 的畫圓函式在 `FTST` 結果錯誤時的 count。先執行 `build.py` |
| `check.c`、`check_i.c`、`check_n.c` | 檢查程式的原始碼，結果寫進 `CHECK.TXT` |
| `test_build.py` | 以上兩支腳本的測試（需要 DOSBox-X 與 Watcom） |

## 輸出

| 檔案 | 內容 |
|---|---|
| `CHECKA.EXE`、`CHECKB.EXE`、`RUN.BAT` | 檢查程式；`RUN.BAT` 刪除舊的 `CHECK.TXT` 後依序執行兩個 |
| `GAMEA.EXE`、`GAMEB.EXE` | 修正前的遊戲，畫圓時呼叫 `IF@DSQRT` |

四個 EXE 都要與遊戲的 `DOS4GW.EXE` 放在同一個資料夾執行。

## 判讀 `CHECK.TXT`

- 每一項先以 1.0、再以無限大（`scratch=infinity`）當作先前留在浮點暫存器的值。正確的浮點單元兩種都不會錯。
- `FTST scratch=infinity` 的 `wrong` 接近 20000、`last status` 是 4500：這台 86Box 有 `FTST` 的缺陷。
- `sqrt IF@D` 有錯而 `sqrt named` 是 0：缺陷只影響 `IF@DSQRT`，也就是只影響修正前的重建版。`sqrt IF@D` 是 0 不代表沒有缺陷，因為暫存器的值可能在呼叫途中被 86Box 改掉。
- A 與 B 的結果相同：與 387 模擬器無關。
- 檔案停在 `next:` 那一行：遊戲的畫圓函式在這裡當掉。
