# program_info/pathfind.md

判斷者：agent
commit：4f5d16f7f

## L3-8 4:a8dff6d85570

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩組手寫組語的遞迴函式：範圍填充與尋路 | src src/util/pathfnd.c:223-230 fd2_init_movement_range_floodfill；ghidra 0x4E040-0x4E0DB fd2_init_movement_range_floodfill；ghidra 0x4E1A6-0x4E27B fd2_pathfind_to_destination | 保留 | |
| 範圍填充也用於攻擊、法術與道具的距離 | ghidra 0x1485D fd2_compute_aoe_targets；ghidra 0x15A60 fd2_ai_score_offensive_spell；src src/ui_menu/status.c:698-713 | 修改 | 原本只說畫移動範圍與 AI 列舉可達格，漏了距離判斷 |
| 尋路輸出每一步的方向 | ghidra 0x4E437-0x4E440 fd2_pathfind_check_destination_save_path | 修改 | 原寫「最短路徑」；實際不保證最短，詳見「存下路徑」 |
| 共用花費表、全域變數與堆疊 | ghidra 0x4E044-0x4E0CC；ghidra 0x4E1AA-0x4E252 | 保留 | |

## L10-22 12:d3b4b0150b26

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範圍填充三個函式的位址、參數數目與角色 | ghidra 0x4E040-0x4E0DB fd2_init_movement_range_floodfill；ghidra 0x4E0DC-0x4E16D fd2_flood_fill_movement_range_recursive；ghidra 0x4E16E-0x4E1A5 fd2_flood_fill_neighbor_step | 保留 | |
| `fd2_pathfind_to_destination` 有 10 個參數，回傳步數 | ghidra 0x4E1A6-0x4E27B fd2_pathfind_to_destination；src src/util/pathfnd.c:721-731 fd2_pathfind_to_destination | 修改 | 原寫回傳 u8；0x4E273 先清 EAX 再放進 1 byte，型別是 uint32 |
| 尋路其餘函式的位址與角色 | ghidra 0x4E27C-0x4E32F fd2_pathfind_recursive_with_direction；ghidra 0x4E330-0x4E3B2 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E3B3-0x4E3CE fd2_pathfind_record_destination_xy；ghidra 0x4E3CF-0x4E400 fd2_pathfind_count_unique_directions；ghidra 0x4E401-0x4E444 fd2_pathfind_check_destination_save_path | 修改 | 「mode 2 目的地即時快照」改成記下找到的單位座標；「方向轉折權重」改成方向段數，因為第一段也算 1 |
| 花費表的一列由 `fd2_get_movement_cost_table_for_job` 取得 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job；src src/table/table.c:651-654 fd2_get_movement_cost_table_for_job | 保留 | |

## L26-36 9:74f0dd44050b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖格子的格式 | repo resource_info/fdfield.md | 改成連結 | 原本在這裡重寫每格 4 bytes 的版面，正本是 fdfield.md |
| `tile_word` 的 bit 10～15 存方向段數，只有尋路會寫 | ghidra 0x4E37A-0x4E382 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E16E-0x4E1A5 fd2_flood_fill_neighbor_step；src src/include/battle.h:132-136 | 修改 | 原寫高 byte 放「方向 nibble」「方向碼」；存的是段數乘 4，不是方向 |
| `flags` 的 0x40 是格上有被標出的單位，0x80 是與它相鄰 | ghidra 0x146A1 fd2_mark_unit_and_adjacent_tiles；ghidra 0x146CD fd2_mark_tile_unit_adjacent；ghidra 0x14625-0x146A6 fd2_mark_unit_and_adjacent_tiles | 修改 | 原寫「不可通行」與「移動 sink」，沒有說明是誰設的 |
| `range_mark` 是剩下的步數，0xFF 是不在範圍內 | ghidra 0x4E1A0 fd2_flood_fill_neighbor_step；ghidra 0x4DC13-0x4DC15 fd2_battle_reset_tile_transient_state | 保留 | |
| 圖磚屬性表 `flags` 的 0x40、0x80 是別的意思 | repo resource_info/fdshap.md | 改成連結 | 原文沒有區分這兩個同名欄位，補一句並連到正本 |

