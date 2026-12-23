# fd2_open_settings_dialog_with_slide

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001741c-0001742d | src/ui_menu/menucfg.c:125-133 | 行為相同 | 編譯器序言 `PUSH 0x44`、`CALL __CHK`（0x36CD7）的堆疊探測，重建版同為 0x44；保存 EBX、ESI、EDI、EBP，`SUB ESP,0x18` 配置框架（入口 ESP 為 0 時）：−40 起的 `slot_offsets[MENU_SLOT_COUNT]`（16 byte）、−24 的 `cursor_char_idx`、−20 的 `frame`。`MOV EBP,[ESP+0x30]` 是第 2 個 cdecl 堆疊參數 `disabled_flags`（入口 +8），第 1 個參數 `sprite_groups`（入口 +4）在迴圈內讀。整個函式 103 條指令與重建版逐條相同，只有結尾的位置不同（原版跳到共用的結尾 0x13FCC，見 0x17578 一段） |
| 00017431-00017436 | src/ui_menu/menucfg.c:135 | 行為相同 | `CALL 0x12C0D`（`fd2_find_char_at_cursor_pos`，無參數）的回傳 EAX 存進框架 −24（`[ESP+0x10]`），即 `cursor_char_idx`；在播音效與重畫戰場之前，與 src/ 的敘述順序相同 |
| 0001743a-0001746a | src/ui_menu/menucfg.c:139-141 | 行為相同 | EDI = [0x53A49]（`data_fd2_graphics_work_area_ptr`）+ 0x8088（`WORK_AREA_VIEW_OFFSET`）+ [0x53AB9]（`data_fd2_battle_cursor_screen_x`，`int32`）× 0x18（`TILE_SIZE`）+ [0x53ABD]（`data_fd2_battle_cursor_screen_y`，`int32`）× 0x2AC0（`TILE_SIZE * WORK_AREA_PITCH`；`SHL 2`／`ADD`、`SHL 2`／`SUB`、`SHL 6`、`SHL 3`／`ADD` 依序是 ×5、×19、×0x4C0、×0x2AC0）。都是 32 位元乘加取低 32 位元，號性不影響結果；只在迴圈前算一次，即 `cursor_tile` |
| 0001746c-00017483 | src/ui_menu/menucfg.c:143-146 | 行為相同 | 四條 `MOV dword [ESP+n],0x390` 把 `2 * WORK_AREA_PITCH` 依序寫進 `slot_offsets[MENU_SLOT_UP..MENU_SLOT_DOWN]`（`enum menu_slot` 0～3）：四個方向從同一點（游標格左上角往下 2 列）出發 |
| 0001748b-0001749a | src/ui_menu/menucfg.c:148-149 | 行為相同 | 由右而左推入 1（播放次數）、8（`COMMON_SFX_SETTINGS_DIALOG`）與 [0x53EEC]（`data_fd2_audio_fdother_sfx_bank_buf_ptr`），`CALL 0x25A96`（`fd2_play_sfx_with_handle`），`ADD ESP,0xC` 由呼叫者清堆疊 |
| 0001749d-0001749d | src/ui_menu/menucfg.c:150 | 行為相同 | `CALL 0x1297D`（`fd2_tick_chapter_palette_animation`，無參數、無回傳值） |
| 000174a2-000174c7 | src/ui_menu/menucfg.c:152-156 | 行為相同 | 由右而左推入 [0x53AAD]（`data_fd2_battle_view_window_origin_y`）、[0x53AA9]（`data_fd2_battle_view_window_origin_x`）、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、[0x53A49] + 0x8088（工作區中戰場視窗左上角），`CALL 0x11EEE`（`fd2_composite_battle_tile_map`），`ADD ESP,0x18` |
| 000174ca-000174ca | src/ui_menu/menucfg.c:157 | 行為相同 | `CALL 0x127A9`（`fd2_composite_all_chars_overlay`，無參數），畫在圖塊之上 |
| 000174cf-000174e4 | src/ui_menu/menucfg.c:158-160 | 行為相同 | 推入 0x1C8（`WORK_AREA_PITCH`）與重讀的 [0x53A49] + 0x8088，`CALL 0x1ACF3`（`fd2_render_terrain_info_hud_panel`），`ADD ESP,8` |
| 000174e7-000174e7 | src/ui_menu/menucfg.c:161 | 行為相同 | `CALL 0x175A9`（`fd2_backup_dialog_area_to_buffer`，無參數）：備份的是圖塊、單位與地形資訊面板都畫好、選單精靈還沒畫的工作區 |
| 000174ec-000174f4 | src/ui_menu/menucfg.c:163 | 行為相同 | 框架 −20 的 `frame` 設為 0，`JMP 0x1757C` 先做條件判斷 |
| 00017578-00017581 | src/ui_menu/menucfg.c:163 | 行為相同 | `INC dword [ESP+0x14]` 是 `frame++`；`CMP dword [ESP+0x14],4`／`JGE 0x13FCC`：`int` 與常數 4 的有號比較，迴圈固定 4 次，不會 0 次。`JGE` 的目標是與其他函式共用的編譯器結尾（`ADD ESP,0x18`、`POP EBP/EDI/ESI/EBX`、`RET`），重建版跳到自己的同一組指令；條件跳躍直接到結尾，每次呼叫的指令數相同。回傳 `void`，沒有亂數抽取 |
| 00017587-00017598 | src/ui_menu/menucfg.c:164-167 | 行為相同 | 每畫格先移動再畫：上槽 `SUB 0x8E8`、左槽 `SUB 6`、右槽 `ADD 6`、下槽 `ADD 0x8E8`（0x8E8 = `5 * WORK_AREA_PITCH`），直接改寫框架上的四個 `int32`；4 畫格後是 −0x2010、0x378、0x3A8、0x2730，左右槽等於 `SETTINGS_CORNER_OFFSET_LEFT`／`SETTINGS_CORNER_OFFSET_RIGHT`，上下槽比 `SETTINGS_CORNER_OFFSET_UP`（−0x23A0）與 `SETTINGS_CORNER_OFFSET_DOWN`（0x2AC0）各靠內 2 列，是原版的行為 |
| 000175a0-000175a0 | src/ui_menu/menucfg.c:169 | 行為相同 | `CALL 0x17643`（`fd2_restore_dialog_area_from_buffer`，無參數），在移動位移之後、畫精靈之前 |
| 000175a5-000175a7 | src/ui_menu/menucfg.c:171 | 行為相同 | `XOR ESI,ESI` 是 `slot = 0`，`JMP 0x17534` 先做條件判斷 |
| 000174f9-00017511 | src/ui_menu/menucfg.c:172 | 行為相同 | EAX = ESI（`slot`）；`MOV EDX,[ESP+0x2C]`（`sprite_groups`）、`MOV EBX,[EDX+EAX*4]` 讀 `sprite_groups[slot]`，`SHL 2`／`SUB` 乘 3；`MOV EDX,[EBP+EAX*4]` 讀 `disabled_flags[slot]`，`ADD EDX,EDX` 乘 2 再加前項。兩者都是 `int32` 的 32 位元乘加，沒有寬度或號性問題；兩個陣列只讀不寫 |
| 00017513-0001751c | src/ui_menu/menucfg.c:177-179 | 行為相同 | `MOV EBX,[0x53A89]` 讀 `data_fd2_menu_dialog_box_sprite_sheet_ptr`，`MOV EDX,[EBX+EDX*4]` 讀精靈集開頭位移表的第 `sprite` 項，`ADD EDX,EBX` 加回精靈集起點，即 `sprite_addr`。src/ 分成兩個敘述才編出這三條 |
| 0001751e-00017530 | src/ui_menu/menucfg.c:180-181 | 行為相同 | 由右而左推入 0x1C8（`WORK_AREA_PITCH`）與 `sprite_addr`（EDX），兩次 `PUSH` 後以 `[ESP+ESI*4+8]` 讀 `slot_offsets[slot]`、`ADD EAX,EDI` 加上 `cursor_tile` 再推入；負的上方位移以二補數相加。`CALL 0x4E9E4`（`fd2_blit_sprite_with_stride_setup`，手寫組語，原型帶 `modify [eax ebx ecx edx]`），呼叫者 `ADD ESP,0xC` 清堆疊；跨越呼叫只依賴 ESI、EDI、EBP 與堆疊 |
| 00017533-00017537 | src/ui_menu/menucfg.c:171 | 行為相同 | `INC ESI` 是 `slot++`；`CMP ESI,4`／`JL 0x174F9`：與 `(int)MENU_SLOT_COUNT` 的有號比較，每畫格固定 4 次 |
| 00017539-00017549 | src/ui_menu/menucfg.c:184-186 | 行為相同 | `CMP dword [ESP+0x10],-1`／`JZ 0x1754C`：`cursor_char_idx` 等於 `CHAR_IDX_NONE`（−1）時跳過；否則推入它呼叫 0x127E0（`fd2_paint_char_sprite_at_world_pos`，一個 dword 參數），`ADD ESP,4` |
| 0001754c-00017575 | src/ui_menu/menucfg.c:188-190 | 行為相同 | 由右而左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、[0x53A49] + 0x8088（每畫格重讀指標）、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），`CALL 0x11EB0`（`fd2_blit_rectangle`），`ADD ESP,0x18`；每畫格寫一次 VGA，畫格之間沒有等待 |
