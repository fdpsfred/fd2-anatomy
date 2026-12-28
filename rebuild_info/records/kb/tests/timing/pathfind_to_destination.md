# tests/timing/pathfind_to_destination.md

判斷者：agent
commit：3728c4782

## L3-3 1:29b974e1d494

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個函式定義在 `src/util/pathfnd.c` | src src/util/pathfnd.c:662 fd2_pathfind_to_destination；src src/util/pathfnd.c:791 fd2_pathfind_recursive_with_direction；src src/util/pathfnd.c:931 fd2_pathfind_neighbor_step_with_tiebreak；src src/util/pathfnd.c:1036 fd2_pathfind_record_destination_xy；src src/util/pathfnd.c:1098 fd2_pathfind_count_unique_directions；src src/util/pathfnd.c:1184 fd2_pathfind_check_destination_save_path | 保留 |  |
| 找一條步數上限內走得到目的地的路徑，不保證格數最少；模式 1 另外接受同分而權重較大的 | ghidra 0x4E355-0x4E371 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E401-0x4E444 fd2_pathfind_check_destination_save_path | 修改 | 原寫「找一條到目的地格的最短路徑」；一格只在剩餘步數更多（或模式 1 同分而權重較大）時才再走進，消耗相同而格數較少的路徑可能不會被試到 |
| `PATHFIND_MODE_LOCATE` 留下的是最後走到的、被標出單位所在的格；遊戲中標出的是對方單位 | ghidra 0x4E3B3-0x4E3CE fd2_pathfind_record_destination_xy；ghidra 0x14185-0x141B0 fd2_ai_seek_optimal_position；ghidra 0x145CD-0x14623 fd2_mark_opposing_unit_tiles；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 18 個呼叫，第 3 次搜尋每章走到有角色的格 83～222 次，搜尋都沒有提早結束 | 修改 | 原寫「回報第一個走到的有角色格」；每次走到都覆寫座標，搜尋不停止。檢查的是 0x40 旗標，自己這一方的單位沒有標記，不算 |
| 執行的指令只取決於列出的地圖、屬性表、消耗列、起點、目的地、步數與模式，以及各段位址 | ghidra 0x4E1A6-0x4E27B fd2_pathfind_to_destination；ghidra 0x4E27C-0x4E32F fd2_pathfind_recursive_with_direction；ghidra 0x4E330-0x4E3B2 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E3B3-0x4E3CE fd2_pathfind_record_destination_xy；ghidra 0x4E3CF-0x4E400 fd2_pathfind_count_unique_directions；ghidra 0x4E401-0x4E444 fd2_pathfind_check_destination_save_path | 修改 | 結論不變；原寫的位址範圍 0x4E3E4 起漏了讀深度的 0x4E3D4，目的地與最佳長度的比較、複製方向碼分開寫明 |
| 輸出緩衝區只被寫入 | ghidra 0x4E3C1-0x4E3C3 fd2_pathfind_record_destination_xy；ghidra 0x4E431-0x4E43A fd2_pathfind_check_destination_save_path | 保留 |  |

## L5-5 1:c37139a3473d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 5 章待命快照出發，起點是游標所在格，目的地是游標附近、游標本身或 (0, 0) | repo tests/timing/pathfind_to_destination.md；repo tools/timing/spec.md | 修改 | 原寫目的地都是游標附近的格，漏了 (0, 0) 那一次 |
| 運算式取 32 位元值相加，函式只用低 byte | repo tools/timing/spec.md；ghidra 0x4E1B3-0x4E1E6 fd2_pathfind_to_destination | 保留 |  |
| 第 9 章有三個目的地超出地圖下緣，必定找不到路徑 | run 讀 5 章的原版待命快照：第 9 章地圖 25×36、游標 (10, 33)，第 2、5、7 次的 y 是 36、37、36，其他章的目的地都在地圖內；ghidra 0x4E2E1-0x4E2E7 fd2_pathfind_recursive_with_direction | 修改 | 原來只泛稱超出地圖的目的地，補上實際發生在哪裡 |
| 消耗列是真實列，資料都來自快照，輸出是緩衝區 0 | ghidra 0x61646 data_fd2_battle_movement_cost_table；repo tests/timing/pathfind_to_destination.md | 保留 |  |

