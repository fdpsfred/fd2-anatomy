# fd2_chapter_event_handler_54__ch27_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000360c0-000360c5 | src/field/chevt2.c:1598-1600 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 000360ca-000360d3 | src/field/chevt2.c:1602-1603 | 行為相同 | 推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）；`MOV EAX,[0x53BEB]` 讀 32 位元的 `data_fd2_battle_runtime_char_count`、`DEC EAX` 後推入當結束索引（src/ 的 int32 減 1，0 時得 −1），再 `JMP 0x34F37` 進入 fd2_chapter_event_handler_12__ch15_dialog_with_state 的尾段：`PUSH 0x10` 起始索引、`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C）、`ADD ESP,0xC` 清除三個參數、一般 `RET`；引數順序與 src/ 相同；callee 以有號 JLE（0x341D6）比較，人數不超過 0x10 時結束索引小於 0x10，迴圈 0 次；呼叫的回傳值不使用；沒有其他全域寫入 |
