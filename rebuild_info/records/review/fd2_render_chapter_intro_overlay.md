# fd2_render_chapter_intro_overlay

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002cf71-0002cf7c | src/gfx/rndmenu.c:162-167 | 行為相同 | `PUSH 0x34`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測；保存 EBX、`SUB ESP,0x8` 配置兩個框架槽（−8 存開場外觀類別，−0xC 暫存肖像串流位址）。本體沒有讀入口 ESP 以上的位置，也不用進入時的暫存器，與 `void (void)` 相符 |
| 0002cf7f-0002cf8f | src/gfx/rndmenu.c:169-171 | 行為相同 | 推入 [0x53C03] `data_fd2_chapter_current_chapter_id`（int32）呼叫 0x4E4B9 fd2_get_chapter_intro_metadata_entry，`ADD ESP,0x4` 清除；以 byte 讀回傳位址 +0（`chapter_intro_metadata_entry.category`）存到框架 −8。src/ 把回傳的 `uint8 *` 轉成結構指標讀 `category`（uint8），讀取寬度與位置相同 |
| 0002cf93-0002cfa9 | src/gfx/rndmenu.c:173-174 | 行為相同 | 由右至左推入 0x25680 `WORK_AREA_SIZE`、[0x53A5D] `data_fd2_battle_scene_tile_gfx_ptr`、[0x53A49] `data_fd2_graphics_work_area_ptr`，呼叫 0x373C4 memmove，`ADD ESP,0xc`，回傳值不用 |
| 0002cfac-0002cfc7 | src/gfx/rndmenu.c:176-180 | 行為相同 | 推入 0x1C8 `WORK_AREA_PITCH`、[0x5413B] `data_fd2_chapter_intro_menu_overlay_buf_ptr`、[0x53A49] + 0x1A20C（`PIXEL_ADDR(WORK_AREA_SCREEN_OFFSET, WORK_AREA_PITCH, 248, 166)` = 0x7964 + 166×0x1C8 + 248），呼叫 0x4E8AF fd2_dialog_sprite_blit_normal（cdecl 三個參數），`ADD ESP,0xc` |
| 0002cfca-0002cffe | src/gfx/rndmenu.c:182-188 | 行為相同 | 由右至左推入 0（不眨眼）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x1C8 `WORK_AREA_PITCH`、[0x53A49] + 0x1ACC4（`PIXEL_ADDR(WORK_AREA_SCREEN_OFFSET, WORK_AREA_PITCH, 256, 172)`）、0x1EF `GAME_TEXT_TOWN_SIGN_BASE` 加 [0x5412B] `data_fd2_ui_town_menu_cursor` 的 32 位元和、[0x53A7D] `data_fd2_all_game_text_ptr`，呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24`，回傳值不用 |
| 0002d001-0002d00b | src/gfx/rndmenu.c:190-193 | 行為相同 | 讀 [0x54133] `data_fd2_chapter_intro_dialog_anim_frame_idx`（int32），等於 3 時改成 1，其餘照用；只比相等，沒有有號或無號的差別 |
| 0002d010-0002d01b | src/gfx/rndmenu.c:199-200 | 行為相同 | EDX = [0x53A61] `data_fd2_portrait_sprite_cache`，讀 32 位元 [EDX + 畫格×4] 再加上 EDX，得快取槽 0 該畫格的 RLE 串流位址，暫存到框架 −0xC；src/ 以 `*(int32 *)(cache + frame * 4) + cache` 寫在呼叫式第 1 個引數內，值相同 |
| 0002d01e-0002d05f | src/gfx/rndmenu.c:195-205 | 行為相同 | 推入 0x1C8 `WORK_AREA_PITCH`；類別 byte 零擴展乘 6 加 [0x5412B] 得平面索引（src/ 的 `pose_idx`，`(uint32)town_variant * 6 + cursor`）；零擴展讀 0x52635 `data_fd2_chapter_intro_portrait_pose_x_column_table[pose_idx]` 加上 [0x53A49] + 0x8088 `WORK_AREA_VIEW_OFFSET`，再加零擴展讀 0x52647 `data_fd2_chapter_intro_portrait_pose_y_row_table[pose_idx]` 乘 0x1C8，推入為第 2 個參數；從框架 −0xC 取回串流位址推入為第 1 個參數；呼叫 0x4DEDA fd2_tile_blit_24x24_passthrough（cdecl 三個參數），`ADD ESP,0xc`。兩張表都是 `const uint8`，讀取寬度與擴展相同；加法交換順序不影響 32 位元和 |
| 0002d062-0002d08b | src/gfx/rndmenu.c:207-209 | 行為相同 | 由右至左推入 0xC0 `BATTLE_VIEW_HEIGHT`、0x138 `BATTLE_VIEW_WIDTH`、0x1C8 `WORK_AREA_PITCH`、[0x53A49] + 0x8088 `WORK_AREA_VIEW_OFFSET`、0x140 `SCREEN_PITCH`、0xA0504 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`，呼叫 0x11EB0 fd2_blit_rectangle（cdecl 六個參數），`ADD ESP,0x18` |
| 0002d08e-0002d092 | src/gfx/rndmenu.c:210 | 行為相同 | `ADD ESP,0x8` 釋放框架、`POP EBX`、`RET`，不清除參數、沒有回傳值 |
