# 對話文字逐字繪製的逐次呼叫計數

`fd2_blit_glyph_1bpp_with_outline`（`src/gfx/blitspr.c`）把字模表中的一個 16×16 字形畫進目的字格：背景色不是 0 時先填滿字格，字形編號不是 `GLYPH_IDX_SKIPPED`（10）時再把每個點亮的位元畫成本體色、在它的下方與左下方寫陰影色。執行的指令只取決於背景色的低 byte 是不是 0（0x4EA70-0x4EA72）、字形編號是不是 10（0x4EA9B-0x4EA9E），以及字形 16 列點陣中點亮的位元數（每個點亮的位元多執行三個寫入，0x4EACC-0x4EAD3）；三個迴圈的次數固定是 16（0x4EA85、0x4EAC0、0x4EAC7）。目的位址、列距、本體色與陰影色只決定寫到哪裡、寫什麼，不影響路徑。

從 CH02 待命計時快照直接呼叫，字模表是快照中遊戲已載入的 `data_fd2_chinese_font_sheet`（FDOTHER.DAT 第 4 筆資源，0xE400 bytes、1824 個字形）。顏色照對話框的引數（本體 0xCD、陰影 0x4C、背景 0x4A，`fd2_show_chapter_intro_text_dialog_mode_3` 傳給 `fd2_display_dialog_scene`），目的是測試緩衝區 1 的第 1 列第 1 欄（左下方的陰影落在第 0 欄）：

- 背景 0x4A、列距 0x140：字形 0～9（內嵌數字的 `'0'`～`'9'` 減 `'0'`）、10（只填背景、不畫字形）、181（點陣全空的字形，每個像素都不寫）、342、370、557（分別點亮 42、15、32 個位元的字形）。
- 背景 0、列距 0x1C8（狀態畫面與部隊總覽的引數，不填背景）：字形 1、10（什麼都不畫）、370、557。

涵蓋兩條背景路徑、字形編號 10 的跳過、點亮與不點亮的像素。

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
