# fd2_chapter_event_handler_0d__ch15_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034e90-00034e9a | src/field/chevt1.c:576-580 | 行為相同 | 編譯器序言 `PUSH 0x2C`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`PUSH EBX` 保存迴圈要用的 callee-saved 暫存器。函式以 cdecl 從堆疊取 1 個參數 event_arg，本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00034e9b-00034ebf | src/field/chevt1.c:582-583 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 6、`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數），`CALL fd2_display_dialog_scene`（0x15F84），`ADD ESP,0x24` 由呼叫者清除 9 個參數；回傳值不使用 |
| 00034ec2-00034ee2 | src/field/chevt1.c:585-587 | 行為相同 | EDX＝0x40 後 `JMP` 到 0x34EDF 先比較：`CMP EDX,0x49`／`JLE`（有號、含等號），與 src/ 的 `int32 i` 由 0x40 到 `i <= 0x49` 相同，執行 10 次、不會 0 次；本體以 SHL 2／LEA／SHL 4 求 i×0x50（`RUNTIME_CHAR_SIZE`），每次重新讀 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）的指標值，以 byte 把立即數 0（`CHAR_SOL`）寫到元素 +0x35（`ai_param1`）；沒有其他寫入 |
| 00034ee4-00034eef | src/field/chevt1.c:588 | 行為相同 | 由右到左推入 `AI_CLASS_ATTACK_CHASE_CHAR`（3）、結束索引 0x49、起始索引 0x40，`CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range`（0x3419C），`ADD ESP,0xC` 由呼叫者清除；回傳值不使用；在迴圈之後執行，順序與 src/ 相同 |
| 00034ef2-00034f01 | src/field/chevt1.c:589-590 | 行為相同 | 推入 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0）、結束索引 0x31、起始索引 0x23 後呼叫 0x3419C 並清除 3 個參數；`POP EBX` 還原後一般 `RET`，由呼叫者清除 event_arg |
