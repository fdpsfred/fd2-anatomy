# fd2_chapter_event_handler_11__ch5_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000346c8-000346cd | src/field/chevt1.c:750-752 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀入口 ESP 以上的位置（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 000346d2-000346dd | src/field/chevt1.c:754 | 行為相同 | 依 cdecl 由右到左推入 `AI_CLASS_ESCAPE_AT_TILE`（7）、結束索引 0x33、起始索引 0x30，與 src/ 的三個引數順序相同；`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C），`ADD ESP,0xC` 由呼叫者清除；回傳值不使用 |
| 000346e0-00034704 | src/field/chevt1.c:755-756 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 6、`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`），`CALL fd2_display_dialog_scene`（0x15F84），`ADD ESP,0x24` 清除 9 個參數；回傳值不使用 |
| 00034707-0003470e | src/field/chevt1.c:757 | 行為相同 | 推入過場事件編號 0x18，`CALL fd2_cutscene_event_trigger`（0x1366A），`ADD ESP,4` 清除；回傳值不使用 |
| 00034711-00034711 | src/field/chevt1.c:758-759 | 行為相同 | `JMP 0x343FA`，此時 ESP 與入口相同，進入 fd2_chapter_event_handler_04__ch1_hawat_berserk 的尾段：由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`、`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`、`SCREEN_PITCH`、`SCREEN_BASE`、段落編號 7、`data_fd2_current_chapter_text_ptr`，`CALL fd2_display_dialog_scene`（0x15F84，呼叫指令在 0x34419）、`ADD ESP,0x24`、`RET`，與 src/ 直接呼叫後返回相同；回傳值不使用；本體沒有其他全域寫入 |
