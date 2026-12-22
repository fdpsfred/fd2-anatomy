# fd2_paint_cursor_overlay_pattern

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000122dc-000122e1 | src/gfx/rndscene.c:150-151 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測；沒有參數、沒有堆疊框架、不保存暫存器。整個函式的重建版與原版 319 條指令逐條相同（`fndiff.py` differing 0）。`PAINT_AT_CURSOR(dx, dy, 索引)`（第 122-125 行）展開成對 fd2_blit_24x24_at_window_relative_pos（0x126F7，cdecl 3 個 dword 參數，沒有回傳值）的呼叫：由右而左推入索引、`[0x53AB5]`（fixup 指向 data_fd2_battle_cursor_world_y）加 dy、`[0x53AB1]`（data_fd2_battle_cursor_world_x）加 dx，之後 `ADD ESP,0xC`；兩個座標全域每次呼叫都重讀，所以巨集直接寫全域而不經區域變數。函式裡沒有迴圈、亂數或 I/O |
| 000122e6-000122f7 | src/gfx/rndscene.c:152-156 | 行為相同 | `CMP dword ptr [0x51A83],1`（data_fd2_battle_cursor_overlay_mode）／`JNZ 0x122FC` 是與 `CURSOR_OVERLAY_CURSOR_ONLY` 的相等比較。每個模式都直接比較記憶體中的全域，所以寫成 if 串；switch 會先把值載入暫存器。相等時推入 `CURSOR_SPRITE_BRACKETS`（0）與 y，`JMP 0x12376` 進入共用尾段推入 x、呼叫、清堆疊、返回 |
| 000122fc-00012307 | src/gfx/rndscene.c:157-158 | 行為相同 | 與 `CURSOR_OVERLAY_AREA_0`（2）的相等比較，不等跳到 0x12309；相等時推入 `CURSOR_SPRITE_BOX`（1）後 `JMP 0x122F1`，經上一段的尾段畫在游標格 |
| 00012309-00012384 | src/gfx/rndscene.c:159-164 | 行為相同 | 與 `CURSOR_OVERLAY_AREA_1`（3）的相等比較，不等跳到 0x12385；相等時依序畫 5 格：(0,0) 索引 0xE、(0,−1) 索引 2、(−1,0) 索引 3、(+1,0) 索引 4、(0,+1) 索引 5，位移以 `DEC EAX`／`INC EAX` 算出，次序與索引都和 src/ 逐列相同。0x1236F、0x12376、0x1237C 是其他模式跳進來共用的尾段，0x12384 `RET` 不帶 byte 數 |
| 00012385-000124b3 | src/gfx/rndscene.c:165-178 | 行為相同 | 與 `CURSOR_OVERLAY_AREA_2`（4）的相等比較，不等跳到 0x124B8；相等時依序畫 13 格：(0,0) 1、(0,−2) 2、(−2,0) 3、(+2,0) 4、(0,+2) 5、(−1,−1) 6、(+1,−1) 7、(−1,+1) 8、(+1,+1) 9、(0,−1) 0xA、(−1,0) 0xB、(+1,0) 0xC、(0,+1) 0xD，位移 2 以 `SUB EAX,2`／`ADD EAX,2` 算出；最後一格推入 0xD 後 `JMP 0x1236F` 共用 y+1、x 的尾段。次序與索引都和 src/ 逐列相同 |
| 000124b8-000126cb | src/gfx/rndscene.c:179-200 | 行為相同 | 與 `CURSOR_OVERLAY_AREA_3`（5）的相等比較，不等跳到 0x126D0；相等時依序畫 21 格：(0,0) 1、(0,−3) 2、(−3,0) 3、(+3,0) 4、(0,+3) 5、(−1,−2) 6、(−2,−1) 6、(+1,−2) 7、(+2,−1) 7、(−1,+2) 8、(−2,+1) 8、(+1,+2) 9、(+2,+1) 9、(0,−2) 0xA、(−2,0) 0xB、(+2,0) 0xC、(0,+2) 0xD、(−1,−1) 0xF、(+1,−1) 0x10、(−1,+1) 0x11、(+1,+1) 0x12；最後一格推完三個參數後 `JMP 0x1237C`。次序與索引都和 src/ 逐列相同；距離 1 的 4 個軸線格沒有呼叫 |
| 000126d0-000126f6 | src/gfx/rndscene.c:201-206 | 行為相同 | 與 `CURSOR_OVERLAY_CLEAR_MARK`（6）的相等比較，不等（0 或大於 6）跳到 0x126F6 `RET`，什麼都不做。相等時 EAX = `[0x53AB5]` × `[0x53AC1]`（data_fd2_battle_map_width_tiles，`IMUL` 只取低 32 位元，號性不影響）+ `[0x53AB1]`，EDX = `[0x53A51]`（data_fd2_battle_tile_map_ptr），`MOV byte ptr [EDX+EAX*4+7],0`：7 是 `tiles`（+4）加 `range_mark`（+3），寫一個 byte；沒有邊界檢查，src/ 也沒有 |
