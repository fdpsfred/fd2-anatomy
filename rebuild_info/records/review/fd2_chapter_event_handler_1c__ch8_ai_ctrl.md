# fd2_chapter_event_handler_1c__ch8_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034a0e-00034a18 | src/field/chevt1.c:1211-1215 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX` 保存 callee-saved 暫存器；唯一的堆疊參數 `event_arg` 本體不讀（src/ 以 `(void)event_arg` 表示），cdecl 由呼叫者清除；沒有回傳值 |
| 00034a19-00034a1b | src/field/chevt1.c:1218 | 行為相同 | `XOR EDX,EDX`、`JMP 0x34A35`：`i = 0` 後先跳到條件判斷，與 for 迴圈先判斷再執行相同 |
| 00034a1d-00034a2f | src/field/chevt1.c:1217-1220 | 行為相同 | `LEA EBX,[EDX+0xa]` 得 `i + 10`；`MOV EAX,EBX`、`SHL EAX,2`、`ADD EBX,EAX`、`SHL EBX,4` 乘上 0x50（`runtime_char` 元素大小）；`MOV EAX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr` 的指標值；`AND byte ptr [EBX+EAX+0x34],0x80` 對元素的 `ai_class`（+0x34，uint8）做 `&= AI_FLAG_HEAL_ITEM_PRIORITY`（0x80），byte 大小的讀改寫，清掉 bit 0～6；索引只在 10..0x1B，乘積不溢位，號性無關 |
| 00034a34-00034a38 | src/field/chevt1.c:1218 | 行為相同 | `INC EDX`、`CMP EDX,0x12`／`JL 0x34A1D`：`i++` 後 `i < 0x12` 的有號比較（`i` 是 int32），共 18 次，不會是 0 次 |
| 00034a3a-00034a3b | src/field/chevt1.c:1222 | 行為相同 | `POP EBX`、`RET`：還原保存的暫存器，bare RET 由呼叫者清除參數；EAX 不是回傳值 |
