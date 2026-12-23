# fd2_animate_combat_hit_with_hp_drain

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001e856-0001e864 | src/anim/anicombt.c:880-889 | 行為相同 | 入口 `PUSH 0x2C`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0xC`，三個堆疊區域變數是防守方最大 HP（`[ESP]`）、剩餘攻擊次數（`[ESP+4]`）、防守方 HP（`[ESP+8]`，攻擊前後共用），重建版位置相同。cdecl、三個堆疊參數、呼叫者清除。整個函式除了結尾之外，指令與原版逐條相同 |
| 0001e867-0001e887 | src/anim/anicombt.c:891-893 | 行為相同 | 第 3 個參數（面板座標的位址）載入 ESI；剩餘攻擊次數設為 1；防守方索引 ×0x50 加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`，防守方紀錄放 EBP |
| 0001e889-0001e8b6 | src/anim/anicombt.c:895-901 | 行為相同 | 推入 0（`EQUIP_CLASS_WEAPON`）與攻擊方索引呼叫 0x1B83D fd2_find_equipped_item_by_kind；回傳的 EAX 整個 32 位元推入 0x1B722 fd2_get_inventory_slot_item_id，不檢查 −1，src/ 相同；結果推入 0x4E56C fd2_get_item_effect_entry，`MOVZX EAX,byte [EAX+9]` 讀 `special_type`，等於 3（`ITEM_SPECIAL_DOUBLE_ATTACK`）時剩餘攻擊次數設為 2 |
| 0001e8be-0001e8d4 | src/anim/anicombt.c:902-904 | 行為相同 | 無條件呼叫一次 0x4E893 fd2_advance_rng_state；被除數是 `CALL` 之後的 EAX（回傳值），`SAR EDX,0x1F`、`IDIV` 100，有號餘數小於 3（`EXTRA_HIT_CHANCE_PERCENT`，`JGE` 跳過）時設為 2；與上一段不累加 |
| 0001e8dc-0001e8e6 | src/anim/anicombt.c:906 | 行為相同 | 先讀舊值再減 1，舊值是 0 時 `JE 0x1E983` 離開；初值至少 1，所以迴圈本體至少執行一次，回傳值一定已寫入 |
| 0001e8ec-0001e908 | src/anim/anicombt.c:907-909 | 行為相同 | `MOVZX` 讀防守方 `hp_current`（+0x40）存進 `[ESP+8]`、`hp_max`（+0x42）存進 `[ESP]`；HP ×0x46（`HP_BAR_FULL_SEGMENTS`）以有號 `IDIV` 除以最大 HP，商放 EBX 當起始段數。src/ 攻擊前後的 HP 共用一個變數，對應同一個堆疊槽 |
| 0001e90a-0001e91c | src/anim/anicombt.c:911 | 行為相同 | 依序推入防守方、攻擊方索引，呼叫 0x1ECC7 fd2_execute_attack_damage_calculation；回傳的攻擊後 HP 放 EDI 並存進 `[ESP+8]` |
| 0001e920-0001e92d | src/anim/anicombt.c:912 | 行為相同 | 同樣的兩個參數呼叫 0x1E98C fd2_animate_attack_hit_sequence，在傷害計算之後 |
| 0001e930-0001e93b | src/anim/anicombt.c:914 | 行為相同 | 攻擊後 HP ×0x45（`HP_BAR_FULL_SEGMENTS - 1`）以有號 `IDIV` 除以同一個最大 HP 再加 1，放 EDI 當結束段數；迴圈前只算一次 |
| 0001e93e-0001e940 | src/anim/anicombt.c:917-920 | 行為相同 | `CMP EBX,EDI`、`JL 0x1E978`：有號，每一段之前先測試；起始段數已小於結束段數時本體 0 次 |
| 0001e942-0001e968 | src/anim/anicombt.c:921-924 | 行為相同 | 推入段數、0x140（`SCREEN_PITCH`）與位址：面板 y（+4）加 6（`COMBAT_PANEL_HP_BAR_Y`）乘 0x140，加 0xA0000（`SCREEN_BASE`）、面板 x（+0）與 7（`COMBAT_PANEL_HP_BAR_X`）；呼叫 0x1E739 fd2_render_combat_hp_bar_segments。乘法與加法取低 32 位元，號性不影響 |
| 0001e96b-0001e972 | src/anim/anicombt.c:925 | 行為相同 | `PUSH 8` 呼叫 delay（0x375B2），8 毫秒 |
| 0001e975-0001e976 | src/anim/anicombt.c:926-927 | 行為相同 | 段數減 1，`JMP 0x1E93E` 回到測試；等於結束段數的那一次也畫 |
| 0001e978-0001e97d | src/anim/anicombt.c:929-932 | 行為相同 | 攻擊後 HP 是 0 就離開，否則 `JNE 0x1E8DC` 回到攻擊次數的測試 |
| 0001e983-0001e987 | src/anim/anicombt.c:933-934 | 行為相同 | 回傳最後一擊之後的 HP（兩條離開的路徑都是）。`JMP 0x1317D` 進入 fd2_walk_step_left 本體內的共用結尾（`ADD ESP,0xC`、還原 EBP、EDI、ESI、EBX、`RET`），重建版是自己的同一組指令 |
