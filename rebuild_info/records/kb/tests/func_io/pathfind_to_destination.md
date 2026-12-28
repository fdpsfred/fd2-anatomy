# tests/func_io/pathfind_to_destination.md

判斷者：agent
commit：c72fc2a82

## L3-3 1:772fa1f8241c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址與所在檔案；在步數上限內搜尋路徑，把方向碼寫進輸出緩衝區、回傳步數，走不到時回傳 `PATHFIND_UNREACHABLE` | ghidra 0x4E1A6-0x4E27B fd2_pathfind_to_destination；ghidra 0x4E355-0x4E371 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E401-0x4E444 fd2_pathfind_check_destination_save_path；src src/util/pathfnd.c:662-712 fd2_pathfind_to_destination；src src/include/util.h:21 | 修改 | 原寫「找一條最短路徑」；一格只有在剩餘步數更多時（模式 1 同分且權重較大時也可以）才會再走進去，不保證找到步數最少的路徑。補上位址與走不到時的回傳值 |
| `PATHFIND_MODE_LOCATE` 記下帶 `BATTLE_TILE_FLAG_UNIT` 的格的座標，後找到的蓋過先找到的，回傳 1 | ghidra 0x4E3B3-0x4E3CE fd2_pathfind_record_destination_xy；ghidra 0x4E385-0x4E396 fd2_pathfind_neighbor_step_with_tiebreak；run 自寫腳本照 asm 模擬兩個模式 2 的案例：各找到 59 次與 25 次，留下最後一次的座標 | 修改 | 原寫「改為記下走到的有角色格的座標」，沒有說明有好幾格時留下哪一格 |
| 模式 2 找的是被標出的對方單位 | ghidra 0x4E3B3-0x4E3B8 fd2_pathfind_record_destination_xy；ghidra 0x14185-0x14189, 0x141B0 fd2_ai_seek_optimal_position；ghidra 0x145FB-0x1461B fd2_mark_opposing_unit_tiles | 修改 | 原寫「改找有角色的格」；只有帶 `BATTLE_TILE_FLAG_UNIT` 的格才算，這個旗標只標在對方單位所在的格，站著同一方單位的格不會被找到 |
| 由五個函式展開 | ghidra 0x4E268-0x4E26D fd2_pathfind_to_destination；ghidra 0x4E27C-0x4E32F fd2_pathfind_recursive_with_direction；ghidra 0x4E364, 0x4E375, 0x4E390, 0x4E3AA fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |
| 輸入取自 CH02 顯示移動範圍的計時快照 | repo tests/func_io/pathfind_to_destination.md；repo tools/func_io/func_io.py:313-370；repo tools/timing/snapshots.md:9-10 | 保留 | |

## L5-8 4:3a5bb8ba899d

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| tile map 27 × 21 格、0x8E0 bytes；10 格帶單位旗標、23 格帶鄰格旗標；職業 1 的消耗列從 (20, 14) 起 4 步的填充標了 34 格，之後其他單位所在的 3 格被改回，留下 31 格 | ghidra 0x18930-0x1894D, 0x18955-0x18958 fd2_player_action_menu_loop；ghidra 0x14721-0x14740 fd2_mark_char_occupant_tiles_for_team；src src/include/battle.h:168-173；run 自寫腳本讀原版的 CH02 range 快照：寬 27、高 21，兩種旗標 10 格與 23 格，不是 0xFF 的標記 31 格，照 asm 從清空的標記重做這次填充是 34 格，只差 (22, 13)、(23, 14)、(16, 14) | 修改 | 原寫那次填充留下 31 格標記；填充標的是 34 格，31 格是後一個函式改回 3 格之後的結果 |
| 旗標由 `fd2_mark_opposing_unit_tiles(1)` 標在敵方單位所在格與鄰格 | ghidra 0x18926-0x18928, 0x189C3-0x189C5 fd2_player_action_menu_loop；ghidra 0x145FB-0x1461B fd2_mark_opposing_unit_tiles；ghidra 0x14639-0x146A1 fd2_mark_unit_and_adjacent_tiles | 修改 | 補上「敵方」：引數不是 0 時標的是隊伍編號 0 的單位 |
| 選單的移動在搜尋前先清掉標記，案例從原有的標記上繼續，原有標記較高的鄰格不會走進去 | ghidra 0x1898D-0x18993, 0x189F8 fd2_player_action_menu_loop；ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；ghidra 0x4E353-0x4E357 fd2_pathfind_neighbor_step_with_tiebreak | 修改 | 原只寫「搜尋從這些標記上繼續」；補上這與遊戲的呼叫不同以及造成的效果 |
| 屬性表 0x400 bytes 是 256 個圖塊；地圖用到的圖塊編號最大是 185 | ghidra 0x4E332-0x4E344 fd2_pathfind_neighbor_step_with_tiebreak；run 自寫腳本讀同一張快照：圖塊編號最大 185 | 保留 | |
| 消耗表 29 列 × 20 = 0x244 bytes | ghidra 0x61646 data_fd2_battle_movement_cost_table；src src/table/btltab3.c:384-414 data_fd2_battle_movement_cost_table | 保留 | |
| 輸出緩衝區只被寫入 | ghidra 0x4E3BB-0x4E3C3 fd2_pathfind_record_destination_xy；ghidra 0x4E431-0x4E440 fd2_pathfind_check_destination_save_path | 保留 | |