## L38-44 6:38682499425f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 搜尋只看標記，由呼叫者準備 | ghidra 0x4E040-0x4E444；ghidra 0x14C0E fd2_ai_walk_to_target_tile；ghidra 0x18928 fd2_player_action_menu_loop | 修改 | 原文沒有寫標記從哪裡來 |
| `fd2_mark_opposing_unit_tiles` 標出對方活著的單位與四個鄰格；參數 0 標不屬於敵方隊伍的，否則標敵方隊伍的 | ghidra 0x145CD-0x14623 fd2_mark_opposing_unit_tiles；ghidra 0x14625-0x146A6 fd2_mark_unit_and_adjacent_tiles | 修改 | 新增；原文沒有寫 |
| `fd2_mark_char_occupant_tiles_for_team` 把己方其他單位的格子改回 0xFF，所以能穿過但不能停 | ghidra 0x146D1-0x14740 fd2_mark_char_occupant_tiles_for_team；ghidra 0x18958 fd2_player_action_menu_loop | 修改 | 新增；原文沒有寫 |
| `fd2_battle_reset_tile_transient_state` 清掉整張地圖的標記，由呼叫者在用完後執行 | ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；ghidra 0x18993 fd2_player_action_menu_loop；ghidra 0x14EAF fd2_ai_walk_to_target_tile；ghidra 0x141DA fd2_ai_seek_optimal_position；ghidra 0x15A60-0x15A6C fd2_ai_score_offensive_spell | 修改 | 新增；原文沒有寫 |

## L48-57 8:4bb63e143f7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 移動時的步數是 `move_range`（+0x3B） | ghidra 0x188D9 fd2_player_action_menu_loop；ghidra 0x142C2 fd2_ai_score_physical_attack；src src/battle/btl_aitg.c:531 fd2_ai_walk_to_target_tile | 修改 | 原寫「combat_aux_block[0x14]」是舊欄位名；又說每個呼叫端都讀 +0x3B，其實距離計算與 28 步搜尋不是 |
| 來自角色表與敵方表，最大值都是 9 | ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x61DA1 data_fd2_battle_character_base_table；src src/battle/btl_init.c:185,198 fd2_init_runtime_char_for_battle；run 以小腳本讀兩張表全部 68 筆與 32 筆的移動力，最大值都是 9 | 保留 | |
| 轉職加上移動力加成，最多 2 | ghidra 0x31759-0x3175E fd2_execute_class_promotion_with_dialog；ghidra 0x615FE data_fd2_battle_class_promotion_data_table；run 讀 36 筆的 byte 1，最大 2 | 保留 | |
| 風精之羽每次永久加 1，沒有上限 | ghidra 0x20F0A-0x20F57 fd2_apply_use_effect_dispatch；ghidra 0x210D8 fd2_apply_item_stat_modifier_with_anim；ghidra 0x602AD data_fd2_battle_item_effect_table；run 找出使用效果 0x13 的道具只有 0x60，增加量 1 | 修改 | 原文說寫入 +0x3B 的指令只有 4 條、移動力最多 11，漏了這一條 |
| 距離計算的步數是該項資料的距離或範圍值 | ghidra 0x15A4F fd2_ai_score_offensive_spell；ghidra 0x14829-0x14849 fd2_compute_aoe_targets；src src/spell/spellsel.c:396-457 | 修改 | 新增；原文把步數一律說成移動力 |
| AI 找遠處目標固定用 28 步 | ghidra 0x141A8 fd2_ai_seek_optimal_position；ghidra 0x14C72 fd2_ai_walk_to_target_tile；src src/include/battle.h:235 | 保留 | |

