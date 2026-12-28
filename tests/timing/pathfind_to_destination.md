# 方向路徑搜尋六個函式的逐次呼叫計數

`fd2_pathfind_to_destination`、`fd2_pathfind_recursive_with_direction`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_count_unique_directions`、`fd2_pathfind_check_destination_save_path`（`src/util/pathfnd.c`）從起點格找一條步數上限內走得到目的地格的路徑，把方向碼寫進輸出緩衝區（`PATHFIND_MODE_LOCATE` 時改為回報被標出的單位所在的格，遊戲中標出的是對方單位；走到好幾個時，留下的是最後走到的那一格，0x4E3C1-0x4E3C6 每次都覆寫）。找到的路徑不保證格數最少：一格只在剩餘步數比原標記多時才再走進一次（0x4E355-0x4E359；`PATHFIND_MODE_PATH_TIEBREAK` 另外接受同分而方向變化權重較大的），所以移動消耗相同而格數較少的路徑可能沒有試到。六個函式執行的指令只取決於：tile map 的寬高與每一格的內容（圖塊編號、格 word 高 byte 的方向變化權重、`BATTLE_TILE_FLAG_UNIT`／`BATTLE_TILE_FLAG_UNIT_ADJACENT`、原有的 `range_mark`）、圖塊屬性表的地形類別、傳入的那一列移動消耗、起點、目的地、步數上限與模式（0x4E291-0x4E30D 的邊界判斷、0x4E332-0x4E3A6 的查表、比較與模式分支、0x4E3B6 的旗標、0x4E3D4-0x4E3F4 讀的步驟堆疊深度與方向碼、0x4E401-0x4E427 的目的地、深度與最佳長度比較、0x4E437-0x4E440 依深度複製方向碼）。輸出緩衝區只被寫入、不被讀。

驅動從 5 章的待命快照出發，起點是游標所在格，目的地是游標附近的格、游標本身或 (0, 0)（運算式取 32 位元值相加，函式只用低 byte；第 9 章有三個目的地超出地圖下緣，必定找不到路徑）。地圖、圖塊屬性表、單位位置與游標都是快照中的真實資料，消耗列是 `data_fd2_battle_movement_cost_table` 的真實列，輸出緩衝區是測試緩衝區 0。

每次搜尋之前的準備取自遊戲的呼叫者：以 `fd2_battle_reset_tile_transient_state` 清標記，以 `fd2_mark_opposing_unit_tiles` 標出擋路的單位（參數 1 標敵方單位，0 標敵方以外的單位）。遊戲中的組合是：

- `PATHFIND_MODE_PATH`：`fd2_player_action_menu_loop`（0x189F8）與 `fd2_ai_walk_to_target_tile`（0x14C3A、0x14E9F）標出單位之後，以單位的移動力為步數。
- `PATHFIND_MODE_PATH_TIEBREAK`：只有 `fd2_ai_walk_to_target_tile`（0x14C7D），清標記之後不標單位，步數是 `AI_PATHFIND_EXTENDED_STEPS`（0x1C）。
- `PATHFIND_MODE_LOCATE`：只有 `fd2_ai_seek_optimal_position`（0x141B0），標出單位之後，步數也是 0x1C。

規格中同分比權重的三次搜尋（模式 1）與遊戲的組合不同：步數 6 與 12 是較小的範圍；步數 0x1C 的那一次標了單位，因此會走到被標出單位的格而拒絕進入。七次搜尋（模式欄 0、1、2 依序是上面三種模式）：

| 消耗列 | 步數 | 目的地 | 模式 | 之前 | 涵蓋 |
| --- | --- | --- | --- | --- | --- |
| 職業 1（+0x14） | 5 | 游標 +2、+1 | 0 | 清標記、標單位（1） | 選單的移動 |
| 職業 1（+0x14） | 6 | 游標 +0、+3 | 1 | 清標記、標單位（1） | 同分時比方向變化權重（0x4E35B-0x4E371）；目的地在第 9 章超出地圖 |
| 職業 1（+0x14） | 0x1C | (0, 0) | 2 | 清標記、標單位（0） | 找被標出的單位所在的格（`fd2_pathfind_record_destination_xy`），格旗標不擋路；5 章的深度都到 29 |
| 職業 0x13（+0x17C，飛行單位用的列） | 7 | 游標本身 | 0 | 清標記、標單位（1） | 起點就是目的地：長度 0（0x4E41F-0x4E427） |
| 職業 5（+0x64） | 12 | 游標 +4、+4 | 1 | 清標記 | 沒有任何單位旗標的地圖，大範圍 |
| 職業 1（+0x14） | 5 | 游標 +1、+0 | 0 | 不清 | 標記與權重是上一次留下的：起點的四個鄰格都因為剩餘步數比原標記少而被拒絕（0x4E357），搜尋在第一層就結束 |
| 職業 1（+0x14） | 0x1C | 游標 +3、+3 | 1 | 清標記、標單位（0） | AI 延長步數的大範圍搜尋；走到被標出單位的格被拒絕（0x4E39C，只有這一次走到），走到這種單位旁邊的格時剩餘步數歸 0（0x4E3A6）。深度依章而異，最大 29 |

這些搜尋走過六個函式中每個條件跳躍的兩個方向，只有一個例外：0x4E41D 的 `JA`（到達目的地，但深度大於目前的最佳長度，不更新路徑）在 5 章都沒有成立過。

`fd2_pathfind_count_unique_directions` 的計數 0（跑 256 次）不會發生：唯一的呼叫者 `fd2_pathfind_neighbor_step_with_tiebreak` 只由 `fd2_pathfind_recursive_with_direction` 呼叫，那時深度已在 0x4E28B 加 1。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_pathfind_to_destination` | 消耗列 20 bytes 的雜湊、起點 x、y、步數、目的地 x、y、模式、第幾個驅動呼叫 | 路徑另取決於整張 tile map 的內容，長度隨章而異，無法以固定長度的雜湊表示；每個驅動呼叫執行前的地圖狀態由快照與前面的驅動呼叫決定，兩邊相同，所以以驅動呼叫的序號指認。輸出緩衝區只被寫入；tile map 與圖塊屬性表的位址兩邊不同，不列入 |
| `fd2_pathfind_recursive_with_direction` | 入口的 EDX（DL、DH 是這一格的座標）與 ECX（CL 是剩餘步數）、第幾個驅動呼叫、在這個驅動呼叫中的第幾次呼叫 | 路徑取決於四個鄰格的內容與步驟堆疊，以呼叫序號指認；EBX（格位址）、EDI（框架位址）兩邊不同，不列入。EDX、ECX 的其餘位元由驅動（暫存器初值 0）與 `fd2_pathfind_neighbor_step_with_tiebreak` 留在 CH 的地形類別決定，兩邊相同 |
| `fd2_pathfind_neighbor_step_with_tiebreak` | 入口的 EDX（鄰格座標）與 ECX（CL 是來源格的剩餘步數）、第幾個驅動呼叫、第幾次呼叫 | 路徑取決於 EBX 所指那一格（`[EBX-3]`～`[EBX]`）、查表結果、模式與步驟堆疊，無法以暫存器雜湊表示，以呼叫序號指認 |
| `fd2_pathfind_record_destination_xy` | 入口的 EDX、第幾個驅動呼叫、第幾次呼叫 | 路徑只取決於 `[EBX-1]` 的旗標，以呼叫序號指認 |
| `fd2_pathfind_count_unique_directions` | 第幾個驅動呼叫、第幾次呼叫 | 沒有輸入暫存器；路徑取決於深度與步驟堆疊的方向碼，以呼叫序號指認 |
| `fd2_pathfind_check_destination_save_path` | 入口的 EDX、第幾個驅動呼叫、第幾次呼叫 | 路徑取決於 DL、DH 與目的地、深度、最佳長度，除了 DL、DH 都是全域，以呼叫序號指認 |

