# tools/shown_text/_index.md

判斷者：agent
commit：d3449b5bf

## L3-3 1:211bc7765d87

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每一頁與每一個字串都要有一列，格式正確、證據存在；不判斷看不看得到 | repo tools/shown_text/rollcall.py；repo rebuild_info/records/shown_text/_index.md | 修改 | 新文件 |

## L5-8 4:26ed72af709f

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩支程式的用途，有問題時結束碼是 1 | repo tools/shown_text/rollcall.py；repo tools/shown_text/test_shown_text.py；run 執行測試，11 項通過 | 修改 | 新文件 |

## L10-13 4:4ade667bdaad

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種執行方式 | run `python tools/shown_text/rollcall.py` 與加上 `--group 33` 各執行一次，都是 0 個問題 | 修改 | 新文件 |

## L15-15 1:120eefc88a80

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `--group` 的值，以及需要 Ghidra 與遊戲檔 | repo tools/shown_text/rollcall.py | 修改 | 新文件 |
