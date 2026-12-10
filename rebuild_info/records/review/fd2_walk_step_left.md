# fd2_walk_step_left

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001300d-00013012 | src/anim/aniwalk.c:170-171 | 行為相同 | 編譯器序言 `PUSH 0x38`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數，沒有回傳值 |
| 00013017-0001301b | src/anim/aniwalk.c:170-177 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0xC`。三個區域變數放在堆疊：原版 pos_x 在 `[ESP]`、frame 在 `[ESP+4]`、view_shift 在 `[ESP+8]`；重建版同樣是三個 dword、同樣的指令，只有位移不同（pos 在 `[ESP]`、view_shift 在 `[ESP+4]`、frame 在 `[ESP+8]`），三者互不重疊、都不以位址傳出，行為相同 |
| 0001301e-00013020 | src/anim/aniwalk.c:179-180 | 行為相同 | scroll_step（EBP）清 0，並把同一個 0 存進 view_shift |
| 00013024-00013038 | src/anim/aniwalk.c:181 | 行為相同 | 入口 +4 的 char_idx 乘 0x50（左移 2、加回、左移 4）後加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）得 unit（ESI） |
| 0001303a-0001303d | src/anim/aniwalk.c:182 | 行為相同 | `MOVZX` 讀 `unit->pos_x`（+0，uint8）零擴展後存進 pos_x |
| 00013040 | src/anim/aniwalk.c:183 | 行為相同 | `unit->facing`（+3）寫入 byte 1（`FACING_LEFT`） |
| 00013044 | src/anim/aniwalk.c:184 | 行為相同 | view_src_offset（EDI）= 0x8088（`WORK_AREA_VIEW_OFFSET`） |
| 00013049 | src/anim/aniwalk.c:185 | 行為相同 | `data_fd2_battle_walk_anim_x_scroll_offset`（0x53B07）寫入 dword 6（`WALK_STEP_FRAME_COUNT`） |
| 00013053-00013065 | src/anim/aniwalk.c:187-189 | 行為相同 | pos_x 減 `data_fd2_battle_view_window_origin_x`（0x53AA9）後與 2（`BATTLE_CURSOR_SCROLL_MARGIN`）比較，`JGE` 是有號比較：差值 ≥ 2 走 else；src/ 寫 `(int)(…) < (int)…`，同為有號。接著視窗原點 X 與 0 比較，等於 0（`JZ`）走 else；`&&` 的短路順序與原版相同 |
| 00013067-00013074 | src/anim/aniwalk.c:190-191 | 行為相同 | scroll_step = 0xFFFFFFFC（−4）、view_shift = 0xFFFFFFFF（−1），跳過 else |
| 00013076 | src/anim/aniwalk.c:193 | 行為相同 | else：`DEC` `data_fd2_battle_cursor_screen_x`（0x53AB9），32 位元 |
| 0001307c-00013084 | src/anim/aniwalk.c:196 | 行為相同 | frame = 1 後跳到迴圈條件（0x1312C）；本體固定執行 6 次 |
| 00013089-00013092 | src/anim/aniwalk.c:197 | 行為相同 | 推入入口 +4 的 char_idx，呼叫 fd2_tick_walk_step_footstep_sfx（0x2C9EC），`ADD ESP,4` 清除 |
| 00013095 | src/anim/aniwalk.c:198 | 行為相同 | 呼叫 fd2_update_palette_cycle_anim（0x4DFCC），沒有參數，回傳值不用 |
| 0001309a-0001309e | src/anim/aniwalk.c:199 | 行為相同 | frame 的低 byte 寫入 `unit->walk_phase`（+4） |
| 000130a1 | src/anim/aniwalk.c:200 | 行為相同 | 呼叫 fd2_tick_chapter_palette_animation（0x1297D） |
| 000130a6 | src/anim/aniwalk.c:201 | 行為相同 | `data_fd2_battle_compose_left_edge_clip_offset`（0x53AED）寫入 dword 0x18（`TILE_SIZE`） |
| 000130b0 | src/anim/aniwalk.c:202 | 行為相同 | `data_fd2_battle_compose_walk_step_sub_pixel_offset`（0x53AF5）加 scroll_step（EBP），32 位元 |
| 000130b6-000130ba | src/anim/aniwalk.c:203 | 行為相同 | `data_fd2_battle_walk_anim_x_scroll_offset`（0x53B07）加 view_shift（0 或 −1），32 位元加法 |
| 000130c0-000130e6 | src/anim/aniwalk.c:205-209 | 行為相同 | 依序推入視窗原點 Y（0x53AAD）、原點 X 減 1（`DEC EAX`）、8（`BATTLE_VIEW_ROWS`）、0xE（`BATTLE_VIEW_COLS + 1`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 0x8070（`WORK_AREA_VIEW_OFFSET - TILE_SIZE`），呼叫 fd2_composite_battle_tile_map（0x11EEE），`ADD ESP,0x18` 清除；捲動與否都走這一段 |
| 000130e9 | src/anim/aniwalk.c:210 | 行為相同 | `data_fd2_battle_compose_left_edge_clip_offset`（0x53AED）寫回 dword 0 |
| 000130f3 | src/anim/aniwalk.c:211 | 行為相同 | 呼叫 fd2_composite_all_chars_overlay（0x127A9） |
| 000130f8 | src/anim/aniwalk.c:212 | 行為相同 | view_src_offset 加 scroll_step（EDI += EBP） |
| 000130fa-00013120 | src/anim/aniwalk.c:213-215 | 行為相同 | 依序推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 view_src_offset（EDI）、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0），`ADD ESP,0x18` 由呼叫者清除 6 個參數；參數順序與 src/ 相同，沒有回傳值 |
| 00013123 | src/anim/aniwalk.c:216 | 行為相同 | 呼叫 fd2_wait_one_bios_tick（0x13460） |
| 00013128-00013131 | src/anim/aniwalk.c:196 | 行為相同 | `frame++` 後與 7（`WALK_STEP_FRAME_COUNT + 1`）比較，`JL` 是有號比較、成立時回到本體；frame 取 1～6，共 6 次 |
| 00013137-0001313d | src/anim/aniwalk.c:219-220 | 行為相同 | pos_x 減 1，低 byte 寫回 `unit->pos_x`（+0） |
| 0001313f-00013143 | src/anim/aniwalk.c:221 | 行為相同 | 視窗原點 X（0x53AA9）加 view_shift（0 或 −1） |
| 00013149 | src/anim/aniwalk.c:222 | 行為相同 | `DEC` `data_fd2_battle_cursor_world_x`（0x53AB1） |
| 0001314f | src/anim/aniwalk.c:223 | 行為相同 | `unit->walk_phase`（+4）寫入 byte 0；這裡也是 fd2_walk_step_right 在 0x1345B 跳入的位置（ESP 與 ESI 相同） |
| 00013153 | src/anim/aniwalk.c:224 | 行為相同 | `data_fd2_battle_compose_walk_step_sub_pixel_offset`（0x53AF5）寫入 dword 0 |
| 0001315d | src/anim/aniwalk.c:225 | 行為相同 | `data_fd2_battle_walk_anim_x_scroll_offset`（0x53B07）寫入 dword 0 |
| 00013167-0001317a | src/anim/aniwalk.c:227-229 | 行為相同 | 依序推入 0（`TILE_EVENT_TRIGGER_STEP_ON`）、`data_fd2_battle_cursor_world_y`（0x53AB5）、`data_fd2_battle_cursor_world_x`（0x53AB1），呼叫 fd2_check_tile_event_post_action（0x13A44），`ADD ESP,0xC` 清除 3 個參數；0x13167 也是 fd2_walk_step_down 在 0x13008 跳入的位置，四個走步函式最後都執行這一段，src/ 各寫一份 |
| 0001317d-00013184 | src/anim/aniwalk.c:230 | 行為相同 | 釋放 0xC bytes 的區域變數，還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
