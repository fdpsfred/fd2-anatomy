# tools/glyph/

把遊戲的字模（`FDOTHER.DAT` 第 4 筆，1,824 個）畫成圖，並與倚天中文系統（ET3）的字型比對，得出每個字模編號是什麼字。字模的格式、編號與對照的依據見 [`resource_info/chinese_glyph_encoding.md`](../../resource_info/chinese_glyph_encoding.md)。

| 檔案 | 內容 |
| --- | --- |
| `render_glyph_atlas.py` | 把全部字模畫成 PNG：一張總表（原寸與 8 倍）與 19 張標了字模編號的分頁，另有列出每個編號在哪一頁哪一格的 `glyph_id_index.csv`。需要 Pillow |
| `et3_pixel_match.py` | 把每個字模與倚天字型逐像素比對，輸出最接近的字、相似度與不同的像素數（`ham=`）的 CSV |
| `ET3_fonts/STDFONT.15` | 倚天的 16×15 中文字型，沒有標點符號區 |
| `ET3_fonts/ASCFONT.15` | 倚天的 8×15 半形字型 |

## 用法

```
python tools/glyph/render_glyph_atlas.py
python tools/glyph/et3_pixel_match.py --limit 100
python tools/glyph/et3_pixel_match.py
```

| 程式 | 參數 | 預設 |
| --- | --- | --- |
| `render_glyph_atlas.py` | `--out-dir`：輸出資料夾 | `workspace/glyph/atlas/` |
| `et3_pixel_match.py` | `--out-csv`：輸出檔 | `workspace/glyph/match/glyph_match.csv` |
| `et3_pixel_match.py` | `--limit`：只比對前幾個字模，試跑用；全部比對要好幾分鐘 | 全部 |

缺少 Pillow 或倚天字型檔時 exit 2。

## 對照表

比對結果要由人確認後才寫進對照表，程式不會改它：`ham=0` 是點陣完全相同，可以直接採用；其他的（數字、字母、大部分標點、一格兩個半形字元）只列出最接近的字，都不是正確的字，要看 `render_glyph_atlas.py` 畫出的圖決定。

對照表有兩份，改其中一份時另一份也要改成相同：給人閱讀的 [`assets/text/glyph_table.md`](../../assets/text/glyph_table.md)，與給程式讀的 [`assets/tables/glyph_id_to_character.csv`](../../assets/tables/glyph_id_to_character.csv)。`tools/decoders/test_fdtxt_parser.py` 檢查兩份是否相同。
