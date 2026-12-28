# ghidra_snapshot/_index.md

判斷者：agent
commit：f0e51270f

## L3-3 1:d1f6db338c3d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 除本檔以外全部是匯出工具的輸出，不要手動編輯 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:61-96；run `run_ghidra_script` 執行 ExportGhidraSnapshot.java（program=FD2.LE，輸出到暫存目錄），寫出的七個檔與本資料夾的七個檔逐 byte 相同，本資料夾沒有其他檔案 | 修改 | 意思不變；原來的連結文字是 ExportGhidraSnapshot.java，連到的卻是工具的索引，改成一致 |
| 改過 Ghidra 之後要重新匯出 | repo CLAUDE.md；repo docs/adr/0004-ghidra-state-as-versioned-text.md | 修改 | 新增一句提醒；細節在匯出工具的索引 |

## L5-13 9:f28f9a219fc7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個檔案的名稱與用途 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:77-85,100-371；repo ghidra_snapshot/program.txt；repo ghidra_snapshot/functions.txt；repo ghidra_snapshot/comments.txt；repo ghidra_snapshot/data_types.txt；repo ghidra_snapshot/labels.txt；repo ghidra_snapshot/data.txt；repo ghidra_snapshot/bookmarks.txt | 修改 | 原來只列檔名，沒有說明用途；改成表格，各加一句用途 |

## L15-15 1:5b568c3ef323

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄位格式、不列出的內容、匯出方式與時機見匯出工具的索引 | repo tools/ghidra_snapshot/_index.md | 修改 | 意思不變；「排除規則」改成該文件的標題用詞 |
| 採用的理由見 ADR 0004 | repo docs/adr/0004-ghidra-state-as-versioned-text.md | 修改 | 原寫「決定記在」，指明 ADR 寫的是理由 |
