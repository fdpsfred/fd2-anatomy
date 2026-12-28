# tools/code_emit/_index.md

判斷者：agent
commit：10bb091b7

## L3-3 1:c30f655423b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯並執行 tests/ 的單元測試，並判斷改動要不要跑 | repo tools/code_emit/build_test.py:189-458；repo tools/code_emit/unit_scope.py:111-215 | 修改 | 新增一句用途，原來只有檔案表 |
| 什麼時候要跑、怎樣算通過在 verification.md | repo rebuild_info/verification.md:425-436,505-522 | 修改 | 新增；原來沒有指出規則寫在哪裡 |
| 有哪些測試在 tests/_index.md | repo tests/_index.md:40-45 | 修改 | 新增；原來沒有指出測試清單在哪裡 |

## L5-14 10:4dbd8d8482c8

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案清單與資料夾現況相同 | run `ls tools/code_emit tools/code_emit/data`，除了 __pycache__ 就是表中的八個檔 | 保留 | |
| `build_test.py` 的用途 | repo tools/code_emit/build_test.py；run `python tools/code_emit/build_test.py`，exit 0，印出 JSON，gate_pass 為 true，30 項通過、0 項失敗 | 保留 | |
| `unit_scope.py` 的用途 | repo tools/code_emit/unit_scope.py；run `python tools/code_emit/unit_scope.py check --help`，輸入是 compare.json，--base 指定原始碼改動的比較對象 | 保留 | |
| `build_test.md` 說明兩支工具的用法與判定規則 | repo tools/code_emit/build_test.md | 修改 | 意思不變，簡化措辭並加上連結 |
| `test_unit_scope.py` 是 `unit_scope.py` 的測試 | repo tools/code_emit/test_unit_scope.py | 修改 | 原來要求「以獨立的 process 執行」，程式沒有這個限制；指令移到「測試」一節 |
| `test_build_test.py` 測試讀取建置訊息，不開 DOSBox-X | repo tools/code_emit/test_build_test.py；run `python tools/code_emit/test_build_test.py`，1 項通過 | 修改 | 新增的測試 |
| `emit_issues.json` 的內容，以函式位址為鍵 | repo tools/code_emit/data/emit_issues.json；run `python -c` 統計全部 100 個函式的 type，等價性疑慮之外，最多的一種是 test_deferral_note（不寫單元測試的理由） | 修改 | 原寫只有等價性疑慮，漏了沒有寫單元測試的理由 |
| 有些名稱與說明已經和現況不同 | run 自寫腳本把 100 個函式名對到 src/ 的 .c 與 .h，有 9 個已經找不到；repo tools/code_emit/build_test.py | 修改 | 新增；例如 0x17EEF 的條目說 DATO.DAT 不在測試準備的遊戲檔中，現在已經在 |
| `open_issues.md` 引用它 | repo open_issues.md:22；run `git grep emit_issues`，`tests/` 沒有引用 | 修改 | 原寫 `tests/testglob.c` 也引用它，那裡的註解已不引用 |
| `routing.json` 是歷史紀錄，現況在 src/ 搜尋函式名 | repo tools/code_emit/data/routing.md；repo tests/where.py:1-20 | 修改 | 原寫用 tests/where.py 查；那支工具的輸入是 src/ 的檔案路徑、輸出是對應的測試檔，不能查函式在哪個檔 |
| `routing.md` 說明欄位與它和 src/ 現況的差異 | repo tools/code_emit/data/routing.md | 修改 | 原來與 routing.json 寫在同一列，都稱為歷史紀錄；它是說明文件，另列一列 |