## L61-67 6:9bb0ce6f5bca

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列數值、呼叫者清單與用到的列 | repo assets/tables/movement_cost.md | 改成連結 | 原本重述表的位址、列距與傳送時的用途，正本是 movement_cost.md |
| 選列由呼叫者決定，預設用 `job_id` | ghidra 0x14BB6 fd2_ai_walk_to_target_tile；ghidra 0x188E1 fd2_player_action_menu_loop；ghidra 0x14153 fd2_ai_seek_optimal_position；ghidra 0x142E8 fd2_ai_score_physical_attack；ghidra 0x116B6 fd2_wait_for_action_target_input | 保留 | |
| 飛行單位改用龍騎士 | ghidra 0x14BBB-0x14BC7 fd2_ai_walk_to_target_tile；src src/include/common.h:554 | 修改 | 原寫「class 0x13（飛行類成本列）」；0x13 是職業編號，龍騎士 |
| 哪些單位會飛 | repo program_info/battle.md | 改成連結 | 正本是 battle.md；原本在這裡重述判定的條件 |
| 達克塞改用劍士或鬥士，兩列內容相同 | ghidra 0x18902 fd2_player_action_menu_loop；ghidra 0x14BD5 fd2_ai_walk_to_target_tile；src src/include/common.h:441,536,551；run 比較 0x61646 起第 1 列與第 0x10 列的 20 bytes，相同 | 修改 | 原寫「特定特殊單位（id 0x1C）」與「0x10 特殊單位列」；是達克塞與鬥士 |
| 計算距離時固定用第 0 列，每種地形都花 1 | ghidra 0x14852-0x14854 fd2_compute_aoe_targets；ghidra 0x159A5-0x159A7 fd2_ai_score_offensive_spell；ghidra 0x61646-0x61659 data_fd2_battle_movement_cost_table；src src/include/common.h:535 | 修改 | 改正：原寫第 0 列（龍）；0x00 不是職業，識別字是 `JOB_NONE` |

## L69-80 10:047249aea208

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 行動選單看 `form_id`，改用鬥士 | ghidra 0x188F9-0x18902 fd2_player_action_menu_loop；src src/ui_menu/menu.c:402-407 fd2_player_action_menu_loop | 修改 | 原寫 portrait_id，是舊欄位名 |
| 傳送目的地的檢查看 `form_id`，改用劍士 | ghidra 0x116BA-0x116D6 fd2_wait_for_action_target_input；src src/input/input.c:941-948 fd2_wait_for_action_target_input | 修改 | 原寫 portrait_id，是舊欄位名 |
| `fd2_ai_walk_to_target_tile` 看 `char_id`，改用劍士 | ghidra 0x14BCC-0x14BD5 fd2_ai_walk_to_target_tile；src src/battle/btl_aitg.c:534-540 fd2_ai_walk_to_target_tile | 保留 | |
| `fd2_ai_seek_optimal_position` 看 `char_id`，改用劍士 | ghidra 0x1416C-0x14175 fd2_ai_seek_optimal_position；src src/battle/btl_aitg.c:812-818 fd2_ai_seek_optimal_position | 修改 | 原文漏了這個函式 |
| `fd2_ai_score_physical_attack` 沒有替達克塞換列 | ghidra 0x142DD-0x142ED fd2_ai_score_physical_attack；src src/battle/btl_aisc.c:621-625 fd2_ai_score_physical_attack | 保留 | |
| 看哪個欄位與判斷順序都不影響結果 | ghidra 0x1F1A3-0x1F1AA fd2_check_char_is_flying；src src/battle/btl_init.c:209,315；src src/ui_menu/promote.c:417-419 fd2_build_promotion_candidates_with_targets；ghidra 0x317EB-0x317EE fd2_build_promotion_candidates_with_targets | 修改 | 原文強調誰蓋過誰；飛行判定先排除 0x1C，轉職又只收 0x12 以下的形態，所以順序沒有差別 |
| 0x1C 列在地形類別 0～5 中只能走進類別 4 | ghidra 0x61876-0x6187B data_fd2_battle_movement_cost_table | 修改 | 新增；說明沒有換列的後果 |

