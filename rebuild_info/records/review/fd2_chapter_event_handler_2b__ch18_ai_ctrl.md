# fd2_chapter_event_handler_2b__ch18_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035091-00035096 | src/field/chevt1.c:1962-1964 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 0003509b-0003509f | src/field/chevt1.c:1966-1967 | 行為相同 | 推入 `AI_CLASS_ATTACK_CHASE_CHAR`（3）、結束索引 0x10 後 `JMP 0x34F37` 進入 fd2_chapter_event_handler_12__ch15_dialog_with_state 的尾段：`PUSH 0x10` 起始索引、`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C）、`ADD ESP,0xC` 清除三個參數、一般 `RET`；三個引數的順序與值與 src/ 相同，callee 的有號比較 JLE 在起訖都是 0x10 時正好執行 1 次；呼叫的回傳值不使用；沒有其他全域寫入 |
