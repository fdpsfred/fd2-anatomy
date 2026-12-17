# fd2_npc_turn_phase_team1

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001d80b-0001d816 | src/battle/btl_ai.c:37-41 | 行為相同 | `PUSH 0x14`／`CALL 0x36CD7`（`__CHK`）是編譯器的堆疊探測；保存 EBX、ESI（EBX 在本體沒有使用，ESI 是迴圈索引 `i`），沒有堆疊區域、沒有參數（唯一呼叫者 fd2_run_full_turn_cycle 在 0x1A4EB 不推入參數），沒有設定回傳值。區域指標 `ch` 只存在 EAX，不佔堆疊 |
| 0001d817-0001d817 | src/battle/btl_ai.c:42 | 行為相同 | `MOV dword [0x51A83],0`：迴圈前把 `data_fd2_battle_cursor_overlay_mode`（uint32）寫成 `CURSOR_OVERLAY_NONE`（0） |
| 0001d821-0001d82c | src/battle/btl_ai.c:43 | 行為相同 | `XOR ESI,ESI` 起始 0，`JMP 0x1D826` 先跳到測試；0x1D825 `INC ESI` 遞增。測試 `CMP ESI,[0x53BEB]`／`JGE 0x1D8B7` 是有號比較，與 `i < (int)data_fd2_battle_runtime_char_count`（int32 與 int 比較）相同；計數為 0 或負時迴圈 0 次，直接到結尾 |
| 0001d832-0001d83c | src/battle/btl_ai.c:44-45 | 行為相同 | `MOV dword [0x51A83],0`（`data_fd2_battle_cursor_overlay_mode` = `CURSOR_OVERLAY_NONE`），`CALL 0x4E031`（`fd2_clear_keyboard_buffer`，沒有參數，回傳不用） |
| 0001d841-0001d851 | src/battle/btl_ai.c:46 | 行為相同 | `ESI*4+ESI` 再 `SHL 4` 得 `i * 0x50`（`sizeof(runtime_char)`），加上 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）得第 i 個 `runtime_char` 的位址，留在 EAX 當 `ch` |
| 0001d853-0001d853 | src/battle/btl_ai.c:47 | 行為相同 | `MOV dword [0x51A8F],0xFF`：行動前把 `data_fd2_chapter_pending_event_handler_idx`（uint32）設成 `CHAPTER_EVENT_HANDLER_NONE` |
| 0001d85d-0001d872 | src/battle/btl_ai.c:48-50 | 行為相同 | `MOVZX EDX,byte [EAX+6]`／`CMP EDX,1`／`JNZ`：`ch->team`（+0x06，uint8 無號擴展）等於 `TEAM_NPC` 才往下；`TEST byte [EAX+5],0x81`／`JNZ`：`ch->flags`（+0x05）的 `CHARFLAG_DEAD \| CHARFLAG_ACTED` 都不成立才往下（兩個 enum 常數 OR 起來是 int，所以是 `TEST byte` 的形式）；`MOVZX EAX,byte [EAX+0x26]`／`TEST EAX,EAX`／`JNZ`：`ch->status_turns[STATUS_PARALYSIS]`（+0x22+4）等於 0 才往下。三個條件任一不成立都跳到 0x1D87E，與 `&&` 的短路順序相同 |
| 0001d874-0001d87b | src/battle/btl_ai.c:51 | 行為相同 | `PUSH EDX`（此時 EDX 仍是與 1 比較相等的 `team`，即 `TEAM_NPC`）、`PUSH ESI`（`i`），`CALL 0x13A9F`（`fd2_enemy_turn_action_dispatcher(uint32 char_idx, uint32 team)`，cdecl），`ADD ESP,8` 清除；回傳不用 |
| 0001d87e-0001d897 | src/battle/btl_ai.c:53-56 | 行為相同 | `CMP dword [0x51A8F],0xFF`／`JZ 0x1D89A`：`data_fd2_chapter_pending_event_handler_idx` 不等於 `CHAPTER_EVENT_HANDLER_NONE` 時，以它重讀的值索引 `CALL [EAX*4+0x51B91]`（`data_fd2_chapter_event_handler_table`，每項 4 byte 的函式指標），推入 `i` 當唯一參數，`ADD ESP,4` 清除。不論角色是否行動都會檢查 |
| 0001d89a-0001d8a7 | src/battle/btl_ai.c:57-58 | 行為相同 | `MOV EAX,[0x53C03]`（`data_fd2_chapter_current_chapter_id`）索引 `CALL [EAX*4+0x51B19]`（`data_fd2_chapter_post_action_handler_table`），推入 `i`，`ADD ESP,4` 清除；每個索引都呼叫 |
| 0001d8aa-0001d8b1 | src/battle/btl_ai.c:59-61 | 行為相同 | `CMP dword [0x53ECC],0`／`JZ 0x1D825`：`data_fd2_battle_end_code` 是 0 就回到遞增處理下一個索引，不是 0 就落到結尾離開迴圈（`break`）。相等比較，號性不影響 |
| 0001d8b7-0001d8b9 | src/battle/btl_ai.c:62-63 | 行為相同 | 迴圈正常結束與 `break` 都到這裡：`POP ESI`、`POP EBX`、`RET`，沒有回傳值 |
