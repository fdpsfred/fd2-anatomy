# fd2_recompute_runtime_char_total_stats

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001145a-00011467 | src/battle/battle.c:690-699 | 行為相同 | 入口 `PUSH 0x24`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI、EDI 後 `SUB ESP,0x10` 配置四個 int 合計，ESP 為入口 −0x1C。唯一的參數 slot_idx 是 cdecl 堆疊參數（入口 +4），回傳 void。重建版的序言逐條相同 |
| 0001146a-0001147e | src/battle/battle.c:701 | 行為相同 | `MOV EDX,[ESP+0x20]` 讀 slot_idx，`SHL 2`、`ADD`、`SHL 4` 乘 0x50（`sizeof(runtime_char)`），`MOV EDI,[0x53BF7]` 讀 `data_fd2_shared_menu_party_roster_buffer_ptr` 後相加得紀錄指標 EDI；不檢查範圍。src/ 把 `uint32` 全域轉成 `runtime_char *` 後以 slot_idx 索引，重建版是同一組指令，fixup 指向同一個全域 |
| 00011480-00011498 | src/battle/battle.c:702-705 | 行為相同 | 三個 `MOVSX` word 讀 +0x37 `base_ap`、+0x39 `base_dp`、+0x3E `base_dx`（有號延伸成 int），分別存成 AP 合計（框架 −0x18）、DP 合計（−0x14），`base_dx` 同時存成迴避合計（−0x10）與命中合計（−0x1C）。src/ 先指定迴避合計再複製給命中合計，指令順序相同。重建版四個合計放在不同的堆疊槽（AP [ESP]、DP [ESP+4]、命中 [ESP+8]、迴避 [ESP+0xC]），指令數與每個合計的讀寫相同；試過宣告順序、哪一個合計先指定、連鎖指定、迴圈計數的型別都改變不了這個配置，堆疊槽不是遊戲狀態 |
| 0001149b-000114a3 | src/battle/battle.c:706 | 行為相同 | `XOR ESI,ESI` 後跳到測試，`CMP ESI,8`／`JGE` 是有號比較，`INC ESI` 排在測試之前：slot_iter 是 `int`，上限寫成 `(int)INVENTORY_SLOT_COUNT`，0～7 共 8 次，不會 0 次 |
| 000114a5-000114b0 | src/battle/battle.c:707-710 | 行為相同 | `LEA EAX,[ESI+ESI]`、`ADD EAX,EDI`、`ADD EAX,0xA` 先算出整個背包格位址（紀錄 + 格索引 × 2 + `offsetof(runtime_char, inventory)`），`TEST byte ptr [EAX],0x40` 測 `flags` 的 `SLOT_EQUIPPED`，為 0 時 `JZ` 回到 `INC ESI` 換下一格。src/ 以 byte 指標運算算出格指標再讀、遮罩寫成 `(int)SLOT_EQUIPPED`，重建版逐條相同 |
| 000114b2-000114bc | src/battle/battle.c:711 | 行為相同 | `MOVZX EAX,byte ptr [EAX+1]` 讀該格的 `item_id`（零延伸），`PUSH` 後 `CALL fd2_get_item_effect_entry`（0x4E56C，cdecl），`ADD ESP,4` 由呼叫者清除；回傳 EAX 是該道具的 `item_effect` 指標，不檢查編號 |
| 000114bf-000114de | src/battle/battle.c:712-716 | 行為相同 | 四個 `MOVSX` word 讀 `item_effect` 的 +1 `ap`、+5 `dp`、+3 `ht`、+7 `ev`，依序 `ADD` 到 AP、DP、命中、迴避合計（int 加法，不夾上下限）；`JMP` 回到 `INC ESI`。src/ 的四個 `+=` 順序相同 |
| 000114e0-000114f7 | src/battle/battle.c:718-721 | 行為相同 | 迴圈結束後依序讀出 AP、DP、命中合計，以 `MOV word ptr` 寫入 +0x48 `ap`、+0x4A `dp`、+0x4C `hit`（截成低 16 位元）；`MOV EAX,[ESP+0xC]` 讀出迴避合計後順流進共用結尾 fd2_set_runtime_char_evade（0x114FB 寫 +0x4E `evade`、釋放框架、`RET`）。重建版的函式也自己寫完 +0x4C、+0x4E 並以 `ADD ESP,0x10`、三個 `POP`、`RET` 結束，同樣成為 fd2_recalculate_combat_stats 跳入的共用結尾 |
