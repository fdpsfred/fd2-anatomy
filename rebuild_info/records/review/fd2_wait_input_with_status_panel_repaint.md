# fd2_wait_input_with_status_panel_repaint

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00018b84-00018b92 | src/input/input.c:457-460 | 行為相同 | `PUSH 0x2C`／`CALL __CHK`（0x36CD7）的堆疊探測序言，`PUSH EBX`、`ESI`、`EDI`、`EBP` 後把第 1 個堆疊參數（入口 +4，`char_idx`）載入 EBP；cdecl，32 位元值，之後只在 0x18C01 推入。`panel_offset` 放在 EDI、`last_tick` 放在 ESI，沒有堆疊區域變數。重建版 61 條指令與原版逐條相同。宣告維持 `void`：返回時 EAX 是 fd2_check_keyboard_buffer_nonempty 的非 0 值，唯一的呼叫者 0x18973 之後（0x18978、0x1897B）不讀 EAX |
| 00018b96-00018ba6 | src/input/input.c:462-467 | 行為相同 | `CMP dword [0x53AB9],7`／`JGE`：`data_fd2_battle_cursor_screen_x` 是 `int32`，有號比較。小於 7 時 `MOV EDI,0x984`（`5 * WORK_AREA_PITCH + 0x9C`，視窗右半）後 `JMP` 到迴圈，大於等於 7 時 `MOV EDI,0x8ED`（`5 * WORK_AREA_PITCH + 5`，左側），所以面板在游標的對側；只在入口決定一次，邊界值 7 歸左側。`if`／`else` 兩個區塊的先後與原版相同 |
| 00018bab-00018bb2 | src/input/input.c:469, 495-496 | 行為相同 | 每輪開頭 `CALL 0x10620`（fd2_check_keyboard_buffer_nonempty，無參數），`TEST EAX,EAX`／`JNZ 0x18B7F`：回傳非 0 就經 fd2_player_action_menu_loop 的共用尾段（POP EBP／EDI／ESI／EBX、`RET`，不清除參數）返回，不讀按鍵；第一次就有按鍵時本體執行 0 次 |
| 00018bb4-00018bb4 | src/input/input.c:470 | 行為相同 | `CALL 0x4DFCC`（fd2_update_palette_cycle_anim，無參數），不受 tick 條件控制，每輪都呼叫 |
| 00018bb9-00018bc3 | src/input/input.c:471 | 行為相同 | `MOV EAX,0x46C`、`MOVSX EAX,word [EAX]`（`(int)(int16)BIOS_TICK_WORD`），`CMP ESI,EAX`／`JZ 0x18BAB`：與上次重畫的 tick 相等就回到迴圈測試，不等才重畫，是 32 位元的相等比較。運算元次序與 src/ 的 `last_tick != ...` 相同。第一輪的 ESI 本函式還沒有寫過（第一次寫入在 0x18C65），是呼叫者 fd2_player_action_menu_loop 在 0x188D1-0x188D7 算出、到 0x18973 之前沒有改寫的 `runtime_char` 指標；它不會等於 16 位元有號延伸的值，所以第一輪一定重畫。src/ 的 `last_tick` 同樣不給初值，重建版的本函式與呼叫者都與原版逐條相同，ESI 的來源也相同 |
| 00018bc5-00018bca | src/input/input.c:472-473 | 行為相同 | 再一次 `CALL 0x4DFCC`（fd2_update_palette_cycle_anim）與 `CALL 0x1297D`（fd2_tick_chapter_palette_animation），都沒有參數；重畫的那一輪共呼叫 fd2_update_palette_cycle_anim 兩次，src/ 保留兩次 |
| 00018bcf-00018bf4 | src/input/input.c:474-478 | 行為相同 | 由右往左推入 `[0x53AAD]`（`data_fd2_battle_view_window_origin_y`）、`[0x53AA9]`（`data_fd2_battle_view_window_origin_x`）、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、`[0x53A49]`+0x8088（`data_fd2_graphics_work_area_ptr` + `WORK_AREA_VIEW_OFFSET`），`CALL 0x11EEE`（fd2_composite_battle_tile_map），`ADD ESP,0x18` 清除 6 個參數（cdecl） |
| 00018bf7-00018bfc | src/input/input.c:479-480 | 行為相同 | `CALL 0x122DC`（fd2_paint_cursor_overlay_pattern）、`CALL 0x127A9`（fd2_composite_all_chars_overlay），都沒有參數；先畫游標再畫角色，次序與 src/ 相同 |
| 00018c01-00018c19 | src/input/input.c:481-484 | 行為相同 | 推入 EBP（`char_idx`）、0x1C8（`WORK_AREA_PITCH`）、`[0x53A49]`+0x8088+EDI（`panel_offset`），`CALL 0x18C6D`（fd2_render_mini_char_status_panel），`ADD ESP,0xC` |
| 00018c1c-00018c31 | src/input/input.c:485-487 | 行為相同 | 推入 0x1C8（`WORK_AREA_PITCH`）與 `[0x53A49]`+0x8088，`CALL 0x1ACF3`（fd2_render_terrain_info_hud_panel），`ADD ESP,8` |
| 00018c34-00018c5d | src/input/input.c:488-490 | 行為相同 | 由右往左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、`[0x53A49]`+0x8088、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），`CALL 0x11EB0`（fd2_blit_rectangle），`ADD ESP,0x18` |
| 00018c60-00018c68 | src/input/input.c:491-495 | 行為相同 | 重新讀一次 tick：`MOV EAX,0x46C`、`MOVSX ESI,word [EAX]` 存進 `last_tick`，不沿用 0x18BBE 讀到的值，所以重畫期間經過的 tick 不會補畫；`JMP 0x18BAB` 回到迴圈測試。本函式不直接寫全域、沒有 I/O 或亂數抽取 |
