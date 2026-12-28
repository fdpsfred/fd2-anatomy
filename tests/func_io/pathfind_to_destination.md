# 方向路徑搜尋

`fd2_pathfind_to_destination`（`src/util/pathfnd.c`，0x4E1A6）在步數上限內從起點格搜尋到目的地格的路徑，把每一步的方向碼寫進輸出緩衝區、回傳步數，走不到時回傳 `PATHFIND_UNREACHABLE`。模式是 `PATHFIND_MODE_LOCATE` 時改找被標出的對方單位：走到帶 `BATTLE_TILE_FLAG_UNIT` 的格就把座標寫進輸出緩衝區的前兩個 byte，後找到的蓋過先找到的，有找到就回傳 1。搜尋由 `fd2_pathfind_recursive_with_direction`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_count_unique_directions`、`fd2_pathfind_check_destination_save_path` 展開。輸入取自 CH02 顯示移動範圍的計時快照，都是遊戲的真實資料：

- 緩衝區 0：戰場 tile map（27 × 21 格，4 + 27 × 21 × 4 = 0x8E0 bytes）。快照中有 10 格帶 `BATTLE_TILE_FLAG_UNIT`、23 格帶 `BATTLE_TILE_FLAG_UNIT_ADJACENT`（`fd2_mark_opposing_unit_tiles(1)` 標出的敵方單位所在格與它們的鄰格），遊戲自己剛做完的那次填充（職業 1 的消耗列，從 (20, 14) 起 4 步）標了 34 格，之後 `fd2_mark_char_occupant_tiles_for_team` 把其他我方與友軍單位所在的 3 格改回 `BATTLE_TILE_NOT_IN_RANGE`，留下 31 格標記。選單的移動在搜尋之前會先以 `fd2_battle_reset_tile_transient_state` 清掉標記，案例則從這些標記上繼續，所以鄰格原有的標記比走到時剩下的步數高時，不會走進去。
- 緩衝區 1：圖塊屬性表開頭 0x400 bytes（256 個圖塊；這張地圖用到的圖塊編號最大是 185）。
- 緩衝區 2：整張 `data_fd2_battle_movement_cost_table`（29 列 × 20 = 0x244 bytes），呼叫時以位移選一列。
- 緩衝區 3：路徑輸出緩衝區，只被寫入，清零。

複製的長度不夠時，函式會讀到案例沒有提供的 byte，案例就失敗。十一個案例（消耗列是緩衝區 2 中的位移，步數是傳入的上限）：

| 案例 | 消耗列 | 起點 | 步數 | 目的地 | 模式 | 涵蓋 |
| --- | --- | --- | --- | --- | --- | --- |
| `menu_path` | +0x14 | (20, 14) | 5 | (22, 15) | 0 | 選單的移動所用的模式：職業 1，3 步走到 |
| `tiebreak_path` | +0x14 | (20, 14) | 8 | (17, 12) | 1 | 同分時比方向變化權重（0x4E35B-0x4E371），比贏與比輸都有；目的地的地形對職業 1 要 20 步，走不到，回傳 `PATHFIND_UNREACHABLE` |
| `locate_unit` | +0x14 | (20, 14) | 28 | (0, 0) | 2 | AI 找對方單位所在的格：走動不受格旗標限制，走到 `BATTLE_TILE_FLAG_UNIT` 的格時記下座標，最後留下的是 (11, 19) |
| `locate_near_enemies` | +0x64 | (10, 15) | 12 | (0, 0) | 2 | 職業 5，起點在下方那群被標出的單位附近，最後留下的是 (10, 18) |
| `start_is_destination` | +0x14 | (20, 14) | 4 | (20, 14) | 0 | 起點就是目的地：長度 0（0x4E41F-0x4E427） |
| `unreachable` | +0x14 | (20, 14) | 3 | (0, 0) | 0 | 四個鄰格原有的標記都比較高，搜尋停在起點：回傳 `PATHFIND_UNREACHABLE` |
| `top_left_corner` | +0 | (0, 0) | 6 | (2, 3) | 1 | 職業 0，x、y 為 0 時不走左與上；5 步走到，後找到的同長度路徑取代先找到的 |
| `bottom_right_corner` | +0x14 | (26, 20) | 5 | (24, 19) | 0 | 右邊界與下邊界；先找到 5 步的路徑，再由 3 步的取代 |
| `fly_far_tiebreak` | +0x17C | (20, 14) | 12 | (10, 15) | 1 | 職業 0x13（飛行單位用的列），大範圍，11 步走到 |
| `ai_extended_tiebreak` | +0x14 | (10, 15) | 28 | (3, 12) | 1 | AI 延長步數的搜尋所用的步數與模式，10 步走到；走進被標出單位的鄰格時剩餘步數歸 0（0x4E3A2-0x4E3A8）。遊戲做這種搜尋時地圖上沒有單位旗標 |
| `blocked_by_adjacent_unit` | +0x14 | (4, 9) | 5 | (3, 8) | 0 | 起點左邊的 (3, 9) 站著被標出的單位，拒絕進入（0x4E39A-0x4E39C 跳走）；2 步走到目的地之後再次走到，但路徑比已存的長，不取代（0x4E417-0x4E41D 跳走） |

六個函式的每個條件跳躍，跳與不跳兩個方向都有案例走到。

其他五個函式的可攜 C 版與原版的介面不同（原版以暫存器與進位旗標傳遞，C 版以參數與回傳值），不能以同一組輸入單獨呼叫，由這些案例涵蓋：`fd2_pathfind_recursive_with_direction`、`fd2_pathfind_neighbor_step_with_tiebreak` 與 `fd2_pathfind_check_destination_save_path` 每個案例都執行，`fd2_pathfind_count_unique_directions` 在 `start_is_destination` 與 `unreachable` 以外的案例執行，`fd2_pathfind_record_destination_xy` 只在兩個模式 2 的案例執行。它們的結果是 tile map 的標記與方向變化權重（緩衝區 0 的內容）、輸出緩衝區（緩衝區 3）、寫進 `data_fd2_battle_pathfind_step_stack` 的框架與路徑搜尋全域，工具比對案例寫過的每個遊戲資料 byte 與每個緩衝區的內容。框架中的格位址指向緩衝區 0，兩邊相同。

`fd2_pathfind_to_destination` 的回傳值是零擴展的 32 位元值（0x4E273-0x4E275），整個 EAX 都比。

```funcio
snapshot range 2
returns fd2_pathfind_to_destination value
case menu_path
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 20 14 5 buf3 22 15 0 buf0 buf1
case tiebreak_path
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 20 14 8 buf3 17 12 1 buf0 buf1
case locate_unit
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 20 14 28 buf3 0 0 2 buf0 buf1
case locate_near_enemies
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x64 10 15 12 buf3 0 0 2 buf0 buf1
case start_is_destination
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 20 14 4 buf3 20 14 0 buf0 buf1
case unreachable
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 20 14 3 buf3 0 0 0 buf0 buf1
case top_left_corner
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2 0 0 6 buf3 2 3 1 buf0 buf1
case bottom_right_corner
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 26 20 5 buf3 24 19 0 buf0 buf1
case fly_far_tiebreak
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x17C 20 14 12 buf3 10 15 1 buf0 buf1
case ai_extended_tiebreak
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 10 15 28 buf3 3 12 1 buf0 buf1
case blocked_by_adjacent_unit
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 4 9 5 buf3 3 8 0 buf0 buf1
```
