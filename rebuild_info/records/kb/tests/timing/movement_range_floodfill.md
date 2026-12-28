# tests/timing/movement_range_floodfill.md

判斷者：agent
commit：d00989110

## L3-3 1:ad74a043bd09

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式定義在 `src/util/pathfnd.c` | src src/util/pathfnd.c:179 fd2_init_movement_range_floodfill；src src/util/pathfnd.c:280 fd2_flood_fill_movement_range_recursive；src src/util/pathfnd.c:393 fd2_flood_fill_neighbor_step | 保留 |  |
| 把到達時剩下的步數寫進走得到的格的 `range_mark` | ghidra 0x4E0D2 fd2_init_movement_range_floodfill；ghidra 0x4E1A0 fd2_flood_fill_neighbor_step | 修改 | 原寫「每一格」；走不到的格不會被寫 |
| 執行的指令只取決於列出的地圖、屬性表、消耗列、起點與步數，以及各段位址 | ghidra 0x4E040-0x4E0DB fd2_init_movement_range_floodfill；ghidra 0x4E0DC-0x4E16D fd2_flood_fill_movement_range_recursive；ghidra 0x4E16E-0x4E1A5 fd2_flood_fill_neighbor_step | 修改 | 結論不變；原寫 0x4E170-0x4E19E 是「查表與三個條件」，但 0x4E19A-0x4E19E 是第四個判斷（鄰格旗標把步數歸 0），分開寫明 |

## L5-5 1:f6d28ca8f5e5

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 5 章待命快照出發，起點都是游標所在格，資料來自快照，消耗列是真實列 | repo tests/timing/movement_range_floodfill.md；repo tools/timing/spec.md；ghidra 0x61646 data_fd2_battle_movement_cost_table | 保留 |  |
| 前四次的準備：清標記，標出敵方單位，填充 | repo tests/timing/movement_range_floodfill.md；ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；ghidra 0x145CD-0x14623 fd2_mark_opposing_unit_tiles | 修改 | 原寫「每次先清標記、標出擋路的單位」；第五次不清、第六次不標，改成前四次 |
| `fd2_player_action_menu_loop` 標出單位後以游標所在格填充 | ghidra 0x18926-0x1894D fd2_player_action_menu_loop | 保留 |  |
| `fd2_ai_walk_to_target_tile` 先清標記、標單位再填充 | ghidra 0x14C94-0x14CC7, 0x14D47-0x14D7D fd2_ai_walk_to_target_tile | 修改 | 原寫呼叫者在這之前都以 `fd2_battle_reset_tile_transient_state` 清過標記；選單本身在填充之前沒有清，改成寫明實際這樣做的呼叫者 |
| 第六次不標單位，與 `fd2_compute_aoe_targets` 相同，它用職業 0 的列 | ghidra 0x1483D-0x1485D fd2_compute_aoe_targets；ghidra 0x4E555 fd2_get_movement_cost_table_for_job | 修改 | 新增；原文把六次都說成照遊戲的順序 |
| 第五次不清標記是為了涵蓋條件 | repo tests/timing/movement_range_floodfill.md | 修改 | 新增；同上 |
| 第七次以 `fd2_mark_opposing_unit_tiles(0)` 標出玩家與友軍的單位，與輪到敵人行動時一樣 | ghidra 0x145CD-0x14623 fd2_mark_opposing_unit_tiles；src src/gfx/rndscene.c:441 fd2_mark_opposing_unit_tiles；src src/battle/btl_aitg.c:550 | 修改 | 新增 |

