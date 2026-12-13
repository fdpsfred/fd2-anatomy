# fd2_load_save_and_init_engine

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00010010-0001001e | src/life/main.c:338-347 | 行為相同 | 入口 `PUSH 0x3C`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,4` 配置一個區域變數（FDICON.B24 的 FILE*）。沒有參數，cdecl |
| 00010021-00010032 | src/life/main.c:349-350 | 行為相同 | 推入 0x59CB（`SAVE_FILE_SIZE`）呼叫 malloc（0x36D16），結果放 EBP；`TEST EAX,EAX`、`JNE 0x10065`：不是 0 才繼續 |
| 00010034-00010060 | src/life/main.c:351-354 | 行為相同 | `MOV word [0x53A8D],3`：`data_fd2_input_int16_regs.w.ax` 寫入 `VIDEO_MODE_TEXT_80X25`；推入 0x53A8D 兩次與 0x10（`INT_BIOS_VIDEO`）呼叫 int386（0x36D98）；推入字串 0x50004 呼叫 printf（0x36DC1，0x10056 起是三個錯誤出口共用的尾段）；推入 1 後 `JMP 0x36DE4`（exit，不返回） |
| 00010065-00010090 | src/life/main.c:357-359 | 行為相同 | 推入模式字串 0x50018 "rb"、檔名 0x5001B "FD2.SAV" 呼叫 fopen（0x36FCC），結果放 EBX；推入 EBX、0x59CB、1、EBP 呼叫 fread（0x37072）；推入 EBX 呼叫 fclose（0x37244）。fopen 的結果不檢查 |
| 00010093-0001009e | src/life/main.c:360 | 行為相同 | 推入 0x59CB、EBP 呼叫 fd2_save_crypt_buffer（0x4DBD8，cdecl 兩個參數） |
| 000100a1-000100a1 | src/life/main.c:361 | 行為相同 | `LEA ESI,[EBP+0x30C3]`：`save_battle_state.scalars` 的位址放 ESI，之後存檔的 18 byte 純量都經 ESI 讀 |
| 000100a7-000100bb | src/life/main.c:362-363 | 行為相同 | 推入 0x59CB、EBP 呼叫 fd2_save_compute_checksum（0x4DBB9）；`CMP EAX,[EBP+0x59C7]`（`SAVE_FILE_CHECKSUM_OFFSET`，32 位元）、`JE 0x1010A`：相等就跳過錯誤對話 |
| 000100bd-000100c4 | src/life/main.c:364 | 行為相同 | 推入 0x4B（`UNIT_UNUSED_4B`）呼叫 fd2_dialog_open_speaker_portrait（0x1956B） |
| 000100c7-000100ee | src/life/main.c:365-368 | 行為相同 | 由右到左推入 1、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA9F23（`SCREEN_BASE` + 127 × 0x140 + 99）、0x1B4（`GAME_TEXT_BATTLE_SAVE_CORRUPTED`）、0x53A7D `data_fd2_all_game_text_ptr` 的值，呼叫 fd2_display_dialog_scene（0x15F84，cdecl 九個參數），回傳值不用 |
| 000100f1-00010105 | src/life/main.c:369-371 | 行為相同 | 各推入 0 呼叫 fd2_paint_portrait_to_dialog_area（0x16559）、fd2_wait_for_input_dialog_with_blink（0x16C57）；呼叫 fd2_close_battle_dialog_with_slide_out（0x196CB）。之後照常往下載入 |
| 0001010a-0001010a | src/life/main.c:374 | 行為相同 | 呼叫 fd2_play_palette_fade_to_black（0x1F882，沒有參數） |
| 0001010f-00010126 | src/life/main.c:375-376 | 行為相同 | 推入 0xA00（`ROSTER_CHAR_CAPACITY` × `RUNTIME_CHAR_SIZE`）、EBP+0x8A3（`save_battle_state.roster`）、0x53BF7 `data_fd2_shared_menu_party_roster_buffer_ptr` 的值呼叫 memmove（0x373C4） |
| 00010129-0001013e | src/life/main.c:377-380 | 行為相同 | 推入 0（`FDOTHER_BASE_PALETTE`）、0x53A65 `data_fd2_vga_palette_data_ptr` 的值、檔名 0x51A4D FDOTHER.DAT 呼叫 fd2_load_dat_resource（0x111BA），結果寫回 0x53A65 |
| 00010143-00010147 | src/life/main.c:381 | 行為相同 | `MOVZX EAX,byte [ESI+2]`（`scalars.chapter_id`，無號擴展）寫入 0x53C03 `data_fd2_chapter_current_chapter_id` |
| 0001014c-0001016a | src/life/main.c:382-386 | 行為相同 | EAX × 3 + 2（`FDFIELD_RESOURCES_PER_CHAPTER`、`FDFIELD_SPAWN_POS_TABLE`）、0x53A59 `data_fd2_chapter_char_spawn_pos_table` 的值、檔名 0x51A59 FDFIELD.DAT 呼叫 fd2_load_dat_resource，結果寫回 0x53A59 |
| 0001016f-00010183 | src/life/main.c:388-389 | 行為相同 | `CMP dword [0x53A55],0`、`JE`：`data_fd2_tile_event_data_table_ptr` 不是 0 時推入它呼叫 free（0x37416） |
| 00010186-0001019a | src/life/main.c:390-391 | 行為相同 | 推入 0x8A3（`sizeof(chapter_battle_setup)`）呼叫 malloc，結果寫入 0x53A55；`TEST EAX,EAX`、`JNE 0x101C3` |
| 0001019c-000101be | src/life/main.c:392-395 | 行為相同 | 與第一個錯誤出口相同的 int386 呼叫；推入字串 0x50023 後 `JMP 0x10056` 到共用的 printf、exit(1) |
| 000101c3-000101d4 | src/life/main.c:397 | 行為相同 | 推入 0x8A3、EBP、0x53A55 的值呼叫 memmove：存檔開頭的 `battle_setup` 複製到新配置的區塊 |
| 000101d7-000101d7 | src/life/main.c:399 | 行為相同 | 呼叫 fd2_load_chapter_background_layers（0x10652） |
| 000101dc-000101f6 | src/life/main.c:400-404 | 行為相同 | 0x53C03 的值加 1、0x53A79 `data_fd2_current_chapter_text_ptr` 的值、檔名 0x51A43 FDTXT.DAT 呼叫 fd2_load_dat_resource，結果寫回 0x53A79 |
| 000101fb-0001021c | src/life/main.c:405-409 | 行為相同 | 0x53C03 的值 × 3、0x53A51 `data_fd2_battle_tile_map_ptr` 的值、FDFIELD.DAT 呼叫 fd2_load_dat_resource，結果寫回 0x53A51 |
| 00010221-0001022e | src/life/main.c:410-411 | 行為相同 | `MOVSX EDX,word [EAX]`、`MOVSX EAX,word [EAX+2]`：地圖的 `width`、`height`（int16，有號擴展）寫入 0x53AC1 `data_fd2_battle_map_width_tiles`、0x53AC5 `data_fd2_battle_map_height_tiles` |
| 00010233-0001023b | src/life/main.c:412 | 行為相同 | `MOVZX EBX,byte [0x53A55 所指 +0]`（`tile_set_id`，無號擴展）、`ADD EBX,EBX`：× 2（`FDSHAP_RESOURCES_PER_TILE_SET`），放 EBX |
| 0001023d-00010251 | src/life/main.c:413-416 | 行為相同 | 推入 EBX、0x53A5D `data_fd2_battle_scene_tile_gfx_ptr` 的值、檔名 0x51A65 FDSHAP.DAT 呼叫 fd2_load_dat_resource，結果寫回 0x53A5D |
| 00010256-0001026b | src/life/main.c:417-420 | 行為相同 | `INC EBX`（加 `FDSHAP_TILE_ATTRIBUTES`）；推入 EBX、0x53A69 `data_fd2_tile_attribute_flags_buffer_ptr` 的值、FDSHAP.DAT 呼叫 fd2_load_dat_resource，結果寫回 0x53A69 |
| 00010270-0001027b | src/life/main.c:421 | 行為相同 | 推入 0x53A51 的值呼叫 fd2_battle_reset_tile_transient_state（0x4DBFC） |
| 0001027e-00010291 | src/life/main.c:422-423 | 行為相同 | 0x53A55 所指 +1（`party_slot_count`）、+2（`spawn_record_count`）各以 `MOVZX` 寫入 0x53BE7 `data_fd2_battle_party_slot_count`、0x53BE3 `data_fd2_resource_field_char_record_count` |
| 00010296-0001029a | src/life/main.c:424 | 行為相同 | `MOVZX EAX,byte [ESI+1]`（`scalars.runtime_char_count`）寫入 0x53BEB `data_fd2_battle_runtime_char_count` |
| 0001029f-000102b3 | src/life/main.c:426-427 | 行為相同 | 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 不是 0 時推入它呼叫 free |
| 000102b6-000102ca | src/life/main.c:428-430 | 行為相同 | 推入 0x1E00（`BATTLE_CHAR_CAPACITY` × `RUNTIME_CHAR_SIZE`）呼叫 malloc，結果寫入 0x53A45；`TEST EAX,EAX`、`JNE 0x102F3` |
| 000102cc-000102ee | src/life/main.c:431-434 | 行為相同 | 第三個錯誤出口：同樣的 int386 呼叫，推入字串 0x50037 後 `JMP 0x10056` |
| 000102f3-00010316 | src/life/main.c:436-437 | 行為相同 | 0x53BEB 的值 × 0x50（移位與加法）、EBP+0x12A3（`save_battle_state.battle_chars`）、0x53A45 的值呼叫 memmove：只複製存檔記錄的筆數 |
| 00010319-0001032d | src/life/main.c:438-439 | 行為相同 | 推入 0x20（`TILE_EVENT_FLAGS_SIZE`）、EBP+0x30A3（`tile_event_flags`）、0x53AD5 `data_fd2_field_map_tile_event_consumed_flags_ptr` 的值呼叫 memmove |
| 00010330-00010344 | src/life/main.c:441-442 | 行為相同 | 0x53A61 `data_fd2_portrait_sprite_cache` 不是 0 時推入它呼叫 free；之後不在這裡重新配置（由 fd2_load_portrait_to_cache 處理） |
| 00010347-00010359 | src/life/main.c:443 | 行為相同 | 推入模式字串 0x5004B "rb"、檔名 0x5004E "FDICON.B24" 呼叫 fopen，`MOV [ESP],EAX`：結果存進框架上的區域變數 |
| 0001035c-0001035c | src/life/main.c:444 | 行為相同 | 0x53BDF `data_fd2_resource_portrait_cache_count` 寫入 0 |
| 00010366-0001039c | src/life/main.c:445-449 | 行為相同 | `XOR EBX,EBX` 後先到測試；本體推入框架上的 FILE*、第 EBX 筆 `runtime_char` 的 +7（`form_id`，`MOVZX`）呼叫 fd2_load_portrait_to_cache（0x11019，cdecl 兩個參數），回傳值的低 byte（DL）寫入同一筆的 +2（`sprite_slot`）；陣列指標在呼叫前後各讀一次 0x53A45；`INC EBX`；`CMP EBX,[0x53BEB]`、`JL`：有號比較，筆數為 0 時不執行 |
| 0001039e-000103a6 | src/life/main.c:450 | 行為相同 | 推入框架上的 FILE* 呼叫 fclose |
| 000103a9-000103d9 | src/life/main.c:452-454 | 行為相同 | 推入模式字串 0x50059 "wb"、檔名 0x5005C "FD2.TMP" 呼叫 fopen，結果放 EBX；推入 EBX、0x32A00（`PORTRAIT_CACHE_SIZE`）、1、0x53A61 的值呼叫 fwrite（0x3744B）；推入 EBX 呼叫 fclose |
| 000103dc-0001041e | src/life/main.c:456-463 | 行為相同 | 八個 `MOVZX EAX,byte [ESI+n]` 各寫入一個 32 位元全域：+0 回合數 0x53BEF、+3／+4 視窗原點 0x53AA9／0x53AAD、+5／+6 游標 world 座標 0x53AB1／0x53AB5、+7／+8 游標畫面座標 0x53AB9／0x53ABD、+9 隊伍人數 0x53BFB；都是無號擴展 |
| 00010423-00010426 | src/life/main.c:464 | 行為相同 | `MOV EAX,[ESI+0xA]`：32 位元的 `party_gold` 寫入 0x53BF3 `data_fd2_shared_party_total_gold` |
| 0001042b-00010446 | src/life/main.c:465-468 | 行為相同 | 四個 byte 原樣複製：+0xE 到 0x53AF9 `data_fd2_ui_game_speed_flag`、+0xF 到 0x51AAB `data_fd2_ui_terrain_hud_user_enabled`、+0x10 到 0x51E61 `data_fd2_audio_bgm_enabled_flag`、+0x11 到 0x51E62 `data_fd2_audio_sfx_enabled_flag` |
| 0001044b-00010462 | src/life/main.c:470-472 | 行為相同 | 推入 EBP 呼叫 free；推入 0x53A59 的值呼叫 free（不檢查是否為 0），再把 0x53A59 寫成 0 |
| 0001046c-00010480 | src/life/main.c:474-476 | 行為相同 | 推入 0（`BGM_LOOP_FOREVER`）與 0x51E63 `data_fd2_audio_per_chapter_player_turn_bgm_track` 以 0x53C03 的值當索引讀出的 byte（`MOVZX`），呼叫 fd2_set_bgm_track_with_fade（0x25977） |
| 00010483-0001049c | src/life/main.c:477-480 | 行為相同 | 0x51A83 `data_fd2_battle_cursor_overlay_mode` 寫入 0（`CURSOR_OVERLAY_NONE`）；呼叫 fd2_tick_tile_event_animations（0x12263）；推入 1 呼叫 fd2_composite_battle_frame（0x11CAC）；呼叫 fd2_play_palette_fade_in（0x1F525） |
| 000104a1-000104a3 | src/life/main.c:483 | 行為相同 | `XOR EBX,EBX` 後 `JMP 0x104B9` 先到測試 |
| 000104a5-000104bc | src/life/main.c:495、483 | 行為相同 | 迴圈本體的最後一段排在測試之前：推入 0x140、0xA0000（`SCREEN_BASE`）、ESI 呼叫 fd2_cleanup_dialog_sprite_buffer（0x15E71）；`INC EBX`；`CMP EBX,9`、`JGE 0x1051F`：有號，畫格 0 到 8 共 9 次 |
| 000104be-000104de | src/life/main.c:484-486 | 行為相同 | 推入 EBX+0x53（`UI_SPRITE_TURN_BANNER_FIRST`）、0x54、0x78、0x140、0xA0000、0x53A81 `data_fd2_ui_anim_sprite_sheet_ptr` 的值，呼叫 fd2_alloc_and_blit_indexed_sprite_chunk（0x15F0E，六個堆疊參數），結果放 ESI |
| 000104e0-000104fe | src/life/main.c:487-491 | 行為相同 | `CMP EBX,6`、`JLE`：有號，畫格 7、8 才執行；推入 3、0x2A（`UI_SPRITE_DIGITS_GREEN`）、0x53BEF 的值、0x140、0xA726B（`SCREEN_BASE` + 91 × 0x140 + 171）呼叫 fd2_render_decimal_number_to_buffer（0x187D6，五個堆疊參數） |
| 00010501-0001051d | src/life/main.c:492-494 | 行為相同 | 推入 0x46 呼叫 delay（0x375B2，毫秒）；`CMP EBX,8`、`JNE 0x104A5`；等於 8 時再推入 0x1F4 呼叫 delay，然後 `JMP 0x104A5` 回到還原與遞增 |
| 0001051f-00010524 | src/life/main.c:499 | 行為相同 | `MOV EBX,2` 後 `JMP 0x105D3` 先到測試 |
| 00010529-0001052b | src/life/main.c:502 | 行為相同 | `MOV ESI,EBX`、`IMUL ESI,EBX`：步數的平方放 ESI |
| 0001052e-00010553 | src/life/main.c:503-506 | 行為相同 | 推入 0x5B（`UI_SPRITE_TURN_BANNER_LAST`）、ESI+0x54、0x74、0x1C8（`WORK_AREA_PITCH`）、0x53A49 `data_fd2_graphics_work_area_ptr` 的值加 0x8088（`WORK_AREA_VIEW_OFFSET`）、0x53A81 的值，呼叫 fd2_alloc_and_blit_indexed_sprite_chunk，結果放 EDI |
| 00010556-00010580 | src/life/main.c:507-511 | 行為相同 | 推入 3、0x2A、0x53BEF 的值、0x1C8；`LEA EDX,[ESI+0x5A]`、`IMUL EDX,EDX,0x1C8`，0x53A49 的值加 0x812F（0x8088 + 0xA7），兩者相加後推入，呼叫 fd2_render_decimal_number_to_buffer。src/ 把列位移寫在加號左邊，指令與原版逐條相同 |
| 00010583-000105ac | src/life/main.c:512-514 | 行為相同 | 推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8、工作區加 0x8088、0x140、0xA0504（`SCREEN_BASE` + `BATTLE_VIEW_SCREEN_OFFSET`）呼叫 fd2_blit_rectangle（0x11EB0，六個堆疊參數） |
| 000105af-000105b6 | src/life/main.c:515 | 行為相同 | 推入 1 呼叫 fd2_wait_n_bios_ticks（0x17AA9） |
| 000105b9-000105cf | src/life/main.c:516-517 | 行為相同 | 推入 0x1C8、工作區加 0x8088、EDI 呼叫 fd2_cleanup_dialog_sprite_buffer |
| 000105d2-000105e6 | src/life/main.c:499-501 | 行為相同 | `INC EBX`；`CMP EBX,6`、`JGE 0x105EB`：有號；`CMP EBX,5`、`JNE 0x10529`；等於 5 時 `MOV EBX,9` 再進本體。步數依序是 2、3、4、9 共四次，第四次之後 EBX 是 10 而結束 |
| 000105eb-000105ff | src/life/main.c:520-521 | 行為相同 | 推入 0 呼叫 fd2_composite_battle_frame；推入 0xC8 呼叫 delay |
| 00010602-0001060c | src/life/main.c:522-523 | 行為相同 | 0x53AE9 `data_fd2_battle_current_active_char_idx` 寫入 0；0x51A83 寫入 1（`CURSOR_OVERLAY_CURSOR_ONLY`） |
| 00010616-0001061b | src/life/main.c:524-525 | 行為相同 | 呼叫 fd2_clear_keyboard_buffer（0x4E031）；`JMP 0x22BBE`：另一個函式本體內的共用結尾（`ADD ESP,4`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`）。重建版是自己的結尾，指令相同、少一條 `JMP`，其餘與原版逐條相同 |
