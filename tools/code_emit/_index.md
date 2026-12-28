# tools/code_emit/ -- 單元測試的建置與選擇

| 檔案 | 用途 |
|---|---|
| `build_test.py` | 在 DOSBox-X 內編譯 src/ 與 `tests/`、連結並執行單元測試，結果以 JSON 印出 |
| `unit_scope.py` | 依機器碼比對結果與原始碼改動判定單元測試要不要跑 |
| `test_unit_scope.py` | `unit_scope.py` 的測試（以獨立的 process 執行：`python tools/code_emit/test_unit_scope.py [-k Unit\|Head]`） |
| `build_test.md` | 上面兩支工具的旗標、輸出欄位、結束偵測與判定規則 |
| `data/emit_issues.json` | 從 Ghidra 寫出 src/ 時記下的等價性疑慮（歷史紀錄，`open_issues.md` 與 `tests/testglob.c` 引用） |
| `data/routing.json`、`data/routing.md` | 寫出 src/ 時每個函式放進哪個原始檔的歷史紀錄。現況以 src/ 為準，用 `tests/where.py` 查 |
