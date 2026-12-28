# 移動範圍洪水填充三個函式的逐次呼叫計數

`fd2_init_movement_range_floodfill`、`fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step`（`src/util/pathfnd.c`）從起點格把「到達時剩下的步數」寫進戰場 tile map 中走得到的每一格的 `range_mark`。三個函式執行的指令只取決於：tile map 的寬高與每一格的內容（圖塊編號、`BATTLE_TILE_FLAG_UNIT`／`BATTLE_TILE_FLAG_UNIT_ADJACENT`、原有的 `range_mark`）、圖塊屬性表的地形類別、傳入的那一列移動消耗、起點座標與步數上限（0x4E0E8-0x4E15B 的邊界判斷；0x4E170-0x4E198 的查表與拒絕進入的三個條件；0x4E19A-0x4E19E 在被標出單位的鄰格把剩餘步數歸 0）。

驅動從 5 章的待命快照出發，起點都是游標所在格。前四次填充的準備與遊戲相同：先以 `fd2_battle_reset_tile_transient_state` 清標記，再以 `fd2_mark_opposing_unit_tiles(1)` 標出敵方單位，然後填充。`fd2_player_action_menu_loop` 標出單位後就以游標所在格填充（0x18926-0x1894D），`fd2_ai_walk_to_target_tile` 在標出單位之前還會自己清一次標記（0x14C94-0x14CC7、0x14D47-0x14D7D）。第六次不標單位，與 `fd2_compute_aoe_targets` 計算範圍時一樣（0x1483D-0x1485D，遊戲在這裡用職業 0 的消耗列）。第五次不清標記，是為了涵蓋條件而安排的。第七次改以 `fd2_mark_opposing_unit_tiles(0)` 標出玩家與友軍的單位，與輪到敵人行動時一樣。地圖、圖塊屬性表、單位位置與游標都是快照中的真實資料，消耗列是 `data_fd2_battle_movement_cost_table` 的真實列。七次填充：

| 消耗列 | 步數 | 之前 | 涵蓋 |
| --- | --- | --- | --- |
| 職業 1（+0x14） | 5 | 清標記、標單位 | 一般步行單位 |
| 職業 0x13（+0x17C，飛行單位用的列） | 7 | 清標記、標單位 | 除了地形類別 5 是 20 以外，每種地形的消耗都是 1，範圍較大 |
| 職業 0（+0） | 4 | 清標記、標單位 | 每種地形的消耗都是 1，小範圍 |
| 職業 5（+0x64） | 12 | 清標記、標單位 | 這一列的內容與職業 1 相同；範圍最大，在第 2、9、16 章碰到地圖邊界，在第 9、16、30 章走進被標出單位的鄰格 |
| 職業 5（+0x64） | 6 | 不清 | 標記是上一次填充留下的：起點的四個鄰格都因為剩餘步數不比原標記多而被拒絕（0x4E18F-0x4E191），填充在第一層就結束 |
| 職業 1（+0x14） | 9 | 清標記、不標單位 | 沒有任何單位旗標的地圖 |
| 職業 1（+0x14） | 5 | 清標記、標玩家與友軍的單位 | 游標格旁邊就有被標出的單位：5 章都有鄰格因為站著被標出的單位而拒絕進入（0x4E198 跳走） |

這些填充走過三個函式中每個條件跳躍的兩個方向（四個方向的邊界都碰到過）。「鄰格有被標出的單位而拒絕進入」（0x4E196-0x4E198）只有第七次走到：走進被標出單位的鄰格後剩餘步數是 0，而每種地形的消耗至少是 1，所以只有起點本身就在這種單位旁邊時才會走到這個判斷；5 章的游標都不在敵方單位旁邊，但旁邊都有自己人。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_init_movement_range_floodfill` | 消耗列 20 bytes 的雜湊、x、y、步數、第幾個驅動呼叫 | 路徑另取決於整張 tile map 的內容，長度隨章而異，無法以固定長度的雜湊表示；每個驅動呼叫執行前的地圖狀態由快照與前面的驅動呼叫決定，兩邊相同，所以以驅動呼叫的序號指認。tile map 與圖塊屬性表的位址兩邊不同，不列入 |
| `fd2_flood_fill_movement_range_recursive` | 入口的 EDX（DL、DH 是這一格的座標）與 ECX（CL 是剩餘步數）、第幾個驅動呼叫、在這個驅動呼叫中的第幾次呼叫 | 路徑取決於四個鄰格的內容，以呼叫序號指認；EBX（格位址）、EDI（框架位址）、ESI（消耗列的位址）是兩邊不同的位址，不列入；EBP（一列格子的 bytes 數）在同一個驅動呼叫中不變。EDX、ECX 的其餘位元由驅動（暫存器初值 0）與 `fd2_flood_fill_neighbor_step` 留在 CH 的地形類別或原標記決定，兩邊相同 |
| `fd2_flood_fill_neighbor_step` | 入口的 EDX（鄰格座標）與 ECX（CL 是來源格的剩餘步數）、第幾個驅動呼叫、第幾次呼叫 | 路徑取決於 EBX 所指那一格（`[EBX-3]`、`[EBX-1]`、`[EBX]`）與查表結果，EBX 之前的 bytes 無法以暫存器雜湊表示，以呼叫序號指認 |

```timing
snapshots idle 2,9,16,23,30
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 1
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 5 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 1
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x17C *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 7 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 1
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 4 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 1
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x64 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 12 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x64 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 6 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 9 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 0
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 5 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
track fd2_init_movement_range_floodfill arg0:h20 arg1:v arg2:v arg3:v arg4:x arg5:x drv
track fd2_flood_fill_movement_range_recursive reg:EDX:v reg:ECX:v drv seq
track fd2_flood_fill_neighbor_step reg:EDX:v reg:ECX:v drv seq
```
