# state_snap — 補拍狀態快照

戰場的「待命」與「顯示移動範圍」兩種快照（[`tools/timing/snapshots.md`](../timing/snapshots.md)）呼叫不到的函式，從這裡補拍的快照出發。判斷者的規格寫明從哪個存檔出發、送哪些鍵、在哪個檢查點拍、快照必須滿足哪些依 asm 寫出的條件；原版與重建版各拍一張，檢查通過才寫出。`tools/timing`、`tools/emu`、`tools/func_io` 的規格以 `snapshot 規格.md` 引用，每次使用前再檢查一次。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 寫補拍規格；知道哪些狀態拍得到、呼叫鏈的限制；處理快照被拒絕 | [`spec.md`](spec.md) |
| 查戰場快照進入得了哪些函式、哪些函式原版到不了 | [`reach.md`](reach.md) |
| 找現有的補拍規格（同一個情境共用一份）；新增規格時登記 | [`tests/timing/snap/_index.md`](../../tests/timing/snap/_index.md) |

## 指令

```
python tools/state_snap/state_snap.py take 規格.md... [--sides orig,rebuild]
python tools/state_snap/state_snap.py check 規格.md... [--sides orig,rebuild]
python tools/state_snap/reach.py [--chapters 1-30]
```

方括號內是預設值。

- `take` 拍快照；邊的寫法同 [`tools/timing/snapshots.md`](../timing/snapshots.md)「邊」。原版那一張取自共用快取，沒有才拍（[`tools/emu/original_cache.md`](../emu/original_cache.md)）。
- `check` 對已經拍好的快照重做使用前的檢查，不重拍；以 `名稱=EXE,MAP` 拍的邊在這裡只寫名稱即可。
- 改了 src/ 之後，`take` 與要使用它的工具的 `snap` 都要重做，兩者的 EXE 必須相同。重建版的 EXE 改變時，`take` 會刪除這一邊全部的舊快照，所以要用到的規格都要重拍。
- 快照寫在 `workspace/state_snap/snap/<邊>/<快照名稱>.ram.gz` 與 `.json`，三個工具都從這裡讀。
- `take` 與 `check` 以結束碼 0 為通過，都需要開著 FD2.LE 的 Ghidra 與 Python 套件 `capstone`。`take` 另需 DOSBox-X、LLVM（組譯送鍵 TSR），建置 `rebuild`、`c` 時還需要 Watcom。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `state_snap.py` | 命令列與模組：規格的解析、拍攝、狀態檢查（`verify`，三個工具開快照時呼叫） |
| `frames.py` | 從快照的堆疊還原呼叫鏈 |
| `reach.py` | 涵蓋量測 |
| `NoCallers.java` | Ghidra script（只讀）：`reach.py` 用它判定原版到不了的函式；輸出格式寫在它的開頭 |
| `test_state_snap.py` | 測試 |

## 測試

```
python tools/state_snap/test_state_snap.py [-k Unit]
```

- 加 `-k Unit` 時不執行 DOSBox-X、不需要 Ghidra，但仍要裝有 DOSBox-X 與 LLVM，因為快取的指紋要讀它們的版本；不到 1 分鐘。
- 不加時另外建置重建版並實際拍快照，需要 DOSBox-X、Watcom、LLVM 與開著 FD2.LE 的 Ghidra；全部約 8 分鐘。
- 輸出在 `workspace/state_snap/test/`，開始時先清空，不要同時跑兩份。
