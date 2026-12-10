# 移動範圍洪水填充三個函式的逐次呼叫計數

`fd2_init_movement_range_floodfill`、`fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step`（`src/util/pathfnd.c`）從起點格把「到達時剩下的步數」寫進戰場 tile map 每一格的 `range_mark`。三個函式執行的指令只取決於：tile map 的寬高與每一格的內容（圖塊編號、`BATTLE_TILE_FLAG_UNIT`／`BATTLE_TILE_FLAG_UNIT_ADJACENT`、原有的 `range_mark`）、圖塊屬性表的地形類別、傳入的那一列移動消耗、起點座標與步數上限（0x4E0E8-0x4E15B 的邊界判斷與 0x4E170-0x4E19E 的查表與三個條件）。

驅動照遊戲自己的順序（`fd2_player_action_menu_loop`：`fd2_paint_threat_overlay_for_team(1)` 之後以游標所在格呼叫填充；呼叫者在這之前都以 `fd2_battle_reset_tile_transient_state` 清過標記）：從 5 章的待命快照出發，每次先清標記、以 `fd2_paint_threat_overlay_for_team(1)` 標出擋路的單位，再從游標所在格填充。地圖、圖塊屬性表、單位位置與游標都是快照中的真實資料，消耗列是 `data_fd2_battle_movement_cost_table` 的真實列。六次填充：

| 消耗列 | 步數 | 之前 | 涵蓋 |
| --- | --- | --- | --- |
| 職業 1（+0x14） | 5 | 清標記、標單位 | 一般步行單位 |
| 職業 0x13（+0x17C，飛行單位用的列） | 7 | 清標記、標單位 | 幾乎所有地形消耗 1，範圍大 |
| 職業 0（+0） | 4 | 清標記、標單位 | 小範圍 |
| 職業 5（+0x64） | 12 | 清標記、標單位 | 大範圍，碰到地圖邊界與被標出的單位 |
| 職業 5（+0x64） | 6 | 不清 | 標記已由上一次填滿：大多數鄰格因為「不優於原標記」被拒絕（0x4E18F-0x4E191） |
| 職業 1（+0x14） | 9 | 清標記、不標單位 | 沒有任何單位旗標的地圖 |

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_init_movement_range_floodfill` | 消耗列 20 bytes 的雜湊、x、y、步數、第幾個驅動呼叫 | 路徑另取決於整張 tile map 的內容，長度隨章而異，無法以固定長度的雜湊表示；每個驅動呼叫執行前的地圖狀態由快照與前面的驅動呼叫決定，兩邊相同，所以以驅動呼叫的序號指認。tile map 與圖塊屬性表的位址兩邊不同，不列入 |
| `fd2_flood_fill_movement_range_recursive` | 入口的 EDX（DL、DH 是這一格的座標）與 ECX（CL 是剩餘步數）、第幾個驅動呼叫、在這個驅動呼叫中的第幾次呼叫 | 路徑取決於四個鄰格的內容，以呼叫序號指認；EBX（格位址）、EDI（框架位址）兩邊不同，不列入。EDX、ECX 的其餘位元由驅動（暫存器初值 0）與 `fd2_flood_fill_neighbor_step` 留在 CH 的值決定，兩邊相同 |
| `fd2_flood_fill_neighbor_step` | 入口的 EDX（鄰格座標）與 ECX（CL 是來源格的剩餘步數）、第幾個驅動呼叫、第幾次呼叫 | 路徑取決於 EBX 所指那一格（`[EBX-3]`、`[EBX-1]`、`[EBX]`）與查表結果，EBX 之前的 bytes 無法以暫存器雜湊表示，以呼叫序號指認 |

```timing
snapshots idle 2,9,16,23,30
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_paint_threat_overlay_for_team 1
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 5 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_flags_buffer_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_paint_threat_overlay_for_team 1
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x17C *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 7 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_flags_buffer_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_paint_threat_overlay_for_team 1
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 4 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_flags_buffer_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_paint_threat_overlay_for_team 1
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x64 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 12 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_flags_buffer_ptr
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x64 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 6 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_flags_buffer_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_init_movement_range_floodfill &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 9 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_flags_buffer_ptr
track fd2_init_movement_range_floodfill arg0:h20 arg1:v arg2:v arg3:v arg4:x arg5:x drv
track fd2_flood_fill_movement_range_recursive reg:EDX:v reg:ECX:v drv seq
track fd2_flood_fill_neighbor_step reg:EDX:v reg:ECX:v drv seq
```
