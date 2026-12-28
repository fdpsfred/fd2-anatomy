# 移動範圍洪水填充

`fd2_init_movement_range_floodfill`（`src/util/pathfnd.c`，0x4E040）從起點格把「到達時剩下的步數」寫進戰場 tile map 每一格的 `range_mark`，由 `fd2_flood_fill_movement_range_recursive` 與 `fd2_flood_fill_neighbor_step` 展開。輸入取自 CH02 顯示移動範圍的計時快照，都是遊戲的真實資料：

- 緩衝區 0：戰場 tile map（27 × 21 格，4 + 27 × 21 × 4 = 0x8E0 bytes）。快照中有 10 格帶 `BATTLE_TILE_FLAG_UNIT`、23 格帶 `BATTLE_TILE_FLAG_UNIT_ADJACENT`（`fd2_mark_opposing_unit_tiles(1)` 標出的敵方單位所在格與它們的鄰格）。遊戲自己剛做完的那次填充（職業 1 的消耗列，從 (20, 14) 起 4 步）標了 34 格，之後 `fd2_mark_char_occupant_tiles_for_team` 把其他我方與友軍單位所在的 3 格改回 `BATTLE_TILE_NOT_IN_RANGE`，留下 31 格標記。案例從這些標記上繼續填充，沒有先清除。
- 緩衝區 1：圖塊屬性表開頭 0x400 bytes（256 個圖塊；這張地圖用到的圖塊編號最大是 185）。
- 緩衝區 2：整張 `data_fd2_battle_movement_cost_table`（29 列 × 20 = 0x244 bytes），呼叫時以位移選一列。

複製的長度不夠時，函式會讀到案例沒有提供的 byte，案例就失敗。十個案例：

| 案例 | 消耗列 | 起點 | 步數 | 涵蓋 |
| --- | --- | --- | --- | --- |
| `game_fill_again` | 職業 1 | (20, 14) | 4 | 與遊戲那一次的參數相同：四個鄰格走到時剩下的步數都等於原標記，不走進去 |
| `walk_far` | 職業 1 | (20, 14) | 9 | 蓋過原有的標記往外擴，碰到右邊界與下邊界 |
| `fly_far` | 職業 0x13（飛行單位用的列） | (20, 14) | 12 | 範圍最大（241 格），碰到右邊界與下邊界；到不了被標出的單位與它們的鄰格 |
| `walk_near_enemies` | 職業 1 | (10, 15) | 8 | 起點在下方那群被標出的單位附近（最近的距離 3 格），走進它們的鄰格，剩下的步數歸 0（0x4E19A-0x4E1A0） |
| `job5_left_cluster` | 職業 5 | (3, 12) | 6 | 起點在左方那群被標出的單位附近（最近的距離 3 格），走進它們的鄰格；沒有碰到地圖邊界 |
| `job0_top_left_corner` | 職業 0 | (0, 0) | 5 | x、y 為 0 時不走左與上（0x4E10B-0x4E10D、0x4E14C-0x4E14E）；只有這個案例碰到左邊界 |
| `walk_bottom_right_corner` | 職業 1 | (26, 20) | 5 | 右邊界與下邊界 |
| `no_steps` | 職業 1 | (20, 14) | 0 | 步數 0：只把起點格的標記從 4 改成 0 |
| `fly_centre` | 職業 0x13 | (13, 10) | 10 | 從地圖中央起的大範圍，碰到上邊界與下邊界，也走進被標出單位的鄰格 |
| `blocked_by_adjacent_unit` | 職業 1 | (4, 9) | 5 | 起點左邊的 (3, 9) 站著被標出的單位，拒絕進入（0x4E196-0x4E198 跳走） |

只有起點本身就在被標出的單位旁邊時，才會走到「鄰格有被標出的單位而拒絕進入」：走進這種單位的鄰格後剩下的步數是 0，而每種地形的消耗至少是 1，不能再走。十個案例中只有 `blocked_by_adjacent_unit` 的起點是這樣。三個函式的每個條件跳躍，跳與不跳兩個方向都有案例走到。

`fd2_flood_fill_movement_range_recursive` 與 `fd2_flood_fill_neighbor_step` 的可攜 C 版與原版的介面不同（原版以暫存器與進位旗標傳遞，C 版以參數與回傳值），不能以同一組輸入單獨呼叫，由每個案例涵蓋：它們的結果是 tile map 的標記（緩衝區 0 的內容）與寫進 `data_fd2_battle_pathfind_step_stack` 的框架，工具比對案例寫過的每個遊戲資料 byte，所以 `fd2_init_movement_range_floodfill` 寫入的八個路徑搜尋全域與每一層的框架都在比對之內。框架中的格位址指向緩衝區 0，兩邊相同。

`fd2_init_movement_range_floodfill` 以 PUSHAD／POPAD 包住本體、沒有回傳值；C 版結束時留在 EAX 的值可能不同，所以 `returns void`。

```funcio
snapshot range 2
returns fd2_init_movement_range_floodfill void
case game_fill_again
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 20 14 4 buf0 buf1
case walk_far
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 20 14 9 buf0 buf1
case fly_far
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x17C 20 14 12 buf0 buf1
case walk_near_enemies
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 10 15 8 buf0 buf1
case job5_left_cluster
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x64 3 12 6 buf0 buf1
case job0_top_left_corner
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2 0 0 5 buf0 buf1
case walk_bottom_right_corner
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 26 20 5 buf0 buf1
case no_steps
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 20 14 0 buf0 buf1
case fly_centre
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x17C 13 10 10 buf0 buf1
case blocked_by_adjacent_unit
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
call fd2_init_movement_range_floodfill buf2+0x14 4 9 5 buf0 buf1
```
