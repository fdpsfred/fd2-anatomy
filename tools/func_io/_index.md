# func_io — 單一函式呼叫的輸入輸出差分

手寫組語函式的可攜 C 版（ADR 0001）指令數本來就不同於原版，不能以計數驗收，這裡改比可觀察的結果：同一份真實輸入放進兩邊相同位址的緩衝區，各呼叫一次，逐案比對。指令數只印不比。哪個參數是指標、要複製多少、回傳值怎麼比，由判斷者寫在規格裡。關卡的規定見 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 寫規格的語法（`from`、`case`、`bda`、`set`、`same`…） | `spec.md` |
| 看懂比對的欄位、處理不通過 | `compare.md` |
| 規格的內容要求、樣板與現有的規格 | `tests/func_io/_index.md` |
| 選邊、快照的內容與檢查 | `tools/timing/snapshots.md` |
| 原版的快照與輸出何時重新產生 | `tools/emu/original_cache.md` |

## 指令

```
python tools/func_io/func_io.py snap [--sides orig,rebuild] [--chapters 2] [--jobs 3]
python tools/func_io/func_io.py run 規格.md [--sides orig,c] [--both]
```

- `snap` 拍的就是 `tools/timing` 的計時快照，存在自己的 `workspace/func_io/snap/`。可攜 C 版是 `c` 邊，組語版是 `rebuild` 邊。
- `run` 的第一邊必須是 `orig`（案例從它的快照產生），`--sides` 的預設是 `orig,rebuild`，驗收 C 版要寫 `orig,c`。以 `名稱=EXE,MAP` 拍的邊在這裡只寫名稱。結束碼 0 為通過。
- `run` 用的是 `snap` 放進快照目錄的建置，所以改了 src/ 要重新 `snap`；只用補拍快照的規格也要先 `snap` 一次，章任給一個。
- `--both`：原版也執行，不讀也不寫快取。

兩個指令都需要開著 FD2.LE 的 Ghidra。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `func_io.py` | 命令列；規格的解析、案例的產生、比對 |
| `FuncIo.java` | Ghidra script（只讀）：逐案執行的模擬器；工作檔與輸出的格式寫在它的開頭 |
| `test_func_io.py` | 測試 |

## 測試

`python tools/func_io/test_func_io.py [類別]`：每次建置重建版、可攜 C 版與試做組語版，並拍用戰場快照的規格需要的章，需要 DOSBox-X、Watcom、LLVM（送鍵 TSR）與開著 FD2.LE 的 Ghidra；輸出在 `workspace/func_io/test/`，每次先清空。全部約 40 分鐘；不能與 `tools/timing` 的測試同時跑。