## L84-96 10:34760a042f85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的參數順序 | src src/util/pathfnd.c:224-230 fd2_init_movement_range_floodfill；ghidra 0x4E044-0x4E081 fd2_init_movement_range_floodfill | 保留 | |
| 起點的標記設成步數，再往外遞迴 | ghidra 0x4E0C6-0x4E0D4 fd2_init_movement_range_floodfill | 保留 | |
| 依右、左、下、上的順序，超出地圖的不試 | ghidra 0x4E0E8-0x4E15B fd2_flood_fill_movement_range_recursive | 保留 | |
| 只用低 8 位元；不檢查起點 | ghidra 0x4E04D-0x4E0B4 fd2_init_movement_range_floodfill | 保留 | |
| 以圖磚編號查屬性表的 `terrain_class`，再查花費 | ghidra 0x4E16E-0x4E188 fd2_flood_fill_neighbor_step；src src/util/pathfnd.c:403-405 fd2_flood_fill_neighbor_step | 修改 | 原寫「primary 表」「secondary 表」；是圖磚屬性表與移動花費表 |
| 花費大於剩餘步數就不能走進 | ghidra 0x4E188-0x4E18B fd2_flood_fill_neighbor_step | 保留 | |
| 必須大於現有標記，有號比較 | ghidra 0x4E18D-0x4E191 fd2_flood_fill_neighbor_step | 保留 | |
| 有 0x40 不能走進；有 0x80 走進後步數變 0 | ghidra 0x4E193-0x4E19E fd2_flood_fill_neighbor_step | 保留 | |
| 寫入剩餘步數，再從這一格繼續 | ghidra 0x4E1A0-0x4E1A3 fd2_flood_fill_neighbor_step；ghidra 0x4E0FA-0x4E0FC fd2_flood_fill_movement_range_recursive | 保留 | |

## L98-109 10:70071a942aa4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者有五個 | run 以 Ghidra 列出 0x4E040 的全部引用：0x14344、0x1485D、0x14CC7、0x14D7D、0x15A60、0x1894D | 保留 | |
| 玩家的移動範圍，先標出對方單位 | ghidra 0x18928-0x1894D fd2_player_action_menu_loop | 保留 | |
| AI 移動時選出範圍內離目標最近的格子，先標出對方單位 | ghidra 0x14CA6-0x14CC7 fd2_ai_walk_to_target_tile；ghidra 0x14D59-0x14D8D fd2_ai_walk_to_target_tile；src src/battle/btl_aitg.c:598-629 fd2_ai_walk_to_target_tile | 保留 | |
| AI 物理評分列出能移動過去的格子，先標出對方單位 | ghidra 0x14329-0x14354 fd2_ai_score_physical_attack | 保留 | |
| `fd2_compute_aoe_targets` 與 `fd2_ai_score_offensive_spell` 用來算距離，不標出單位 | src src/battle/btl_aitg.c:694-758 fd2_compute_aoe_targets；src src/battle/btl_aisc.c:308-321 fd2_ai_score_offensive_spell；run 以 Ghidra 列出 0x145CD 的全部引用，沒有這兩個函式 | 修改 | 新增用途與是否標出單位；原文只列名稱 |
| 後兩個的範圍是菱形 | ghidra 0x61646-0x61659 data_fd2_battle_movement_cost_table；ghidra 0x4E188 fd2_flood_fill_neighbor_step | 修改 | 新增；每格花 1 又沒有阻擋，走得到的就是橫向加縱向距離不超過步數的格子 |
| 0x10 以上改成十字形 | ghidra 0x14834-0x14837 fd2_compute_aoe_targets；src src/battle/btl_aitg.c:715-730 fd2_compute_aoe_targets | 保留 | |

## L113-118 4:8c70e5f18662

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數順序 | ghidra 0x4E1AA-0x4E207 fd2_pathfind_to_destination；src src/util/pathfnd.c:721-723 fd2_pathfind_to_destination | 修改 | 原寫 ct、sx、f1、af 等縮寫，改成 src/ 現在的參數名 |
| 回傳步數，0 是起點就是目的地，0xFF 是走不到 | ghidra 0x4E261-0x4E275 fd2_pathfind_to_destination；ghidra 0x4E411-0x4E427 fd2_pathfind_check_destination_save_path；src src/include/util.h:20-22 | 保留 | |
| 方向值：下 0、左 1、上 2、右 3，與單位面向相同 | ghidra 0x4E27C fd2_pathfind_recursive_with_direction；ghidra 0x4E2B5 fd2_pathfind_recursive_with_direction；ghidra 0x4E2DA fd2_pathfind_recursive_with_direction；ghidra 0x4E302 fd2_pathfind_recursive_with_direction；src src/include/common.h:44-50 | 保留 | |
| 起點、方向順序與花費的查法和範圍填充相同 | ghidra 0x4E20C-0x4E258 fd2_pathfind_to_destination；ghidra 0x4E28B-0x4E316 fd2_pathfind_recursive_with_direction；ghidra 0x4E330-0x4E34D fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |

