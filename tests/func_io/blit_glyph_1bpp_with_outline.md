# 對話文字逐字繪製

`fd2_blit_glyph_1bpp_with_outline`（`src/gfx/blitspr.c`，0x4EA2A）把字模表中的一個 16×16 字形畫進目的字格：背景色的低 byte 不是 0 時先以它填滿字格（0x4EA70-0x4EA94），字形編號不是 `GLYPH_IDX_SKIPPED`（10）時再把每個點亮的位元畫成本體色、在它的下方與左下方各寫一個陰影色的像素（0x4EACE-0x4EAD3）。七個參數都先寫進 `data_fd2_graphics_glyph_blit_state`（0x4EA2E-0x4EA62）。

輸入與 [`tests/timing/blit_glyph_1bpp_with_outline.md`](../timing/blit_glyph_1bpp_with_outline.md) 相同，取自 CH02 待命快照：字模表是遊戲已載入的 `data_fd2_chinese_font_sheet`（FDOTHER.DAT 第 4 筆資源）；顏色照遊戲的引數，本體 0xCD、陰影 0x4C，背景是對話框的 0x4A，或部隊總覽等畫面不填背景的 0。

- 緩衝區 0：整張字模表 0xE400 bytes（1824 個字形 × 0x20 bytes），從原版快照複製；函式只讀字形編號 × 0x20 起的 0x20 bytes，編號 10 時完全不讀。
- 緩衝區 1：目的區，清零。函式只寫不讀，寫入的三種顏色都不是 0，所以看得出哪些像素沒有被寫。字格的左上角放在第 1 列第 1 欄，在左邊留一欄給可能落在字格外的左下方陰影。
- 背景 0x4A、列距 0x140（螢幕的列距）：字形 0～9（內嵌數字）、10（只填背景、不畫字形）、181（點陣全空，只看得到背景）、342、370、557。
- 背景 0、列距 0x1C8（戰場工作區的列距）：字形 1、10（什麼都不畫）、370、557。

這 19 個案例涵蓋填與不填背景兩條路徑、字形編號 10 的跳過、點亮與不點亮的像素。沒有涵蓋陰影落在字格外的情形：選用的字形都沒有點亮最左一欄。字模表中沒有任何字形點亮最下一列，所以遊戲的字形不會把陰影畫到字格下方。

函式寫入的 `data_fd2_graphics_glyph_blit_state`（17 bytes，含函式只寫不讀的 `bg_color`）由工具依名稱比對。函式沒有回傳值：原版本體以 PUSHAD／POPAD 包住，EAX 會還原成進入時的值，C 版不保證這一點，所以寫 `returns void`。

```funcio
snapshot idle 2
returns fd2_blit_glyph_1bpp_with_outline void
case glyph0_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 0 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph1_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 1 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph2_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 2 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph3_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 3 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph4_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 4 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph5_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 5 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph6_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 6 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph7_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 7 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph8_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 8 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph9_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 9 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph10_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 10 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph181_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 181 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph342_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 342 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph370_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 370 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph557_bg0x4A
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 557 buf1+0x141 0x140 0xCD 0x4C 0x4A
case glyph1_bg0
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 1 buf1+0x1C9 0x1C8 0xCD 0x4C 0
case glyph10_bg0
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 10 buf1+0x1C9 0x1C8 0xCD 0x4C 0
case glyph370_bg0
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 370 buf1+0x1C9 0x1C8 0xCD 0x4C 0
case glyph557_bg0
buf 0 snap 0xE400 *data_fd2_chinese_font_sheet
buf 1 zero
call fd2_blit_glyph_1bpp_with_outline buf0 557 buf1+0x1C9 0x1C8 0xCD 0x4C 0
```
