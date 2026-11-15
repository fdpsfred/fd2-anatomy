# fd2_scroll_text_screen_up_by_lines

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl，呼叫者 ADD ESP,0x4 清除）：行數；非 0 時只把低 byte 存入 data_fd2_graphics_text_scroll_pending_line_count 並返回，0 時以該全域的值 N 把 data_fd2_graphics_static_bg_buffer_ptr 指向的 0xC0 列 × 0x138 byte 緩衝區循環移動 N 列（第 i 列移到第 i+N 列，原本底部 N 列移到頂端）；沒有回傳值。依據：00024d2e, 00024d33, 00024d35, 00024d39, 00024d41-00024d7e, 00024d98-00024dc7, 00024dc9-00024dde

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是保存 EBX/ESI 後的一般 cdecl 呼叫（malloc、memmove、free）與 `ADD ESP` 清除。依據：00024d22-00024d2d, 00024d4f, 00024d7e, 00024de7

## 時序敏感
- 是：fd2_composite_battle_tile_map 在每次 BIOS tick 改變時呼叫它（0x120A7 比較 tick 後 0x120B1 以 0 呼叫），每次以 memmove 搬動整個 0xC0 列背景緩衝區（暫存 N 列、逐列 0xC0−N 次、放回 N 列），是每個畫格都可能執行的繪圖迴圈。依據：00024d41-00024dde

## 計算類函式
- 否：只做背景緩衝區的列位址計算與記憶體搬移，不計算遊戲數值。依據：00024d41-00024dde

## 痕跡候選
- 無。依據：00024d22

## 只以位址傳出的堆疊實體
- 無：傳給 malloc、memmove、free 的都是值、全域緩衝區位址或 malloc 回傳的暫存區位址，沒有框架內的位址。依據：00024d4e, 00024d7c, 00024d7d, 00024dab, 00024dbb, 00024dd7, 00024dd8, 00024de6