## L7-11 4:3c8200f7ba37

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清標記與標單位的函式，參數 1 標敵方、0 標敵方以外 | ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；ghidra 0x145CD-0x14623 fd2_mark_opposing_unit_tiles | 修改 | 原寫遊戲的順序一律是先清標記、標出單位、再搜尋；三個呼叫者各不相同，改成逐一列出，並補上參數的意思 |
| `PATHFIND_MODE_PATH`：選單與 AI 移動，標出單位後以移動力為步數 | ghidra 0x189C3-0x189F8 fd2_player_action_menu_loop；ghidra 0x14C0A-0x14C7D, 0x14E5B-0x14E9F fd2_ai_walk_to_target_tile；ghidra 0x188D9-0x188DD fd2_player_action_menu_loop；ghidra 0x14B9F-0x14BA3 fd2_ai_walk_to_target_tile | 修改 | 原寫模式 0 只有選單使用；AI 的移動也用 |
| `PATHFIND_MODE_PATH_TIEBREAK`：清標記後不標單位，0x1C 步 | ghidra 0x14C4D-0x14C7D fd2_ai_walk_to_target_tile；src src/include/battle.h:236 AI_PATHFIND_EXTENDED_STEPS | 修改 | 原文說搜尋前都會標出單位；這一次在清標記之後直接搜尋 |
| `PATHFIND_MODE_LOCATE`：標出單位後以 0x1C 步搜尋 | ghidra 0x14185-0x141B0 fd2_ai_seek_optimal_position | 保留 |  |
| 每種模式只有列出的呼叫者 | ghidra 0x189F8 fd2_player_action_menu_loop；ghidra 0x14C3A, 0x14C7D, 0x14E9F fd2_ai_walk_to_target_tile；ghidra 0x141B0 fd2_ai_seek_optimal_position | 保留 |  |

## L13-13 1:1fcaae64be21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模式 1 的三次搜尋與遊戲的組合不同，模式欄 0、1、2 對應三種模式 | repo tests/timing/pathfind_to_destination.md；ghidra 0x14C4D-0x14C7D fd2_ai_walk_to_target_tile；ghidra 0x4E39A-0x4E39C fd2_pathfind_neighbor_step_with_tiebreak；src src/include/util.h:13-15 | 修改 | 原寫「模式與步數是呼叫者實際傳的值」；步數 6、12 的模式 1 與標了單位的模式 1 在遊戲中都不會發生 |

## L15-23 9:2730f02717d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七次搜尋的消耗列、步數、目的地、模式與準備 | repo tests/timing/pathfind_to_destination.md；ghidra 0x61646 data_fd2_battle_movement_cost_table；src src/include/common.h:536,540,554 | 保留 |  |
| 第 1、2 次：選單的移動；同分時比權重 | ghidra 0x189C3-0x189F8 fd2_player_action_menu_loop；ghidra 0x4E35B-0x4E371 fd2_pathfind_neighbor_step_with_tiebreak；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 18 個呼叫，第 2 次每章比權重，比贏與比輸都有 | 保留 |  |
| 第 3 次：找被標出的單位所在的格，格旗標不擋路，5 章深度都到 29 | ghidra 0x4E385-0x4E396 fd2_pathfind_neighbor_step_with_tiebreak；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 18 個呼叫，第 3 次的最大深度 5 章都是 29 | 修改 | 補上深度；原寫找「有角色的格」，沒有被標出的單位不算；原表把「深度最大」只寫在第 7 次 |
| 第 4 次：飛行單位用職業 0x13 的列，起點就是目的地，長度 0 | ghidra 0x188EE-0x188F2 fd2_player_action_menu_loop；ghidra 0x4E41F-0x4E427 fd2_pathfind_check_destination_save_path；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 18 個呼叫，第 4 次都回傳 0 | 保留 |  |
| 第 5 次：沒有任何單位旗標 | ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；repo tests/timing/pathfind_to_destination.md | 保留 |  |
| 第 6 次：起點的四個鄰格都被拒絕，第一層就結束 | ghidra 0x4E355-0x4E357 fd2_pathfind_neighbor_step_with_tiebreak；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 18 個呼叫，第 6 次每章只檢查 4 個鄰格，都在 0x4E357 跳走 | 修改 | 原寫「大多數鄰格因為不優於原標記被拒絕」；實際是四個全部被拒絕，而且都是比原標記少 |
| 第 7 次：走到被標出單位的格被拒絕、鄰格步數歸 0，深度最大 29 | ghidra 0x4E397-0x4E3A8 fd2_pathfind_neighbor_step_with_tiebreak；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 18 個呼叫，0x4E39C 的跳躍只在第 7 次成立、每章都有，最大深度依序 10、29、29、29、21 | 修改 | 原寫「深度最大」；第 2、30 章的深度比第 3 次小，其他章相同 |

