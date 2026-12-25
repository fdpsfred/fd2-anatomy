# assets/text/glyph_table.md

判斷者：agent
commit：86ea927e8

## L3-8 5:fd40f37df610

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 4 筆有 1,824 個字模，依編號排列 | data FDOTHER.DAT[4]；src src/include/rsrc.h:42；run 以自己的腳本取出第 4 筆，58,368 bytes 除以 32 是 1,824 | 修改 | 原來以英文夾雜的寫法說明；改成中文，內容相同 |
| 字模的格式與編號的用法 | repo resource_info/chinese_glyph_encoding.md | 改成連結 | 原來重述每個字模 32 bytes、總共 58,368 bytes、16×16 1bpp，正本在 chinese_glyph_encoding.md |
| 兩個字元的格是兩個半形字元並排，`-` 是半形橫線 | data FDOTHER.DAT[4]；run 以自己的腳本把 43 個兩字元的字模逐一畫成點陣來看，都是左右兩個半形字元 | 修改 | 原文沒有說明，表中又把橫線寫成中文字「一」；補上 |
| `0x00B5` 是空白，寫成全形空格 | data FDOTHER.DAT[4]；run 以自己的腳本數點陣，32 bytes 全是 0，是唯一全空的字模 | 修改 | 原文沒有說明，表中那一格看起來像漏填；補上 |
| `0x000A` 的字模是 A，但不會畫出來 | data FDOTHER.DAT[4]；ghidra 0x4EA96-0x4EA9E fd2_blit_glyph_1bpp_with_outline；src src/gfx/blitspr.c:1942-1945 | 修改 | 原文沒有寫；補上，避免以為編號 10 會顯示 A |
| `0x04A4` 與 `0x05E3` 都是頓號，點陣不同 | data FDOTHER.DAT[4]；run 以自己的腳本畫出兩個字模，並列出它們在 FDTXT.DAT 中的前後文，都用在並列的詞句之間 | 修改 | 原文沒有說明為什麼同一個標點有兩種寫法；補上 |

## L10-1835 1826:ca2b722b5d30

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號從 0x0000 到 0x071F，沒有缺漏或重複 | compare 字模編號 | 保留 |  |
| 1,722 個中文字與 `<`、`>` 是什麼字 | data FDOTHER.DAT[4]；run 以自己的腳本把每個字模與 tools/glyph/ET3_fonts 的 STDFONT.15、ASCFONT.15 逐像素比對，1,724 格都有完全相同的點陣，而且那個點陣只對應表中寫的字 | 保留 |  |
| 數字、字母、20 個標點、空白，以及 33 個不含橫線的兩字元字模 | data FDOTHER.DAT[4]；run 以自己的腳本畫出這些字模，逐格看過，與表中的字相同 | 保留 |  |
| `0x040C` 是 `--` | data FDOTHER.DAT[4]；run 以自己的腳本畫出點陣，是兩條各 7 像素寬的橫線 | 修改 | 原寫「一一」；是兩條半形橫線，不是中文字「一」 |
| `0x0642` 是 `-F`、`0x066D` 是 `-3`、`0x067F` 是 `-0` | data FDOTHER.DAT[4]；run 以自己的腳本畫出點陣，左半格是一條橫線 | 修改 | 原寫「一F」「一3」「一0」；左半格是半形橫線 |
| `0x0657` 是 `X-`、`0x0661` 是 `R-`、`0x066C` 是 `7-`、`0x0675` 是 `1-`、`0x067D` 是 `C-`、`0x0680` 是 `3-` | data FDOTHER.DAT[4]；run 以自己的腳本畫出點陣，右半格是一條橫線 | 修改 | 原寫「X一」「R一」「7一」「1一」「C一」「3一」；右半格是半形橫線 |

## 比對 字模編號

```toml
kind = "table"
basis = "FDOTHER.DAT 第 4 筆沒有檔頭，每 32 bytes 一個字模；fd2_blit_glyph_1bpp_with_outline 以編號乘以 32 取字模（0x4EAA0-0x4EAA9）"
heading = "字模編號與文字對照表（FDOTHER.DAT[4]）"
indexes = 'range(len(dat("FDOTHER.DAT", 4)) // 32)'

[columns]
glyph_id = 'f"`0x{i:04X}`"'

[skip]
char = "遊戲檔只有點陣，沒有文字；每一格由判斷者依點陣核對，寫在引用的段落"
```