## L10-24 14:d087b1eb68ed

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀到案例沒有提供的 byte，案例就失敗 | repo tools/func_io/func_io.py:695-704 | 保留 | |
| 十一個案例的消耗列、起點、步數、目的地、模式；步數是傳入的上限 | run 自寫腳本以 func_io.py 的 parse_spec 解析規格區塊：11 個案例的參數與表格相同；ghidra 0x4E1C3-0x4E1C6 fd2_pathfind_to_destination | 修改 | 補上「步數是傳入的上限」，與走到所需的步數區分；案例多了 `blocked_by_adjacent_unit` |
| `menu_path`：選單用模式 0；3 步走到 | ghidra 0x189D9, 0x189F8 fd2_player_action_menu_loop；run 自寫腳本模擬：回傳 3 | 修改 | 原寫「5 步，目的地在範圍內」；5 是上限，走到是 3 步 |
| `tiebreak_path`：同分時比權重，比贏與比輸都有；目的地走不到 | ghidra 0x4E35B-0x4E371 fd2_pathfind_neighbor_step_with_tiebreak；run 自寫腳本模擬：同分比贏 137 次、比輸 148 次，回傳 0xFF，目的地的地形類別是 1，職業 1 的消耗是 20 | 修改 | 原沒有寫這個案例走不到目的地 |
| `locate_unit`：AI 以 28 步、目的地 (0, 0)、模式 2 找對方單位所在的格，走動不受格旗標限制；最後是 (11, 19) | ghidra 0x14185-0x141B0 fd2_ai_seek_optimal_position；ghidra 0x4E385-0x4E396 fd2_pathfind_neighbor_step_with_tiebreak；run 自寫腳本模擬：最後寫入 (11, 19) | 修改 | 補上留下的座標；原寫「有角色的格」，搜尋之前只標出對方單位，同一方單位的格不算 |
| `locate_near_enemies`：職業 5，起點在下方那群單位附近；最後是 (10, 18) | run 自寫腳本：下方那群是 (9, 17)、(8, 18)、(10, 18)、(7, 19)、(9, 19)、(11, 19)，模擬最後寫入 (10, 18) | 修改 | 原寫「旁邊」；最近的單位在 3 格外，不相鄰。補上留下的座標 |
| `start_is_destination`：長度 0 | ghidra 0x4E268 fd2_pathfind_to_destination；ghidra 0x4E41F-0x4E427 fd2_pathfind_check_destination_save_path；run 自寫腳本模擬：回傳 0 | 保留 | |
| `unreachable`：四個鄰格原有的標記都比較高，搜尋停在起點 | ghidra 0x4E353-0x4E357 fd2_pathfind_neighbor_step_with_tiebreak；run 自寫腳本：四個鄰格的標記都是 3，走到時只剩 2，模擬只展開起點一格，回傳 0xFF | 修改 | 原寫「目的地超出步數」；(0, 0) 確實超出，但這個案例實際上一步都沒有走出去 |
| `top_left_corner`：職業 0，不走左與上；5 步，同長度的後一條取代前一條 | ghidra 0x4E2BA-0x4E2BC, 0x4E307-0x4E309 fd2_pathfind_recursive_with_direction；ghidra 0x4E417-0x4E41F fd2_pathfind_check_destination_save_path；run 自寫腳本模擬：先後找到兩條 5 步的路徑 | 修改 | 補上步數與取代的情形 |
| `bottom_right_corner`：右邊界與下邊界；5 步的路徑由 3 步的取代 | ghidra 0x4E293-0x4E299, 0x4E2E1-0x4E2E7 fd2_pathfind_recursive_with_direction；run 自寫腳本模擬：先找到 5 步，再找到 3 步 | 修改 | 補上較短路徑取代較長的情形 |
| `fly_far_tiebreak`：職業 0x13 是飛行單位用的列；大範圍，11 步走到 | ghidra 0x14BC3-0x14BC7 fd2_ai_walk_to_target_tile；ghidra 0x188EE-0x188F2 fd2_player_action_menu_loop；run 自寫腳本模擬：展開 241 格，回傳 11，沒有碰到任何帶單位旗標或鄰格旗標的格 | 修改 | 原寫「繞過被標出的單位」，不成立：12 步到不了那些單位與它們的鄰格 |
| `ai_extended_tiebreak`：AI 以 28 步、模式 1 搜尋，當時沒有單位旗標；10 步走到；走進被標出單位的鄰格時步數歸 0 | ghidra 0x14C4D-0x14C7D fd2_ai_walk_to_target_tile；ghidra 0x4DC18-0x4DC1E fd2_battle_reset_tile_transient_state；ghidra 0x4E3A2-0x4E3A8 fd2_pathfind_neighbor_step_with_tiebreak；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：回傳 10，走進鄰格的模式 0、1 案例是它與 `blocked_by_adjacent_unit` | 修改 | 原寫「深度最大」；`locate_unit` 的深度也是 29。補上與遊戲的差別與它走進的鄰格 |
| `blocked_by_adjacent_unit`：(3, 9) 有單位，拒絕進入；2 步走到之後，較長的路徑不取代 | ghidra 0x4E39A-0x4E39C fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E417-0x4E41D fd2_pathfind_check_destination_save_path；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：回傳 2，兩個跳躍各跳 1 次，(3, 9) 的 `flags` 是 0x40 | 修改 | 新增案例：原本沒有案例走到這兩條路徑 |