## L120-124 5:5041aa8f22f9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模式 0 的條件與範圍填充相同，由玩家行動選單與 AI 移動的第一次、最後一次搜尋使用 | ghidra 0x4E353-0x4E362 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E397-0x4E3AF fd2_pathfind_neighbor_step_with_tiebreak；src src/ui_menu/menu.c:433-436 fd2_player_action_menu_loop；ghidra 0x14C22 fd2_ai_walk_to_target_tile；ghidra 0x14E81 fd2_ai_walk_to_target_tile | 修改 | 新增使用者；原文沒有寫各模式由誰使用 |
| 模式 1 在步數相同時比方向段數，由 28 步搜尋使用 | ghidra 0x4E35B-0x4E371 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x14C67-0x14C7D fd2_ai_walk_to_target_tile | 修改 | 新增使用者 |
| 模式 2 不理會 0x40、0x80，記下有 0x40 的格子的座標 | ghidra 0x4E385-0x4E396 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E3B3-0x4E3CE fd2_pathfind_record_destination_xy；ghidra 0x1419D-0x141B0 fd2_ai_seek_optimal_position | 修改 | 原寫「忽略障礙＋記錄目的地，每次都記下」；只有格上有 0x40 才記，記的是單位不是目的地 |

## L126-131 5:76071b3e834d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 方向段數是連續相同方向算一段的段數 | ghidra 0x4E3D4-0x4E3FE fd2_pathfind_count_unique_directions；src src/util/pathfnd.c:1103-1115 fd2_pathfind_count_unique_directions | 修改 | 原寫轉折次數；起始值 0xFF 讓第一步也算一段，所以是段數 |
| 通過步數比較就寫入段數，有 0x40 的格子也一樣 | ghidra 0x4E375-0x4E39C fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |
| 模式 1 步數相同時偏好轉彎較多的路 | ghidra 0x4E364-0x4E371 fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |
| 格數不多於現存路徑就取代，相同時留後找到的 | ghidra 0x4E411-0x4E440 fd2_pathfind_check_destination_save_path | 保留 | |
| 地形花費不一致時不一定是格數最少或花費最少 | ghidra 0x4E355-0x4E359 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E417-0x4E41D fd2_pathfind_check_destination_save_path；run 以 Python 照 asm 的規則重寫搜尋：一張 4×2 的地圖回傳 3 格但花費較多的路，一張 2×4 的地圖回傳 5 格的路，而 3 格的路存在 | 修改 | 原寫「最短路徑」「最短步數」；進入條件比剩餘步數，存路徑比格數，兩者不一致 |

## L133-136 4:e770528120d9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 後找到的蓋掉先找到的，不一定最近 | ghidra 0x4E3B3-0x4E3CD fd2_pathfind_record_destination_xy；ghidra 0x4E395 fd2_pathfind_neighbor_step_with_tiebreak | 修改 | 新增；原文沒有寫留下哪一個 |
| 找到時回傳 1，不是步數 | ghidra 0x4E3C6 fd2_pathfind_record_destination_xy | 修改 | 原文只說回傳步數 |
| 起點仍與 (0, 0) 比較，站在 (0, 0) 時沒找到也回傳 0，呼叫者讀取未寫入的座標，單位可能走出地圖 | ghidra 0x4E268 fd2_pathfind_to_destination；ghidra 0x4E401-0x4E427 fd2_pathfind_check_destination_save_path；ghidra 0x1419F-0x141E7 fd2_ai_seek_optimal_position；run 未修改的原版，第 7 章戰場存檔只把 9 號敵人移到 (0,0)：敵方回合走到地圖外的 (237,16)，下一個敵方回合停住 | 修改 | 新增；原版 bug，完整敘述交給 known_bugs.md |

