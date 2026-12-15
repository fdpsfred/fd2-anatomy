# fd2_run_chapter_intro_menu_typeC

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003072f-00030734 | src/ui_menu/chintro.c:441-442 | 行為相同 | 編譯器序言 `PUSH 0x3c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生。整個函式：cdecl，一個堆疊參數 pose_bitmap（入口 +4），回傳 uint32 固定為 0；唯一呼叫者 fd2_chapter_transition_with_intro 在 0x2D2BF 呼叫（data_fd2_ui_town_menu_cursor == TOWN_MENU_CHURCH）。框架 `SUB ESP,8`：town_variant（uint8）在 [ESP]、select_result（uint8）在 [ESP+4]；EDI 存 pose_bitmap，ESI 是 money_panel_sprite（迴圈後是除數 10），EBX 是 stored_cursor（迴圈後是 frame）。重建版與原版只差 0x3096F-0x3097D 一處暫存器配置（見該段）；原版沒有自己的結尾，0x309FA 跳進 fd2_run_chapter_intro_menu_typeB 的 0x2FF84，重建版是自己的 free、清 0、回傳 0 與結尾 |
| 00030739-0003073f | src/ui_menu/chintro.c:441-449 | 行為相同 | 保存 EBX、ESI、EDI，配置 8 byte 框架，參數 pose_bitmap 載入 EDI，整個函式不改寫 |
| 00030743-00030753 | src/ui_menu/chintro.c:451-453 | 行為相同 | 推入 data_fd2_chapter_current_chapter_id（0x53C03）呼叫 fd2_get_chapter_intro_metadata_entry，清 4 byte；讀回傳項目 +0 的 byte（chapter_intro_metadata_entry.category）存進 [ESP] 的 town_variant |
| 00030756-0003076b | src/ui_menu/chintro.c:455-458 | 行為相同 | fd2_load_dat_resource(data_fd2_string_resource_filename_fdother_dat 0x51A4D, 舊的 data_fd2_ui_menu_screen_sprite_atlas_buf_ptr 0x54147, FDOTHER_TOWN_MENU_ATLAS 0xE)，清 12 byte；回傳寫回 0x54147 |
| 00030770-00030782 | src/ui_menu/chintro.c:459 | 行為相同 | fd2_blit_indexed_sprite_rle(SCREEN_BASE 0xA0000, SCREEN_PITCH 0x140, atlas=EAX, 0)，清 16 byte |
| 00030785-00030794 | src/ui_menu/chintro.c:460-461 | 行為相同 | fd2_play_palette_fade_in()；delay(200) |
| 00030797-000307a4 | src/ui_menu/chintro.c:462-463 | 行為相同 | `MOVZX` 讀 data_fd2_chapter_intro_menu_speaker_portrait_id_table[TOWN_MENU_CHURCH]（0x5265D，第 4 項）推入，呼叫 fd2_dialog_open_speaker_portrait |
| 000307a7-000307af | src/ui_menu/chintro.c:465-468 | 行為相同 | money_panel_sprite（ESI）= 圖集 +0xA 的 int32 位移加圖集起點；起點由全域 0x54147 重讀，`MOV ESI,[EAX+0xA]`／`ADD ESI,EAX`：src/ 由全域讀、表項寫在加號左邊才是這三條（寫成區域 atlas 時圖集留在 EBX、少一條載入） |
| 000307b1-000307c1 | src/ui_menu/chintro.c:469 | 行為相同 | fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 5, 95)=0xA76C5, money_panel_sprite, SCREEN_PITCH)，清 12 byte |
| 000307c4-000307dd | src/ui_menu/chintro.c:470-471 | 行為相同 | fd2_render_decimal_number_to_buffer(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99)=0xA7BD0, 0x140, data_fd2_shared_party_total_gold [0x53BF3], UI_SPRITE_DIGITS_WHITE 0x1F, GOLD_DISPLAY_DIGITS 8)，清 20 byte |
| 000307e0-000307f6 | src/ui_menu/chintro.c:472-474 | 行為相同 | fd2_dialog_sprite_blit_normal(data_fd2_ui_slide_bg_snapshot_buf_ptr [0x53C5F] + 0x76C5, money_panel_sprite, 0x140)，清 12 byte |
| 000307f9-00030818 | src/ui_menu/chintro.c:475-477 | 行為相同 | fd2_render_decimal_number_to_buffer(data_fd2_ui_slide_bg_snapshot_buf_ptr + 0x7BD0, 0x140, 金錢, 0x1F, 8)，清 20 byte；全域指標在推入第 2 個參數之後才讀 |
| 0003081b-00030842 | src/ui_menu/chintro.c:479-481 | 行為相同 | fd2_display_dialog_scene(data_fd2_all_game_text_ptr [0x53A7D], GAME_TEXT_ASK_BUSINESS 0x249, 0xA94CC, 0x140, 0xCD, 0x4C, 0x4A, 0x13, 1)，清 0x24 byte |
| 00030845-0003084c | src/ui_menu/chintro.c:482 | 行為相同 | fd2_paint_portrait_to_dialog_area(0) |
| 0003084f-0003084f | src/ui_menu/chintro.c:484 | 行為相同 | stored_cursor = 0（EBX） |
| 00030851-0003085e | src/ui_menu/chintro.c:485-487 | 行為相同 | 迴圈起點：data_fd2_ui_menu_cursor_idx（0x53C57）= stored_cursor；fd2_animate_chapter_intro_dialog_wings(0) |
| 00030861-00030872 | src/ui_menu/chintro.c:488-491 | 行為相同 | fd2_chapter_intro_menu_input_loop 回傳的低 byte 存進 [ESP+4]；與 1（MENU_SELECT_CONFIRMED）相等比較，成立時 stored_cursor = data_fd2_ui_menu_cursor_idx |
| 00030878-00030882 | src/ui_menu/chintro.c:492-493 | 行為相同 | fd2_animate_chapter_intro_dialog_wings(1)；無條件呼叫 fd2_close_intro_dialog_with_slide_out |
| 00030887-0003088f | src/ui_menu/chintro.c:494 | 行為相同 | select_result 零擴展與 1 比較，不等跳到迴圈條件 0x30916；相等時 EAX 保持 1 |
| 00030895-000308a3 | src/ui_menu/chintro.c:495-496 | 行為相同 | `CMP [0x53C57],0`（CHURCH_OPTION_STATUS）相等時呼叫 fd2_run_status_screen_member_menu（0x2FFA5），跳到 0x308D2 |
| 000308a5-000308b2 | src/ui_menu/chintro.c:497-498 | 行為相同 | `CMP EAX,[0x53C57]`：EAX 是上一段比較後的 1，即 CHURCH_OPTION_GIVE；相等時呼叫 fd2_run_give_item_menu（0x2F8EA） |
| 000308b4-000308c2 | src/ui_menu/chintro.c:499-500 | 行為相同 | `CMP [0x53C57],2`（CHURCH_OPTION_REVIVE）相等時呼叫 fd2_run_revive_menu_main（0x30DC3） |
| 000308c4-000308cd | src/ui_menu/chintro.c:501-503 | 行為相同 | `CMP [0x53C57],3`（CHURCH_OPTION_PROMOTE）相等時呼叫 fd2_run_class_promotion_menu_main（0x31385）；其他值不呼叫，同樣往下 |
| 000308d2-00030913 | src/ui_menu/chintro.c:504-509 | 行為相同 | 以 speaker_portrait_id_table[TOWN_MENU_CHURCH] 開肖像；fd2_display_dialog_scene(data_fd2_all_game_text_ptr, GAME_TEXT_ASK_MORE_BUSINESS 0x24A, 0xA94CC, 0x140, 0xCD, 0x4C, 0x4A, 0x13, 1)；fd2_paint_portrait_to_dialog_area(0) |
| 00030916-0003091e | src/ui_menu/chintro.c:511 | 行為相同 | do-while 條件：select_result 零擴展等於 1 時跳回 0x30851 |
| 00030924-0003094b | src/ui_menu/chintro.c:513-516 | 行為相同 | fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH, data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, 0)；delay(200)；fd2_play_palette_fade_to_black() |
| 00030950-0003095a | src/ui_menu/chintro.c:517 | 行為相同 | frame（EBX）= 10，除數 10 放 ESI，跳到測試 0x309F2；11 次、有號 `JGE` |
| 0003095f-0003096e | src/ui_menu/chintro.c:529 | 行為相同 | 推入 SCALED_BLIT_FP_PIXEL - frame * 9（`SHL 3` 加回自己、`MOV EAX,0x80`／`SUB`）與 pose_bitmap（EDI） |
| 0003096f-0003097d | src/ui_menu/chintro.c:521-528 | 行為相同 | 索引 data_fd2_ui_town_menu_cursor + town_variant * 6 放 ECX，運算與值相同，只有暫存器配置不同：原版 town_variant×6 算在 EAX、`MOV ECX,[0x5412B]`、`ADD ECX,EAX`（4 條），重建版算在 ECX 後 `ADD ECX,[0x5412B]`（3 條）。同一份寫法在 fd2_run_chapter_intro_menu_typeB 編出原版的 4 條；試過運算元對調、索引改無號運算、拿掉 atlas 區域變數、money_panel_sprite 改 uint32、區域變數宣告順序，都不改變這 3 條；索引先存進區域變數則整個排到兩次推入之前（差更多）。EAX 隨即被覆寫，ECX 的值相同 |
| 0003097f-0003099b | src/ui_menu/chintro.c:525-528 | 行為相同 | 第 2 個參數：y 表 data_fd2_chapter_intro_portrait_pose_y_row_table（0x52647）零擴展，減 0x64，乘 frame，`SAR EDX,0x1F`／`IDIV ESI` 有號除以 10，`SHL 7`，加 0x3200 |
| 0003099c-000309bb | src/ui_menu/chintro.c:521-524 | 行為相同 | 第 1 個參數：x 表 data_fd2_chapter_intro_portrait_pose_x_column_table（0x52635）零擴展，減 0x96，乘 frame，有號除以 10，乘 0x80，加 0x5000 |
| 000309bc-000309c1 | src/ui_menu/chintro.c:520 | 行為相同 | 呼叫 fd2_blit_scaled_chapter_pose（0x2FB9F），清 16 byte |
| 000309c4-000309d9 | src/ui_menu/chintro.c:530-531 | 行為相同 | memmove(SCREEN_BASE, data_fd2_graphics_work_area_ptr [0x53A49], SCREEN_SIZE 0xFA00) |
| 000309dc-000309ee | src/ui_menu/chintro.c:532 | 行為相同 | fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, frame << 2) |
| 000309f1-000309f4 | src/ui_menu/chintro.c:517 | 行為相同 | frame--；`TEST`／`JGE` 回本體 |
| 000309fa-000309fa | src/ui_menu/chintro.c:535-538 | 行為相同 | `JMP 0x2FF84` 進入 fd2_run_chapter_intro_menu_typeB 的尾段：free(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr)、清 0、回傳 0、`ADD ESP,8`、還原 EDI、ESI、EBX、`RET`；兩個函式的框架與保存的暫存器相同，重建版寫成自己的同樣四件事 |
