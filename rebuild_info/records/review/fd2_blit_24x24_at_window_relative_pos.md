# fd2_blit_24x24_at_window_relative_pos

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000126f7-00012702 | src/gfx/blittile.c:33-38 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，`PUSH EBX` 與 `SUB ESP,0x4` 配置一個 dword 區域槽（框架 −8，`tile_offset`）；重建版的 48 條指令與原版逐條相同。本體不使用 EBX：被呼叫的 fd2_tile_blit_24x24_passthrough 是手寫組語函式，header 的 `modify` 含 EBX，所以編譯器在這裡保存。三個參數由堆疊傳入（入口 +4、+8、+0xC），呼叫者以 `ADD ESP,0xc` 清除，沒有回傳值；不讀傳入的暫存器 |
| 00012705-0001270f | src/gfx/blittile.c:40 | 行為相同 | `world_x` 與 `data_fd2_battle_view_window_origin_x`（0x53AA9）以有號比較，`JL` 成立（x < 原點）就返回；src/ 兩邊都轉成 `(int)` 再以 `>=` 比較，等號繼續 |
| 00012715-00012724 | src/gfx/blittile.c:41-42 | 行為相同 | 原點 x 加 `data_fd2_battle_view_window_width_tiles`（0x51A87），和 <= `world_x`（`JLE`，有號）就返回；src/ 以 uint32 相加再轉 `(int)`，低 32 位元與 `ADD` 相同，x = 原點 + 寬時不畫 |
| 0001272a-00012734 | src/gfx/blittile.c:43 | 行為相同 | `world_y` 與 `data_fd2_battle_view_window_origin_y`（0x53AAD）的同一種有號比較，`JL` 成立就返回，等號繼續 |
| 00012736-00012745 | src/gfx/blittile.c:44-45 | 行為相同 | 原點 y 加 `data_fd2_battle_view_window_height_tiles`（0x51A8B），和 <= `world_y`（`JLE`，有號）就返回。四個條件的求值順序相同，都沒有副作用 |
| 00012747-00012765 | src/gfx/blittile.c:50 | 行為相同 | (`world_y` − 原點 y) 以移位與加減分解乘 0x2AC0：×5、×4 減 1 得 ×19、×64、×9；src/ 依序乘 `TILE_SIZE`（24）與 `WORK_AREA_PITCH`（0x1C8），24 × 0x1C8 = 0x2AC0。只取低 32 位元，有號與無號的結果相同；此時差值在 0 到視窗高 − 1 之間 |
| 00012767-00012776 | src/gfx/blittile.c:51 | 行為相同 | (`world_x` − 原點 x) 以 `IMUL EDX,EDX,0x18` 乘 `TILE_SIZE`，加上列位移，存進框架 −8 的 `tile_offset` |
| 00012779-00012783 | src/gfx/blittile.c:55-56 | 行為相同 | 讀 `data_fd2_cursor_highlight_sprite_sheet_ptr`（0x53A4D）與第 3 個參數，`ADD EDX,[EDX+EAX*4+0x6]` 以 dword 讀位移表第 `sprite_idx` 項並加回表起點；src/ 的 `sheet + 6 + (int)sprite_idx * 4` 是同一個位址，`int32` 讀取沒有擴展。索引沒有範圍檢查，兩邊相同；轉成 `(int)` 只影響指令選擇，乘 4 後的低 32 位元相同 |
| 00012787-000127a1 | src/gfx/blittile.c:58-61 | 行為相同 | 依序推入 `WORK_AREA_PITCH`（0x1C8）、目的位址（`data_fd2_graphics_work_area_ptr`（0x53A49）＋ `tile_offset` ＋ `WORK_AREA_VIEW_OFFSET`（0x8088））與 sprite 位址，`CALL fd2_tile_blit_24x24_passthrough`（0x4DEDA）後 `ADD ESP,0xc`；參數順序與原型 `(src, dst, stride)` 相符。0x12791 在推入一個參數之後讀 [ESP+4]，即 `tile_offset` |
| 000127a4-000127a8 | src/gfx/blittile.c:62-63 | 行為相同 | 四個條件不成立的跳躍目標也是這裡：釋放區域槽、還原 EBX、`RET`；兩條路徑都沒有寫入全域 |
