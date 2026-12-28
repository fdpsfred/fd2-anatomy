# tests/timing/blit_glyph_1bpp_with_outline.md

判斷者：agent
commit：fa61ecce4

## L3-3 1:89b5be6c0ae3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式所在的檔案與位址；把字模表中的一個 16×16 字形畫進目的字格 | ghidra 0x4EA2A, 0x4EAC0-0x4EAC7 fd2_blit_glyph_1bpp_with_outline；src src/gfx/blitspr.c:1824-1880 fd2_blit_glyph_1bpp_with_outline | 修改 | 補上原版位址 |
| 背景色的低 byte 不是 0 時先填滿字格 | ghidra 0x4EA5F-0x4EA62, 0x4EA70-0x4EA94 fd2_blit_glyph_1bpp_with_outline | 修改 | 原寫「背景色不是 0 時」；原版只測 AL |
| 字形編號不是 10 時才畫；點亮的位元畫本體色，下方與左下方寫陰影色 | ghidra 0x4EA96-0x4EA9E, 0x4EAB1-0x4EAB4, 0x4EABA, 0x4EACC-0x4EAD3 fd2_blit_glyph_1bpp_with_outline；src src/include/gfx.h:478-480 | 保留 | |
| 執行的指令只取決於背景色低 byte 是否為 0、編號是否為 10、點亮的位元數；每個點亮的位元多執行三個寫入 | ghidra 0x4EA70-0x4EA72, 0x4EA9B-0x4EA9E, 0x4EACC-0x4EAD3 fd2_blit_glyph_1bpp_with_outline | 保留 | 整個函式的條件跳躍只有這三處與三個迴圈的結尾 |
| 三個迴圈（填背景的列、字形的列、每列的像素）的次數都固定是 16 | ghidra 0x4EA85, 0x4EA92-0x4EA94, 0x4EAC0, 0x4EAC7, 0x4EAD8-0x4EAE1 fd2_blit_glyph_1bpp_with_outline | 修改 | 補上是哪三個迴圈 |
| 目的位址、列距、本體色與陰影色不影響路徑 | ghidra 0x4EA67-0x4EA69, 0x4EA7F, 0x4EA90, 0x4EAAB-0x4EABA, 0x4EACE-0x4EAD3, 0x4EADD fd2_blit_glyph_1bpp_with_outline | 保留 | |

## L5-5 1:ab2a36f46488

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式不讀遊戲狀態，只用一張 CH02 待命快照直接呼叫 | ghidra 0x4EA2A-0x4EAE5 fd2_blit_glyph_1bpp_with_outline；repo tests/timing/blit_glyph_1bpp_with_outline.md | 修改 | 補上只用一張快照的理由；函式只讀參數、自己剛寫入的 `data_fd2_graphics_glyph_blit_state` 與字模表 |
| 字模表是遊戲已載入的 FDOTHER.DAT 第 4 筆資源，0xE400 bytes、1824 個字形 | src src/life/main.c:101-104 main；ghidra 0x53A75 data_fd2_chinese_font_sheet；data FDOTHER.DAT[4]；run 自寫腳本讀 FDOTHER.DAT：第 4 筆長 0xE400 bytes，等於 1824 × 0x20 | 保留 | |
| 本體 0xCD、陰影 0x4C；背景在對話框是 0x4A，在部隊總覽是 0 | ghidra 0x3490A-0x3490E fd2_show_dialog_page_3；ghidra 0x1B58A-0x1B58E, 0x1B5CA-0x1B5CE fd2_render_party_status_overview_content；ghidra 0x160F5-0x16119, 0x1645F-0x16477 fd2_display_dialog_scene | 修改 | 原寫顏色都照對話框的引數、背景 0x4A；有四個呼叫的背景是 0，不是對話框的引數 |
| 目的是測試緩衝區 1 的第 1 列第 1 欄；選用的字形都沒有點亮最左一欄，留的那一欄不會被寫到 | ghidra 0x4EA8D, 0x4EAB1-0x4EAB3, 0x4EAD0 fd2_blit_glyph_1bpp_with_outline；data FDOTHER.DAT[4]；run 自寫腳本解字模表：會畫出的選用字形，點亮的欄最小是第 1 欄，而且 0x141 = 0x140 + 1，0x1C9 = 0x1C8 + 1 | 修改 | 原寫「左下方的陰影落在第 0 欄」；陰影最左只到緩衝區的第 1 欄 |

