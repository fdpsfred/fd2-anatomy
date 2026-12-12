# fd2_chapter_event_handler_3c__ch26_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035675-0003567a | src/field/chevt2.c:605 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`__CHK` 返回時彈出自己的參數，ESP 回到入口；函式以 cdecl 從堆疊取 1 個參數 `stepping_char_id`，沒有回傳值 |
| 0003567f-00035698 | src/field/chevt2.c:607 | 行為相同 | `MOV EDX,[ESP+0x4]` 讀 `stepping_char_id`；`MOV EAX,EDX`、`SHL EAX,2`、`ADD EAX,EDX`、`SHL EAX,4` 乘上 0x50（`runtime_char` 元素大小），與 src/ 對 `runtime_char *` 的索引相同（uint32 乘法，號性無關）；`MOV EDX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr` 的指標值；`CMP byte ptr [EDX+EAX+0x6],0x0` 比較元素的 `team`（+0x06，uint8）與 `TEAM_ENEMY`（0），byte 大小、只比相等；`JZ 0x356B6` 在敵方時跳過兩次呼叫直接 RET，與 src/ 的 `!= TEAM_ENEMY` 條件相同 |
| 0003569a-000356a5 | src/field/chevt2.c:608 | 行為相同 | 依 cdecl 由右到左推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0x18、起始索引 0x17，與 src/ 的三個引數順序相同；`CALL 0x3419C`（fd2_set_combat_aux_block_byte_d_low4_for_char_range），`ADD ESP,0xC` 由呼叫者清除三個參數；回傳值不使用 |
| 000356a8-000356b3 | src/field/chevt2.c:609 | 行為相同 | 推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0x38、起始索引 0x35；`CALL 0x3419C`、`ADD ESP,0xC`；回傳值不使用。0x356AE 起的 CALL／ADD／RET 另由 fd2_chapter_event_handler_50__ch30_ai_ctrl 在 0x35F6A JMP 進來共用，是編譯器合併相同尾段，不影響本函式的路徑 |
| 000356b6-000356b6 | src/field/chevt2.c:611 | 行為相同 | bare `RET`，參數由呼叫者清除；兩條路徑（敵方跳過、非敵方呼叫兩次）都在此返回；本函式沒有其他全域寫入 |