## L7-15 9:2dc0eebe0c3a

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七次填充的消耗列、步數與準備 | repo tests/timing/movement_range_floodfill.md；src src/include/common.h:535-554 | 修改 | 加上第七次 |
| 第 1 次：步行單位 | ghidra 0x188E1-0x18908 fd2_player_action_menu_loop；src src/include/common.h:536 | 保留 |  |
| 第 2 次：飛行單位用職業 0x13 的列，只有地形類別 5 是 20，其他都是 1 | ghidra 0x188EE-0x188F2 fd2_player_action_menu_loop；ghidra 0x617C2-0x617D5 data_fd2_battle_movement_cost_table | 修改 | 原寫「幾乎所有地形消耗 1」；改成確切的內容 |
| 第 3 次：職業 0 的消耗都是 1，範圍小 | ghidra 0x61646-0x61659 data_fd2_battle_movement_cost_table；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 15 個呼叫，第 3 次每章標 37～41 格 | 修改 | 補上消耗都是 1 |
| 第 4 次：這一列與職業 1 相同；範圍最大；碰到地圖邊界與走進鄰格的章 | ghidra 0x6165A-0x6166D, 0x616AA-0x616BD data_fd2_battle_movement_cost_table；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 15 個呼叫，第 4 次標 117～200 格，邊界跳躍在第 2、9、16 章成立，0x4E19E 在第 9、16、30 章執行 | 修改 | 原寫「碰到地圖邊界與被標出的單位」；5 章都沒有走到被標出單位所在的格，只走進它們的鄰格，而且不是每章都有 |
| 第 5 次：起點的四個鄰格全部被拒絕，第一層就結束 | ghidra 0x4E18F-0x4E191 fd2_flood_fill_neighbor_step；run 以 x86 模擬器（Unicorn）從 5 章的原版待命快照執行規格的 15 個呼叫，第 5 次每章只檢查 4 個鄰格，都在 0x4E191 跳走 | 修改 | 原寫「大多數鄰格」被拒絕；實際是四個全部 |
| 第 6 次：沒有任何單位旗標 | ghidra 0x4DC18-0x4DC1E fd2_battle_reset_tile_transient_state；repo tests/timing/movement_range_floodfill.md | 保留 |  |
| 第 7 次：5 章都有鄰格因為站著被標出的單位而拒絕進入 | ghidra 0x4E193-0x4E198 fd2_flood_fill_neighbor_step；run 以自寫的 Unicorn 腳本從原版 5 章的待命快照執行規格的 18 個驅動呼叫：0x4E198 跳走的次數在 CH02、CH09、CH16、CH23、CH30 是 1、3、1、2、1，都在第 7 次 | 修改 | 新增 |

## L17-17 1:9695d95b3282

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個條件跳躍兩個方向都走到；0x4E198 的跳躍只有第七次成立 | ghidra 0x4E196-0x4E198 fd2_flood_fill_neighbor_step；run 以自寫的 Unicorn 腳本從原版 5 章的待命快照執行規格的 18 個驅動呼叫：三個函式的每個條件跳躍兩個方向都走到，去掉第 7 次時 0x4E198 從不跳走 | 修改 | 原寫 0x4E198 的跳躍沒有走到；第七次填充補上 |
| 原因：鄰格的剩餘步數是 0，每種地形的消耗至少是 1；游標不在敵方單位旁邊，但旁邊有自己人 | ghidra 0x4E188-0x4E18B, 0x4E19A-0x4E19E fd2_flood_fill_neighbor_step；ghidra 0x61646-0x61889 data_fd2_battle_movement_cost_table；ghidra 0x14625-0x146A6 fd2_mark_unit_and_adjacent_tiles；run 以自寫的 Unicorn 腳本從原版 5 章的待命快照執行規格的 18 個驅動呼叫：標出敵方單位時 0x4E198 不跳走，標出玩家與友軍時 5 章都跳走 | 修改 | 補上旁邊有自己人 |

## L19-25 6:1c6793621678

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_init_movement_range_floodfill` 的指紋與理由 | ghidra 0x4E040-0x4E0DB fd2_init_movement_range_floodfill；repo tests/timing/movement_range_floodfill.md；repo tools/timing/spec.md | 保留 |  |
| `fd2_flood_fill_movement_range_recursive`：EDX、ECX 的內容；EBX、EDI、ESI 是位址，EBP 不變 | ghidra 0x4E0DC-0x4E16D fd2_flood_fill_movement_range_recursive；ghidra 0x4E044, 0x4E094, 0x4E0B4-0x4E0CC fd2_init_movement_range_floodfill | 修改 | 補上原來沒有說明的 ESI 與 EBP |
| EDX、ECX 的其餘位元由驅動的初值 0 與留在 CH 的地形類別或原標記決定 | ghidra 0x4E182, 0x4E18D fd2_flood_fill_neighbor_step；repo tools/timing/CallCount.java:234；run 模擬時 EDX、ECX 的高 16 位元都是 0 | 修改 | 結論不變；寫明留在 CH 的是什麼 |
| `fd2_flood_fill_neighbor_step`：入口暫存器與它讀的格 | ghidra 0x4E16E-0x4E1A5 fd2_flood_fill_neighbor_step | 保留 |  |

## L27-50 24:e590d9dbc03b

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、18 個呼叫與正文的表相同，參數順序是消耗列、x、y、步數、地圖、屬性表 | ghidra 0x4E044-0x4E081 fd2_init_movement_range_floodfill；src src/util/pathfnd.c:179-180 fd2_init_movement_range_floodfill；repo tools/timing/spec.md；run 以自寫的 Unicorn 腳本從原版 5 章的待命快照執行規格的 18 個驅動呼叫：全部返回 | 修改 | 加上第七次填充的三個呼叫 |
| 三行 track 與指紋表相同 | repo tests/timing/movement_range_floodfill.md；repo tools/timing/spec.md | 保留 |  |
