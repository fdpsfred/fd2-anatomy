# fd2_run_chapter_intro_menu_typeB

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002fc85-0002fc8a | src/ui_menu/chintro.c:293-294 | 行為相同 | 編譯器序言 `PUSH 0x3c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生。整個函式：cdecl，一個堆疊參數 snapshot_buf（入口 +4），回傳 uint32；唯一呼叫者 fd2_chapter_transition_with_intro 在 0x2D2A2 呼叫（data_fd2_ui_town_menu_cursor == TOWN_MENU_TAVERN）。框架 `SUB ESP,8`：town_variant（uint8）在 [ESP]、select_result（uint8）在 [ESP+4]；EDI 存 snapshot_buf，ESI 是 stored_cursor（迴圈後是除數 10），EBX 是 prompt_result（迴圈後是 frame）。重建版與原版逐條相同（fndiff 0 條不同） |
| 0002fc8f-0002fc95 | src/ui_menu/chintro.c:293-301 | 行為相同 | 保存 EBX、ESI、EDI，配置 8 byte 框架，參數 snapshot_buf 載入 EDI，整個函式不改寫 |
| 0002fc99-0002fca9 | src/ui_menu/chintro.c:303-305 | 行為相同 | 推入 data_fd2_chapter_current_chapter_id（0x53C03）呼叫 fd2_get_chapter_intro_metadata_entry，cdecl 清 4 byte；讀回傳項目 +0 的 byte（chapter_intro_metadata_entry.category）存進 [ESP] 的 town_variant |
| 0002fcac-0002fcc1 | src/ui_menu/chintro.c:307-310 | 行為相同 | fd2_load_dat_resource(data_fd2_string_resource_filename_fdother_dat 0x51A4D, 舊的 data_fd2_ui_menu_screen_sprite_atlas_buf_ptr 0x54147, FDOTHER_CAMP_MENU_ATLAS 0xD)，清 12 byte；回傳寫回 0x54147，EAX 留作 atlas |
| 0002fcc6-0002fcd8 | src/ui_menu/chintro.c:311 | 行為相同 | fd2_blit_indexed_sprite_rle(SCREEN_BASE 0xA0000, SCREEN_PITCH 0x140, atlas=EAX, 0)，清 16 byte |
| 0002fcdb-0002fcea | src/ui_menu/chintro.c:312-313 | 行為相同 | fd2_play_palette_fade_in()；delay(200)，清 4 byte |
| 0002fced-0002fcfa | src/ui_menu/chintro.c:314-315 | 行為相同 | `MOVZX` 讀 data_fd2_chapter_intro_menu_speaker_portrait_id_table[TOWN_MENU_TAVERN]（0x52659，第 0 項）零擴展推入，呼叫 fd2_dialog_open_speaker_portrait |
| 0002fcfd-0002fd24 | src/ui_menu/chintro.c:316-318 | 行為相同 | fd2_display_dialog_scene(data_fd2_all_game_text_ptr [0x53A7D], GAME_TEXT_ASK_BUSINESS 0x249, PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119)=0xA94CC, 0x140, 0xCD, 0x4C, 0x4A, 0x13, 1)，九個參數由右往左推入，清 0x24 byte |
| 0002fd27-0002fd2e | src/ui_menu/chintro.c:319 | 行為相同 | fd2_paint_portrait_to_dialog_area(0) |
| 0002fd31-0002fd31 | src/ui_menu/chintro.c:321 | 行為相同 | stored_cursor = 0（ESI） |
| 0002fd33-0002fd40 | src/ui_menu/chintro.c:322-324 | 行為相同 | 迴圈起點：data_fd2_ui_menu_cursor_idx（0x53C57）= stored_cursor；fd2_animate_chapter_intro_dialog_wings(0) |
| 0002fd43-0002fd54 | src/ui_menu/chintro.c:325-328 | 行為相同 | fd2_chapter_intro_menu_input_loop 的回傳取低 byte 存進 [ESP+4] 的 select_result；`MOVZX`／`CMP EAX,1`（MENU_SELECT_CONFIRMED）相等比較，成立時 stored_cursor = data_fd2_ui_menu_cursor_idx |
| 0002fd5a-0002fd64 | src/ui_menu/chintro.c:329-330 | 行為相同 | fd2_animate_chapter_intro_dialog_wings(1)；無條件呼叫 fd2_close_intro_dialog_with_slide_out |
| 0002fd69-0002fd71 | src/ui_menu/chintro.c:331 | 行為相同 | select_result 零擴展與 1 比較，不等時跳到迴圈條件 0x2FEA0；相等時 EAX 保持 1 |
| 0002fd77-0002fd85 | src/ui_menu/chintro.c:332-333 | 行為相同 | `CMP [0x53C57],0`（TAVERN_OPTION_STATUS）相等時呼叫 fd2_run_status_screen_member_menu（0x2FFA5），跳到 0x2FE5C 的「還有事嗎」 |
| 0002fd8a-0002fd9b | src/ui_menu/chintro.c:334-337 | 行為相同 | `CMP EAX,[0x53C57]`：EAX 是上一段比較後的 1，即 TAVERN_OPTION_SAVE；相等時推入 EAX（=1）呼叫 fd2_save_current_state_to_slot，參數 1 是以眨眼對話等待讀鍵；src/ 寫字面值 1，編譯器知道 EAX 為 1 而推入暫存器，清 4 byte 後跳到 0x2FE5C |
| 0002fda0-0002fdae | src/ui_menu/chintro.c:338-339 | 行為相同 | `CMP [0x53C57],2`（TAVERN_OPTION_LOAD）相等時呼叫 fd2_load_state_from_selected_slot（0x301F4），跳到 0x2FE5C |
| 0002fdb3-0002fdc0 | src/ui_menu/chintro.c:340-342 | 行為相同 | 其他值（TAVERN_OPTION_DEPART）：以 speaker_portrait_id_table[TOWN_MENU_TAVERN] 開啟肖像 |
| 0002fdc3-0002fdea | src/ui_menu/chintro.c:343-345 | 行為相同 | fd2_display_dialog_scene(data_fd2_all_game_text_ptr, GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT 0x19F, 0xA94CC, 0x140, 0xCD, 0x4C, 0x4A, 0x13, 1)，清 0x24 byte |
| 0002fded-0002fdf4 | src/ui_menu/chintro.c:346 | 行為相同 | fd2_paint_portrait_to_dialog_area(0) |
| 0002fdf7-0002fdfe | src/ui_menu/chintro.c:347-348 | 行為相同 | prompt_result = fd2_dialog_yes_no_prompt_loop()（存 EBX，跨過下一個呼叫）；fd2_animate_dialog_page_advance_collapse() |
| 0002fe03-0002fe0f | src/ui_menu/chintro.c:349-350 | 行為相同 | `CMP EBX,-1`（DIALOG_PROMPT_CANCELLED）相等跳 0x2FE57；`CMP [0x53C57],0`（DIALOG_CHOICE_YES）不等跳 0x2FE57；`&&` 的短路順序相同 |
| 0002fe11-0002fe38 | src/ui_menu/chintro.c:351-353 | 行為相同 | fd2_display_dialog_scene(data_fd2_all_game_text_ptr, GAME_TEXT_LEAVE_BATTLEFIELD_REPLY 0x1A0, PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 138)=0xAAC8C, 0x140, 0xCD, 0x4C, 0x4A, 0x13, 1)，清 0x24 byte；這一頁不重開肖像、不畫肖像畫格 |
| 0002fe3b-0002fe52 | src/ui_menu/chintro.c:354-356 | 行為相同 | delay(200)；fd2_close_intro_dialog_with_slide_out；`MOV EAX,1` 後 JMP 到結尾 0x2FF9E 直接返回：不跑退場動畫，也不釋放、不清 data_fd2_ui_menu_screen_sprite_atlas_buf_ptr，src/ 的 `return 1` 同樣跳過函式尾端的 free |
| 0002fe57-0002fe57 | src/ui_menu/chintro.c:358 | 行為相同 | 取消或選「否」：fd2_close_intro_dialog_with_slide_out 後落到 0x2FE5C |
| 0002fe5c-0002fe9d | src/ui_menu/chintro.c:360-365 | 行為相同 | 三個選項與未成立的離開確認共用：以 speaker_portrait_id_table[TOWN_MENU_TAVERN] 開肖像；fd2_display_dialog_scene(data_fd2_all_game_text_ptr, GAME_TEXT_ASK_MORE_BUSINESS 0x24A, 0xA94CC, 0x140, 0xCD, 0x4C, 0x4A, 0x13, 1)；fd2_paint_portrait_to_dialog_area(0) |
| 0002fea0-0002fea8 | src/ui_menu/chintro.c:367 | 行為相同 | do-while 條件：select_result 零擴展等於 1 時跳回 0x2FD33；取消（0xFF）時往下 |
| 0002feae-0002fed5 | src/ui_menu/chintro.c:369-372 | 行為相同 | fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH, data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, 0)；delay(200)；fd2_play_palette_fade_to_black() |
| 0002feda-0002fee4 | src/ui_menu/chintro.c:373 | 行為相同 | frame（EBX）= 10，除數 10 放 ESI，跳到測試 0x2FF7C；迴圈 11 次（10..0），`TEST`／`JGE` 是有號判斷，與 `frame >= 0`（int）相同 |
| 0002fee9-0002fef8 | src/ui_menu/chintro.c:385 | 行為相同 | 先推入第 4 個參數 SCALED_BLIT_FP_PIXEL - frame * 9（frame×9 以 `SHL 3` 加回自己，`MOV EAX,0x80`／`SUB`），再推入第 3 個參數 snapshot_buf（EDI）；寫成 `0x80 - frame*9` 才是 `MOV`／`SUB`，`frame * -9 + 0x80` 會編成 `NEG`／`ADD` |
| 0002fef9-0002ff07 | src/ui_menu/chintro.c:377-382 | 行為相同 | 索引 data_fd2_ui_town_menu_cursor + town_variant * 6：town_variant 在兩次推入後位於 [ESP+8]，零擴展乘 6，加上 0x5412B 的值放 ECX；寫在引數內才排在兩次推入之後，x、y 兩處共用 ECX |
| 0002ff09-0002ff25 | src/ui_menu/chintro.c:381-384 | 行為相同 | 第 2 個參數：y 表 data_fd2_chapter_intro_portrait_pose_y_row_table（0x52647）零擴展，減 SCREEN_HEIGHT / 2（0x64），乘 frame，`SAR EDX,0x1F`／`IDIV ESI` 有號除以 10，`SHL 7`（乘 SCALED_BLIT_FP_PIXEL），加 0x3200 |
| 0002ff26-0002ff45 | src/ui_menu/chintro.c:377-380 | 行為相同 | 第 1 個參數：x 表 data_fd2_chapter_intro_portrait_pose_x_column_table（0x52635）零擴展，減 0x96，乘 frame，有號除以 10，乘 0x80，加 0x5000（(SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL） |
| 0002ff46-0002ff4b | src/ui_menu/chintro.c:376 | 行為相同 | 呼叫 fd2_blit_scaled_chapter_pose（0x2FB9F），清 16 byte |
| 0002ff4e-0002ff63 | src/ui_menu/chintro.c:386-387 | 行為相同 | memmove(SCREEN_BASE, data_fd2_graphics_work_area_ptr [0x53A49], SCREEN_SIZE 0xFA00)，清 12 byte |
| 0002ff66-0002ff78 | src/ui_menu/chintro.c:388 | 行為相同 | fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX 0xFF, frame << 2)，清 12 byte |
| 0002ff7b-0002ff7e | src/ui_menu/chintro.c:373 | 行為相同 | frame--；`TEST EBX,EBX`／`JGE` 回本體 |
| 0002ff84-0002ff9c | src/ui_menu/chintro.c:391-393 | 行為相同 | free(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr)；清 0；`XOR EAX,EAX` 回傳 0。這一段也是 fd2_run_chapter_intro_menu_typeC 在 0x309FA 跳進來共用的尾段 |
| 0002ff9e-0002ffa4 | src/ui_menu/chintro.c:394 | 行為相同 | 釋放框架、還原 EDI、ESI、EBX，`RET`（cdecl 由呼叫者清參數）；回傳 1 的路徑由 0x2FE52 跳到這裡（fd2_run_give_item_menu 的結尾也跳進這一段，重建版各自有結尾） |
