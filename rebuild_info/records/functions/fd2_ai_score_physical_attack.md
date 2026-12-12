# fd2_ai_score_physical_attack

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者 0x14F0B、0x13E26 之後以 ADD ESP,8 清除）：行動角色的 `runtime_char` 陣列索引，用來取攻擊力、防禦力、座標、移動力、職業與裝備武器，並傳給 fd2_find_equipped_item_by_kind、fd2_get_inventory_slot_item_id、fd2_check_char_is_flying，以及當 fd2_mark_char_occupant_tiles_for_team 要排除的角色。依據：00014258, 0001429d, 000142d1, 00014350, 000143c9
- 第 2 個堆疊參數（入口 ESP +8）：行動方的隊伍選擇旗標，只判斷是否為 0；原樣傳給 fd2_mark_opposing_unit_tiles 與 fd2_mark_char_occupant_tiles_for_team，為 0 時傳給 fd2_compute_aoe_targets 的隊伍篩選值是 1（team 非 0 的單位），非 0 時是 0（team 為 0 的單位）。依據：00014316, 0001431d, 00014325, 0001434c, 00014430
- 回傳值 EAX：兩條結束路徑都經 0x145C3 的 XOR EAX,EAX 回傳 0；評估結果寫在 `data_fd2_battle_ai_best_physical_target_x`、`data_fd2_battle_ai_best_physical_target_y`、`data_fd2_battle_ai_best_physical_target_idx`、`data_fd2_battle_ai_best_physical_score` 四個全域。依據：00014296, 0001427e, 000144dd, 000144e6, 000144ef, 000144f4, 000145c3

## 手寫組語函式
- 否：入口是 `PUSH 0x80` 加 `CALL __CHK` 的編譯器序言，保存 EBX、ESI、EDI、EBP 後 SUB ESP,0x54，其餘是一般 cdecl 呼叫、索引乘法分解與有號除法的編譯器編碼。依據：00014237, 0001423c, 00014241-00014245, 000145c5-000145cc

## 時序敏感
- 否：敵方回合為一個角色選擇物理攻擊目標時呼叫一次的評估，迴圈只跑候選格與目標，沒有直接存取硬體、沒有畫面或等待。依據：00014392-0001459a

## 計算類函式
- 是：以攻擊力、防禦力、地形修正百分比、目標 HP、反擊可能與角色編號計算估計傷害與分數等級，從所有可到達格與射程內目標中選出最佳者寫進結果全域，輸入涵蓋整個戰場角色陣列與地圖。依據：000143f1-0001442c, 00014479-000144f4, 00014556-00014595

## 痕跡候選
- malloc(0x20) 配置、存進框架 −0x58 的緩衝區除了結尾 0x145AB 推入給 free 之外沒有任何讀寫。依據：000142f7, 00014301, 000145ab
- 回傳值永遠是 0：找不到武器的提早返回與正常結束都經 0x145C3 的 XOR EAX,EAX。依據：00014296, 000145c3
- 地形的攻擊力、防禦力修正只在 fd2_check_char_is_flying 回傳非 0（飛行單位）時套用，行動單位與目標都是；實際的傷害公式 fd2_execute_attack_damage_calculation 相反，只在回傳 0 時套用（0x1ED8A `TEST EAX,EAX`、0x1ED8C `JNZ` 跳過）。依據：000143d5, 000143d7, 0001453e, 00014540
- 結尾的 0x145C9（POP EDI、POP ESI、POP EBX、RET）也是 fd2_mark_opposing_unit_tiles（0x145F2）與 fd2_mark_char_occupant_tiles_for_team（0x146F9）以 JGE 跳入的共用尾段，跳入時 ESP 為各自入口 −12。依據：000145c9

## 只以位址傳出的堆疊實體
- 框架 −0x64 起 8 byte（SUB ESP,0x54 配置區域的最低 8 byte）的圖塊資訊區塊：位址以第 3 個參數傳給 fd2_read_tile_attribute_at_pos，兩處各一次——候選格的地形（0x143D9 `MOV EAX,ESP`，此時 ESP 為入口 −0x64）與目標所在格的地形（0x14542 `MOV EAX,ESP`）；呼叫後只讀回 +5 byte（地形類別）當修正表索引。依據：000143d9, 000143db, 000143e4, 000143ec, 00014542, 00014544, 0001454e, 00014556
