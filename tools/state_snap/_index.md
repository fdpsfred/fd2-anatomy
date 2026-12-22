# state_snap — 補拍狀態快照

戰場的「待命」與「顯示移動範圍」兩種快照（`tools/timing/snapshots.md`）呼叫不到的函式，從這裡補拍的快照出發。判斷者的規格寫明從哪個存檔出發、送哪些鍵、在哪個檢查點拍、快照必須滿足哪些依 asm 寫出的條件；兩邊各拍一張，檢查通過才寫出。`tools/timing`、`tools/emu`、`tools/func_io` 的規格以 `snapshot 規格.md` 引用，每次使用前再檢查一次。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 寫補拍規格；知道哪些狀態拍得到、呼叫鏈的限制；處理快照被拒絕 | `spec.md` |
| 查戰場快照進入得了哪些函式、哪些函式原版到不了 | `reach.md` |
| 找現有的補拍規格（同一個情境共用一份） | `tests/timing/snap/_index.md` |

## 指令

```
python tools/state_snap/state_snap.py take 規格.md... [--sides orig,rebuild]
python tools/state_snap/state_snap.py check 規格.md... [--sides orig,rebuild]
python tools/state_snap/reach.py [--chapters 1-30]
```

- `take` 拍快照；邊的寫法同 `tools/timing/snapshots.md`「邊」。原版那一張取自共用快取，沒有才拍（`tools/emu/original_cache.md`）。
- `check` 只重做使用前的檢查。
- 改了 src/ 之後，`take` 與要使用它的工具的 `snap` 都要重做，兩者的 EXE 必須相同。
- 快照寫在 `workspace/state_snap/snap/<邊>/<快照名稱>.ram.gz` 與 `.json`，三個工具都從這裡讀。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `state_snap.py` | 命令列與模組：規格的解析、拍攝、狀態檢查（`verify`，三個工具開快照時呼叫） |
| `frames.py` | 從快照的堆疊還原呼叫鏈 |
| `reach.py`、`NoCallers.java` | 涵蓋量測；到不了的函式的判定（只讀） |
| `test_state_snap.py` | 測試 |

## 測試

`python tools/state_snap/test_state_snap.py -k Unit`：不需要 DOSBox-X 與 Ghidra，約 15 秒。不加 `-k Unit` 另跑實跑，需要 DOSBox-X、Watcom、LLVM 與開著 FD2.LE 的 Ghidra。`tests/timing/snap/` 的每份規格都要列在該資料夾 `_index.md` 的表中，否則測試失敗。
