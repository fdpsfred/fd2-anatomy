# fd2_recalculate_combat_stats

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b750-0001b75d | src/battle/battle.c:746-755 | 行為相同 | 入口 `PUSH 0x24`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI、EDI 後 `SUB ESP,0x10` 配置四個 int 合計，ESP 為入口 −0x1C，沒有對齊的堆疊框架。唯一的參數 char_idx 是 cdecl 堆疊參數，回傳 void。重建版的序言逐條相同（浮點乘法寫成 `(float)` 才沒有 `MOV EBP,ESP`／`AND ESP,-8` 的對齊框架，見 0x1B7EF 一段） |
| 0001b760-0001b774 | src/battle/battle.c:757 | 行為相同 | `MOV EDX,[ESP+0x20]` 讀 char_idx，`SHL 2`、`ADD`、`SHL 4` 乘 0x50，`MOV EDI,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr` 後相加得單位指標 EDI；不檢查範圍。重建版逐條相同，fixup 指向同一個全域 |
| 0001b776-0001b78a | src/battle/battle.c:758-760 | 行為相同 | 三個 `MOVSX` word 讀 `base_ap`、`base_dp`、`base_dx`（有號延伸），存成 AP 合計（框架 −0x14）、DP 合計（−0x10）與迴避合計（−0x18）。重建版的堆疊槽不同（AP [ESP+8]、DP [ESP]、迴避 [ESP+0xC]、命中 [ESP+4]），每個合計的讀寫與指令數相同，堆疊槽不是遊戲狀態 |
| 0001b78e-0001b796 | src/battle/battle.c:761-763 | 行為相同 | `MOVZX EAX,byte ptr [EDI+0x24]`／`TEST EAX,EAX`／`JZ`：`status_turns[STATUS_DX_UP]` 不為 0（任何非零值）才 `ADD dword ptr [ESP+4],0xF`，把 `STATUS_DX_UP_BONUS` 加到迴避合計的初值。src/ 寫成 `!= 0` 的比較，與 `MOVZX`／`TEST` 對應 |
| 0001b79b-0001b79f | src/battle/battle.c:764 | 行為相同 | 讀出迴避合計（含增益的 `base_dx`）存成命中合計（框架 −0x1C），所以命中與迴避都多 15。src/ 先在迴避合計加增益再複製給命中合計，與 asm 的槽位關係一致 |
| 0001b7a2-0001b7aa | src/battle/battle.c:765 | 行為相同 | `XOR ESI,ESI`、跳到測試、`CMP ESI,8`／`JGE` 有號比較、`INC ESI` 在測試之前：slot_iter 是 `int`，上限 `(int)INVENTORY_SLOT_COUNT`，8 次 |
| 0001b7ac-0001b7b7 | src/battle/battle.c:767-769 | 行為相同 | `LEA EAX,[ESI+ESI]`、`ADD EAX,EDI`、`ADD EAX,0xA` 算出背包格位址，`TEST byte ptr [EAX],0x40`／`JZ` 測 `SLOT_EQUIPPED`，未裝備就換下一格。src/ 的 byte 指標運算與 `(int)SLOT_EQUIPPED` 遮罩，重建版逐條相同 |
| 0001b7b9-0001b7c3 | src/battle/battle.c:770 | 行為相同 | `MOVZX` 讀 `item_id`、`PUSH`、`CALL fd2_get_item_effect_entry`（0x4E56C，cdecl）、`ADD ESP,4`；回傳 `item_effect` 指標 |
| 0001b7c6-0001b7e5 | src/battle/battle.c:771-775 | 行為相同 | `MOVSX` 讀 `ap`（+1）、`dp`（+5）、`ht`（+3）、`ev`（+7），依序加到 AP、DP、命中、迴避合計（int，不夾上下限），`JMP` 回到 `INC ESI` |
| 0001b7e7-0001b7fe | src/battle/battle.c:777-784 | 行為相同 | 迴圈結束後 `MOVZX` 讀 +0x22 `status_turns[STATUS_AP_UP]`，為 0 就 `JZ` 跳過；否則 `FILD dword` 載入 AP 合計，`FMUL double ptr [0x5018D]` 乘 1.15（`data_fd2_battle_stat_buff_multiplier_115`），`CALL __CHP`（0x377A4）以截斷模式取整（向零），`FISTP dword` 寫回 AP 合計。src/ 寫成 `(int)((float)ap_total * 1.15)`：重建版同樣是 `FILD`／`FMUL qword`（字面值 1.15 的 double，兩處共用一份）／`CALL __CHP`／`FISTP`；`(float)` 不產生捨入指令，合計的絕對值小於 9 × 0x8000，轉成 float 也不失真 |
| 0001b802-0001b819 | src/battle/battle.c:785-787 | 行為相同 | 同上，+0x23 `status_turns[STATUS_DP_UP]` 不為 0 時 DP 合計乘 1.15 向零取整；AP 與 DP 的增益各自獨立判斷 |
| 0001b81d-0001b838 | src/battle/battle.c:788-791 | 行為相同 | 讀出 AP、DP、命中合計，以 `MOV word ptr` 寫入 +0x48 `ap`、+0x4A `dp`、+0x4C `hit`（截成低 16 位元）；`MOV EAX,[ESP+4]` 讀出迴避合計後 `JMP 0x114FB` 進入 fd2_recompute_runtime_char_total_stats 的結尾（寫 +0x4E `evade`、`ADD ESP,0x10`、三個 `POP`、`RET`），兩個函式的框架相同。重建版也以 `JMP` 進入 fd2_recompute_runtime_char_total_stats 的結尾，只是落點早一條（EAX 帶命中合計、從寫 +0x4C 開始），因為重建版兩個函式的迴避合計同在 [ESP+0xC]；寫入的欄位與值相同 |
