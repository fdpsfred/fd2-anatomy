# 對話文字逐字繪製的逐次呼叫計數

`fd2_blit_glyph_1bpp_with_outline`（`src/gfx/blitspr.c`，0x4EA2A）把字模表中的一個 16×16 字形畫進目的字格：背景色的低 byte 不是 0 時先填滿字格，字形編號不是 `GLYPH_IDX_SKIPPED`（10）時再把每個點亮的位元畫成本體色、在它的下方與左下方寫陰影色。執行的指令只取決於背景色的低 byte 是不是 0（0x4EA70-0x4EA72）、字形編號是不是 10（0x4EA9B-0x4EA9E），以及字形 16 列點陣中點亮的位元數（每個點亮的位元多執行三個寫入，0x4EACC-0x4EAD3）；填背景的列、字形的列與每列的像素三個迴圈，次數都固定是 16（0x4EA85、0x4EAC0、0x4EAC7）。目的位址、列距、本體色與陰影色只決定寫到哪裡、寫什麼，不影響路徑。

函式不讀遊戲狀態，所以只用一張 CH02 待命計時快照直接呼叫。字模表是快照中遊戲已載入的 `data_fd2_chinese_font_sheet`（FDOTHER.DAT 第 4 筆資源，0xE400 bytes、1824 個字形）。本體色 0xCD 與陰影色 0x4C 是遊戲的對話框與部隊總覽都使用的引數，背景色在對話框是 0x4A（`fd2_show_dialog_page_3`，0x3490A-0x3490E），在部隊總覽是 0（`fd2_render_party_status_overview_content`，0x1B58A-0x1B58E）。目的是測試緩衝區 1 的第 1 列第 1 欄，在左邊留一欄給可能落在字格外的左下方陰影；選用的字形都沒有點亮最左一欄，所以那一欄不會被寫到。

- 背景 0x4A、列距 0x140（螢幕的列距）：字形 0～9（內嵌數字的 `'0'`～`'9'` 減 `'0'`，0x1610A-0x1610F）、10（只填背景、不畫字形）、181（點陣全空的字形，只看得到背景）、342、370、557（分別點亮 42、15、32 個位元的字形）。
- 背景 0、列距 0x1C8（戰場工作區的列距，部隊總覽等待按鍵時的重畫 0x1B339 與小狀態面板的重畫 0x18C02 傳入）：字形 1、10（什麼都不畫）、370、557。

這 19 個呼叫涵蓋填與不填背景兩條路徑、字形編號 10 的跳過、點亮與不點亮的像素。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_glyph_1bpp_with_outline` | 字模表整張 0xE400 bytes 的雜湊、字形編號、背景色 | 字形的點陣是字模表 + 編號 × 0x20 起的 0x20 bytes（0x4EAA0-0x4EAA9，`LODSW` 0x4EAC2），由字模表內容與編號決定；0xE400 正好是整張字模表，不讀過結尾。背景色決定填不填背景（0x4EA70）。目的位址、列距、兩種顏色不影響路徑 |

```timing
snapshots idle 2
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 0 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 1 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 2 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 3 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 4 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 5 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 6 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 7 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 8 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 9 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 10 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 181 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 342 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 370 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 557 buf1+0x141 0x140 0xCD 0x4C 0x4A
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 1 buf1+0x1C9 0x1C8 0xCD 0x4C 0
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 10 buf1+0x1C9 0x1C8 0xCD 0x4C 0
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 370 buf1+0x1C9 0x1C8 0xCD 0x4C 0
call fd2_blit_glyph_1bpp_with_outline *data_fd2_chinese_font_sheet 557 buf1+0x1C9 0x1C8 0xCD 0x4C 0
track fd2_blit_glyph_1bpp_with_outline arg0:h0xE400 arg1:v arg2:x arg3:x arg4:x arg5:x arg6:v
```
