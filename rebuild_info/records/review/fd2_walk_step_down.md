# fd2_walk_step_down

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012eaa-00012eaf | src/anim/aniwalk.c:75-76 | 行為相同 | 編譯器序言 `PUSH 0x38`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數，沒有回傳值 |
| 00012eb4-00012eb8 | src/anim/aniwalk.c:75-82 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0xC`。三個區域變數放在堆疊：原版 frame 在 `[ESP]`、pos_y 在 `[ESP+4]`、view_shift 在 `[ESP+8]`；重建版同樣是三個 dword、同樣的指令，只有位移不同（pos 在 `[ESP]`、view_shift 在 `[ESP+4]`、frame 在 `[ESP+8]`），三者互不重疊、都不以位址傳出，行為相同 |
| 00012ebb-00012ebd | src/anim/aniwalk.c:84-85 | 行為相同 | scroll_step（EDI）清 0，並把同一個 0 存進 view_shift；兩個 32 位元的指定 |
| 00012ec1-00012ed5 | src/anim/aniwalk.c:86 | 行為相同 | 入口 +4 的 char_idx 乘 0x50（左移 2、加回、左移 4，`sizeof(runtime_char)`）後加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）得 unit（ESI）；指標加索引，不檢查範圍 |
| 00012ed7-00012edb | src/anim/aniwalk.c:87 | 行為相同 | `MOVZX` 讀 `unit->pos_y`（+1，uint8）零擴展後存進 pos_y；EAX 留著同一個值給下面的比較用 |
| 00012edf | src/anim/aniwalk.c:88 | 行為相同 | `unit->facing`（+3）寫入 byte 0（`FACING_DOWN`） |
| 00012ee3 | src/anim/aniwalk.c:89 | 行為相同 | view_src_offset（EBP）= 0x8088（`WORK_AREA_VIEW_OFFSET`） |
| 00012ee8 | src/anim/aniwalk.c:90 | 行為相同 | `data_fd2_battle_walk_anim_y_scroll_rows`（0x53B0B）寫入 dword 0（用 EDI 中的 0） |
| 00012eee-00012f0a | src/anim/aniwalk.c:92-96 | 行為相同 | pos_y 減 `data_fd2_battle_view_window_origin_y`（0x53AAD）後與 5 比較，`JLE` 是有號比較：差值 ≤ 5 走 else；src/ 寫 `(int)(…) > (int)(BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1)`（8 − 2 − 1 = 5），同為有號。接著 `data_fd2_battle_map_height_tiles`（0x53AC5）減 `data_fd2_battle_view_window_height_tiles`（0x51A8B）與視窗原點 Y 比較，相等（`JZ`）走 else；`&&` 的短路順序與原版相同 |
| 00012f0c-00012f19 | src/anim/aniwalk.c:97-98 | 行為相同 | scroll_step = 0x720（4 × 0x1C8）、view_shift = 1，跳過 else |
| 00012f1b | src/anim/aniwalk.c:100 | 行為相同 | else：`INC` `data_fd2_battle_cursor_screen_y`（0x53ABD），32 位元 |
| 00012f21-00012f28 | src/anim/aniwalk.c:103 | 行為相同 | frame = 1 後跳到迴圈條件（0x12F62）；條件對常數恆先成立，本體固定執行 6 次 |
| 00012f2a | src/anim/aniwalk.c:126 | 行為相同 | 兩個分支會合處：呼叫 fd2_composite_all_chars_overlay（0x127A9），沒有參數 |
| 00012f2f | src/anim/aniwalk.c:127 | 行為相同 | view_src_offset 加 scroll_step（EBP += EDI），32 位元加法 |
| 00012f31-00012f57 | src/anim/aniwalk.c:128-130 | 行為相同 | 依序推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 view_src_offset（EBP）、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0），`ADD ESP,0x18` 由呼叫者清除 6 個參數；參數順序與 src/ 相同，沒有回傳值 |
| 00012f5a | src/anim/aniwalk.c:131 | 行為相同 | 呼叫 fd2_wait_one_bios_tick（0x13460），每畫格等一個 tick |
| 00012f5f-00012f66 | src/anim/aniwalk.c:103 | 行為相同 | `frame++` 後與 7（`WALK_STEP_FRAME_COUNT + 1`）比較，`JGE` 是有號比較、成立時離開；src/ 的 frame 是 int，`frame < (int)(…)` 同為有號。frame 取 1～6，共 6 次 |
| 00012f68-00012f71 | src/anim/aniwalk.c:104 | 行為相同 | 推入入口 +4 的 char_idx（此時 `[ESP+0x20]`），呼叫 fd2_tick_walk_step_footstep_sfx（0x2C9EC），`ADD ESP,4` 清除 |
| 00012f74 | src/anim/aniwalk.c:105 | 行為相同 | 呼叫 fd2_update_palette_cycle_anim（0x4DFCC，手寫組語，宣告為會改動 EAX、EBX、ECX、EDX），沒有參數，回傳值不用 |
| 00012f79-00012f7c | src/anim/aniwalk.c:106 | 行為相同 | frame 的低 byte 寫入 `unit->walk_phase`（+4）；src/ 寫 `(uint8)frame`，同為截斷 |
| 00012f7f | src/anim/aniwalk.c:107 | 行為相同 | 呼叫 fd2_tick_chapter_palette_animation（0x1297D），沒有參數 |
| 00012f84 | src/anim/aniwalk.c:108 | 行為相同 | `data_fd2_battle_compose_walk_step_sub_pixel_offset`（0x53AF5）加 scroll_step，32 位元 |
| 00012f8a-00012f8e | src/anim/aniwalk.c:109 | 行為相同 | `data_fd2_battle_walk_anim_y_scroll_rows`（0x53B0B）加 view_shift，32 位元加法，號性不影響結果 |
| 00012f94-00012f96 | src/anim/aniwalk.c:112 | 行為相同 | `TEST EDI,EDI`／`JNZ`：scroll_step 為 0 走第一個分支，不為 0 跳到 0x12FC5 |
| 00012f98-00012fc0 | src/anim/aniwalk.c:113-117 | 行為相同 | 不捲動：依序推入視窗原點 Y（0x53AAD）、原點 X（0x53AA9）、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、`data_fd2_graphics_work_area_ptr`（0x53A49）加 0x8088，呼叫 fd2_composite_battle_tile_map（0x11EEE），`ADD ESP,0x18` 清除 6 個參數，跳回 0x12F2A。0x12FA6 起的後三個推入與呼叫也是捲動分支跳來共用的一段，兩條路徑推入的值相同 |
| 00012fc5-00012fd3 | src/anim/aniwalk.c:120-124 | 行為相同 | 捲動：推入視窗原點 Y、原點 X、9（`BATTLE_VIEW_ROWS + 1`）後跳到 0x12FA6 共用其餘的推入與呼叫；只有列數與不捲動時不同 |
| 00012fd5-00012fdd | src/anim/aniwalk.c:134-135 | 行為相同 | 迴圈結束：pos_y 加 1，低 byte 寫回 `unit->pos_y`（+1） |
| 00012fe0-00012fe4 | src/anim/aniwalk.c:136 | 行為相同 | 視窗原點 Y（0x53AAD）加 view_shift（0 或 1） |
| 00012fea | src/anim/aniwalk.c:137 | 行為相同 | `INC` `data_fd2_battle_cursor_world_y`（0x53AB5） |
| 00012ff0 | src/anim/aniwalk.c:138 | 行為相同 | `unit->walk_phase`（+4）寫入 byte 0；這裡也是 fd2_walk_step_up 在 0x13310 跳入的位置（那條路徑的 ESP 與 ESI 相同） |
| 00012ff4 | src/anim/aniwalk.c:139 | 行為相同 | `data_fd2_battle_compose_walk_step_sub_pixel_offset`（0x53AF5）寫入 dword 0 |
| 00012ffe | src/anim/aniwalk.c:140 | 行為相同 | `data_fd2_battle_walk_anim_y_scroll_rows`（0x53B0B）寫入 dword 0 |
| 00013008 | src/anim/aniwalk.c:142-145 | 行為相同 | 共用尾段：跳到 fd2_walk_step_left 的 0x13167，在那裡推入 0（`TILE_EVENT_TRIGGER_STEP_ON`）、`data_fd2_battle_cursor_world_y`、`data_fd2_battle_cursor_world_x`，呼叫 fd2_check_tile_event_post_action（0x13A44）後釋放框架、還原暫存器並 `RET`；跳入時 ESP 是入口 −0x1C，與該函式自己循序到達時相同；src/ 各函式各寫一份相同的敘述，編譯器合併成同一段 |
