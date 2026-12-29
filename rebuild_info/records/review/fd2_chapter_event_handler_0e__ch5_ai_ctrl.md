# fd2_chapter_event_handler_0e__ch5_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000345ea-000345ef | src/field/chevt1.c:619-621 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 000345f4-000345ff | src/field/chevt1.c:623 | 行為相同 | 依 cdecl 由右到左推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0x28、起始索引 0x25，與 src/ 的三個引數順序相同；`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C），`ADD ESP,0xC` 由呼叫者清除；回傳值不使用 |
| 00034602-0003460d | src/field/chevt1.c:624 | 行為相同 | 同上，推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0x18、起始索引 0xD 後呼叫 0x3419C 並清除 3 個參數；兩次呼叫的先後與 src/ 相同 |
| 00034610-00034629 | src/field/chevt1.c:625-626 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 3，再 `JMP 0x3452F` 進入 fd2_chapter_event_handler_09__ch3_char_cond 的尾段：`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數）、`CALL fd2_display_dialog_scene`（0x15F84）、`ADD ESP,0x24` 清除 9 個參數、`RET`，與 src/ 直接呼叫後返回相同；回傳值不使用；本體沒有其他全域寫入 |
