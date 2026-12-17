# fd2_check_all_player_acted_or_incapacitated

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013565-0001356f | src/battle/btl_turn.c:216-220 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測與 0x1356F `PUSH EBX` 保存被呼叫者保存的 EBX（在 0x135DB 還原）；函式沒有參數、沒有框架區域，三個區域變數 `char_idx`、`rc`、`all_done` 都放在暫存器（EDX、EAX、ECX），不配置堆疊槽。src/ 的宣告（`src/include/battle.h`）是 `void (void)`，與 asm 不讀入口 ESP 以上的堆疊位置相符。重建版整個本體的指令與原版逐條相同（`fndiff.py` 34 條、差異 0） |
| 00013570-00013570 | src/battle/btl_turn.c:222 | 行為相同 | `MOV ECX,1`：`all_done = 1`，在迴圈之前設定，迴圈 0 次時保持 1 |
| 00013575-00013580 | src/battle/btl_turn.c:223-224 | 行為相同 | 0x13575 `XOR EDX,EDX` 設 `char_idx = 0`；0x1357A `CMP EDX,[0x53BEB]` 與 0x13580 `JGE` 是有號比較，fixup 指向 0x53BEB，即 `data_fd2_battle_runtime_char_count`（header 宣告為 `int32`，`int` 與 `int32` 的比較是有號，與 `JGE` 相符）；每一輪重讀這個全域，計數為 0 或負時迴圈 0 次，直接到 0x135AF；0x13579 `INC EDX` 是 `char_idx++` |
| 00013582-00013592 | src/battle/btl_turn.c:225 | 行為相同 | 0x13582-0x1358A `MOV EAX,EDX`、`SHL EAX,2`、`LEA EBX,[EDX+EAX]`、`SHL EBX,4` 算出 `char_idx * 0x50`，即 `sizeof(runtime_char)`（`RUNTIME_CHAR_SIZE`，由 `ASSERT_SIZE` 固定）；0x1358D `MOV EAX,[0x53A45]` 每一輪重讀 `data_fd2_battle_runtime_char_array_ptr`（fixup 指向 0x53A45），0x13592 `ADD EAX,EBX` 得 `rc = &data_fd2_battle_runtime_char_array_ptr[char_idx]` |
| 00013594-00013598 | src/battle/btl_turn.c:226 | 行為相同 | `TEST byte ptr [EAX+5],0x81`：位元組大小讀 +0x05 的 `runtime_char.flags`（`ASSERT_OFFSET` 固定），遮罩 0x81 是 `CHARFLAG_DEAD \| CHARFLAG_ACTED`（0x01 \| 0x80）；任一位元成立就 `JNE` 回到 0x13579，下一個條件不讀，與 `&&` 的短路相同。只讀不寫 |
| 0001359a-000135a1 | src/battle/btl_turn.c:227 | 行為相同 | `MOVZX EBX,byte ptr [EAX+6]` 無號擴展讀 +0x06 的 `runtime_char.team`（uint8），`CMP EBX,2` 與 `TEAM_PLAYER`（2）比相等，不等就回到 0x13579；相等比較不涉號性 |
| 000135a3-000135a9 | src/battle/btl_turn.c:228 | 行為相同 | `MOVZX EAX,byte ptr [EAX+0x26]` 無號擴展讀 +0x26 的位元組，即 `runtime_char.status_turns`（+0x22）的第 `STATUS_PARALYSIS`（4）個元素；`TEST EAX,EAX` 非 0（麻痺）就回到 0x13579。EAX 被這次讀取覆寫，下一輪在 0x1358D 重算 `rc` |
| 000135ab-000135ad | src/battle/btl_turn.c:229 | 行為相同 | 三個條件都成立（活著、本回合未行動、我方、未麻痺）時 `XOR ECX,ECX` 設 `all_done = 0`，`JMP` 回到 0x13579 繼續迴圈：找到一個仍可行動的角色後不提早離開，迴圈總是走完全部 `data_fd2_battle_runtime_char_count` 個角色，兩邊相同；迴圈內沒有寫入記憶體、沒有呼叫 |
| 000135af-000135b2 | src/battle/btl_turn.c:232-233 | 行為相同 | `CMP ECX,1`、`JNE 0x135DB`：src/ 寫成 `all_done == 1`（附原版位址的註解），與原版的比較指令相同；`all_done` 只會是 0 或 1，寫成非 0 判斷也同義，但照原版的比較寫 |
| 000135b4-000135c5 | src/battle/btl_turn.c:234-236 | 行為相同 | 0x135B4 `MOV byte ptr [0x51AAC],0` 寫位元組大小的 `data_fd2_ui_play_active_flag`（header 宣告為 `uint8`、位址 0x51AAC）；0x135BB `MOV dword ptr [0x51A83],0` 寫 32 位元的 `data_fd2_battle_cursor_overlay_mode`（`uint32`、位址 0x51A83）為 `CURSOR_OVERLAY_NONE`（0）；寫入順序與 src/ 相同，都在呼叫之前完成；0x135C5 `CALL 0x1A30B` 是 `fd2_run_full_turn_cycle`，沒有參數，回傳值不使用 |
| 000135ca-000135dc | src/battle/btl_turn.c:237-240 | 行為相同 | 0x135CA `MOV dword ptr [0x51A83],1` 寫 `CURSOR_OVERLAY_CURSOR_ONLY`（1），0x135D4 `MOV byte ptr [0x51AAC],1` 把 `data_fd2_ui_play_active_flag` 設回 1，順序與 src/ 相同；兩個寫入都是無條件寫定值，不還原呼叫前的值，src/ 同樣寫定值。0x135DB `POP EBX`、0x135DC `RET` 不帶清除量；函式是 `void`，EAX 只留著迴圈最後讀的值或 callee 留下的值，不是回傳值 |