## L7-8 2:3c1987753676

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 背景 0x4A 的列距 0x140 是螢幕的列距；字形 0～9 是內嵌數字的字元減 `'0'` | ghidra 0x34913 fd2_show_dialog_page_3；ghidra 0x1610A-0x1610F fd2_display_dialog_scene；data FDOTHER.DAT[4]；run 自寫腳本把字形 0～9 印成點陣，都是對應的數字 | 修改 | 補上列距的來源與減 `'0'` 的位址 |
| 字形 10 只填背景；181 點陣全空；342、370、557 分別點亮 42、15、32 個位元 | ghidra 0x4EA9B-0x4EA9E fd2_blit_glyph_1bpp_with_outline；data FDOTHER.DAT[4]；run 自寫腳本數點亮的位元：0、42、15、32，全空的字形只有 181 | 修改 | 原寫 181「每個像素都不寫」；這個呼叫會填背景，只是沒有畫字形的像素 |
| 背景 0 的列距 0x1C8 是戰場工作區的列距，由部隊總覽等待按鍵時的重畫與小狀態面板的重畫傳入 | ghidra 0x1B2EE-0x1B349 fd2_open_party_status_overview_screen；ghidra 0x18C02-0x18C14 fd2_wait_input_with_status_panel_repaint；ghidra 0x18D5F-0x18D7F fd2_render_mini_char_status_panel；src src/include/gfx.h:47 | 修改 | 原寫「狀態畫面與部隊總覽的引數」；傳 0x1C8 的是小狀態面板，不是完整狀態畫面 |
| 背景 0 的字形是 1、10、370、557，10 什麼都不畫 | ghidra 0x4EA70-0x4EA72, 0x4EA9B-0x4EA9E fd2_blit_glyph_1bpp_with_outline；repo tests/timing/blit_glyph_1bpp_with_outline.md | 保留 | |

## L10-10 1:fee1c11231dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 19 個呼叫涵蓋兩條背景路徑、編號 10 的跳過、點亮與不點亮的像素 | ghidra 0x4EA72, 0x4EA9E, 0x4EACC fd2_blit_glyph_1bpp_with_outline；run 自寫腳本解析規格區塊：背景 0x4A 有 15 個呼叫，背景 0 有 4 個 | 保留 | |

## L12-16 4:1e468c8f77a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 點陣是字模表 + 編號 × 0x20 起的 0x20 bytes，由字模表內容與編號決定 | ghidra 0x4EAA0-0x4EAA9, 0x4EAC0-0x4EAC2, 0x4EADF-0x4EAE1 fd2_blit_glyph_1bpp_with_outline | 保留 | |
| 0xE400 正好是整張字模表，不讀過結尾 | data FDOTHER.DAT[4]；run 自寫腳本：第 4 筆資源長 0xE400 bytes | 保留 | |
| 背景色決定填不填背景；目的位址、列距、兩種顏色不影響路徑 | ghidra 0x4EA70-0x4EA72, 0x4EAAB-0x4EABA, 0x4EACE-0x4EAD3 fd2_blit_glyph_1bpp_with_outline | 保留 | |

## L18-40 23:79bf58d98108

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、19 個呼叫的字形、目的、列距與顏色、指紋 | repo tools/timing/spec.md；run `tools/timing/timing.py` 的 `parse_spec` 讀得出全部內容，逐行與正文相同 | 保留 | |
