# timing — 逐次呼叫計數與計時快照

手寫組語函式與時序敏感函式的計數驗收：同一組驅動呼叫從原版與重建版各自的快照執行，被追蹤函式的每次呼叫都記下輸入指紋與計數；同一函式、同一指紋的呼叫，指令數與字串重複次數都必須等於原版。哪些函式要做、指紋取哪些輸入，由判斷者依 asm 決定。關卡的規定見 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 寫計數規格（語法、參數運算式、指紋） | `spec.md` |
| 記錄並套用容許的一條指令差別（`epilogue`、`allocation`、`tailmerge`） | `exceptions.md` |
| 看懂結果、處理不通過、查函式在哪些畫格迴圈中被呼叫 | `output.md` |
| 拍計時快照、選邊、處理快照被拒絕 | `snapshots.md` |
| 規格的內容要求、樣板與現有的規格 | `tests/timing/_index.md` |
| 計時快照呼叫不到的函式要補拍快照 | `tools/state_snap/_index.md` |

## 指令

```
python tools/timing/timing.py snap [--sides orig,rebuild] [--chapters 1-30] [--jobs 4]
python tools/timing/timing.py count 規格.md [--sides orig,rebuild] [--chapters 2] [--both]
python tools/timing/timing.py loops 函式...
```

`count` 用的 EXE 與 map 是 `snap` 放進快照目錄的那一份，所以改了 src/ 要重新 `snap`；只用補拍快照的規格也要先 `snap` 一次，章任給一個。`count` 需要開著 FD2.LE 的 Ghidra，結束碼 0 為通過。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `timing.py` | 命令列；規格的解析、工作檔、比對。`tools/func_io` 與 `tools/state_snap` 也使用它 |
| `CallCount.java` | Ghidra script（只讀）：計數模擬器；工作檔與輸出的格式寫在它的開頭 |
| `FrameLoops.java` | Ghidra script（只讀）：`loops` 的靜態分析；輸出格式寫在它的開頭 |
| `test_timing.py` | 測試 |

## 測試

`python tools/timing/test_timing.py [類別]`：每次建置重建版、可攜 C 版與試做組語版並拍 CH02 與各規格所用章節的快照，需要 DOSBox-X、Watcom、LLVM（送鍵 TSR）與開著 FD2.LE 的 Ghidra；輸出在 `workspace/timing/test/`，每次先清空。`tests/timing/` 的每份規格都要列在該資料夾 `_index.md` 的表中，否則測試失敗。全部約 2 小時 10 分；它與 `tools/func_io` 的測試共用試做建置的目錄，不能同時跑。
