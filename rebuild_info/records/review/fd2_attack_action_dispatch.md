# fd2_attack_action_dispatch

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00014ef0-00014f05 | src/battle/btl_ai.c:497-503 | 行為相同 | cdecl 堆疊呼叫：`PUSH 0x20`／`CALL __CHK` 序言，保存 EBX、ESI、EDI、EBP，`SUB ESP,4` 配置唯一的區域（入口 −0x14，`ap_minus_dp`）；入口 +4 的 `char_idx` 載入 ESI、入口 +8 的 `team` 載入 EDI，兩者都是 `uint32`，本函式只把 `team` 原樣轉傳。回傳 `int`（EAX）。原版經 0x14F7F、0x15050 的 `JMP 0x22BBE` 進入與其他函式共用的結尾（`ADD ESP,4`、`POP`×4、`RET`），重建版是自己的同樣結尾，暫存器還原與返回相同 |
| 00014f09-00014f24 | src/battle/btl_ai.c:505-507 | 行為相同 | 依序呼叫 fd2_ai_score_physical_attack（0x14237）、fd2_ai_score_offensive_spell（0x1598A）、fd2_ai_score_item_use（0x1567E），每次推入 `team`、`char_idx`，呼叫後 `ADD ESP,8`；回傳值不讀，三者把最佳分數寫進全域 |
| 00014f27-00014f4a | src/battle/btl_ai.c:509-511 | 行為相同 | `char_idx`×0x50（SHL 2、ADD、SHL 4）加 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）得 `caster`（EDX）；`data_fd2_battle_ai_best_physical_target_idx`（0x53C4B）×0x50 加同一基底得 `target`（EAX）。索引是 `uint32`，乘法無號，沒有範圍檢查 |
| 00014f4c-00014f52 | src/battle/btl_ai.c:512-513 | 行為相同 | 讀 `caster->ai_class`（+0x34 byte），先以位元組 `AND 0x40`（`AI_FLAG_PREFER_PHYSICAL`）再 `MOVZX` 進 EBP，得 `prefer_physical` 為 0 或 0x40 |
| 00014f55-00014f5f | src/battle/btl_ai.c:514 | 行為相同 | `caster->ap`（+0x48）與 `target->dp`（+0x4A）都 `MOVZX` 零擴展成 32 位元，相減存入 −0x14 的 `ap_minus_dp`；兩邊都是 `uint16` 轉 `int`，差可為負 |
| 00014f62-00014f7f | src/battle/btl_ai.c:516-519 | 行為相同 | `data_fd2_battle_ai_best_physical_score`（0x53C4F）、`data_fd2_battle_ai_best_spell_score`（0x53C23）、`data_fd2_battle_ai_best_item_score`（0x53C33）依序與 6（`AI_SCORE_ACTION_THRESHOLD`）有號比較（`JGE`），任一達門檻就往下，三者都小於 6 時 `XOR EAX,EAX` 回傳 0；三個全域都是 `int32`，常數不必轉型 |
| 00014f84-00014fa0 | src/battle/btl_ai.c:521-523 | 行為相同 | 物理分數有號大於法術分數且大於道具分數（`JLE` 不成立）時，推入 `team`、`char_idx` 呼叫 fd2_execute_ai_physical_attack（0x1548E），再跳到 0x1503E 清堆疊；回傳值不讀 |
| 00014fa5-00014fc5 | src/battle/btl_ai.c:524-526 | 行為相同 | 物理分數等於法術分數（`JNE` 不成立）且有號大於道具分數時，推入 `data_fd2_battle_ai_best_spell_id`（0x53C2F）呼叫 fd2_get_spell_effect_entry（0x4E516），回傳的表項指標留在 EAX 當 `spell` |
| 00014fc8-00014fe0 | src/battle/btl_ai.c:527-531 | 行為相同 | `data_fd2_battle_ai_best_spell_id`（`int32`）與 0xB（`SPELL_EARTHQUAKE`）有號比較，小於時讀 `spell->damage`（+0 word，`MOVZX`）與 `ap_minus_dp` 有號比較：傷害小於差（`JL`）時跳到 0x14F99 呼叫 fd2_execute_ai_physical_attack，否則呼叫 fd2_execute_ai_offensive_spell（0x15311）；兩條路徑都跳到 0x1503E |
| 00014fe5-00014fe9 | src/battle/btl_ai.c:532-536 | 行為相同 | 法術 ID 不小於 0xB 時測試 `prefer_physical`（EBP）：為 0 跳到 0x14FD9 施法，非 0 跳到 0x14F99 物理攻擊 |
| 00014feb-0001500b | src/battle/btl_ai.c:537-542 | 行為相同 | 物理分數等於道具分數且有號大於法術分數時：`prefer_physical` 非 0 跳到 0x14F99 物理攻擊，否則推入 `team`、`char_idx` 呼叫 fd2_execute_ai_item_use（0x15055），跳到 0x1503E |
| 0001500d-00015020 | src/battle/btl_ai.c:543-545 | 行為相同 | 法術分數有號大於物理分數，而且有號大於或等於道具分數（`JGE`）時跳到 0x14FD9 呼叫 fd2_execute_ai_offensive_spell；不成立時往下 |
| 00015022-0001503e | src/battle/btl_ai.c:546-549 | 行為相同 | 道具分數有號大於物理分數且大於法術分數時推入 `team`、`char_idx` 呼叫 fd2_execute_ai_item_use；0x1503E 的 `ADD ESP,8` 是各執行呼叫共用的清堆疊。三者同分（且至少 6）時所有條件都不成立，不呼叫任何執行函式，直接到 0x15041 |
| 00015041-00015050 | src/battle/btl_ai.c:551-553 | 行為相同 | 所有沒有提早返回的路徑都把 `data_fd2_battle_cursor_overlay_mode`（0x51A83）寫成 0（`CURSOR_OVERLAY_NONE`），`MOV EAX,1` 回傳 1，再進入結尾 |
