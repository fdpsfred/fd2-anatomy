# fd2_wait_input_with_dialog_repaint

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017898-000178a9 | src/input/input.c:331-333 | 行為相同 | `PUSH 0x28`／`CALL __CHK`（0x36CD7）的堆疊探測序言，`PUSH EBX`、`ESI`、`EDI` 後把第 1 個堆疊參數（入口 +4，`sprite_groups`）載入 EDI、第 2 個（入口 +8，`disabled_flags`）載入 ESI；cdecl，兩個參數都是 32 位元值，本函式不另外使用 |
| 000178ad-000178b4 | src/input/input.c:334 | 行為相同 | 每次迴圈開頭 `CALL 0x10620`（fd2_check_keyboard_buffer_nonempty，無參數），`TEST EAX,EAX`／`JNZ 0x17982`：回傳非 0 就離開迴圈去讀按鍵，回傳 0 才進本體；第一次就有按鍵時本體執行 0 次 |
| 000178ba-000178ba | src/input/input.c:337 | 行為相同 | `CALL 0x4DFCC`（fd2_update_palette_cycle_anim，無參數），每次迴圈都呼叫 |
| 000178bf-000178d5 | src/input/input.c:338-340 | 行為相同 | `MOV EAX,0x46C`、`MOV AX,word [EAX]`、`CWDE`：BIOS tick 的 word 有號延伸成 32 位元（`(int)(int16)BIOS_TICK_WORD`），`SUB EAX,[0x53C17]` 減去 `data_fd2_dialog_blink_phase_oscillator_tick_latch` 的 32 位元值；`CMP EAX,3`／`JG` 與 `TEST EAX,EAX`／`JGE` 都是有號比較：差 > 3 或差 < 0 才進入前進區塊，0～3 跳到 0x178FD。src/ 的 `ticks_since_step` 是 `int`，`> 3`、`< 0` 是有號比較，`\|\|` 的短路次序相同 |
| 000178d7-000178e6 | src/input/input.c:341-344 | 行為相同 | `INC dword [0x53C13]`（`data_fd2_dialog_blink_phase_oscillator`，int32）後 `CMP dword [0x53C13],2`／`JNZ`：等於 2 時 `MOV dword [0x53C13],0`，振盪器在 0、1 之間交替 |
| 000178f0-000178f8 | src/input/input.c:345-346 | 行為相同 | 重新讀一次 tick：`MOV EAX,0x46C`、`MOVSX EAX,word [EAX]`、`MOV [0x53C17],EAX`；不沿用 0x178C4 讀到的值，src/ 同樣再讀一次 `BIOS_TICK_WORD` 並有號延伸後存成 32 位元 |
| 000178fd-00017927 | src/input/input.c:348-353 | 行為相同 | `CALL 0x1297D`（fd2_tick_chapter_palette_animation）；接著由右往左推入 `[0x53AAD]`（`data_fd2_battle_view_window_origin_y`）、`[0x53AA9]`（`data_fd2_battle_view_window_origin_x`）、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、`[0x53A49]`+0x8088（`data_fd2_graphics_work_area_ptr` + `WORK_AREA_VIEW_OFFSET`），`CALL 0x11EEE`（fd2_composite_battle_tile_map），`ADD ESP,0x18` 清除 6 個參數（cdecl） |
| 0001792a-00017944 | src/input/input.c:354-357 | 行為相同 | `CALL 0x127A9`（fd2_composite_all_chars_overlay，無參數）；推入 0x1C8（`WORK_AREA_PITCH`）與 `[0x53A49]`+0x8088，`CALL 0x1ACF3`（fd2_render_terrain_info_hud_panel），`ADD ESP,8` |
| 00017947-0001794e | src/input/input.c:358-359 | 行為相同 | `PUSH ESI`（`disabled_flags`）、`PUSH EDI`（`sprite_groups`），`CALL 0x179D5`（fd2_repaint_settings_dialog_borders），`ADD ESP,8`；兩個參數原樣轉交，順序與 src/ 相同 |
| 00017951-0001797d | src/input/input.c:360-363 | 行為相同 | 由右往左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、`[0x53A49]`+0x8088、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），`CALL 0x11EB0`（fd2_blit_rectangle），`ADD ESP,0x18`；`JMP 0x178AD` 回到迴圈測試。每次迴圈都重繪並複製，不受 tick 條件控制，與 src/ 的區塊位置相同 |
| 00017982-0001799a | src/input/input.c:364-366 | 行為相同 | `MOV byte [0x53A8E],0x10`：`data_fd2_input_key_input_mode`（`data_fd2_input_int16_regs.h.ah`）寫入 `BIOS_KBD_READ_EXTENDED_KEY`；推入 0x53A8D 兩次與 0x16（`INT_BIOS_KEYBOARD`），`CALL 0x36D98`（int386），`ADD ESP,0xC`；兩個 REGS 指標都是 `&data_fd2_input_int16_regs`（0x53A8D） |
| 0001799d-000179b0 | src/input/input.c:367-370 | 行為相同 | `MOVZX EAX,byte [0x53A8E]` 後 `CMP EAX,0xE0`／`JZ`、`CMP EAX,0x52`／`JNZ`：等於 `SCANCODE_KEYPAD_ENTER` 或 `SCANCODE_INSERT` 時 `MOV byte [0x53A8E],0x1C`（`SCANCODE_ENTER`）；相等比較，零擴展的 byte 與常數比較的寫法對應 original_compiler.md 第一列 |
| 000179b7-000179c3 | src/input/input.c:371-373 | 行為相同 | 重新 `MOVZX EAX,byte [0x53A8E]`，`CMP EAX,0x53`／`JNZ`：等於 `SCANCODE_DELETE` 時 `MOV byte [0x53A8E],1`（`SCANCODE_ESC`） |
| 000179ca-000179d4 | src/input/input.c:374-375 | 行為相同 | `MOVZX EAX,byte [0x53A8E]` 零擴展成回傳值，`POP EDI`、`ESI`、`EBX`，`RET` 不清除參數（cdecl）；src/ 的 `(int)` 轉型對 `uint8` 也是零擴展 |
