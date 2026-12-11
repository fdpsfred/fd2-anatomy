# fd2_show_damage_number

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001e0db-0001e0ec | src/anim/anicombt.c:665-666 | 行為相同 | `PUSH 0x28`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x8`（5 byte 的 `digits` 對齊成 8）。`MOV EBP,[ESP+0x1c]` 取第 1 個堆疊參數 `amount`（ESP 為入口 −0x18）。cdecl 三個堆疊參數，呼叫者清除，與 anim.h 的原型相符 |
| 0001e0f0-0001e0f8 | src/anim/anicombt.c:667-669 | 行為相同 | `MOV EDI,ESP`、`MOV ESI,0x52045`、`MOVSD`、`MOVSB`：資料區的 5 byte（四個空白加 0）複製到框架底，排在另外兩個區域變數的初值之前。src/ 是帶初值的區域陣列 `char digits[5] = "    "`，重建版同樣以 MOVSD 加 MOVSB 在同一位置複製（初值在本檔的資料段），內容與 0x52045 逐 byte 相同 |
| 0001e0f9-0001e0fe | src/anim/anicombt.c:670-671 | 行為相同 | `MOV EDI,3`（`slots_after`）、`XOR ESI,ESI`（`next_digit`）：兩個無號區域變數的初值 |
| 0001e100-0001e118 | src/anim/anicombt.c:678-680 | 行為相同 | 第 3 個參數 `target_idx`（[ESP+0x24]，整個 dword）×5、再 `SHL 4` 得 ×0x50（`sizeof(runtime_char)`），加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`；`MOVZX EDX,byte [EAX]`（`pos_x`）、`MOVZX EBX,byte [EAX+1]`（`pos_y`），零延伸到 int |
| 0001e11c-0001e158 | src/anim/anicombt.c:682-688 | 行為相同 | x：`[0x53aa9]` `data_fd2_battle_view_window_origin_x` 減 1，`JLE`（有號）出去；原點加 `[0x51a87]` `data_fd2_battle_view_window_width_tiles`，`JGE` 出去。y：`[0x53aad]` 原點減 1，`JL` 出去；原點加 `[0x51a8b]` 高，`JG` 出去。四個比較都是有號，與 src/ 的 `(int)` 轉型相符，順序與短路相同。被裁掉時跳到 0x10B46（fd2_noop_stub_b43 內的共用結尾：`ADD ESP,8`、還原 EBP、EDI、ESI、EBX、`RET`），重建版是自己的同一段結尾；什麼都沒寫入，佇列長度不變 |
| 0001e15e-0001e160 | src/anim/anicombt.c:690 | 行為相同 | `XOR EBX,EBX`（`slot` = 0）、`JMP` 先到測試 |
| 0001e162-0001e168 | src/anim/anicombt.c:706-710 | 行為相同 | 長度不夠的那一支：`MOV byte [EAX+0x53c6c],0`，EAX 是 0x1E1B2-0x1E1B7 算好的 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx` + `slot`；寫 `FLOATING_DAMAGE_SPRITE_NONE` 到 `data_fd2_battle_floating_damage_sprite_id_queue` |
| 0001e169-0001e16e | src/anim/anicombt.c:690、711 | 行為相同 | `DEC EDI`（`slots_after--`）、`INC EBX`（`slot++`）；`CMP EBX,4`、`JGE`（有號，`(int)FLOATING_DAMAGE_SPRITES_PER_ENTRY`）：固定 4 圈 |
| 0001e170-0001e180 | src/anim/anicombt.c:691 | 行為相同 | 推入 EBP（`amount`）、0x501B6（"%d"）、`LEA EAX,[ESP+8]`（`digits`）呼叫 sprintf（0x377D9），`ADD ESP,0xC` 呼叫者清除。每圈都重新格式化 |
| 0001e183-0001e193 | src/anim/anicombt.c:693-695 | 行為相同 | `MOV AL,BL`、`MOV AH,5`、`MUL AH`、`ADD DL,2`：byte 運算 `slot * FLOATING_DAMAGE_SPRITE_STEP_X + 2`，結果只取低 byte（src/ 的 `(uint8)` 轉型）；讀 `[0x53ec4]` 後寫 `[EBX+EAX+0x53d34]` `data_fd2_battle_floating_damage_x_offset_queue[queue_idx + slot]` |
| 0001e19a-0001e19e | src/anim/anicombt.c:696-697 | 行為相同 | `MOV DL,[ESP+0x24]`：`target_idx` 的低 byte，寫 `[EBX+EAX+0x53dfc]` `data_fd2_battle_floating_damage_target_char_idx_queue`；EAX 沿用上一段讀的佇列長度（兩段之間沒有寫它） |
| 0001e1a5-0001e1af | src/anim/anicombt.c:699 | 行為相同 | `MOV EAX,ESP`（`digits`）推入呼叫 strlen（0x37805），結果存 EDX（`len`），`ADD ESP,4` |
| 0001e1b2-0001e1bb | src/anim/anicombt.c:700-701 | 行為相同 | 重讀 `[0x53ec4]` 加 EBX 得兩支共用的佇列位置；`CMP EDX,EDI`、`JBE`：無號比較 `len > slots_after`，長度不大於時到 0x1E162。src/ 兩者都是 `uint32`，運算元順序與原版相同（註解附 0x1E1B9） |
| 0001e1bd-0001e1c7 | src/anim/anicombt.c:702-704 | 行為相同 | `MOV DL,[ESP+0x20]`（`digit_zero_sprite` 的低 byte）、`ADD DL,[ESP+ESI]`（`digits[next_digit]`）、`SUB DL,0x30`（`'0'`），byte 運算沒有號性延伸，寫 `[EAX+0x53c6c]` `data_fd2_battle_floating_damage_sprite_id_queue` |
| 0001e1cd-0001e1ce | src/anim/anicombt.c:705 | 行為相同 | `INC ESI`（`next_digit++`，只在顯示數字的那一支）、`JMP` 到 0x1E169 的遞增 |
| 0001e1d0-0001e1d7 | src/anim/anicombt.c:714-715 | 行為相同 | `ADD dword [0x53ec4],4`：`data_fd2_battle_spell_aoe_count_and_fx_queue_idx += FLOATING_DAMAGE_SPRITES_PER_ENTRY`，不檢查上限；`JMP 0x10B46` 到共用結尾，重建版是自己的同一段結尾。全函式只寫三個佇列與佇列長度，沒有 I/O 與亂數 |
