# fd2_chapter_event_handler_1a__ch7_char_cond

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003499b-000349a0 | src/field/chevt1.c:1132-1133 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器；唯一的堆疊參數 `stepping_char_id` 由呼叫者清除（cdecl），沒有回傳值 |
| 000349a5-000349bf | src/field/chevt1.c:1134 | 行為相同 | `MOV EDX,[ESP+4]` 讀參數；`MOV EAX,EDX`、`SHL EAX,2`、`ADD EDX,EAX`、`SHL EDX,4` 把索引乘上 0x50（`runtime_char` 元素大小，32 位元無號乘法的低位，與 C 的索引運算相同）；`MOV EAX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr` 的指標值；`MOVZX EAX,byte [EDX+EAX+6]` 零擴展讀元素的 `team`（+0x06，uint8）；`TEST EAX,EAX`／`JZ 0x349D8`：等於 `TEAM_ENEMY`（0）時直接跳到 RET，否則進入條件區塊，與 `!= TEAM_ENEMY` 相同，零的相等比較沒有號性問題 |
| 000349c1-000349cc | src/field/chevt1.c:1135 | 行為相同 | 由右到左 `PUSH 0`（`AI_CLASS_ATTACK_SEEK_ADVANCE`）、`PUSH 0x1B`、`PUSH 9` 後 `CALL 0x3419C`（`fd2_set_combat_aux_block_byte_d_low4_for_char_range`），三個參數依序是起始索引 9、結束索引 0x1B 與 AI 行為類別 0，cdecl 由本函式以 `ADD ESP,0xC` 清除三個參數；回傳值不使用 |
| 000349cf-000349d4 | src/field/chevt1.c:1136 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr` 的指標值，`MOV byte [EAX+0x10],1` 寫格事件已觸發旗標陣列第 0x10 項為 1，byte 大小的寫入 |
| 000349d8-000349d8 | src/field/chevt1.c:1137-1138 | 行為相同 | `RET`：兩條路徑都在這裡返回，bare RET 由呼叫者清除參數；EAX 不是回傳值 |