```timing
snapshots idle 2,9,16,23,30
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 1
call fd2_pathfind_to_destination &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 5 buf0 *data_fd2_battle_cursor_world_x+2 *data_fd2_battle_cursor_world_y+1 0 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 1
call fd2_pathfind_to_destination &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 6 buf0 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y+3 1 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 0
call fd2_pathfind_to_destination &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 0x1C buf0 0 0 2 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 1
call fd2_pathfind_to_destination &data_fd2_battle_movement_cost_table+0x17C *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 7 buf0 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 0 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_pathfind_to_destination &data_fd2_battle_movement_cost_table+0x64 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 12 buf0 *data_fd2_battle_cursor_world_x+4 *data_fd2_battle_cursor_world_y+4 1 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_pathfind_to_destination &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 5 buf0 *data_fd2_battle_cursor_world_x+1 *data_fd2_battle_cursor_world_y 0 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
call fd2_mark_opposing_unit_tiles 0
call fd2_pathfind_to_destination &data_fd2_battle_movement_cost_table+0x14 *data_fd2_battle_cursor_world_x *data_fd2_battle_cursor_world_y 0x1C buf0 *data_fd2_battle_cursor_world_x+3 *data_fd2_battle_cursor_world_y+3 1 *data_fd2_battle_tile_map_ptr *data_fd2_tile_attribute_table_ptr
track fd2_pathfind_to_destination arg0:h20 arg1:v arg2:v arg3:v arg4:x arg5:v arg6:v arg7:v arg8:x arg9:x drv
track fd2_pathfind_recursive_with_direction reg:EDX:v reg:ECX:v drv seq
track fd2_pathfind_neighbor_step_with_tiebreak reg:EDX:v reg:ECX:v drv seq
track fd2_pathfind_record_destination_xy reg:EDX:v drv seq
track fd2_pathfind_count_unique_directions drv seq
track fd2_pathfind_check_destination_save_path reg:EDX:v drv seq
```
