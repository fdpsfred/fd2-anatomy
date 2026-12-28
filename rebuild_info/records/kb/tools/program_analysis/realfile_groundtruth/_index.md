# tools/program_analysis/realfile_groundtruth/_index.md

判斷者：agent
commit：a521c3f59

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `dump_real.py` 印出部分資源的位置與大小、FD2.SAV 解密後的欄位，供測試取期望值 | commit 60b2e43e9；run 在 repo 搜尋 `dump_real`、`realfile.h`，沒有使用者；repo tools/decoders/_index.md | 刪除 | 整個資料夾已刪：以它取期望值的測試已不存在，列出與解碼資源用 `tools/decoders/` |
