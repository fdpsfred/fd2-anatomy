# fd2_ai_score_physical_attack

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00014237-00014245 | src/battle/btl_aisc.c:566-599 | 行為相同 | 入口 `PUSH 0x80`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x54` 配置區域變數。cdecl、兩個堆疊參數在入口 +4、+8，呼叫者清除（`watcom_abi.md`；呼叫點 0x13E26、0x14F0B 之後 `ADD ESP,8`）。重建版的探測量與 `SUB ESP,0x54` 相同 |
| 00014248-00014250 | src/battle/btl_aisc.c:601-602 | 行為相同 | 框架 −0x24（同級比較用的最佳估計值）設 0；框架 −0x48（隊伍篩選值）設 0（`TEAM_FILTER_ENEMY`）。src/ 的 best_damage、team_filter 初值相同 |
| 00014258-0001427a | src/battle/btl_aisc.c:603-605 | 行為相同 | 第 1 個參數（`[ESP+0x68]`，入口 +4）以 `SHL 2`、`ADD`、`SHL 4` 乘 0x50（`runtime_char` 大小），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 的值放 ESI；`MOVZX word [ESI+0x48]`、`[ESI+0x4A]` 零延伸讀 `ap`、`dp`，存進框架 −0x40、−0x3C。src/ 以 `runtime_char *` 的索引取址，uint16 欄位指定給 int，同樣零延伸 |
| 0001427e-0001427e | src/battle/btl_aisc.c:606 | 行為相同 | `MOV dword [0x53C4F],0`：`data_fd2_battle_ai_best_physical_score` 整個 dword 清 0，在檢查武器之前；0x53C43、0x53C47、0x53C4B 不清。重建版的 fixup 指向同名符號 |
| 00014288-00014290 | src/battle/btl_aisc.c:608 | 行為相同 | 由右到左推入 0（`EQUIP_CLASS_WEAPON`）、EDX（第 1 個參數）呼叫 fd2_find_equipped_item_by_kind（0x1B83D，cdecl 兩個參數） |
| 00014293-00014296 | src/battle/btl_aisc.c:609-611 | 行為相同 | `CMP EAX,-1`、`JZ 0x145C3`：等於 `EQUIPPED_SLOT_NONE` 時直接到 `XOR EAX,EAX` 回傳 0，不配置任何緩衝區。src/ 的 slot 是 uint32，相等比較與號性無關 |
| 0001429c-000142a6 | src/battle/btl_aisc.c:613 | 行為相同 | 由右到左推入格索引（EAX）、第 1 個參數呼叫 fd2_get_inventory_slot_item_id（0x1B722，cdecl 兩個參數）；src/ 傳 `(int)slot`，值相同 |
| 000142a9-000142af | src/battle/btl_aisc.c:614 | 行為相同 | 回傳值原樣推入呼叫 fd2_get_item_effect_entry（0x4E56C，cdecl 一個參數）。src/ 的 item_id 是 int，不經截斷，重建版同樣直接 `PUSH EAX` |
| 000142b2-000142be | src/battle/btl_aisc.c:615-616 | 行為相同 | `MOVZX byte [EAX+0xB]`、`[EAX+0xC]` 零延伸讀 `range_min`、`range_max`，存進框架 −0x54、−0x50；src/ 以 uint8 欄位指定給 uint32 |
| 000142c2-000142cd | src/battle/btl_aisc.c:617-619 | 行為相同 | `MOVZX` 零延伸讀 `move_range`（EDI）、`pos_x`（EBP）、`pos_y`（框架 −0x5C）。重建版 `move_range` 放 EBP、`pos_x` 放 EDI，`pos_y` 放框架 −0x58（原版放 −0x58 的是 0x20 byte 的緩衝區位址，重建版放 −0x5C），只是暫存器與堆疊槽的分配，讀到的值與之後的用途相同 |
| 000142d1-000142f5 | src/battle/btl_aisc.c:621-625 | 行為相同 | 以第 1 個參數呼叫 fd2_check_char_is_flying（0x1F183）；`TEST`、`JZ`：非 0 時 EAX＝0x13（`JOB_DRAGON_KNIGHT`），否則 `MOVZX byte [ESI+0x20]`（`job_id`），再推入 EAX 呼叫 fd2_get_movement_cost_table_for_job（0x4E555），回傳的移動消耗列放 EBX。重建版兩邊各自推入（`PUSH 0x13` 與 `PUSH EAX`）後各呼叫一次，參數值與呼叫次數相同 |
| 000142f7-00014301 | src/battle/btl_aisc.c:627-628 | 行為相同 | 推入 0x20 呼叫 malloc（0x36D16），位址存進框架 −0x58；之後只在 0x145AB 交給 free。src/ 寫成 `unused_buf`，同樣只在結尾釋放 |
| 00014305-00014312 | src/battle/btl_aisc.c:629 | 行為相同 | 推入 0x800（`AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE`）呼叫 malloc，位址存進框架 −0x44；不檢查是否為 0，src/ 也不檢查 |
| 00014316-0001431d | src/battle/btl_aisc.c:630-632 | 行為相同 | `CMP dword [ESP+0x6C],0`（第 2 個參數，入口 +8）、`JNZ`：為 0（`TEAM_ENEMY`）時框架 −0x48＝1（`TEAM_FILTER_NOT_ENEMY`）。src/ 的 `team == TEAM_ENEMY` 是相等比較 |
| 00014325-0001432e | src/battle/btl_aisc.c:634 | 行為相同 | 推入第 2 個參數呼叫 fd2_mark_opposing_unit_tiles（0x145CD，cdecl 一個參數） |
| 00014331-00014349 | src/battle/btl_aisc.c:635-638 | 行為相同 | 由右到左推入 0x53A69 `data_fd2_tile_attribute_flags_buffer_ptr` 的值、0x53A51 `data_fd2_battle_tile_map_ptr` 的值、移動力、`pos_y`、`pos_x`、移動消耗列，呼叫 fd2_init_movement_range_floodfill（0x4E040，cdecl 六個參數），`ADD ESP,0x18`。src/ 的六個引數依序相同；重建版推入的暫存器與堆疊槽依上面的分配 |
| 0001434c-00014359 | src/battle/btl_aisc.c:639 | 行為相同 | 由右到左推入第 2 個參數、第 1 個參數，呼叫 fd2_mark_char_occupant_tiles_for_team（0x146D1，cdecl 兩個參數） |
| 0001435c-00014368 | src/battle/btl_aisc.c:640 | 行為相同 | 推入框架 −0x44 的格座標緩衝區呼叫 fd2_collect_unmarked_tile_positions（0x14B16），回傳的格數存進框架 −0x4C |
| 0001436c-00014377 | src/battle/btl_aisc.c:641 | 行為相同 | 推入 `data_fd2_battle_tile_map_ptr` 的值呼叫 fd2_battle_reset_tile_transient_state（0x4DBFC，cdecl 一個參數） |
| 0001437a-00014384 | src/battle/btl_aisc.c:642 | 行為相同 | 推入 0x64（`TARGET_CANDIDATE_BUFFER_SIZE`）呼叫 malloc，位址存進框架 −0x30 |
| 00014388-0001439e | src/battle/btl_aisc.c:644 | 行為相同 | 框架 −0x38 的格索引設 0 後跳到條件；0x14392 `INC` 是遞增，也是 `continue`（0x14466）與內層迴圈結束（0x14506）的落點；`CMP EAX,[ESP+0x18]`、`JGE 0x1459F` 有號比較，索引 ≥ 格數時離開，格數 ≤ 0 時 0 次。src/ 的 tile_idx、n_move_tiles 都是 int，本體有 `continue`，重建版的迴圈排列相同 |
| 000143a4-000143b5 | src/battle/btl_aisc.c:645-646 | 行為相同 | `ADD EAX,EAX` 得索引 ×2（`tile_pos` 大小），加緩衝區位址；`MOVZX byte [EAX]`、`[EAX+1]` 零延伸讀 x、y，存進框架 −0x20、−0x1C |
| 000143b9-000143c5 | src/battle/btl_aisc.c:647-648 | 行為相同 | 攻擊力、防禦力複製到框架 −0x28、−0x2C（有效攻擊力、有效防禦力），每個格都重設 |
| 000143c9-000143d7 | src/battle/btl_aisc.c:650 | 行為相同 | 以第 1 個參數呼叫 fd2_check_char_is_flying；`TEST`、`JZ 0x14430`：回傳 0（不飛行）時不套地形修正。與傷害公式的條件相反，src/ 照原版（標頭註解寫明） |
| 000143d9-000143e9 | src/battle/btl_aisc.c:651 | 行為相同 | 由右到左推入框架 −0x64 的 8 byte 區塊位址（`MOV EAX,ESP`）、y、x，呼叫 fd2_read_tile_attribute_at_pos（0x12E38，cdecl 三個參數）。src/ 的 `tile`（`tile_info`）在重建版同樣在框架 −0x64 |
| 000143ec-0001442c | src/battle/btl_aisc.c:652-657 | 行為相同 | `MOVZX EBX,byte [ESP+5]`（`tile.attr.terrain_class`）當索引，讀 0x51A12 `data_fd2_battle_tile_attr_ap_modifier_table` 的 int32，`IMUL` 攻擊力、`SAR EDX,0x1F`、`IDIV` 100（有號），加回攻擊力存進有效攻擊力；0x51A2A 的 dp 表同樣算有效防禦力，沿用 ECX 的 100。src/ 的 int 乘除是有號，運算順序（乘後除）相同；沒有範圍檢查，src/ 也沒有 |
| 00014430-00014452 | src/battle/btl_aisc.c:660-662 | 行為相同 | 由右到左推入隊伍篩選值、`range_min`（第 5 個參數，排除的內圈半徑）、`range_max`（第 4 個參數）、目標索引緩衝區、y、x，呼叫 fd2_compute_aoe_targets（0x14818，cdecl 六個參數），`ADD ESP,0x18`；回傳的目標數放 ESI 並存進框架 −0x34。src/ 的六個引數依序相同 |
| 00014456-00014461 | src/battle/btl_aisc.c:663-664 | 行為相同 | 以 `data_fd2_battle_tile_map_ptr` 的值呼叫 fd2_battle_reset_tile_transient_state；每個格都清，不論有沒有目標 |
| 00014464-00014466 | src/battle/btl_aisc.c:665-667 | 行為相同 | `TEST ESI,ESI`、`JZ 0x14392`：目標數為 0 時到外層的遞增 |
| 0001446c-00014474 | src/battle/btl_aisc.c:669 | 行為相同 | 框架 −0x18 的目標索引設 0 後跳到 0x144FE 的條件 |
| 00014479-00014479 | src/battle/btl_aisc.c:689-691 | 行為相同 | 0x1458F `JLE` 的落點：`XOR EDI,EDI`，分數等級 0，接著進入 HP 比較。src/ 的 else 分支，排列見 0x14586 那一段 |
| 0001447b-00014485 | src/battle/btl_aisc.c:692-695 | 行為相同 | `MOVZX word [EBX+0x40]`（`hp_current`）、`CMP ESI,EAX`、`JLE` 有號比較：估計值大於目前 HP 時 `ADD ESI,ESI` 加倍、EDI＝0x12（`AI_SCORE_PHYSICAL_KO`）。src/ 的 damage 是 int、uint16 欄位提升成 int，同為有號比較 |
| 0001448a-000144a9 | src/battle/btl_aisc.c:696-699 | 行為相同 | 由右到左推入 y、x、目標索引呼叫 fd2_check_can_default_attack_target（0x1DEBE，cdecl 三個參數）；`CMP EAX,1`、`JNZ`：等於 1 時估計值加上「有效防禦力 − 目標的有效攻擊力（EBP）」。src/ 的 `== 1` 與 int 加減相同 |
| 000144ab-000144c3 | src/battle/btl_aisc.c:700-702 | 行為相同 | `MOVZX byte [EBX+8]`（`char_id`）、`TEST`、`JNZ`：為 0（`CHAR_SOL`）時估計值 ×3（`SHL 2`、`SUB`），`SAR EDX,0x1F`、`SUB`、`SAR 1` 有號除以 2、向 0 截斷。src/ 的 `damage * 3 / 2` 是 int 運算，重建版指令相同 |
| 000144c5-000144d3 | src/battle/btl_aisc.c:703-705 | 行為相同 | `CMP EDI,[0x53C4F]`、`JG` 有號：分數等級大於最佳就更新；`JNZ` 不相等就略過；相等時 `CMP ESI,[ESP+0x40]`、`JLE` 有號，估計值大於框架 −0x24 才更新。src/ 的 score、全域（int32）、damage、best_damage 都是有號 |
| 000144d5-000144f4 | src/battle/btl_aisc.c:706-710 | 行為相同 | 依序寫框架 −0x24（估計值）、0x53C43（x）、0x53C47（y）、0x53C4B（目標索引）、0x53C4F（分數等級），都是整個 dword；重建版的 fixup 指向 `data_fd2_battle_ai_best_physical_target_x`、`_target_y`、`_target_idx`、`data_fd2_battle_ai_best_physical_score`，寫入順序相同 |
| 000144fa-00014506 | src/battle/btl_aisc.c:669 | 行為相同 | `INC dword [ESP+0x4C]`；`CMP EAX,[ESP+0x30]`、`JGE 0x14392` 有號，索引 ≥ 目標數時回到外層的遞增。src/ 的 target_i、n_targets 都是 int |
| 0001450c-00014528 | src/battle/btl_aisc.c:670-671 | 行為相同 | 緩衝區位址加索引，`MOVZX byte` 讀目標的 `runtime_char` 索引存進框架 −0x14，乘 0x50 加上陣列基底指標得目標紀錄（EBX）。重建版乘積算在 EAX、基底載入 EBX 再相加，結果同在 EBX |
| 0001452a-0001452e | src/battle/btl_aisc.c:672-673 | 行為相同 | `MOVZX word` 讀目標的 `ap`（EBP）、`dp`（EDI） |
| 00014532-00014540 | src/battle/btl_aisc.c:675 | 行為相同 | 以目標索引呼叫 fd2_check_char_is_flying；`TEST`、`JZ 0x14586`：不飛行時不套地形修正 |
| 00014542-00014553 | src/battle/btl_aisc.c:676-677 | 行為相同 | 由右到左推入框架 −0x64 的區塊位址、目標的 `pos_y`、`pos_x`（`MOVZX` 零延伸），呼叫 fd2_read_tile_attribute_at_pos |
| 00014556-00014584 | src/battle/btl_aisc.c:678-681 | 行為相同 | `terrain_class` 當索引讀 ap 表、`IMUL EBP`、有號 `IDIV` 100 後加進 EBP；dp 表同樣修正 EDI。src/ 的 `+=` 與 int 乘除相同 |
| 00014586-0001458f | src/battle/btl_aisc.c:684-687 | 行為相同 | 有效攻擊力減目標有效防禦力放 ESI；`CMP ESI,2`（`AI_PHYSICAL_NEGLIGIBLE_DAMAGE`）、`JLE 0x14479` 有號。src/ 先寫 `damage > AI_PHYSICAL_NEGLIGIBLE_DAMAGE` 的一邊，重建版同為 `JLE` 跳到分數 0 的一邊（改寫前寫成 `<=` 在前時是 `JG`） |
| 00014595-0001459a | src/battle/btl_aisc.c:687-688 | 行為相同 | EDI＝8（`AI_SCORE_PHYSICAL_HIT`）後 `JMP 0x1447B` 進入 HP 比較 |
| 0001459f-000145a8 | src/battle/btl_aisc.c:715 | 行為相同 | 外層迴圈結束：推入框架 −0x30 的目標索引緩衝區呼叫 free（0x37416） |
| 000145ab-000145b4 | src/battle/btl_aisc.c:716 | 行為相同 | 推入 0x20 byte 緩衝區的位址呼叫 free；重建版從框架 −0x5C 讀 |
| 000145b7-000145c0 | src/battle/btl_aisc.c:717 | 行為相同 | 推入框架 −0x44 的格座標緩衝區呼叫 free；三個 free 的順序與 src/ 相同 |
| 000145c3-000145cc | src/battle/btl_aisc.c:718-719, 610 | 行為相同 | `XOR EAX,EAX` 回傳 0；釋放 0x54 byte 區域變數、還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl）。0x14296 的提早返回跳到 0x145C3。0x145C9 起的尾段也是 fd2_mark_opposing_unit_tiles 與 fd2_mark_char_occupant_tiles_for_team 跳入的共用結尾，重建版這兩個函式在 src/ 是各自的結尾；本函式的重建版結尾指令相同 |
