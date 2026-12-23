# fd2_find_char_at_cursor_pos

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012c0d-00012c18 | src/battle/btl_turn.c:122-127 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；保存 EBX、ESI 兩個被呼叫者保存的暫存器，沒有 `SUB ESP`。本體不讀 EAX、EDX 或入口 ESP 以上的堆疊，與 src/ 的 `(void)` 無參數相同。整個函式 30 條指令與重建版逐條相同（`fndiff.py` differing 0） |
| 00012c19-00012c21 | src/battle/btl_turn.c:129-130 | 行為相同 | `MOV EBX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr`（`runtime_char *`）當元素游標 `rc`；`XOR ESI,ESI` 是 `char_idx = 0`；`JMP 0x12C27` 先做條件判斷，迴圈本體在第一次判斷前不執行 |
| 00012c23-00012c26 | src/battle/btl_turn.c:130, 140 | 行為相同 | `ADD EBX,0x50` 是迴圈本體最後的 `rc++`（`runtime_char` 大小 0x50，`RUNTIME_CHAR_SIZE`），`INC ESI` 是 for 的 `char_idx++`；兩者同步前進一個元素 |
| 00012c27-00012c2d | src/battle/btl_turn.c:130 | 行為相同 | `CMP ESI,[0x53BEB]`／`JGE 0x12C58`：與 `data_fd2_battle_runtime_char_count`（`int32`）做有號比較，src/ 的 `int < int32` 也是有號；數量為 0 或負時一次都不進入本體，直接走到回傳 −1 |
| 00012c2f-00012c44 | src/battle/btl_turn.c:133-136 | 行為相同 | `MOVZX EDX,byte [EBX]` 讀 `rc->pos_x`（+0x00）進 `tile_x`，`MOVZX EAX,byte [EBX+1]` 讀 `rc->pos_y`（+0x01）進 `tile_y`，兩者零延伸；`CMP EDX,[0x53AB1]`／`JNZ` 與 `data_fd2_battle_cursor_world_x`（`uint32`）、`CMP EAX,[0x53AB5]`／`JNZ` 與 `data_fd2_battle_cursor_world_y`（`uint32`）比較相等，不相等就跳到 0x12C23 的遞增。只比相等，號性不影響；兩個座標都在第一次比較之前讀出，src/ 以兩個區域變數寫出這個順序；`&&` 的短路順序 x 先 y 後相同 |
| 00012c46-00012c51 | src/battle/btl_turn.c:137 | 行為相同 | `PUSH ESI`、`CALL 0x3453E`（`fd2_check_char_is_dead`）、`ADD ESP,4`：cdecl 堆疊參數一個 dword，傳 `(uint32)char_idx`，呼叫者清堆疊；只有座標相符時才呼叫。`TEST EAX,EAX`／`JNZ 0x12C23`：回傳非 0（已陣亡）時繼續下一個，與 `!fd2_check_char_is_dead(...)` 相同 |
| 00012c53-00012c57 | src/battle/btl_turn.c:138 | 行為相同 | `MOV EAX,ESI` 回傳目前索引 `char_idx`，還原 ESI、EBX 後 `RET`；找到第一個符合的就離開，沒有其他副作用 |
| 00012c58-00012c5f | src/battle/btl_turn.c:142 | 行為相同 | 走完全部槽仍沒找到：`MOV EAX,0xffffffff` 回傳 `CHAR_IDX_NONE`（−1），還原暫存器後 `RET`。整個函式沒有全域寫入、I/O 或亂數抽取 |
