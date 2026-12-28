# tools/glyph/_index.md

判斷者：agent
commit：11365b0c2

## L3-10 7:f83790d81943

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 字模在 FDOTHER.DAT 第 4 筆，共 1,824 個 | data FDOTHER.DAT[4]；run `python tools/glyph/render_glyph_atlas.py --out-dir <暫存資料夾>`，第 4 筆 58,368 bytes，除以每字 32 bytes 是 1,824 | 保留 | |
| 字模的格式、編號與對照的依據 | repo resource_info/chinese_glyph_encoding.md | 改成連結 | 原來在檔案清單裡寫字模是 1bpp 16×16；正本是字模的文件 |
| `render_glyph_atlas.py` 輸出原寸與 8 倍的總表、19 張分頁與 `glyph_id_index.csv`，需要 Pillow | repo tools/glyph/render_glyph_atlas.py；run 同一次執行產生這 22 個檔案，看過第 1 張分頁，每格上方標了編號 | 修改 | 原來只寫 PNG atlas 與 index CSV，使用流程又寫成 1,824 個 PNG；實際是 21 張拼好的圖，不是每字一張。補上需要 Pillow |
| `et3_pixel_match.py` 的 CSV 列出最接近的字、相似度與不同的像素數 | repo tools/glyph/et3_pixel_match.py；run 不加 `--limit` 執行，只改 `--out-csv`，產生 1,824 列 | 修改 | 原來寫成字模編號與 Big5 候選字；輸出的是文字本身，每個編號只有一個字，而且比對的還有 `ASCFONT.15` |
| `STDFONT.15` 是 16×15 中文字型，沒有標點符號區 | repo tools/glyph/ET3_fonts/STDFONT.15；run 檔案 392,820 bytes 是 13,094 個 30 bytes 的字模，依排列解出的字從「一」開始，沒有逗號、句號、問號等標點，遊戲的 1,722 個中文字都依這個排列對到正確的字 | 修改 | 原來寫「Big5 + 倚天擴充」，沒有說明缺標點符號區，而這正是標點比對不到的原因 |
| `ASCFONT.15` 是 8×15 半形字型 | repo tools/glyph/ET3_fonts/ASCFONT.15；run 檔案 3,840 bytes 是 256 個 15 bytes 的字模，`<` 與 `>` 對到正確的字 | 保留 | |

## L14-26 11:f7332b7d3a42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個指令 | run 三個指令都 exit 0（只把輸出改到暫存資料夾），`--limit 100` 產生 100 列 | 修改 | 原來只寫執行哪一支程式，沒有指令 |
| `--out-dir`、`--out-csv`、`--limit` 與各自的預設 | repo tools/glyph/render_glyph_atlas.py；repo tools/glyph/et3_pixel_match.py；run 兩支程式的 `--help` | 修改 | 原來只請讀者看 `--help`，預設寫成 `workspace/glyph/<sub>/`；改成列出實際路徑 |
| 全部比對要好幾分鐘 | run 全部 1,824 個比對花了 3 分 46 秒 | 修改 | 新增；執行中要等很久 |
| 缺少 Pillow 或字型檔時 exit 2 | repo tools/glyph/render_glyph_atlas.py；repo tools/glyph/et3_pixel_match.py；run 分別讓 Pillow 無法載入、把字型檔路徑改成不存在，都回傳 2 | 修改 | 新增 |

## L30-32 2:a2cc8dd85057

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式不會改對照表，要由人確認 | repo tools/glyph/et3_pixel_match.py；repo tools/glyph/render_glyph_atlas.py | 修改 | 原來寫人工校正後產生 `glyph_table.json`；兩支程式都不產生也不讀這個檔，repo 裡也沒有 |
| `ham=0` 可以直接採用，其他的只列出最接近的字，都不是正確的字 | run 把全部比對的結果與對照表逐列比較：1,724 個 `ham=0` 的字全部相同，其餘 100 個（含 1 個空白）沒有一個相同 | 修改 | 原來只說要校正 Hamming 不是 0 的，沒有說明哪些字屬於這種、要看什麼 |
| 對照表有兩份，內容要相同，`test_fdtxt_parser.py` 檢查 | repo assets/text/glyph_table.md；repo assets/tables/glyph_id_to_character.csv；repo tools/decoders/test_fdtxt_parser.py:29-33；repo tools/decoders/fdtxt_parser.py:61；run 以自己的腳本逐列比對兩份，1,824 列相同 | 修改 | 原來只寫 `glyph_table.md`，漏了程式讀的 CSV，照做會讓兩份不同 |