## L140-149 8:93357fdfce83

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 步以移動力、模式 0 搜尋 | ghidra 0x14C0E-0x14C47 fd2_ai_walk_to_target_tile | 修改 | 新增；原文只列出呼叫者 |
| 第 2 步清掉標記後以 28 步、模式 1 搜尋，沒有重新標出對方單位 | ghidra 0x14C4D-0x14C8E fd2_ai_walk_to_target_tile | 修改 | 新增；說明長路會穿過對方單位 |
| 把長路上最後一個在移動範圍內的格子當成新目標 | src src/battle/btl_aitg.c:560-595 fd2_ai_walk_to_target_tile；ghidra 0x14C94-0x14D43 fd2_ai_walk_to_target_tile | 修改 | 新增 |
| 第 3 步在沒有己方單位的可達格中選最近的 | src src/battle/btl_aitg.c:598-629 fd2_ai_walk_to_target_tile；ghidra 0x14D47-0x14D8D fd2_ai_walk_to_target_tile | 修改 | 新增 |
| 第 4 步以移動力搜尋並走過去 | src src/battle/btl_aitg.c:631-645 fd2_ai_walk_to_target_tile；ghidra 0x14E9F fd2_ai_walk_to_target_tile | 修改 | 新增 |
| 玩家命令全體移動也用這個函式 | ghidra 0x17113 fd2_field_command_menu_loop；src src/ui_menu/menu.c:75-109 fd2_field_command_menu_loop | 修改 | 新增 |
| AI 的呼叫時機 | repo program_info/battle.md | 改成連結 | 原本放在「交叉引用」清單，併成一句 |
| 移動後能不能施法 | repo program_info/spell.md | 改成連結 | 原本放在「交叉引用」清單，併成一句 |

## L153-159 5:eba0cee32c6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種遞迴共用 0x60079 的 256 bytes，EDI 是堆疊指標 | ghidra 0x60079 data_fd2_battle_pathfind_step_stack；ghidra 0x4E0CC fd2_init_movement_range_floodfill；ghidra 0x4E252 fd2_pathfind_to_destination | 保留 | |
| 範圍填充每層 7 bytes 的內容 | ghidra 0x4E0DC-0x4E0E5 fd2_flood_fill_movement_range_recursive；src src/include/util.h:63-68 | 保留 | |
| 尋路每層 8 bytes 的內容 | ghidra 0x4E27C-0x4E288 fd2_pathfind_recursive_with_direction；src src/include/util.h:45-51 | 保留 | |
| 計算段數與存路徑時從第一層起讀方向 | ghidra 0x4E3DA-0x4E3F4 fd2_pathfind_count_unique_directions；ghidra 0x4E42B-0x4E440 fd2_pathfind_check_destination_save_path | 保留 | |
| 只讀同一次搜尋寫入的內容，結束後沒有人讀，是暫存區 | ghidra 0x4E0DC-0x4E16D fd2_flood_fill_movement_range_recursive；ghidra 0x4E27C-0x4E32F fd2_pathfind_recursive_with_direction；run 以 Ghidra 列出 0x60079 的全部引用：0x4E0CC、0x4E252、0x4E3DA、0x4E42B | 保留 | |

