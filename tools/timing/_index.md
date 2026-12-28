# timing — 逐次呼叫計數與計時快照

手寫組語函式與時序敏感函式的計數驗收：同一組驅動呼叫從原版與重建版各自的快照執行，被追蹤函式的每次呼叫都記下輸入指紋與計數；同一函式、同一指紋的呼叫，指令數與字串重複次數都必須等於原版，只有判斷者記錄過的一條指令差別可以排除。哪些函式要做、指紋取哪些輸入，由判斷者依 asm 決定。關卡的規定見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)「改動 src/ 後的驗證關卡」。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 寫計數規格（語法、參數運算式、指紋） | [`spec.md`](spec.md) |
| 記錄並套用容許的一條指令差別（`epilogue`、`allocation`、`tailmerge`） | [`exceptions.md`](exceptions.md) |
| 看懂結果、處理不通過、查函式在哪些畫格迴圈中被呼叫 | [`output.md`](output.md) |
| 拍計時快照、選邊、處理快照被拒絕 | [`snapshots.md`](snapshots.md) |
| 規格的內容要求、樣板與現有的規格 | [`tests/timing/_index.md`](../../tests/timing/_index.md) |
| 計時快照呼叫不到的函式要補拍快照 | [`tools/state_snap/_index.md`](../state_snap/_index.md) |

## 指令

```
python tools/timing/timing.py snap [--sides orig,rebuild] [--chapters 1-30] [--jobs 4]
python tools/timing/timing.py count 規格.md [--sides orig,rebuild] [--chapters 2] [--both]
python tools/timing/timing.py loops 函式...
```

- `snap` 建置 `rebuild` 邊並拍計時快照，`count` 執行規格並比對，`loops` 只列出靜態證據。`snap` 與 `count` 以結束碼 0 為通過。
- 章可以寫成 `1-30` 或 `2,5`；`--jobs` 是同時拍幾份。`snap` 的三個旗標與 `count` 的 `--sides` 不寫時就是上面的值；`count` 不寫 `--chapters` 時執行規格的全部快照。`--both` 讓原版也重新執行，不用快取。
- `count` 用的 EXE 與 map 是 `snap` 放進快照目錄的那一份，所以改了 src/ 要重新 `snap`；只用補拍快照的規格也要先 `snap` 一次，章任給一個。
- 三個指令都需要開著 FD2.LE 的 Ghidra 與 Python 套件 `capstone`；`snap` 另外需要 DOSBox-X、Watcom 與 LLVM（組譯送鍵用的 TSR）。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `timing.py` | 命令列；規格的解析、工作檔、比對。`tools/func_io` 與 `tools/state_snap` 也使用它 |
| `CallCount.java` | Ghidra script（只讀）：計數模擬器；工作檔與輸出的格式寫在它的開頭 |
| `FrameLoops.java` | Ghidra script（只讀）：`loops` 的靜態分析；輸出格式寫在它的開頭 |
| `test_timing.py` | 測試 |

## 測試

```
python tools/timing/test_timing.py [類別]
```

需要的環境與 `snap` 相同。每次都先清空 `workspace/timing/test/`、建置重建版與試做組語版，並拍好用計時快照的規格需要的章，只跑一個類別也一樣。全部約 2 小時 10 分；同時有其他工作時更久，實測過 3 小時 49 分。

- 不能同時跑兩份，第二份會報錯結束。與 `tools/func_io/test_func_io.py`、`tools/asm_align/test_asm_align.py` 共用試做組語版的建置目錄，一次只有一支使用：開始時若別支正在跑，會印出 `waiting` 並等到它結束。
- 從補拍快照出發的規格不會在這裡執行，要另外用 `count` 跑。
