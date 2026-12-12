# fd2_chapter_event_handler_3b__ch26_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035641-00035646 | src/field/chevt2.c:583-584 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 stepper_idx（入口 ESP+4），沒有回傳值 |
| 0003564b-00035664 | src/field/chevt2.c:585 | 行為相同 | `MOV EDX,[ESP+4]` 取 stepper_idx，SHL 2／ADD／SHL 4 得 stepper_idx×0x50（`runtime_char` 元素大小），加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）的指標值後以 byte 比較 +0x06 `team` 與 0（`TEAM_ENEMY`）；`JZ 0x35674` 在等於時直接返回，與 src/ 的 `team != TEAM_ENEMY` 相等比較相同（相等比較沒有號性問題）；索引以 32 位元整數乘，與 src/ 以 `uint32` 索引陣列相同 |
| 00035666-00035671 | src/field/chevt2.c:586 | 行為相同 | 依 cdecl 由右到左推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0x2C、起始索引 0x27，與 src/ 的三個引數順序相同；`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C）後 `ADD ESP,0xC` 由呼叫者清除三個參數；回傳值不使用；本體沒有其他全域寫入 |
| 00035674-00035674 | src/field/chevt2.c:587-588 | 行為相同 | 兩條路徑匯合於一般 `RET`，不清除參數（cdecl），與 src/ 的 void 函式結尾相同 |
