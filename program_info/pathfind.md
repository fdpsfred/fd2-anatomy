# 移動範圍與尋路 (pathfind)

`src/util/pathfnd.c` 在戰場地圖上回答兩個問題，用的是兩組手寫組語的遞迴函式：

- **範圍填充**：從一格出發，標出步數以內走得到的每一格。用於移動範圍，也用於攻擊、法術與道具的距離。
- **尋路**：找出走到指定格的路，輸出每一步的方向。

兩者用同一份移動花費表扣步數，也共用同一批全域變數與同一塊堆疊。

| 函式 | 位址 | 角色 |
|---|---|---|
| `fd2_init_movement_range_floodfill` | 0x4E040 | 範圍填充的入口，6 個參數，沒有回傳值 |
| `fd2_flood_fill_movement_range_recursive` | 0x4E0DC | 範圍填充的遞迴，依序試四個鄰格 |
| `fd2_flood_fill_neighbor_step` | 0x4E16E | 範圍填充判斷能不能走進一個鄰格 |
| `fd2_pathfind_to_destination` | 0x4E1A6 | 尋路的入口，10 個參數，回傳步數 |
| `fd2_pathfind_recursive_with_direction` | 0x4E27C | 尋路的遞迴，另外記錄方向 |
| `fd2_pathfind_neighbor_step_with_tiebreak` | 0x4E330 | 尋路判斷能不能走進一個鄰格 |
| `fd2_pathfind_record_destination_xy` | 0x4E3B3 | 尋找單位的模式中，記下找到的座標 |
| `fd2_pathfind_count_unique_directions` | 0x4E3CF | 計算目前這條路的方向段數 |
| `fd2_pathfind_check_destination_save_path` | 0x4E401 | 判斷是否到達目的地，並存下路徑 |

移動花費表的一列由 `src/table/table.c` 的 `fd2_get_movement_cost_table_for_job`（0x4E555）取得。

## 地圖格子上的標記

