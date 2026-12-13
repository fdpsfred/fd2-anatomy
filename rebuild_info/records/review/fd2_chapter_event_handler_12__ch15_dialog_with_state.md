# fd2_chapter_event_handler_12__ch15_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034f02-00034f07 | src/field/chevt1.c:763-765 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00034f0c-00034f30 | src/field/chevt1.c:767-768 | 行為相同 | 依 cdecl 由右到左推入眨眼旗標 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落 8，最後推 `data_fd2_current_chapter_text_ptr`（0x53A79 的 32 位元值），與 src/ 九個引數的順序相同；`CALL fd2_display_dialog_scene`（0x15F84）後 `ADD ESP,0x24` 由呼叫者清除九個參數；回傳值 EAX 不使用 |
| 00034f33-00034f41 | src/field/chevt1.c:769 | 行為相同 | 推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0x22、起始索引 0x10，與 src/ 的三個引數順序相同；`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C）後 `ADD ESP,0xC` 清除參數、一般 `RET`；呼叫的回傳值不使用；本體沒有其他全域寫入。0x34F37 起的尾段另被 2b、2d、54 跳入，0x34F39 起被 2c、30 跳入，是編譯器合併相同尾段，不影響本函式的路徑 |
