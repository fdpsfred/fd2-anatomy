# fd2_chapter_event_handler_2d__ch19_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000350b9-000350be | src/field/chevt1.c:2013-2015 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 000350c3-000350c7 | src/field/chevt1.c:2017-2018 | 行為相同 | 推入 `AI_CLASS_ATTACK_CHASE_CHAR`（3）、結束索引 0x1F 後 `JMP 0x34F37` 進入 fd2_chapter_event_handler_12__ch15_dialog_with_state 的尾段：`PUSH 0x10` 起始索引、`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C）、`ADD ESP,0xC` 清除三個參數、一般 `RET`；三個引數的順序與值與 src/ 相同（範圍 0x10～0x1F，16 個角色槽）；呼叫的回傳值不使用；沒有其他全域寫入 |