## L161-174 12:03516dd895f1

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不檢查深度；每格花費至少 1，層數最多是步數加 1 | ghidra 0x4E0E5 fd2_flood_fill_movement_range_recursive；ghidra 0x4E288-0x4E28B fd2_pathfind_recursive_with_direction；ghidra 0x61646-0x61889 data_fd2_battle_movement_cost_table；run 讀 580 bytes，最小 1、最大 20；run 解 FDFIELD.DAT 33 張地圖與對應的 FDSHAP.DAT 屬性表，用到的地形類別都在 0～5，寶箱打開後的下一張圖磚也在表內 | 保留 | |
| 256 bytes 夠尋路 32 層、範圍填充 36 層 | ghidra 0x60079 data_fd2_battle_pathfind_step_stack；ghidra 0x4E0E5 fd2_flood_fill_movement_range_recursive；ghidra 0x4E288 fd2_pathfind_recursive_with_direction | 修改 | 新增；由每層 7 與 8 bytes 算出 |
| 移動力不計風精之羽最多 9 | run 逐一計算每個角色的基本移動力加上他能走的轉職加成，最大是 9；src src/ui_menu/promote.c:417-428 fd2_build_promotion_candidates_with_targets；ghidra 0x317EB fd2_build_promotion_candidates_with_targets | 修改 | 原文把 11 當成絕對上限；9 的角色沒有再加移動力的轉職，另外用風精之羽可以超過 |
| 固定值 28，只用在尋路 | ghidra 0x141A8 fd2_ai_seek_optimal_position；ghidra 0x14C72 fd2_ai_walk_to_target_tile | 保留 | |
| 法術距離最多 20 | ghidra 0x15A4F fd2_ai_score_offensive_spell；ghidra 0x619FD data_fd2_battle_spell_effect_table；run 讀 36 筆的 +3，最大 20 | 保留 | |
| `fd2_compute_aoe_targets` 最多 15 | ghidra 0x14834-0x14849 fd2_compute_aoe_targets；run 讀過它在 src/ 的 17 個呼叫點，傳入的都是資料表的無號 byte 或常數 1 | 保留 | |
| 通常最深 29 層、232 bytes | run 以 Python 照 asm 的規則搜尋 40×20 的空地圖，28 步的最深層數是 29 | 保留 | |
| 移動力 32 以上時第 33 層的 y 寫進搜尋模式；AI 走路的路徑緩衝區是 32 bytes，33 以上可能寫超過，正常遊玩到不了 32 | ghidra 0x4E27E fd2_pathfind_recursive_with_direction；ghidra 0x4E288 fd2_pathfind_recursive_with_direction；ghidra 0x6017A data_fd2_battle_pathfind_mode；ghidra 0x14BE9 fd2_ai_walk_to_target_tile；run 未修改的原版，只改存檔中索爾的移動力：32 時 0x6017A 變成 2 並走錯格，31 時正常，40 時全體移動蓋掉下一個堆積區塊的大小並停住，31 時正常；run 解 FDFIELD.DAT 的寶物與掉落並對照商店表：風精之羽最多 12 個 | 修改 | 原文斷言絕不會越界；漏算風精之羽，這個結論不成立 |
| 每走一步用 1 byte；配置 32 bytes 沒有多出來的空間，一超過就蓋掉下一個區塊的大小 | ghidra 0x4E437-0x4E440 fd2_pathfind_check_destination_save_path；ghidra 0x3D27A-0x3D281 __MemAllocator；ghidra 0x3D30E-0x3D311 __MemAllocator；run 32 加 7 再去掉最低 2 位元是 36，其中 4 bytes 是區塊開頭的大小欄位，傳回的位址在它後面，所以可用的正好是 32 bytes；run 相關結果 R-03：移動力 40 時釋放後區塊大小變成 0x02020226，等於 0x24 加上被蓋成 0x02020202 的下一塊大小，區塊確實是 36 bytes | 修改 | 新增 |

