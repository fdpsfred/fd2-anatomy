# tools/code_emit/ — 單元測試的建置與選擇

編譯並執行 `tests/` 的單元測試，並判斷一次改動要不要跑單元測試。什麼時候要跑、怎樣算通過，見 [`verification.md`](../../rebuild_info/verification.md)；有哪些測試，見 [`tests/_index.md`](../../tests/_index.md)。

| 檔案 | 用途 |
|---|---|
| `build_test.py` | 在 DOSBox-X 內編譯 `src/` 與 `tests/`、連結並執行單元測試，結果以 JSON 印出 |
| `unit_scope.py` | 依機器碼比對結果與原始碼的改動，判定單元測試要不要跑 |
| [`build_test.md`](build_test.md) | 上面兩支工具的用法與判定規則 |
| `test_unit_scope.py` | `unit_scope.py` 的測試 |
| `test_build_test.py` | `build_test.py` 讀取建置訊息的測試（不開 DOSBox-X） |
| `data/emit_issues.json` | 從 Ghidra 寫出 `src/` 時，逐函式記下的等價性疑慮與沒有寫單元測試的理由，以函式位址為鍵。只當歷史紀錄：有些名稱與說明已經和現在的 `src/`、工具不同，不能當成現況。`open_issues.md` 與 `tests/testglob.c` 引用它 |
| `data/routing.json` | 寫出 `src/` 時每個函式預定放進哪個原始檔的歷史紀錄。現況在 `src/` 搜尋函式名 |
| [`data/routing.md`](data/routing.md) | `routing.json` 的欄位，以及它與 `src/` 現況的差異 |

## 測試

```
python tools/code_emit/test_unit_scope.py [-k Unit|Head]
python tools/code_emit/test_build_test.py
```

`Unit` 不需要建置結果。`Head` 使用目前 commit 的正式建置；共用快取中沒有時會先建置一次，需要 DOSBox-X 與 Watcom。
