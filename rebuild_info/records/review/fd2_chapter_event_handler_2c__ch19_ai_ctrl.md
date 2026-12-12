# fd2_chapter_event_handler_2c__ch19_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000350a4-000350a9 | src/field/chevt1.c:2028-2030 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 000350ae-000350b4 | src/field/chevt1.c:2032-2033 | 行為相同 | 依 cdecl 由右到左推入 `AI_CLASS_ATTACK_CHASE_CHAR`（3）、結束索引 0x3B、起始索引 0x1D，與 src/ 的三個引數順序相同；`JMP 0x34F39` 進入 fd2_chapter_event_handler_12__ch15_dialog_with_state 的尾段：`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C）、`ADD ESP,0xC` 由呼叫者清除三個參數、一般 `RET`，與 src/ 直接呼叫後返回相同；呼叫的回傳值不使用；本體沒有其他全域寫入 |
