# fd2_walk_step_up

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013185-0001318a | src/anim/aniwalk.c:258-259 | 行為相同 | 編譯器序言 `PUSH 0x38`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數，沒有回傳值 |
| 0001318f-00013193 | src/anim/aniwalk.c:258-265 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0xC`。三個區域變數放在堆疊：原版 frame 在 `[ESP]`、pos_y 在 `[ESP+4]`、view_shift 在 `[ESP+8]`；重建版同樣是三個 dword、同樣的指令，只有位移不同（pos 在 `[ESP]`、view_shift 在 `[ESP+4]`、frame 在 `[ESP+8]`），三者互不重疊、都不以位址傳出，行為相同 |
| 00013196-00013198 | src/anim/aniwalk.c:267-268 | 行為相同 | scroll_step（EBP）清 0，並把同一個 0 存進 view_shift |
| 0001319c-000131b0 | src/anim/aniwalk.c:269 | 行為相同 | 入口 +4 的 char_idx 乘 0x50（左移 2、加回、左移 4）後加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）得 unit（ESI） |
| 000131b2-000131b6 | src/anim/aniwalk.c:270 | 行為相同 | `MOVZX` 讀 `unit->pos_y`（+1，uint8）零擴展後存進 pos_y |
| 000131ba | src/anim/aniwalk.c:271 | 行為相同 | `unit->facing`（+3）寫入 byte 2（`FACING_UP`） |
| 000131be | src/anim/aniwalk.c:272 | 行為相同 | view_src_offset（EDI）= 0x8088（`WORK_AREA_VIEW_OFFSET`） |
| 000131c3-000131d8 | src/anim/aniwalk.c:274-278 | 行為相同 | `data_fd2_battle_view_window_origin_y`（0x53AAD）與 0 比較：不為 0 時 `data_fd2_battle_walk_anim_y_scroll_rows`（0x53B0B）寫入 dword 6（`WALK_STEP_FRAME_COUNT`），為 0 時寫入 0（用 EBP 中的 0）；兩個分支的先後與 src/ 相同 |
| 000131de-000131f4 | src/anim/aniwalk.c:280-282 | 行為相同 | 重新讀出 pos_y，減視窗原點 Y 後與 2（`BATTLE_CURSOR_SCROLL_MARGIN`）比較，`JGE` 是有號比較：差值 ≥ 2 走 else；接著視窗原點 Y 與 0 比較，等於 0（`JZ`）走 else；`&&` 的短路順序與原版相同 |
| 000131f6-00013203 | src/anim/aniwalk.c:283-284 | 行為相同 | scroll_step = 0xFFFFF8E0（−0x720，−(4 × 0x1C8)）、view_shift = 0xFFFFFFFF（−1），跳過 else |
| 00013205 | src/anim/aniwalk.c:286 | 行為相同 | else：`DEC` `data_fd2_battle_cursor_screen_y`（0x53ABD） |
| 0001320b-00013212 | src/anim/aniwalk.c:289 | 行為相同 | frame = 1 後跳到迴圈條件（0x13274）；本體固定執行 6 次 |
| 00013214-00013239 | src/anim/aniwalk.c:310-314 | 行為相同 | 視窗原點 Y 為 0 的分支（從 0x132AD 跳來）：依序推入視窗原點 Y（0x53AAD，此時是 0）、原點 X（0x53AA9）、9（`BATTLE_VIEW_ROWS + 1`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 0x8088，呼叫 fd2_composite_battle_tile_map（0x11EEE），`ADD ESP,0x18` 清除；src/ 傳的同樣是全域的值 |
| 0001323c | src/anim/aniwalk.c:317 | 行為相同 | 兩個分支會合處：呼叫 fd2_composite_all_chars_overlay（0x127A9） |
| 00013241 | src/anim/aniwalk.c:318 | 行為相同 | view_src_offset 加 scroll_step（EDI += EBP） |
| 00013243-00013269 | src/anim/aniwalk.c:319-321 | 行為相同 | 依序推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 view_src_offset（EDI）、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0），`ADD ESP,0x18` 由呼叫者清除 6 個參數；參數順序與 src/ 相同，沒有回傳值 |
| 0001326c | src/anim/aniwalk.c:322 | 行為相同 | 呼叫 fd2_wait_one_bios_tick（0x13460） |
| 00013271-00013278 | src/anim/aniwalk.c:289 | 行為相同 | `frame++` 後與 7（`WALK_STEP_FRAME_COUNT + 1`）比較，`JGE` 是有號比較、成立時離開；frame 取 1～6，共 6 次 |
| 0001327a-00013283 | src/anim/aniwalk.c:290 | 行為相同 | 推入入口 +4 的 char_idx，呼叫 fd2_tick_walk_step_footstep_sfx（0x2C9EC），`ADD ESP,4` 清除 |
| 00013286 | src/anim/aniwalk.c:291 | 行為相同 | 呼叫 fd2_update_palette_cycle_anim（0x4DFCC），沒有參數，回傳值不用 |
| 0001328b-0001328e | src/anim/aniwalk.c:292 | 行為相同 | frame 的低 byte 寫入 `unit->walk_phase`（+4） |
| 00013291 | src/anim/aniwalk.c:293 | 行為相同 | 呼叫 fd2_tick_chapter_palette_animation（0x1297D） |
| 00013296 | src/anim/aniwalk.c:294 | 行為相同 | `data_fd2_battle_compose_walk_step_sub_pixel_offset`（0x53AF5）加 scroll_step（EBP） |
| 0001329c-000132a0 | src/anim/aniwalk.c:295 | 行為相同 | `data_fd2_battle_walk_anim_y_scroll_rows`（0x53B0B）加 view_shift（0 或 −1） |
| 000132a6-000132ad | src/anim/aniwalk.c:297 | 行為相同 | 視窗原點 Y（0x53AAD）與 0 比較：等於 0（`JZ`）跳到 0x13214 的 else 分支，不為 0 循序進入 if 分支 |
| 000132b3 | src/anim/aniwalk.c:299 | 行為相同 | `data_fd2_battle_compose_parallax_scroll_y_rows`（0x53AF1）寫入 dword 0x18（`TILE_SIZE`） |
| 000132bd-000132e3 | src/anim/aniwalk.c:300-305 | 行為相同 | 依序推入視窗原點 Y 減 1（`DEC EAX`）、原點 X（0x53AA9）、9（`BATTLE_VIEW_ROWS + 1`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 0x55C8（`WORK_AREA_VIEW_OFFSET - TILE_SIZE * WORK_AREA_PITCH`），呼叫 fd2_composite_battle_tile_map（0x11EEE），`ADD ESP,0x18` 清除 |
| 000132e6-000132f0 | src/anim/aniwalk.c:306 | 行為相同 | `data_fd2_battle_compose_parallax_scroll_y_rows`（0x53AF1）寫回 dword 0，跳到會合處 0x1323C |
| 000132f5-000132fd | src/anim/aniwalk.c:325-326 | 行為相同 | 迴圈結束：pos_y 減 1，低 byte 寫回 `unit->pos_y`（+1） |
| 00013300-00013304 | src/anim/aniwalk.c:327 | 行為相同 | 視窗原點 Y（0x53AAD）加 view_shift（0 或 −1） |
| 0001330a | src/anim/aniwalk.c:328 | 行為相同 | `DEC` `data_fd2_battle_cursor_world_y`（0x53AB5） |
| 00013310 | src/anim/aniwalk.c:329-336 | 行為相同 | 共用尾段：跳到 fd2_walk_step_down 的 0x12FF0，在那裡把 `unit->walk_phase`、`data_fd2_battle_compose_walk_step_sub_pixel_offset`、`data_fd2_battle_walk_anim_y_scroll_rows` 清為 0，再經 0x13008 跳到 0x13167 呼叫 fd2_check_tile_event_post_action（參數 `data_fd2_battle_cursor_world_x`、`data_fd2_battle_cursor_world_y`、`TILE_EVENT_TRIGGER_STEP_ON`）、釋放框架並 `RET`；跳入時 ESP 是入口 −0x1C、ESI 是 unit，與該函式自己循序到達時相同；src/ 各函式各寫一份相同的敘述，編譯器合併成同一段 |
