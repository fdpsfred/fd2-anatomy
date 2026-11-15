# fd2_execute_aoe_spell_with_caster_portrait_radial_scatter

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫）：散布中心 X，存在 ESI，兩次以第 6 個參數傳給 fd2_scatter_sprite_around_origin_with_random_offset。依據：00021be4, 00021c5d, 00021d88
- 第 2 個堆疊參數（入口 ESP +8）：散布中心 Y，存在 EDI，兩次以第 7 個參數傳給 fd2_scatter_sprite_around_origin_with_random_offset。依據：00021beb, 00021c5c, 00021d87
- 第 3 個堆疊參數（入口 ESP +0xC）：要繪製的精靈在 `data_fd2_resource_portrait_sheet_ptr` 精靈表位移表中的索引，取出的精靈資料當每個散布點的重新著色遮罩。依據：00021c07, 00021c0e, 00021c14
- 第 4 個堆疊參數（入口 ESP +0x10）：散布半徑上限，存在 EBP，兩次以第 1 個參數傳給 fd2_scatter_sprite_around_origin_with_random_offset。依據：00021bf2, 00021c71, 00021d9c
- 第 5 個堆疊參數（入口 ESP +0x14）：動畫畫格總數，與 byte 畫格計數做有號比較，達到即結束。依據：00021c3e, 00021c45
- 第 6 個堆疊參數（入口 ESP +0x18）：同時存在的精靈數上限，使用中精靈數未達它時每畫格多散布一個；函式本身不檢查它是否超過框架陣列容量。依據：00021c53, 00021c5a
- 第 7 個堆疊參數（入口 ESP +0x1C）：工作區背景備份的位址，每畫格以 memmove 的 src 整段 0x25680 byte 還原到 [0x53A49] 工作區。依據：00021c81, 00021c86, 00021c93

## 手寫組語函式
- 否：入口是 `PUSH 0x13C` 加 `CALL __CHK` 的編譯器序言，接著保存四個暫存器並 `SUB ESP,0x10C` 配置框架，呼叫都以 cdecl 推入後 `ADD ESP` 清除，結尾的 POP/RET 也被 fd2_render_filled_circle_band_anim 以 Watcom 結尾合併共用。依據：00021bd0-00021bde, 00021c77, 00021da7, 00021dad

## 時序敏感
- 是：每個畫格整段還原 0x25680 byte 工作區、對每個使用中精靈呼叫逐像素的 fd2_blit_palette_remap_with_sprite_mask、再把 312×192 的戰場視窗複製到 VGA 畫面，之後才 fd2_delay_ms(10)，每格的指令數直接加在動畫的畫格時間上。依據：00021c81-00021c93, 00021cac-00021d15, 00021d17-00021d3b, 00021c25-00021c27

## 計算類函式
- 否：只做精靈座標的上移、畫面範圍判斷與繪製，隨機散布由 callee 計算，不計算遊戲數值。依據：00021cc2-00021ce1, 00021d6c-00021d85

## 痕跡候選
- 沒有呼叫者：沒有 CALL 或其他參考指向入口 0x21BD0（Ghidra 對入口沒有任何參考）。依據：00021bd0
- 本函式的結尾 0x21DAD 起的 POP EBP/EDI/ESI/EBX、RET 被 fd2_render_filled_circle_band_anim 在 0x220FF 以 `JGE 0x21DAD` 跳入共用。依據：00021dad, 000220ff
- 框架陣列的容量是 int16 陣列各 50 項（0x64 byte）、byte 陣列 0x34 byte，槽索引是使用中精靈數，只受第 6 個參數限制，沒有陣列長度的檢查。依據：00021c4b-00021c5a, 00021c70

## 只以位址傳出的堆疊實體
- 框架 −0x11C 起 0x64 byte 的 int16 陣列（50 個精靈槽的 Y 座標）：位址以第 4 個參數傳給 fd2_scatter_sprite_around_origin_with_random_offset（0x21C66 `LEA EDX,[ESP+0xC]`、0x21D91 `LEA EAX,[ESP+0xC]`），本函式另以索引直接讀寫。依據：00021c66, 00021d91, 00021c72, 00021d9d
- 框架 −0xB8 起 0x64 byte 的 int16 陣列（50 個精靈槽的 X 座標）：位址以第 3 個參數傳給 fd2_scatter_sprite_around_origin_with_random_offset（0x21C6B `LEA EDX,[ESP+0x74]`、0x21D96 `LEA EAX,[ESP+0x74]`），本函式另以索引直接讀。依據：00021c6b, 00021d96, 00021c72, 00021d9d
- 框架 −0x54 起 0x34 byte 的 byte 陣列（每個精靈槽的上升速度）：位址以第 5 個參數傳給 fd2_scatter_sprite_around_origin_with_random_offset（0x21C5E `LEA EDX,[ESP+0xD0]`、0x21D89 `LEA EAX,[ESP+0xD0]`），本函式另以索引直接讀。依據：00021c5e, 00021d89, 00021c72, 00021d9d