## L26-26 1:fcef1884d437

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個函式的每個條件跳躍，兩個方向都有案例走到 | ghidra 0x4E1A6-0x4E444；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行十一個案例，記錄 0x4E1A6-0x4E444 每個條件跳躍的去向：沒有一個只走一個方向，也沒有沒執行到的指令 | 修改 | 原寫兩條路徑沒有案例走到；新增的案例走到了 |

## L28-30 2:b0bc652866a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他五個函式的 C 版以參數與回傳值傳遞，原版以暫存器與進位旗標傳遞 | src src/util/pathfnd.c:791-793 fd2_pathfind_recursive_with_direction；src src/util/pathfnd.c:931-933 fd2_pathfind_neighbor_step_with_tiebreak；src src/util/pathfnd.c:1036 fd2_pathfind_record_destination_xy；src src/util/pathfnd.c:1098 fd2_pathfind_count_unique_directions；src src/util/pathfnd.c:1184 fd2_pathfind_check_destination_save_path；ghidra 0x4E29E-0x4E2A3 fd2_pathfind_recursive_with_direction；ghidra 0x4E395-0x4E396, 0x4E3B1-0x4E3B2 fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |
| 各函式由哪些案例執行 | ghidra 0x4E268-0x4E26D fd2_pathfind_to_destination；ghidra 0x4E364, 0x4E375, 0x4E390 fd2_pathfind_neighbor_step_with_tiebreak；run 自寫腳本模擬十個案例並計數每個函式的呼叫 | 修改 | 原寫「由每個案例涵蓋」；兩個函式只有部分案例會執行 |
| 結果落在標記、權重、輸出緩衝區、步驟堆疊的框架與全域，工具逐 byte 比對 | ghidra 0x4E27E-0x4E285 fd2_pathfind_recursive_with_direction；ghidra 0x4E37A-0x4E382, 0x4E3A8 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x60079 data_fd2_battle_pathfind_step_stack；repo tools/func_io/func_io.py:624-655,707-718 | 保留 | |
| 框架中的格位址指向緩衝區 0，兩邊相同 | ghidra 0x4E285 fd2_pathfind_recursive_with_direction；repo tools/func_io/func_io.py:258-259 | 保留 | |
| 回傳值零擴展成 32 位元，整個 EAX 都比 | ghidra 0x4E273-0x4E275 fd2_pathfind_to_destination；repo tools/func_io/func_io.py:624-641；repo tools/func_io/spec.md:16 | 保留 | |

## L32-101 70:e2fd5fe6ddf1

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章顯示移動範圍的快照、回傳值全比、11 個案例各四個緩衝區與一次呼叫 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：緩衝區長度、來源與每次呼叫的參數都與正文相同；ghidra 0x4E1AA-0x4E207 fd2_pathfind_to_destination；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：每個案例都執行完，沒有讀到沒提供的 byte | 修改 | 多了案例 `blocked_by_adjacent_unit` |