地圖格子的格式見 [fdfield.md](../resource_info/fdfield.md#地圖格子chapter_id--3)。搜尋使用格子中只在執行時有意義的位元：

| 位置 | 意義 |
|---|---|
| `tile_word` 的 bit 10～15 | 尋路時走到這一格的路徑有幾個方向段，只有尋路會寫 |
| `flags` 的 0x40（`BATTLE_TILE_FLAG_UNIT`） | 格上有被標出的單位 |
| `flags` 的 0x80（`BATTLE_TILE_FLAG_UNIT_ADJACENT`） | 上、下、左、右有被標出的單位 |
| `range_mark` | 走到這一格後剩下的步數，0xFF 表示不在範圍內 |

這裡的 `flags` 是地圖格子的欄位。圖磚屬性表也有一個 `flags`，它的 0x40 與 0x80 是別的意思，見
[fdshap.md](../resource_info/fdshap.md#flags0)。

搜尋本身不看單位的位置，只看這些標記，由呼叫者準備：

- `fd2_mark_opposing_unit_tiles`（0x145CD）替對方每個活著的單位設 0x40，並替它的四個鄰格設 0x80。參數是 0 時標出
  不屬於敵方隊伍的單位，否則標出敵方隊伍的單位。
- `fd2_mark_char_occupant_tiles_for_team`（0x146D1）在範圍填充之後執行，把己方其他單位所在的格子改回 0xFF。所以可以穿過
  己方單位，但不能停在那一格。
- `fd2_battle_reset_tile_transient_state`（0x4DBFC）清掉整張地圖的上述標記，用完一次搜尋的結果後由呼叫者執行。

## 步數從哪裡來

移動時的步數是單位的移動力，`runtime_char` +0x3B 的 `move_range`。它來自：

- 角色與敵方單位建立時的資料表，見 [character_base.md](../assets/tables/character_base.md) 與
  [enemy_data.md](../assets/tables/enemy_data.md)，兩張表的最大值都是 9。
- 轉職時加上轉職表的移動力加成（0x3175E），最多 2，見 [class_promotion.md](../assets/tables/class_promotion.md)。
- 風精之羽每次永久加 1，沒有上限（`fd2_apply_use_effect_dispatch`，0x20F0A；
  `fd2_apply_item_stat_modifier_with_anim`，0x210D8）。

計算攻擊、法術與道具的距離時，步數是該項資料的距離或範圍值。AI 找遠處的目標時固定用 28 步
（`AI_PATHFIND_EXTENDED_STEPS`）。

## 用哪一列移動花費

移動花費表每個職業一列。各列的數值、完整的呼叫者清單與各自用到的列見
[movement_cost.md](../assets/tables/movement_cost.md)。選哪一列由呼叫者決定，搜尋只收到那一列的位址：

- 移動時預設用單位的 `job_id`（+0x20）。
- 飛行單位改用龍騎士（0x13）。哪些單位會飛，見 [battle.md](battle.md#物理傷害公式)；達克塞不算。
- 達克塞（編號 0x1C）改用劍士（0x01）或鬥士（0x10），兩列的內容相同。
- 計算距離時固定用第 0 列（`JOB_NONE`，不是職業），這一列每種地形都花 1，所以不受地形影響。

各函式判斷達克塞的寫法不同：

| 函式 | 看哪個欄位 | 達克塞改用 | 位址 |
|---|---|---|---|
| `fd2_player_action_menu_loop` | `form_id`（+0x07） | 鬥士 | 0x188F9～0x18902 |
| `fd2_wait_for_action_target_input` | `form_id`（+0x07） | 劍士 | 0x116BA～0x116C4 |
| `fd2_ai_walk_to_target_tile` | `char_id`（+0x08） | 劍士 | 0x14BCC～0x14BD5 |
| `fd2_ai_seek_optimal_position` | `char_id`（+0x08） | 劍士 | 0x1416C～0x14175 |
| `fd2_ai_score_physical_attack` | 不判斷 | 不改，用他自己的 0x1C 列 | 0x142DD～0x142E8 |

達克塞不能轉職，`form_id` 與 `char_id` 都是 0x1C，飛行判定又把他排除，所以看哪個欄位、先判斷哪一項都不影響結果。
只有最後一個函式沒有替他換列，結果才不同：0x1C 列在地形類別 0～5 之中只能走進類別 4。

## 範圍填充

`fd2_init_movement_range_floodfill(move_cost_row, x, y, max_steps, tile_map, tile_attributes)`

起點的 `range_mark` 設成 `max_steps`，再從起點往外遞迴。每一格依右、左、下、上的順序試四個鄰格，超出地圖的不試。
座標、步數與地圖的寬高都只用低 8 位元；起點是否在地圖內沒有檢查。

走進一個鄰格的判斷（`fd2_flood_fill_neighbor_step`）：

1. 以 `tile_word` 低 10 位元的圖磚編號查圖磚屬性表，取得 `terrain_class`。
2. 以 `terrain_class` 查移動花費，花費大於剩餘步數就不能走進。
3. 扣掉花費後的步數必須大於這一格現有的 `range_mark`，否則不走進。這裡是有號比較，所以 0xFF 是 -1，比 0 步還小。
4. 有 0x40 的格子不能走進。
5. 有 0x80 的格子可以走進，但剩餘步數變成 0，移動到此為止。
6. 把剩餘步數寫進 `range_mark`，再從這一格繼續。

呼叫者有五個：

| 函式 | 用途 | 是否先標出對方單位 |
|---|---|---|
| `fd2_player_action_menu_loop`（0x18890） | 玩家單位的移動範圍 | 是 |
| `fd2_ai_walk_to_target_tile`（0x14B78） | 選出移動範圍內離目標最近的格子 | 是 |
| `fd2_ai_score_physical_attack`（0x14237） | 列出能移動過去攻擊的格子 | 是 |
| `fd2_compute_aoe_targets`（0x14818） | 找出距離內的單位 | 否 |
| `fd2_ai_score_offensive_spell`（0x1598A） | 列出法術能瞄準的格子 | 否 |

後兩個用第 0 列，又沒有標出單位，所以範圍就是橫向加縱向距離不超過步數的菱形。`fd2_compute_aoe_targets` 只在範圍值小於
0x10 時用範圍填充，0x10 以上改成十字形（0x14834）。

## 尋路

`fd2_pathfind_to_destination(move_cost_row, x, y, max_steps, path_out, dest_x, dest_y, mode, tile_map, tile_attributes)`

回傳值是路徑的步數；0 表示起點就是目的地，0xFF（`PATHFIND_UNREACHABLE`）表示走不到。`path_out` 收到每一步的方向，
值與單位的面向相同：下 0、左 1、上 2、右 3。

起點、四個方向的順序與移動花費的查法都和範圍填充相同，差別在 `mode`：

| `mode` | 名稱 | 規則 | 使用者 |
|---|---|---|---|
| 0 | `PATHFIND_MODE_PATH` | 走進鄰格的條件與範圍填充相同 | `fd2_player_action_menu_loop`、`fd2_ai_walk_to_target_tile` 的第一次與最後一次搜尋 |
| 1 | `PATHFIND_MODE_PATH_TIEBREAK` | 剩餘步數與 `range_mark` 相同時，方向段數比格上記錄的多也可以走進 | `fd2_ai_walk_to_target_tile` 的 28 步搜尋 |
| 2 | `PATHFIND_MODE_LOCATE` | 不理會 0x40 與 0x80，也不輸出路徑；走進有 0x40 的格子就記下座標 | `fd2_ai_seek_optimal_position` |

**方向段數**是把路徑中連續的相同方向算成一段的段數，例如右、右、下是 2 段。通過步數比較的格子都會寫入段數；
模式 0、1 遇到有 0x40 的格子時仍然不能走進，但段數已經寫入。模式 1 在步數相同時偏好轉彎較多的路。

**存下路徑**（`fd2_pathfind_check_destination_save_path`）：走進目的地時，只要格數不多於目前存下的路徑就取代它，
格數相同時留下後找到的。這裡比的是格數，能不能再次走進目的地看的卻是剩餘步數，所以地形花費不一致時，
結果取決於搜尋順序，不一定是格數最少的路，也不一定是花費最少的路。

**模式 2** 找到單位後仍繼續搜尋，後找到的座標蓋掉先找到的，所以留下的是搜尋順序上的最後一個，不一定最近。
找到時回傳值固定是 1，不是步數。這個模式沒有目的地，呼叫者傳 (0, 0)，但起點仍會與它比較：單位站在 (0, 0) 時，
即使什麼都沒找到也回傳 0，呼叫者會當成找到，讀取沒有寫入過的座標（0x4E268、0x141B8～0x141E7），單位因此可能走出地圖，
見 [known_bugs.md](known_bugs.md)。

### AI 怎麼走向遠處的目標

`fd2_ai_walk_to_target_tile` 依序做：

1. 以移動力搜尋到目標的路（模式 0）。
2. 走不到時清掉單位標記，改用 28 步、模式 1 再找一次。這次沒有重新標出對方單位（0x14C53～0x14C7D），所以會穿過他們。
   找到時，把這條路上最後一個在移動範圍內的格子當成新目標。
3. 在移動範圍內、沒有己方單位的格子中，選出離目標最近的一格。
4. 以移動力搜尋到那一格的路（模式 0），照著走過去。

第 2 步的長路只用來決定方向，實際走的路仍受移動力與對方單位限制。玩家使用「行軍」（命令全體移動）時也用這個函式（0x17113）。
AI 什麼時候呼叫它見 [battle.md](battle.md)；玩家移動之後能不能施法見 [spell.md](spell.md)。

## 堆疊與深度上限

兩種遞迴都把每一層的資料放在 `data_fd2_battle_pathfind_step_stack`（0x60079，256 bytes），以 EDI 當堆疊指標：

- 範圍填充每層 7 bytes（`floodfill_step_frame`）：x、y、剩餘步數、這一格 `range_mark` 的位址。
- 尋路每層 8 bytes（`pathfind_step_frame`）：x、y、剩餘步數、目前嘗試的方向、`range_mark` 的位址。計算方向段數與
  存下路徑時，就是從第一層起依序讀這些方向。

讀取的都是同一次搜尋中寫入的內容，搜尋結束後也沒有程式再讀，所以它只是暫存區。

程式不檢查深度。移動花費表的每一格都至少是 1，所以層數最多是步數加 1，而 256 bytes 夠尋路用 32 層、範圍填充用 36 層：

| 步數 | 上限 | 使用者 |
|---|---|---|
| `move_range`，不計風精之羽 | 9 | 移動 |
| 固定值 | 28 | AI 找遠處的目標，只用尋路 |
| 法術距離 | 20 | `fd2_ai_score_offensive_spell`，只用範圍填充 |
| 距離或範圍值 | 15 | `fd2_compute_aoe_targets`，只用範圍填充 |

因此通常最深是尋路的 29 層，232 bytes，不會越界。例外是用很多風精之羽把移動力加到 32 以上的單位：尋路到第 33 層時，
這一層的 y 會寫進堆疊後面的 `data_fd2_battle_pathfind_mode`（0x6017A），改掉搜尋模式
（0x4E27E、0x4E288）。`fd2_ai_walk_to_target_tile` 的路徑緩衝區則固定是 32 bytes（0x14BE9），每走一步用 1 byte，
移動力 33 以上時可能寫超過。配置 32 bytes 時沒有多出來的空間（0x3D27A～0x3D281），所以超過時通常會蓋掉下一個記憶體區塊的大小。
正常遊玩能拿到的風精之羽不夠多，移動力到不了 32，見 [known_bugs.md](known_bugs.md)。

## 狀態全域

都在 `.object3`，載入時是 0。除了堆疊，用到的欄位都由入口函式在搜尋前寫入。

| 位址 | 全域 | 意義 |
|---|---|---|
| 0x60060 | `data_fd2_battle_pathfind_tile_attribute_table_ptr` | 圖磚屬性表 |
| 0x60064 | `data_fd2_battle_pathfind_battle_tile_map_ptr` | 地圖 |
| 0x60068 | `data_fd2_battle_pathfind_map_width` | 地圖寬度，格數 |
| 0x60069 | `data_fd2_battle_pathfind_map_height` | 地圖高度，格數 |
| 0x6006A | `data_fd2_battle_pathfind_move_cost_table_ptr` | 移動花費的那一列；只寫入，沒有程式讀取，搜尋改從 ESI 取得同一個位址 |
| 0x6006E | `data_fd2_battle_pathfind_floodfill_seed_x` | 起點 x，尋路也用 |
| 0x6006F | `data_fd2_battle_pathfind_floodfill_seed_y` | 起點 y，尋路也用 |
| 0x60070 | `data_fd2_battle_pathfind_floodfill_max_steps` | 步數，尋路也用 |
| 0x60071 | `data_fd2_battle_pathfind_dst_x` | 目的地 x，只有尋路使用 |
| 0x60072 | `data_fd2_battle_pathfind_dst_y` | 目的地 y，只有尋路使用 |
| 0x60073 | `data_fd2_battle_pathfind_path_output_buffer_ptr` | 輸出路徑或座標的緩衝區，只有尋路使用 |
| 0x60077 | `data_fd2_battle_pathfind_current_depth` | 目前的層數，也就是走了幾步，只有尋路使用 |
| 0x60078 | `data_fd2_battle_pathfind_best_path_length` | 存下的路徑步數，也是回傳值，初值 0xFF，只有尋路使用 |
| 0x60079 | `data_fd2_battle_pathfind_step_stack` | 遞迴用的堆疊 |
| 0x6017A | `data_fd2_battle_pathfind_mode` | 搜尋模式，只有尋路使用 |
