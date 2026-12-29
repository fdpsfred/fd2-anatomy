# fd2_chapter_event_handler_0f__ch5_reinforcement_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003462e-00034633 | src/field/chevt1.c:684-686 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀它（src/ 以 `(void)event_arg` 表示），宣告為 void；EBX 沒有使用 |
| 00034638-00034638 | src/field/chevt1.c:688 | 行為相同 | `MOV dword ptr [0x51A83],0x0`：以 dword 寫入 `data_fd2_battle_cursor_overlay_mode` 值 `CURSOR_OVERLAY_NONE`（0），與 src/ 的指定相同 |
| 00034642-00034653 | src/field/chevt1.c:689-691 | 行為相同 | `MOV byte ptr [0x53AFA],0x1`（`data_fd2_chapter_spawn_exact_position_flag`）、推入出場群組 2、`CALL fd2_place_spawn_group_and_dump_tmp`（0x10B4E）、`ADD ESP,0x4`、`MOV byte ptr [0x53AFA],0x0`；byte 寫入、先後順序與 src/ 相同，回傳值不使用 |
| 0003465a-00034663 | src/field/chevt1.c:692 | 行為相同 | 由右到左推入 Y 0、X 0xE，`CALL fd2_pan_cursor_and_window`（0x135DD），`ADD ESP,0x8` |
| 00034666-0003466d | src/field/chevt1.c:693 | 行為相同 | 推入過場事件 0x17、`CALL fd2_cutscene_event_trigger`（0x1366A）、`ADD ESP,0x4`；回傳值不使用 |
| 00034670-00034670 | src/field/chevt1.c:694 | 行為相同 | `CALL fd2_clear_all_chars_facing`（0x134E4），沒有參數 |
| 00034675-00034680 | src/field/chevt1.c:695 | 行為相同 | 由右到左推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0xC、起始索引 7，`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C），`ADD ESP,0xC`；回傳值不使用 |
| 00034683-0003468e | src/field/chevt1.c:696 | 行為相同 | 同上，推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0x23、起始索引 0x21 後呼叫 0x3419C 並清除 3 個參數；兩次呼叫的先後與 src/ 相同 |
| 00034691-00034691 | src/field/chevt1.c:697-699 | 行為相同 | 堆疊已回到入口 ESP，`JMP 0x34516` 進入 fd2_chapter_event_handler_09__ch3_reinforcement 的尾段：由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 4、`data_fd2_current_chapter_text_ptr`（[0x53A79]），`CALL fd2_display_dialog_scene`（0x15F84）、`ADD ESP,0x24`、`RET`，與 src/ 直接呼叫後返回相同；回傳值不使用 |