## L25-25 1:0d317b275b84

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個條件跳躍兩個方向都走到，只有 0x4E41D 的 JA 沒有成立過 | run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 18 個呼叫，並記錄每個條件跳躍的方向；ghidra 0x4E417-0x4E41D fd2_pathfind_check_destination_save_path | 修改 | 新增；真實資料沒有走到的路徑要在正文寫明 |

## L27-27 1:526addf0ca85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 深度 0 會跑 256 次，但不會發生 | ghidra 0x4E3D4, 0x4E3F2-0x4E3F4 fd2_pathfind_count_unique_directions；ghidra 0x4E364, 0x4E375 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E28B, 0x4E29E, 0x4E2C3, 0x4E2EB, 0x4E30F fd2_pathfind_recursive_with_direction | 修改 | 結論不變；原寫法像是呼叫者就在 `fd2_pathfind_recursive_with_direction` 中，補上中間的函式 |

## L29-38 9:a3f0f86788da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_pathfind_to_destination` 的指紋與理由 | ghidra 0x4E1A6-0x4E27B fd2_pathfind_to_destination；repo tests/timing/pathfind_to_destination.md；repo tools/timing/CallCount.java | 保留 |  |
| `fd2_pathfind_recursive_with_direction`：EDX、ECX 的內容，其餘位元由驅動與留在 CH 的地形類別決定 | ghidra 0x4E27C-0x4E32F fd2_pathfind_recursive_with_direction；ghidra 0x4E344 fd2_pathfind_neighbor_step_with_tiebreak；repo tools/timing/CallCount.java:234 | 保留 |  |
| `fd2_pathfind_neighbor_step_with_tiebreak`：入口暫存器與它讀的格 | ghidra 0x4E330-0x4E3B2 fd2_pathfind_neighbor_step_with_tiebreak | 保留 |  |
| `fd2_pathfind_record_destination_xy`：只取決於 `[EBX-1]` 的旗標 | ghidra 0x4E3B3-0x4E3CE fd2_pathfind_record_destination_xy | 保留 |  |
| `fd2_pathfind_count_unique_directions`：沒有輸入暫存器 | ghidra 0x4E3CF-0x4E400 fd2_pathfind_count_unique_directions | 保留 |  |
| `fd2_pathfind_check_destination_save_path`：DL、DH 以外都是全域 | ghidra 0x4E401-0x4E444 fd2_pathfind_check_destination_save_path | 修改 | 原寫「後三者是全域」，改成較清楚的說法 |

## L40-66 27:14023e704012

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、18 個呼叫與正文的表相同，參數順序是消耗列、起點、步數、輸出、目的地、模式、地圖、屬性表 | ghidra 0x4E1A6-0x4E27B fd2_pathfind_to_destination；src src/util/pathfnd.c:662-664 fd2_pathfind_to_destination；repo tools/timing/spec.md | 保留 |  |
| 六行 track 與指紋表相同 | repo tests/timing/pathfind_to_destination.md；repo tools/timing/spec.md | 保留 |  |
