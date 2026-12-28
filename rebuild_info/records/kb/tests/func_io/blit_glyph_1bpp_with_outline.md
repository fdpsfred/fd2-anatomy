# tests/func_io/blit_glyph_1bpp_with_outline.md

判斷者：agent
commit：7afa7b167

## L3-3 1:ed3ad6d4f2cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式所在的檔案與位址；字形是 16×16 | ghidra 0x4EA2A, 0x4EAC0-0x4EAC7 fd2_blit_glyph_1bpp_with_outline；src src/gfx/blitspr.c:1824-1880 fd2_blit_glyph_1bpp_with_outline | 修改 | 補上原版位址 |
| 背景色的低 byte 不是 0 時先填滿字格 | ghidra 0x4EA5F-0x4EA62, 0x4EA70-0x4EA94 fd2_blit_glyph_1bpp_with_outline | 保留 | |
| 字形編號不是 10 時才畫；點亮的位元畫本體色，下方與左下方寫陰影色 | ghidra 0x4EA96-0x4EA9E, 0x4EAB1-0x4EAB4, 0x4EABA, 0x4EACC-0x4EAD3 fd2_blit_glyph_1bpp_with_outline；src src/include/gfx.h:479 | 保留 | |
| 七個參數都先寫進狀態全域 | ghidra 0x4EA2E-0x4EA62 fd2_blit_glyph_1bpp_with_outline；ghidra 0x627A3 data_fd2_graphics_glyph_blit_state | 保留 | |

## L5-5 1:27f247f1275f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸入與計數規格相同 | repo tests/timing/blit_glyph_1bpp_with_outline.md；run 自寫腳本把兩份規格的呼叫逐一對照：19 個呼叫的字形、目的、列距與顏色都相同，順序也相同 | 修改 | 路徑改成連結 |
| 字模表是遊戲啟動時載入的 FDOTHER.DAT 第 4 筆資源 | ghidra 0x25CCB-0x25CE0 main；ghidra 0x53A75 data_fd2_chinese_font_sheet；data FDOTHER.DAT[4] | 保留 | |
| 顏色照遊戲的引數：對話框是 0xCD、0x4C、0x4A；不填背景的呼叫同樣用 0xCD、0x4C，背景是 0 | ghidra 0x3490A-0x3490E fd2_show_dialog_page_3；ghidra 0x1B58A-0x1B58E, 0x1B5CA-0x1B5CE fd2_render_party_status_overview_content；ghidra 0x1645F-0x16477 fd2_display_dialog_scene | 修改 | 原寫顏色都照對話框的引數、背景 0x4A；有四個案例的背景是 0，那是部隊總覽等畫面的引數 |

## L7-10 4:4cdef8b3f21f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整張字模表 0xE400 bytes、1824 個字形，從原版快照複製 | data FDOTHER.DAT[4]；repo tools/func_io/func_io.py:301-305,354-356；run 自寫腳本讀 FDOTHER.DAT：第 4 筆在檔中 0xB7F7 起，長 0xE400 bytes，等於 1824 × 0x20 | 保留 | |
| 只讀字形編號 × 0x20 起的 0x20 bytes，編號 10 時不讀 | ghidra 0x4EA9B-0x4EAA9, 0x4EAC0-0x4EAC2, 0x4EADF-0x4EAE1 fd2_blit_glyph_1bpp_with_outline | 修改 | 補上編號 10 不讀字模表 |
| 緩衝區 1 清零，只寫不讀；寫入的顏色都不是 0，看得出哪些像素沒有被寫 | ghidra 0x4EA8D, 0x4EACE-0x4EAD3 fd2_blit_glyph_1bpp_with_outline；repo tools/func_io/func_io.py:517-521 | 修改 | 補上顏色都不是 0，這是可以用清零緩衝區的前提 |
| 字格在第 1 列第 1 欄，左邊留一欄給可能落在字格外的陰影 | ghidra 0x4EAB1-0x4EAB3, 0x4EAD0 fd2_blit_glyph_1bpp_with_outline；repo tests/func_io/blit_glyph_1bpp_with_outline.md；run 計算：0x141 = 0x140 + 1，0x1C9 = 0x1C8 + 1 | 修改 | 原寫左下方的陰影落在第 0 欄、第 15 列的陰影落在字格下方一列；案例的字形都沒有點亮最左一欄與最下一列，兩件事都不會發生 |
| 背景 0x4A 的字形；0～9 是內嵌數字，10 只填背景，181 點陣全空；0x140 是螢幕的列距 | ghidra 0x160F5-0x16119 fd2_display_dialog_scene；ghidra 0x34913 fd2_show_dialog_page_3；ghidra 0x4EA9B-0x4EA9E fd2_blit_glyph_1bpp_with_outline；data FDOTHER.DAT[4]；run 自寫腳本解字模表：0～9 是數字的字形，全空的字形只有 181 | 修改 | 補上 181 的結果只看得到背景，以及列距的來源 |
| 背景 0 的字形；10 什麼都不畫；0x1C8 是戰場工作區的列距 | ghidra 0x1B339-0x1B349 fd2_open_party_status_overview_screen；ghidra 0x18C02-0x18C14 fd2_wait_input_with_status_panel_repaint；ghidra 0x4EA70-0x4EA72, 0x4EA9B-0x4EA9E fd2_blit_glyph_1bpp_with_outline；src src/include/gfx.h:47 | 修改 | 補上列距的來源 |

## L12-12 1:995a51a173d2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 19 個案例涵蓋兩條背景路徑、編號 10 的跳過、點亮與不點亮的像素 | ghidra 0x4EA72, 0x4EA9E, 0x4EACC fd2_blit_glyph_1bpp_with_outline；run 自寫腳本數案例與點亮的位元：15 個案例背景 0x4A、4 個背景 0，字形 342、370、557 點亮 42、15、32 個位元 | 保留 | |
| 沒有涵蓋陰影落在字格外：選用的字形都沒有點亮最左一欄；整張字模表沒有字形點亮最下一列 | data FDOTHER.DAT[4]；run 自寫腳本解字模表：選用的字形點亮的欄最小是 1，1824 個字形中 1640 個點亮第 0 欄，點亮第 15 列的有 0 個 | 修改 | 新增：原本沒有寫出未涵蓋的情形 |

## L14-14 1:ccdfa4f3625b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 狀態全域 17 bytes，`bg_color` 只寫不讀，由工具依名稱比對 | ghidra 0x627A3 data_fd2_graphics_glyph_blit_state；ghidra 0x4EA62-0x4EA74 fd2_blit_glyph_1bpp_with_outline；src src/include/gfx.h:533-540；repo tools/func_io/func_io.py:459-479,707-714 | 保留 | 0x627A6 在整個程式中只有 0x4EA62 一處寫入 |
| PUSHAD／POPAD 包住本體，沒有回傳值，不比 EAX | ghidra 0x4EA2D, 0x4EAE3-0x4EAE5 fd2_blit_glyph_1bpp_with_outline；src src/include/gfx.h:696；repo tools/func_io/func_io.py:624-631 | 修改 | 原寫 C 版留在 EAX 的值不同；改成說明原因：原版還原 EAX，C 版的原型允許改變它，不保證相同 |

## L16-95 80:26b74f6551e0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、回傳值不比、19 個案例 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：19 個案例的名稱與呼叫的字形編號、背景色一致，兩個緩衝區的宣告都相同，目的位移與列距符合正文 | 保留 | |
