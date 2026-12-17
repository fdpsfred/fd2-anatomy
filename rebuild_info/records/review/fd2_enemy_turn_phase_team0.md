# fd2_enemy_turn_phase_team0

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 1d8ba-1d8d1 | src/battle/btl_ai.c:87-92 | 行為相同 | 整個函式：沒有參數也沒有回傳值（不讀入口 ESP 以上，EAX 不作回傳）；`PUSH 0x14`／`CALL __CHK` 序言，保存 EBX、ESI，沒有區域堆疊框架；ESI 是兩輪迴圈的角色索引 i。第 1 輪 i 從 0 起，先跳到比較處：與 `data_fd2_battle_runtime_char_count`（0x53BEB，int32）有號比較、JGE 離開，count 為 0 時一次也不執行；0x1D8CA 的 INC 是迴圈遞增。 |
| 1d8d7-1d8e1 | src/battle/btl_ai.c:93-94 | 行為相同 | `data_fd2_battle_cursor_overlay_mode`（0x51A83）寫 0（`CURSOR_OVERLAY_NONE`），再呼叫 fd2_clear_keyboard_buffer（0x4E031），不帶參數。 |
| 1d8e6-1d8f8 | src/battle/btl_ai.c:95-96 | 行為相同 | i×4、LEA 加回 i、SHL 4 得 i×0x50，加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）的值得 `&array_ptr[i]`（`runtime_char` 80 byte）；`data_fd2_chapter_pending_event_handler_idx`（0x51A8F）寫 0xFF（`CHAPTER_EVENT_HANDLER_NONE`），在資格判斷之前，每個角色都寫。 |
| 1d902-1d916 | src/battle/btl_ai.c:97-99 | 行為相同 | `team`（+6）byte 零擴展到 EDX 與 0（`TEAM_ENEMY`）比較；`flags`（+5）byte 與 0x81（`CHARFLAG_DEAD \| CHARFLAG_ACTED`）TEST；`status_turns[STATUS_PARALYSIS]`（+0x26）byte 零擴展與 0 比較；任一不成立就跳到 0x1D94A 的事件處理，與 `&&` 的短路順序相同。 |
| 1d918-1d92a | src/battle/btl_ai.c:100-101 | 行為相同 | fd2_ai_score_offensive_spell（0x1598A）參數 i、EDX（剛判斷為 0 的 `team`，即 `TEAM_ENEMY`）；fd2_ai_score_item_use（0x1567E）參數 i、0（`TEAM_ENEMY`）；都是 cdecl、呼叫者 `ADD ESP,8`，兩個回傳值都不讀。 |
| 1d92d-1d947 | src/battle/btl_ai.c:102-105 | 行為相同 | `data_fd2_battle_ai_best_spell_score`（0x53C23，int32）與 6（`AI_SCORE_ACTION_THRESHOLD`）有號比較、JGE 直接分派；否則 `data_fd2_battle_ai_best_item_score`（0x53C33，int32）有號 JL 6 就跳過；分派呼叫 fd2_enemy_turn_action_dispatcher（0x13A9F）參數 i、0（`TEAM_ENEMY`），`ADD ESP,8`。src/ 兩個分數都是 int32 與 `(int)` 常數比較，同為有號。 |
| 1d94a-1d963 | src/battle/btl_ai.c:107-110 | 行為相同 | `data_fd2_chapter_pending_event_handler_idx` 整個 dword 與 0xFF 比較，相等就跳過；否則以它為索引讀 `data_fd2_chapter_event_handler_table`（0x51B91，每項 4 byte）的函式指標間接呼叫，參數 i，`ADD ESP,4`。不論角色是否合格都執行。 |
| 1d966-1d973 | src/battle/btl_ai.c:111-112 | 行為相同 | 以 `data_fd2_chapter_current_chapter_id`（0x53C03）為索引讀 `data_fd2_chapter_post_action_handler_table`（0x51B19）的函式指標間接呼叫，參數 i，`ADD ESP,4`；每個角色都呼叫。 |
| 1d976-1d983 | src/battle/btl_ai.c:113-114 | 行為相同 | `data_fd2_battle_end_code`（0x53ECC）dword 與 0 比較，非 0 跳到 0x1DA13 返回（不進第 2 輪），否則 JMP 回 0x1D8CA 遞增 i。 |
| 1d988-1d993 | src/battle/btl_ai.c:116 | 行為相同 | 第 2 輪 i 從 0 起，先跳到比較處，與 `data_fd2_battle_runtime_char_count` 有號比較、JGE 到 0x1DA13 返回；0x1D98C 的 INC 是迴圈遞增。 |
| 1d999-1d999 | src/battle/btl_ai.c:117 | 行為相同 | 只呼叫 fd2_clear_keyboard_buffer；第 2 輪沒有寫 `data_fd2_battle_cursor_overlay_mode`，src/ 同樣沒有。 |
| 1d99e-1d9b0 | src/battle/btl_ai.c:118-119 | 行為相同 | 同第 1 輪：i×0x50 加 `data_fd2_battle_runtime_char_array_ptr` 得 `&array_ptr[i]`；待處理事件索引寫 0xFF。 |
| 1d9ba-1d9ce | src/battle/btl_ai.c:120-122 | 行為相同 | 同第 1 輪的三項資格判斷（`team` 為 0、`flags & 0x81` 為 0、+0x26 為 0），不成立跳到 0x1D9DA；第 1 輪已分派的角色帶 `CHARFLAG_ACTED` 在這裡被擋下。 |
| 1d9d0-1d9d7 | src/battle/btl_ai.c:123-124 | 行為相同 | fd2_enemy_turn_action_dispatcher 參數 i、EDX（剛判斷為 0 的 `team`，即 `TEAM_ENEMY`），`ADD ESP,8`。 |
| 1d9da-1d9f3 | src/battle/btl_ai.c:125-128 | 行為相同 | 同第 1 輪的待處理事件判斷與 `data_fd2_chapter_event_handler_table` 間接呼叫，參數 i。 |
| 1d9f6-1da03 | src/battle/btl_ai.c:129-130 | 行為相同 | 同第 1 輪的章節行動後處理表間接呼叫，參數 i；同一個角色一回合在兩輪各呼叫一次。 |
| 1da06-1da0d | src/battle/btl_ai.c:131-132 | 行為相同 | `data_fd2_battle_end_code` 等於 0 就跳回 0x1D98C 遞增 i，否則落到返回。 |
| 1da13-1da15 | src/battle/btl_ai.c:133 | 行為相同 | 兩輪的提早返回與正常結束都到這裡：POP ESI、EBX，不帶位元組數的 RET。 |
