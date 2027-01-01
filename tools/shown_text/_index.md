# shown_text — 遊戲文字會不會顯示的點名

檢查 [`rebuild_info/records/shown_text/`](../../rebuild_info/records/shown_text/_index.md) 的判定紀錄：`FDTXT.DAT` 的每一頁與 `FD2.EXE` 的每一個字串都要有一列，而且格式正確、證據存在。工具不判斷文字看不看得到，那由判斷者決定。

| 檔案 | 內容 |
| --- | --- |
| `rollcall.py` | 命令列：點名。有問題時逐項印出，結束碼是 1；最後印出各種判定的數量 |
| `test_shown_text.py` | `rollcall.py` 的測試 |

```
python tools/shown_text/rollcall.py
python tools/shown_text/rollcall.py --group 33
```

`--group` 只檢查一組：`FDTXT.DAT` 的筆號，或 `exe`（`FD2.EXE` 的字串）。需要 Ghidra 開著 FD2.LE，以及 `fd2_game_files/` 的遊戲檔。
