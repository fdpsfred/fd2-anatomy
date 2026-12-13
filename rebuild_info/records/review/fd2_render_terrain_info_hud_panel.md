# fd2_render_terrain_info_hud_panel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001acf3-0001acf8 | src/gfx/rndstat.c:697-699 | 行為相同 | 編譯器序言 `PUSH 0x38`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述 |
| 0001acfd-0001ad08 | src/gfx/rndstat.c:701-712 | 行為相同 | 保存 EBX、ESI、EDI、EBP，`SUB ESP,0xC` 配置框架（8 byte 的 `tile` 與溢出到堆疊的 `char_sprite_src`）；入口 +4 的 buf 讀進 EBP、入口 +8 的 stride 讀進 EDI；cdecl、兩個參數都在堆疊（`watcom_abi.md`） |
| 0001ad0c-0001ad24 | src/gfx/rndstat.c:714-717 | 行為相同 | `MOVZX` 讀 0x51AAB（`data_fd2_ui_terrain_hud_user_enabled`）與 0x51AAC（`data_fd2_ui_play_active_flag`）後 `TEST`，任一為 0 就 `JZ` 到共用尾段 0x1317D 返回；與 src/ 的 `== 0 \|\| == 0` 相同，短路順序相同 |
| 0001ad2a-0001ad46 | src/gfx/rndstat.c:719-721 | 行為相同 | `CMP [0x53ABD],5`／`JLE`（`data_fd2_battle_cursor_screen_y`，有號）、`CMP [0x53AB9],3`／`JGE`（`data_fd2_battle_cursor_screen_x`，有號），都不跳時寫 0xF2（`TERRAIN_HUD_PANEL_X_RIGHT`）到 0x51A0C（`data_fd2_ui_terrain_hud_panel_offset`）後跳過另一個分支；src/ 的 `(int)` 轉型保持有號比較，邊界 y=5、x=3 都不寫 |
| 0001ad48-0001ad5a | src/gfx/rndstat.c:722-725 | 行為相同 | 再次 `CMP [0x53ABD],5`／`JLE`、`CMP [0x53AB9],9`／`JLE`（都是有號），都不跳時寫 1（`TERRAIN_HUD_PANEL_X_LEFT`）；兩個條件都不成立時保留原值，與 src/ 的 `else if` 相同 |
| 0001ad64-0001ad6c | src/gfx/rndstat.c:727-729 | 行為相同 | `IMUL EAX,EDI,0x9D`、`ADD EBP,EAX`、`ADD EBP,[0x51A0C]`：buf 改成面板左上角，32 位元無號加法的結果與 src/ 相同（只有低 32 位元參與） |
| 0001ad72-0001ad8b | src/gfx/rndstat.c:731-737 | 行為相同 | 讀 0x53A81（`data_fd2_ui_anim_sprite_sheet_ptr`）進 EAX 後 `ADD EAX,[EAX+0x20E]`：0x20E = 6 + 0x82 × 4，精靈表位移表第 0x82 項（`UI_SPRITE_TERRAIN_HUD_PANEL`，地形資訊面板底圖）加回起點；src/ 寫成 `+ 6 + UI_SPRITE_TERRAIN_HUD_PANEL * 4`，常數在編譯時合成同一個位移；由後往前推入 -1（`RLE_PALETTE_OP_PASSTHROUGH`）、stride、面板左上角、0、0、圖像位址，呼叫 fd2_rle_blit_sprite（0x4E63D），`ADD ESP,0x18`；回傳值不用 |
| 0001ad8e-0001ada2 | src/gfx/rndstat.c:739-740 | 行為相同 | `MOV EAX,ESP` 取框架上 `tile` 的位址推入，再推入 0x53AB5（`data_fd2_battle_cursor_world_y`）、0x53AB1（`data_fd2_battle_cursor_world_x`）的值，呼叫 fd2_read_tile_attribute_at_pos（0x12E38），`ADD ESP,0xC` |
| 0001ada5-0001adc9 | src/gfx/rndstat.c:742-750 | 行為相同 | `MOVZX EAX,word [ESP]`（`tile.tile_id`，無號擴展），讀 0x53A5D（`data_fd2_battle_scene_tile_gfx_ptr`）一次進 EDX，`MOV EAX,[EDX+EAX*4+6]`、`ADD EAX,EDX` 得圖塊圖像位址；推入 stride、面板左上角 + stride×5 + 6、圖像位址，呼叫 fd2_tile_blit_24x24_passthrough（0x4DEDA），`ADD ESP,0xC` |
| 0001adcc-0001ade9 | src/gfx/rndstat.c:752-754 | 行為相同 | `MOVZX EAX,byte [ESP+5]`（`tile.attr.terrain_class`，無號擴展），推入 [EAX*4+0x51A12]（`data_fd2_battle_tile_attr_ap_modifier_table`，fixup 指向該表）的 32 位元值、stride、面板左上角 + stride×8 + 0x2B，呼叫 fd2_render_signed_modifier_with_icon（0x1AEB1），`ADD ESP,0xC`；索引沒有範圍檢查，與 src/ 相同 |
| 0001adec-0001ae07 | src/gfx/rndstat.c:755-757 | 行為相同 | 重讀 `tile.attr.terrain_class`，推入 [EAX*4+0x51A2A]（`data_fd2_battle_tile_attr_dp_modifier_table`）、stride、面板左上角 + stride×0x13 + 0x2B，呼叫 fd2_render_signed_modifier_with_icon，`ADD ESP,0xC` |
| 0001ae0a-0001ae12 | src/gfx/rndstat.c:759-762 | 行為相同 | 呼叫 fd2_find_char_at_cursor_pos（0x12C0D），`CMP EAX,-1`（`CHAR_IDX_NONE`）相等時 `JZ` 到共用尾段返回 |
| 0001ae18-0001ae28 | src/gfx/rndstat.c:763 | 行為相同 | 索引 ×5 再 `SHL 4` 得 ×0x50（`runtime_char` 的大小），加上 0x53A45（`data_fd2_battle_runtime_char_array_ptr`）的值，得元素位址放在 ESI |
| 0001ae2a-0001ae31 | src/gfx/rndstat.c:764-766 | 行為相同 | `MOVZX EAX,byte [ESI+7]`（`form_id`）、`CMP EAX,0x79`（`UNIT_SWAMP_MONSTER`），相等時返回 |
| 0001ae37-0001ae47 | src/gfx/rndstat.c:767-769 | 行為相同 | `MOVZX EAX,byte [ESI+0x1F]`（`race_id`）`CMP EAX,0xA`（`RACE_DRAGON`），不等時跳到 0x1AE4D；相等時 `MOVZX EAX,byte [ESI+6]`（`team`）`CMP EAX,1`（`TEAM_NPC`），相等時返回；與 src/ 的 `&&` 短路相同 |
| 0001ae4d-0001ae70 | src/gfx/rndstat.c:771-781 | 行為相同 | `MOVZX EDX,byte [ESI+2]`（`sprite_slot`）`IMUL EDX,EDX,0xC`；讀 0x53C0B（`data_fd2_graphics_chapter_ambient_palette_anim_idx`）`CMP EAX,3`（`CHAR_SPRITE_FRAMES_PER_FACING`）不等時跳過，相等時換成 1；`ADD EAX,EDX`，讀 0x53A61（`data_fd2_portrait_sprite_cache`）一次進 EDX，`MOV EAX,[EDX+EAX*4]`、`ADD EAX,EDX` 存到框架 −0x14（`char_sprite_src`）；等於比較不受號性影響 |
| 0001ae74-0001ae8b | src/gfx/rndstat.c:782-783 | 行為相同 | 推入 stride、面板左上角 + stride×5 + 6（與地形圖示同一位置，覆蓋它）、框架 −0x14 的值，呼叫 fd2_tile_blit_24x24_passthrough，`ADD ESP,0xC` |
| 0001ae8e-0001aea9 | src/gfx/rndstat.c:784-788 | 行為相同 | `MOVZX EAX,word [ESI+0x40]`（`hp_current`）、`MOVZX EDX,word [ESI+0x42]`（`hp_max`），無號擴展；推入 3、hp_max、hp、stride、面板左上角 + stride×0x15 + 9，呼叫 fd2_render_number_white_when_full（0x1875D），`ADD ESP,0x14`；參數順序與 src/ 相同 |
| 0001aeac | src/gfx/rndstat.c:789 | 行為相同 | `JMP 0x1317D`：跳進 fd2_walk_step_left 的尾段（`ADD ESP,0xC`、POP EBP、EDI、ESI、EBX、`RET`），是編譯器合併相同結尾的結果；重建版兩個函式不在同一個檔，函式自己帶同樣的尾段，不清除參數（cdecl），沒有回傳值 |