## L178-196 18:f5bb8248a55b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 載入時是 0，用到的欄位在搜尋前寫入 | ghidra 0x60060-0x6017A；ghidra 0x4E044-0x4E081 fd2_init_movement_range_floodfill；ghidra 0x4E1AA-0x4E207 fd2_pathfind_to_destination；ghidra 0x4E25A-0x4E261 fd2_pathfind_to_destination | 修改 | 原寫每個欄位都由兩個入口寫入；有 6 個只有尋路寫，堆疊則由遞迴函式寫 |
| 0x60060 是圖磚屬性表 | ghidra 0x60060 data_fd2_battle_pathfind_tile_attribute_table_ptr；ghidra 0x4E17B fd2_flood_fill_neighbor_step；ghidra 0x4E33D fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |
| 0x60064、0x60068、0x60069 是地圖與寬高 | ghidra 0x60064 data_fd2_battle_pathfind_battle_tile_map_ptr；ghidra 0x60068 data_fd2_battle_pathfind_map_width；ghidra 0x60069 data_fd2_battle_pathfind_map_height；ghidra 0x4E1EB-0x4E1FE fd2_pathfind_to_destination | 保留 | |
| 0x6006A 只寫入，沒有程式讀取 | ghidra 0x6006A data_fd2_battle_pathfind_move_cost_table_ptr；run 以 Ghidra 列出全部引用，只有 0x4E047、0x4E1AD 兩個寫入；ghidra 0x4E188 fd2_flood_fill_neighbor_step | 修改 | 原文沒有說它不會被讀取 |
| 0x6006E～0x60070 是起點與步數，兩種搜尋都用 | ghidra 0x6006E data_fd2_battle_pathfind_floodfill_seed_x；ghidra 0x6006F data_fd2_battle_pathfind_floodfill_seed_y；ghidra 0x60070 data_fd2_battle_pathfind_floodfill_max_steps；ghidra 0x4E1B6-0x4E1C6 fd2_pathfind_to_destination | 修改 | 原寫步數來自 +0x3B；也可能是距離或 28 |
| 0x60071～0x60073 是目的地與輸出緩衝區 | ghidra 0x60071 data_fd2_battle_pathfind_dst_x；ghidra 0x60072 data_fd2_battle_pathfind_dst_y；ghidra 0x60073 data_fd2_battle_pathfind_path_output_buffer_ptr；ghidra 0x4E3BB fd2_pathfind_record_destination_xy | 保留 | |
| 0x60077、0x60078 是層數與存下的步數 | ghidra 0x60077 data_fd2_battle_pathfind_current_depth；ghidra 0x60078 data_fd2_battle_pathfind_best_path_length；ghidra 0x4E28B fd2_pathfind_recursive_with_direction；ghidra 0x4E329 fd2_pathfind_recursive_with_direction | 保留 | |
| 0x60079 是堆疊，0x6017A 是模式 | ghidra 0x60079 data_fd2_battle_pathfind_step_stack；ghidra 0x6017A data_fd2_battle_pathfind_mode；ghidra 0x4E1E6 fd2_pathfind_to_destination | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 驗證對象清單列出的 src/ 檔案 | src src/util/pathfnd.c:224 fd2_init_movement_range_floodfill | 刪除 | 原在「驗證對象」；檔案已寫在開頭，函式位址留在函式表，呼叫者寫在各節 |
| 地圖與屬性表在開戰時由 FDFIELD.DAT 建成 | repo resource_info/fdshap.md | 刪除 | 原在「相關資源」；屬性表來自 FDSHAP.DAT，原句錯誤，格式與來源已由連結說明 |
| `SUB DI` 只動低 16 位元但不會出錯 | ghidra 0x4E160 fd2_flood_fill_movement_range_recursive；ghidra 0x4E31B fd2_pathfind_recursive_with_direction | 刪除 | 原在深度上限一節；說法成立但對讀者沒有用處，src/ 註解已寫 |
| 屬性索引最多加 1、會改動它的寫入只有兩處，條件是格子的 `(flags & 0x60) == 0x20` | ghidra 0x1229E-0x122D0 fd2_tick_tile_event_animations | 刪除 | 原在深度上限一節；條件寫錯，0x1229E 讀的是圖磚屬性表的 flags，不是格子的 flags。地形類別不越界改以遊戲檔直接核對 |
| 引用 tile map 指標的 33 個函式中，沒有一個把 flags 設回 0x20 | ghidra 0x1229E-0x122D0 fd2_tick_tile_event_animations | 刪除 | 原在深度上限一節；建立在上一列弄錯的欄位上，論證不成立 |
| 起點標記位址的算式與乘法不溢位 | ghidra 0x4E096-0x4E0B4 fd2_init_movement_range_floodfill | 刪除 | 原在範圍填充一節；一般的二維陣列索引，程式與註解已寫明 |
