# fd2_ai_score_item_use

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001567e-0001568c | src/battle/btl_aisc.c:398-416 | 行為相同 | 入口 `PUSH 0x78`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x48` 配置區域變數。cdecl、兩個堆疊參數在入口 +4、+8，呼叫者清除（`watcom_abi.md`）。重建版把目前瞄準格的 x 放在 EDI、不佔堆疊槽，區域變數少 4 byte（探測量 0x74、`SUB ESP,0x44`），保存的暫存器相同，其餘堆疊槽的位移也相同 |
| 0001568f-0001568f | src/battle/btl_aisc.c:418 | 行為相同 | `MOV dword [0x53C33],0`：`data_fd2_battle_ai_best_item_score` 清 0，整個 dword；0x53C37、0x53C3B、0x53C3F 不清。重建版的 fixup 指向同名符號 |
| 00015699-000156a0 | src/battle/btl_aisc.c:419 | 行為相同 | 推入 0（`JOB_DRAGON`）呼叫 fd2_get_movement_cost_table_for_job（0x4E555，cdecl 一個參數）；回傳的 EAX 在 0x156A7 被覆蓋，沒有使用。src/ 同樣呼叫後不取回傳值，呼叫次數相同 |
| 000156a3-000156b8 | src/battle/btl_aisc.c:421 | 行為相同 | 第 1 個參數（`[ESP+0x5C]`，入口 +4）以 `SHL 2`、`ADD`、`SHL 4` 乘 0x50（`runtime_char` 大小），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 的值，存進框架 −0x34。src/ 以 `runtime_char *` 的索引取址，重建版編出同樣的 ×0x50（無號的 32 位元乘加，沒有範圍檢查） |
| 000156bc-000156cb | src/battle/btl_aisc.c:422-423 | 行為相同 | `MOVZX byte [EAX]`、`MOVZX byte [EAX+1]` 零延伸讀出 `pos_x`、`pos_y`，存成 dword（框架 −0x2C、−0x28）；src/ 的 uint8 欄位指定給 uint32，同樣零延伸 |
| 000156cf-000156dc | src/battle/btl_aisc.c:424 | 行為相同 | 推入 0x190（`AI_USE_RANGE_TILE_POS_BUFFER_SIZE`＝400）呼叫 malloc（0x36D16），回傳位址存進框架 −0x24；不檢查是否為 0，src/ 也不檢查 |
| 000156e0-000156f2 | src/battle/btl_aisc.c:425-428 | 行為相同 | 以第 1 個參數呼叫 fd2_count_usable_inventory_slots（0x1B8A6，cdecl 一個參數），回傳值存進框架 −0x38；`TEST EAX,EAX`、`JZ 0x15878` 為 0 時直接到尾段，此時 EAX 就是 0，也不呼叫 free（0x156D4 配置的緩衝區沒有釋放）。src/ 的 `return 0` 在重建版同樣編成 `JE` 跳到 `ADD ESP` 的尾段、不經過 free，回傳的 EAX 同為 0 |
| 000156f8-0001570e | src/battle/btl_aisc.c:430 | 行為相同 | 框架 −0x1C 的道具格索引設 0 後跳到條件；0x15702 `INC dword [ESP+0x3C]` 是遞增，也是 `continue`（0x15744）與內層迴圈結束（0x1582D）的落點；`CMP EAX,[ESP+0x20]`、`JGE 0x1586A` 是有號比較，索引 ≥ 非空格數時離開。src/ 的 slot_idx、n_items 都是 int，`<` 有號；非空格數在這裡至少是 1 |
| 00015714-0001571e | src/battle/btl_aisc.c:431 | 行為相同 | 索引 ×2（`ADD EAX,EAX`）加施放者位址，`MOVZX byte [EAX+0xB]` 零延伸讀出 `inventory[slot_idx].item_id`（+0x0A 起每格 2 byte 的 +1），存進框架 −0x20。不讀該格的 `flags`；src/ 同樣只讀 item_id |
| 00015722-0001572b | src/battle/btl_aisc.c:432 | 行為相同 | 推入道具編號呼叫 fd2_get_item_effect_entry（0x4E56C，cdecl 一個參數），回傳的 `item_effect` 位址放 ESI；重建版放 EBX |
| 0001572d-0001573c | src/battle/btl_aisc.c:433-439 | 行為相同 | `XOR DH,DH` 把排除半徑清 0，`MOV DL,[EAX+0x10]` 讀 `cast_range`，`MOVZX EAX,DL`、`CMP EAX,0xF`、`JLE` 是零延伸後的有號比較：大於 0xF（`RANGE_CODE_STRAIGHT_BASE - 1`）時 DL＝1、DH＝1。src/ 的 `(int)aim_range > RANGE_CODE_STRAIGHT_BASE - 1`，重建版同為 `XOR DH,DH`、`MOV DL`、`MOVZX`、`CMP EAX,0xF`、`JLE`、`MOV DL,1`、`MOV DH,DL` |
| 0001573e-00015744 | src/battle/btl_aisc.c:440-442 | 行為相同 | `MOVZX byte [ESI+0xD]`、`TEST`、`JZ 0x15702`：`use_effect` 為 0 時換下一格。重建版以 `CMP byte [EBX+0xD],0`、`JE` 判斷，條件相同；這個判斷在範圍代碼的處理之後，順序與原版一致（兩者都沒有副作用） |
| 00015746-0001575f | src/battle/btl_aisc.c:444-445 | 行為相同 | 由右到左推入 0（`TEAM_FILTER_ENEMY`）、DH 零延伸（排除半徑）、DL 零延伸（範圍代碼）、0（不要輸出緩衝區）、施放者 y、施放者 x，呼叫 fd2_compute_aoe_targets（0x14818，cdecl 六個參數），`ADD ESP,0x18`；回傳值不用，只留下 tile map 上的範圍標記。src/ 的六個引數依序相同，同樣丟棄回傳值 |
| 00015762-0001576e | src/battle/btl_aisc.c:446 | 行為相同 | 推入緩衝區位址呼叫 fd2_collect_unmarked_tile_positions（0x14B16，cdecl 一個參數），回傳的格數存進框架 −0x30 |
| 00015772-0001577d | src/battle/btl_aisc.c:447-448 | 行為相同 | 推入 0x53A51 `data_fd2_battle_tile_map_ptr` 的值呼叫 fd2_battle_reset_tile_transient_state（0x4DBFC，cdecl 一個參數） |
| 00015780-00015782 | src/battle/btl_aisc.c:450 | 行為相同 | EDI（瞄準格索引）清 0 後跳到 0x15829 的條件，格數 ≤ 0 時迴圈 0 次；重建版用 ESI |
| 00015787-00015789 | src/battle/btl_aisc.c:457-458 | 行為相同 | 0x1585A 的 `JNZ` 落點：第 2 個參數為 0 而 `target_side` 不是 0 時 EAX＝0（`TEAM_FILTER_ENEMY`） |
| 0001578b-0001578b | src/battle/btl_aisc.c:460-461 | 行為相同 | 0x1584E 的 `JNZ` 落點：第 2 個參數不是 0 時 `MOVZX byte [ESI+0x11]`，隊伍篩選值＝`target_side` 零延伸 |
| 0001578f-00015798 | src/battle/btl_aisc.c:465-466 | 行為相同 | `MOV DL,[ESI+0x10]`、`MOVZX EBP,DL`、`CMP EBP,0xF`、`JLE 0x157BF`：`cast_range` 零延伸後有號比較，不大於 0xF 走範圍型（0x157BF），否則走直線掃描。src/ 把 `effect->cast_range` 再讀進 `aim_range`（原版同樣讀進存放它的 DL；這一格道具的瞄準範圍在 0x15746 已用過，之後沒有人讀舊值），再以 `(int)aim_range > RANGE_CODE_STRAIGHT_BASE - 1` 比較；EAX 的隊伍篩選值在這幾條指令間保持不變 |
| 0001579a-000157bd | src/battle/btl_aisc.c:467-470 | 行為相同 | 由右到左推入 0（篩選旗標，寫死，不用 EAX 的隊伍篩選值）、`cast_range − 0x10`（`SUB EBP,0x10`，步數）、施放者 y、x、框架 −0x58 的目標緩衝區位址（`LEA EAX,[ESP+0x10]`）、瞄準格 y、x，呼叫 fd2_scan_chars_along_line_with_team_filter（0x149F8，cdecl 七個參數），`ADD ESP,0x1C` 後跳到 0x157DC。src/ 的七個引數依序相同，步數寫成 `(int)aim_range - RANGE_CODE_STRAIGHT_BASE`，用的是 0x1578F 讀到的同一個值 |
| 000157bf-000157d9 | src/battle/btl_aisc.c:471-474 | 行為相同 | 由右到左推入 EAX（隊伍篩選值）、0（不排除內圈）、`MOVZX byte [ESI+0x12]`（`area` 零延伸）、目標緩衝區位址（`LEA EAX,[ESP+0xC]`，同為框架 −0x58）、瞄準格 y、x，呼叫 fd2_compute_aoe_targets，`ADD ESP,0x18`。src/ 的六個引數依序相同 |
| 000157dc-000157e9 | src/battle/btl_aisc.c:467, 472, 476-477 | 行為相同 | 兩條路徑的回傳值（目標數）放 EBP，再以 `data_fd2_battle_tile_map_ptr` 的值呼叫 fd2_battle_reset_tile_transient_state；每個瞄準格都清一次，不論有沒有目標 |
| 000157ec-000157ee | src/battle/btl_aisc.c:479 | 行為相同 | `TEST EBP,EBP`、`JZ 0x15828`：目標數為 0 時不計分 |
| 000157f0-000157fd | src/battle/btl_aisc.c:480-481 | 行為相同 | 由右到左推入目標緩衝區位址（`MOV EAX,ESP`，此時 ESP 即框架 −0x58）、目標數、框架 −0x20 的道具編號，呼叫 fd2_score_item_candidate（0x15880，cdecl 三個參數），`ADD ESP,0xC` |
| 00015800-00015806 | src/battle/btl_aisc.c:482 | 行為相同 | `CMP EAX,[0x53C33]`、`JLE 0x15828`：分數有號大於 `data_fd2_battle_ai_best_item_score` 才更新，相等時保留先找到的。src/ 的 score 與該全域都是有號 32 位元，重建版同為 `CMP`、`JLE` |
| 00015808-00015823 | src/battle/btl_aisc.c:483-486 | 行為相同 | 依序寫入 0x53C33（分數）、0x53C37（瞄準格 x）、0x53C3B（瞄準格 y）、0x53C3F（道具格索引），都是整個 dword；重建版的四個 fixup 指向 `data_fd2_battle_ai_best_item_score`、`_target_x`、`_target_y`、`_slot`，寫入順序相同 |
| 00015828-0001582d | src/battle/btl_aisc.c:450 | 行為相同 | `INC EDI`；`CMP EDI,[ESP+0x28]`、`JGE 0x15702` 有號比較，索引 ≥ 格數時回到外層的遞增。src/ 的 tile_idx、n_aim_tiles 都是 int；重建版把條件反過來寫成 `JL` 回到迴圈本體，判斷相同 |
| 00015833-00015845 | src/battle/btl_aisc.c:451-452 | 行為相同 | `LEA EAX,[EDI+EDI]` 得索引 ×2（`tile_pos` 大小），加緩衝區位址；`MOVZX byte [EAX]`、`MOVZX byte [EAX+1]` 零延伸讀出 x、y，存進框架 −0x18、−0x14。src/ 以 `tile_pos` 陣列的 x、y 欄位讀取，重建版的 x 留在 EDI |
| 00015849-00015865 | src/battle/btl_aisc.c:454-462 | 行為相同 | `CMP dword [ESP+0x60],0`（第 2 個參數，入口 +8）、`JNZ 0x1578B`；為 0 時 `MOVZX byte [ESI+0x11]`、`TEST`、`JNZ 0x15787`，`target_side` 為 0 時 EAX＝1（`TEAM_FILTER_NOT_ENEMY`）後跳到 0x1578F。src/ 的三個分支與它一一對應（先分第 2 個參數是否為 `TEAM_ENEMY`，再分 `target_side`）；這段在每個瞄準格都重算，結果只取決於參數與 `target_side` |
| 0001586a-00015873 | src/battle/btl_aisc.c:492 | 行為相同 | 外層迴圈結束：推入框架 −0x24 的緩衝區位址呼叫 free（0x37416） |
| 00015876-0001587f | src/battle/btl_aisc.c:493-494, 427 | 行為相同 | `XOR EAX,EAX` 回傳 0；0x15878 起釋放 0x48 byte 區域變數、還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl）。0x156F2 的提早返回直接跳到 0x15878。兩個呼叫者都不讀回傳值（fd2_attack_action_dispatch 0x14F24 之後 0x14F27 `MOV EAX,ESI` 覆蓋；fd2_enemy_turn_phase_team0 0x1D92A 之後下一次用到 EAX 是 0x1D956 或 0x1D966 的 `MOV EAX,[...]`）；改寫前 src/ 宣告成 void、結尾不設 EAX，現在是 int、兩條路徑都回傳 0 |
