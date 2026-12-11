# fd2_set_combat_aux_block_byte_d_low4_for_char_range

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003419c-000341a7 | src/battle/btl_turn.c:308-312 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `i`（EDX）與 `unit`（EAX）都在暫存器。三個參數都經堆疊傳入、`RET` 不帶數字，呼叫者清除，與 src/ 的 cdecl 原型（`int start_idx, int end_idx, uint32 ai_class`）相同 |
| 000341a8-000341b4 | src/battle/btl_turn.c:314 | 行為相同 | ESP 為入口 −8：`[ESP+0x10]`（入口 +8）是 `end_idx` 載入 ESI，`[ESP+0x14]`（入口 +0xC）是 `ai_class` 載入 ECX，`[ESP+0xC]`（入口 +4）是 `start_idx` 載入 EDX 當 `i` 的初值；`JMP 0x341D4` 先檢查條件，`start_idx > end_idx` 時一次都不寫 |
| 000341b6-000341c6 | src/battle/btl_turn.c:315 | 行為相同 | `MOV EAX,EDX`、`SHL EAX,2`、`ADD EAX,EDX`、`SHL EAX,4` 是 `i * sizeof(runtime_char)`（×0x50，`RUNTIME_CHAR_SIZE`）；`MOV EBX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr` 的值、`ADD EAX,EBX` 得 `&data_fd2_battle_runtime_char_array_ptr[i]`。索引在呼叫者給的範圍內（最大 0x4A），乘積不溢位 |
| 000341c8-000341d0 | src/battle/btl_turn.c:316 | 行為相同 | `MOV BL,[EAX+0x34]` 讀 `unit->ai_class`（+0x34，byte）；`AND BL,0xF0` 是 `& ~AI_CLASS_MASK`，保留高 4 bit 的旗標；`OR BL,CL` 是 `\| (uint8)ai_class`，OR 之前沒有遮罩，src/ 也只截成 byte、不遮罩；`MOV [EAX+0x34],BL` 寫回同一個 byte。整個運算都是 8 位元，沒有擴展。唯一的副作用是這個欄位的寫入 |
| 000341d3-000341d6 | src/battle/btl_turn.c:314 | 行為相同 | `INC EDX` 是 `i++`；`CMP EDX,ESI`、`JLE 0x341B6` 是有號比較且含等號，與 src/ 的 `int i <= int end_idx` 相同；迴圈 `end_idx - start_idx + 1` 次，起點大於終點時 0 次 |
| 000341d8-000341da | src/battle/btl_turn.c:318 | 行為相同 | `POP ESI`、`POP EBX` 還原保存的暫存器，`RET` 由呼叫者清除參數；沒有回傳值，src/ 為 `void` |
