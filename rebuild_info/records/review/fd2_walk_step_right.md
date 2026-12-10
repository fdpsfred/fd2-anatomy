# fd2_walk_step_right

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013315-0001331a | src/anim/aniwalk.c:357-358 | 行為相同 | 編譯器序言 `PUSH 0x38`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數，沒有回傳值 |
| 0001331f-00013323 | src/anim/aniwalk.c:357-364 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0xC`。三個區域變數放在堆疊：原版 frame 在 `[ESP]`、pos_x 在 `[ESP+4]`、view_shift 在 `[ESP+8]`；重建版同樣是三個 dword、同樣的指令，只有位移不同（pos 在 `[ESP]`、view_shift 在 `[ESP+4]`、frame 在 `[ESP+8]`），三者互不重疊、都不以位址傳出，行為相同 |
| 00013326-00013328 | src/anim/aniwalk.c:366-367 | 行為相同 | scroll_step（EDI）清 0，並把同一個 0 存進 view_shift |
| 0001332c-00013340 | src/anim/aniwalk.c:368 | 行為相同 | 入口 +4 的 char_idx 乘 0x50（左移 2、加回、左移 4）後加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）得 unit（ESI） |
| 00013342-00013345 | src/anim/aniwalk.c:369 | 行為相同 | `MOVZX` 讀 `unit->pos_x`（+0，uint8）零擴展後存進 pos_x |
| 00013349 | src/anim/aniwalk.c:370 | 行為相同 | `unit->facing`（+3）寫入 byte 3（`FACING_RIGHT`） |
| 0001334d | src/anim/aniwalk.c:371 | 行為相同 | view_src_offset（EBP）= 0x8088（`WORK_AREA_VIEW_OFFSET`） |
| 00013352 | src/anim/aniwalk.c:372 | 行為相同 | `data_fd2_battle_walk_anim_x_scroll_offset`（0x53B07）寫入 dword 0（用 EDI 中的 0） |
| 00013358-00013374 | src/anim/aniwalk.c:374-378 | 行為相同 | pos_x 減 `data_fd2_battle_view_window_origin_x`（0x53AA9）後與 0xA 比較，`JLE` 是有號比較：差值 ≤ 10 走 else；src/ 寫 `(int)(…) > (int)(BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1)`（13 − 2 − 1 = 10），同為有號。接著 `data_fd2_battle_map_width_tiles`（0x53AC1）減 `data_fd2_battle_view_window_width_tiles`（0x51A87）與視窗原點 X 比較，相等（`JZ`）走 else；`&&` 的短路順序與原版相同 |
| 00013376-00013383 | src/anim/aniwalk.c:379-380 | 行為相同 | scroll_step = 4（`WALK_STEP_PIXELS_PER_FRAME`）、view_shift = 1，跳過 else |
| 00013385 | src/anim/aniwalk.c:382 | 行為相同 | else：`INC` `data_fd2_battle_cursor_screen_x`（0x53AB9） |
| 0001338b-00013392 | src/anim/aniwalk.c:385 | 行為相同 | frame = 1 後跳到迴圈條件（0x133CC）；本體固定執行 6 次 |
| 00013394 | src/anim/aniwalk.c:408 | 行為相同 | 兩個分支會合處：呼叫 fd2_composite_all_chars_overlay（0x127A9） |
| 00013399 | src/anim/aniwalk.c:409 | 行為相同 | view_src_offset 加 scroll_step（EBP += EDI） |
| 0001339b-000133c1 | src/anim/aniwalk.c:410-412 | 行為相同 | 依序推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 view_src_offset（EBP）、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0），`ADD ESP,0x18` 由呼叫者清除 6 個參數；參數順序與 src/ 相同，沒有回傳值 |
| 000133c4 | src/anim/aniwalk.c:413 | 行為相同 | 呼叫 fd2_wait_one_bios_tick（0x13460） |
| 000133c9-000133d0 | src/anim/aniwalk.c:385 | 行為相同 | `frame++` 後與 7（`WALK_STEP_FRAME_COUNT + 1`）比較，`JGE` 是有號比較、成立時離開；frame 取 1～6，共 6 次 |
| 000133d2-000133db | src/anim/aniwalk.c:386 | 行為相同 | 推入入口 +4 的 char_idx，呼叫 fd2_tick_walk_step_footstep_sfx（0x2C9EC），`ADD ESP,4` 清除 |
| 000133de | src/anim/aniwalk.c:387 | 行為相同 | 呼叫 fd2_update_palette_cycle_anim（0x4DFCC），沒有參數，回傳值不用 |
| 000133e3-000133e6 | src/anim/aniwalk.c:388 | 行為相同 | frame 的低 byte 寫入 `unit->walk_phase`（+4） |
| 000133e9 | src/anim/aniwalk.c:389 | 行為相同 | 呼叫 fd2_tick_chapter_palette_animation（0x1297D） |
| 000133ee | src/anim/aniwalk.c:390 | 行為相同 | `data_fd2_battle_compose_walk_step_sub_pixel_offset`（0x53AF5）加 scroll_step（EDI） |
| 000133f4-000133f8 | src/anim/aniwalk.c:391 | 行為相同 | `data_fd2_battle_walk_anim_x_scroll_offset`（0x53B07）加 view_shift（0 或 1） |
| 000133fe-00013400 | src/anim/aniwalk.c:394 | 行為相同 | `TEST EDI,EDI`／`JNZ`：scroll_step 為 0 走第一個分支，不為 0 跳到 0x1342F |
| 00013402-0001342a | src/anim/aniwalk.c:395-399 | 行為相同 | 不捲動：依序推入視窗原點 Y（0x53AAD）、原點 X（0x53AA9）、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 0x8088，呼叫 fd2_composite_battle_tile_map（0x11EEE），`ADD ESP,0x18` 清除，跳回 0x13394。0x13412 起的後兩個推入與呼叫也是捲動分支跳來共用的一段，兩條路徑推入的值相同 |
| 0001342f-0001343f | src/anim/aniwalk.c:402-406 | 行為相同 | 捲動：推入視窗原點 Y、原點 X、8（`BATTLE_VIEW_ROWS`）、0xE（`BATTLE_VIEW_COLS + 1`）後跳到 0x13412 共用其餘的推入與呼叫；只有欄數與不捲動時不同 |
| 00013441-00013449 | src/anim/aniwalk.c:416-417 | 行為相同 | 迴圈結束：pos_x 加 1，低 byte 寫回 `unit->pos_x`（+0） |
| 0001344b-0001344f | src/anim/aniwalk.c:418 | 行為相同 | 視窗原點 X（0x53AA9）加 view_shift（0 或 1） |
| 00013455 | src/anim/aniwalk.c:419 | 行為相同 | `INC` `data_fd2_battle_cursor_world_x`（0x53AB1） |
| 0001345b | src/anim/aniwalk.c:420-427 | 行為相同 | 共用尾段：跳到 fd2_walk_step_left 的 0x1314F，在那裡把 `unit->walk_phase`、`data_fd2_battle_compose_walk_step_sub_pixel_offset`、`data_fd2_battle_walk_anim_x_scroll_offset` 清為 0，接著循序到 0x13167 呼叫 fd2_check_tile_event_post_action（參數 `data_fd2_battle_cursor_world_x`、`data_fd2_battle_cursor_world_y`、`TILE_EVENT_TRIGGER_STEP_ON`）、釋放框架並 `RET`；跳入時 ESP 是入口 −0x1C、ESI 是 unit，與該函式自己循序到達時相同；src/ 各函式各寫一份相同的敘述，編譯器合併成同一段 |
