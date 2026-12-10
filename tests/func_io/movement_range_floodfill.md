# 移動範圍洪水填充

`fd2_init_movement_range_floodfill`（`src/util/pathfnd.c`）從起點格把「到達時剩下的步數」寫進戰場 tile map 每一格的 `range_mark`，由 `fd2_flood_fill_movement_range_recursive` 與 `fd2_flood_fill_neighbor_step` 展開。輸入取自 CH02 顯示移動範圍的計時快照，都是遊戲的真實資料：

- 緩衝區 0：戰場 tile map（27 × 21 格，4 + 27 × 21 × 4 = 0x8E0 bytes）。快照中有 10 格帶 `BATTLE_TILE_FLAG_UNIT`（`fd2_paint_threat_overlay_for_team(1)` 標出的單位所在格）、23 格帶 `BATTLE_TILE_FLAG_UNIT_ADJACENT`（它們的鄰格），遊戲自己剛做完的那次填充（職業 1 的消耗列，從 (20, 14) 起 4 步）留下 31 格標記。
- 緩衝區 1：圖塊屬性表開頭 0x400 bytes（256 個圖塊；這張地圖用到的圖塊編號最大是 185）。
- 緩衝區 2：整張 `data_fd2_battle_movement_cost_table`（29 列 × 20 = 0x244 bytes），呼叫時以位移選一列。

複製的長度不夠時，函式會讀到案例沒有提供的 byte，案例就失敗。九個案例：

| 案例 | 消耗列 | 起點 | 步數 | 涵蓋 |
| --- | --- | --- | --- | --- |
| `game_fill_again` | 職業 1 | (20, 14) | 4 | 與遊戲那一次相同：每個鄰格都不優於原標記 |
| `walk_far` | 職業 1 | (20, 14) | 9 | 蓋過原有的標記往外擴 |
| `fly_far` | 職業 0x13（飛行單位用的列） | (20, 14) | 12 | 大範圍，走到被標出單位的鄰格與所在格 |
| `walk_near_enemies` | 職業 1 | (10, 15) | 8 | 起點在下方那群被標出的單位旁邊 |
| `job5_left_cluster` | 職業 5 | (3, 12) | 6 | 起點在左方那群被標出的單位旁邊，碰到左邊界 |
| `job0_top_left_corner` | 職業 0 | (0, 0) | 5 | x、y 為 0 時不走左與上 |
| `walk_bottom_right_corner` | 職業 1 | (26, 20) | 5 | 右邊界與下邊界 |
| `no_steps` | 職業 1 | (20, 14) | 0 | 步數 0：只改起點格的標記 |
| `fly_centre` | 職業 0x13 | (13, 10) | 10 | 地圖中央的大範圍 |

`fd2_flood_fill_movement_range_recursive` 與 `fd2_flood_fill_neighbor_step` 的可攜 C 版與原版的介面不同（原版以暫存器與進位旗標傳遞，C 版以參數與回傳值），不能以同一組輸入單獨呼叫，由每個案例涵蓋：它們的結果是 tile map 的標記（緩衝區 0 的內容）與寫進 `data_fd2_battle_pathfind_step_stack` 的框架，工具比對案例寫過的每個遊戲資料 byte，所以八個路徑搜尋全域與每一層的框架都在比對之內。框架中的格位址指向緩衝區 0，兩邊相同。

`fd2_init_movement_range_floodfill` 以 PUSHAD／POPAD 包住本體、沒有回傳值；C 版結束時留在 EAX 的值不同，所以 `returns void`。

```funcio
snapshot range 2
returns fd2_init_movement_range_floodfill void
case game_fill_again
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 20 14 4 buf0 buf1
case walk_far
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 20 14 9 buf0 buf1
case fly_far
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x17C 20 14 12 buf0 buf1
case walk_near_enemies
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 10 15 8 buf0 buf1
case job5_left_cluster
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x64 3 12 6 buf0 buf1
case job0_top_left_corner
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2 0 0 5 buf0 buf1
case walk_bottom_right_corner
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 26 20 5 buf0 buf1
case no_steps
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 20 14 0 buf0 buf1
case fly_centre
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_flags_buffer_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x17C 13 10 10 buf0 buf1
```
