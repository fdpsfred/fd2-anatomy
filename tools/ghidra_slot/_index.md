# tools/ghidra_slot/ -- Ghidra 腳本的共用排隊

執行中的 Ghidra 一次只跑一支腳本：前一支還在跑時送出的 `run_ghidra_script`／`run_script_inline`，要等前一支結束才會執行並回應。工具若直接送出請求，它的 HTTP 逾時會把排在別人後面的時間也算進去，一個 worktree 的長時間模擬就會讓另一個 worktree 的建置關卡逾時而回報失敗。所以每個送腳本的工具都在送出請求之前先取得這個共用的名額：逾時只算自己的腳本，等待另外記錄。

| 檔案 | 用途 |
|---|---|
| [`usage.md`](usage.md) | 程式介面與新增送腳本工具的做法、名額的規則、適用範圍、等待紀錄的欄位 |
| `ghidra_slot.py` | 名額機制與命令列 |
| `test_ghidra_slot.py` | 測試 |

## 跑法

```bash
python tools/ghidra_slot/ghidra_slot.py status                   # 名額目前有沒有人持有（held 或 free）與它的資料夾
python tools/ghidra_slot/ghidra_slot.py waits                    # 依工具彙總取得次數、等待與持有的秒數
python tools/ghidra_slot/ghidra_slot.py waits --by worktree --since 2026-12-01T00:00:00
python tools/ghidra_slot/test_ghidra_slot.py -k Unit             # 名額機制的測試，不需要 Ghidra
python tools/ghidra_slot/test_ghidra_slot.py -k Scan             # 檢查送腳本的工具都經過名額，不需要 Ghidra
python tools/ghidra_slot/test_ghidra_slot.py                     # 全部，另含需要 Ghidra 開著 FD2.LE 的 Live
```

測試的輸出寫到 `workspace/ghidra_slot/test/`，不要同時跑兩份。`Unit` 用自己的暫存快取目錄，不動真正的名額；`Live` 會占用真正的名額 40 多秒，並在真正的等待紀錄留下資料列。
