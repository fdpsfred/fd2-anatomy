# tests/func_io/movement_range_floodfill.md

判斷者：agent
commit：84f2a41f0

## L3-3 1:abf8ee65868c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址與所在檔案；把到達時剩下的步數寫進 `range_mark` | ghidra 0x4E040-0x4E0DB fd2_init_movement_range_floodfill；ghidra 0x4E1A0 fd2_flood_fill_neighbor_step；src src/util/pathfnd.c:179-211 fd2_init_movement_range_floodfill | 修改 | 補上位址 |
| 由兩個函式展開 | ghidra 0x4E0D4 fd2_init_movement_range_floodfill；ghidra 0x4E0DC-0x4E16D fd2_flood_fill_movement_range_recursive；ghidra 0x4E16E-0x4E1A5 fd2_flood_fill_neighbor_step | 保留 | |
| 輸入取自 CH02 顯示移動範圍的計時快照 | repo tests/func_io/movement_range_floodfill.md；repo tools/func_io/func_io.py:313-370；repo tools/timing/snapshots.md:9-10 | 保留 | |

## L5-7 3:bb8cdad6e3dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| tile map 27 × 21 格、0x8E0 bytes；10 格帶單位旗標、23 格帶鄰格旗標 | run 自寫腳本讀原版的 CH02 range 快照：寬 27、高 21，兩種旗標 10 格與 23 格；src src/include/battle.h:170-173 | 保留 | |
| 旗標由 `fd2_mark_opposing_unit_tiles(1)` 標在敵方單位所在格與鄰格 | ghidra 0x18926-0x18928 fd2_player_action_menu_loop；ghidra 0x145FB-0x1461B fd2_mark_opposing_unit_tiles；ghidra 0x14639-0x146A1 fd2_mark_unit_and_adjacent_tiles；src src/include/common.h:80 | 修改 | 原寫「標出的單位」；補上是敵方：引數不是 0 時標的是隊伍編號 0 的單位 |
| 遊戲那次填充是職業 1 的消耗列、(20, 14)、4 步，標了 34 格，之後 3 格被清掉，留下 31 格 | ghidra 0x18930-0x1894D, 0x18955-0x18958 fd2_player_action_menu_loop；ghidra 0x14721-0x14740 fd2_mark_char_occupant_tiles_for_team；run 自寫腳本照 asm 從清空的標記重做這次填充：34 格，與快照只差 (22, 13)、(16, 14)、(23, 14)，快照的角色陣列中這三格各站著一個不是敵方的單位 | 修改 | 原寫「那次填充留下 31 格標記」；填充標的是 34 格，31 格是後一個函式清掉其他單位所在格之後的結果 |
| 案例從原有的標記上繼續填充 | repo tests/func_io/movement_range_floodfill.md；ghidra 0x4E18D-0x4E191 fd2_flood_fill_neighbor_step | 修改 | 新增：說明案例沒有先清除標記 |
| 屬性表 0x400 bytes 是 256 個圖塊；圖塊編號最大 185 | ghidra 0x4E170-0x4E182 fd2_flood_fill_neighbor_step；run 自寫腳本讀同一張快照：圖塊編號最大 185 | 保留 | |
| 消耗表 29 列 × 20 = 0x244 bytes | ghidra 0x61646 data_fd2_battle_movement_cost_table；src src/table/btltab3.c:384-414 data_fd2_battle_movement_cost_table | 保留 | |

## L9-22 13:380d48e85648

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀到案例沒有提供的 byte，案例就失敗 | repo tools/func_io/func_io.py:695-704 | 保留 | |
| 十個案例的消耗列、起點、步數 | run 自寫腳本以 func_io.py 的 parse_spec 解析規格區塊：10 個案例的參數與表格相同（+0x14 是職業 1、+0x64 是職業 5、+0x17C 是職業 0x13） | 修改 | 案例多了 `blocked_by_adjacent_unit` |
| `game_fill_again`：四個鄰格都等於原標記，不走進去 | ghidra 0x4E18F-0x4E191 fd2_flood_fill_neighbor_step；run 自寫腳本模擬：四個鄰格都是同分，只展開起點 | 修改 | 原寫「都不優於原標記」；改寫成實際情形（同分） |
| `walk_far`：蓋過原有標記往外擴，碰到右、下邊界 | ghidra 0x4E0EA-0x4E0F0, 0x4E12C-0x4E132 fd2_flood_fill_movement_range_recursive；run 自寫腳本模擬：蓋過舊標記，x 到 26、y 到 20 | 修改 | 補上碰到的邊界 |
| `fly_far`：職業 0x13 是飛行單位用的列；241 格，到不了被標出的單位與鄰格 | ghidra 0x188EE-0x188F2 fd2_player_action_menu_loop；run 自寫腳本模擬：進入 241 格，走進帶鄰格旗標的格 0 次、碰到帶單位旗標的格 0 次 | 修改 | 原寫「走到被標出單位的鄰格與所在格」，不成立：最近的單位距離 14 格，12 步到不了；所在格依 0x4E196-0x4E198 本來就不能進入 |
| `walk_near_enemies`：起點附近最近的被標出單位距離 3 格；走進鄰格，剩下步數歸 0 | ghidra 0x4E19A-0x4E1A0 fd2_flood_fill_neighbor_step；run 自寫腳本模擬：走進 7 個帶鄰格旗標的格 | 修改 | 原寫「旁邊」；起點與單位不相鄰。補上走到的路徑 |
| `job5_left_cluster`：最近的被標出單位距離 3 格；走進鄰格；沒有碰到邊界 | ghidra 0x4E10B-0x4E10D fd2_flood_fill_movement_range_recursive；run 自寫腳本模擬：進入的格 x 為 1 到 9、y 為 9 到 12，四個方向的邊界判斷都沒有成立 | 修改 | 原寫「旁邊，碰到左邊界」，不成立：最左只到 x = 1 |
| `job0_top_left_corner`：不走左與上；只有它碰到左邊界 | ghidra 0x4E10B-0x4E10D, 0x4E14C-0x4E14E fd2_flood_fill_movement_range_recursive；run 自寫腳本模擬原有的九個案例並計數邊界判斷：左邊界只在這個案例成立，新增的案例改變的格 x 最小是 2 | 修改 | 補上左邊界只有它涵蓋 |
| `walk_bottom_right_corner`：右邊界與下邊界 | ghidra 0x4E0EA-0x4E0F0, 0x4E12C-0x4E132 fd2_flood_fill_movement_range_recursive；run 自寫腳本模擬：右邊界 10 次、下邊界 4 次 | 保留 | |
| `no_steps`：只把起點格的標記從 4 改成 0 | ghidra 0x4E0D2 fd2_init_movement_range_floodfill；ghidra 0x4E188-0x4E18B fd2_flood_fill_neighbor_step；run 自寫腳本模擬：四個鄰格都因步數不夠而不進入，只有起點格改變 | 修改 | 補上原值與新值 |
| `fly_centre`：地圖中央的大範圍，碰到上、下邊界，也走進鄰格 | ghidra 0x4E12C-0x4E132, 0x4E14C-0x4E14E fd2_flood_fill_movement_range_recursive；run 自寫腳本模擬：進入 214 格，上、下邊界各 1 次，走進 6 個帶鄰格旗標的格 | 修改 | 補上碰到的邊界與鄰格 |
| `blocked_by_adjacent_unit`：(3, 9) 有單位，拒絕進入 | ghidra 0x4E193-0x4E198 fd2_flood_fill_neighbor_step；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：0x4E198 跳到 0x4E1A4 1 次，(3, 9) 的 `flags` 是 0x40 | 修改 | 新增案例：原本沒有案例走到這條路徑 |

## L24-24 1:c9864ad12888

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有起點在單位旁邊時才會走到「鄰格有被標出的單位而拒絕進入」，只有 `blocked_by_adjacent_unit` 是這樣；每個條件跳躍的兩個方向都有案例走到 | ghidra 0x4E188-0x4E18B, 0x4E193-0x4E1A0 fd2_flood_fill_neighbor_step；src src/table/btltab3.c:384-414 data_fd2_battle_movement_cost_table；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行十個案例，記錄 0x4E040-0x4E1A5 每個條件跳躍的去向：沒有一個只走一個方向，拒絕進入只在這個案例發生 | 修改 | 原寫沒有案例走到這條路徑；新增的案例走到了 |

## L26-28 2:d5fec1c01930

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式的 C 版以參數與回傳值傳遞，原版以暫存器與進位旗標傳遞 | src src/util/pathfnd.c:280-325 fd2_flood_fill_movement_range_recursive；src src/util/pathfnd.c:393-423 fd2_flood_fill_neighbor_step；ghidra 0x4E0F5-0x4E0FC fd2_flood_fill_movement_range_recursive；ghidra 0x4E1A2-0x4E1A5 fd2_flood_fill_neighbor_step | 保留 | |
| 由每個案例涵蓋 | ghidra 0x4E0D4 fd2_init_movement_range_floodfill；run 自寫腳本模擬：每個案例至少展開起點一次、判斷鄰格至少 4 次 | 保留 | |
| 結果是標記與步驟堆疊的框架，工具逐 byte 比對寫過的遊戲資料 | ghidra 0x4E0DC-0x4E0E5 fd2_flood_fill_movement_range_recursive；ghidra 0x60079 data_fd2_battle_pathfind_step_stack；repo tools/func_io/func_io.py:624-655,707-718 | 保留 | |
| `fd2_init_movement_range_floodfill` 寫入八個路徑搜尋全域 | ghidra 0x4E047-0x4E081 fd2_init_movement_range_floodfill | 修改 | 原寫「八個路徑搜尋全域」，沒說是哪八個；路徑搜尋的全域不只八個，寫明是這個函式寫入的 |
| 框架中的格位址指向緩衝區 0，兩邊相同 | ghidra 0x4E0E2 fd2_flood_fill_movement_range_recursive；repo tools/func_io/func_io.py:258-259 | 保留 | |
| PUSHAD／POPAD 包住本體、沒有回傳值，所以 `returns void` | ghidra 0x4E043, 0x4E0D9-0x4E0DB fd2_init_movement_range_floodfill；src src/util/pathfnd.c:179-211 fd2_init_movement_range_floodfill；repo tools/func_io/spec.md:16 | 修改 | 原寫 EAX 的值「不同」；C 版的 EAX 沒有定義，只能說「可能不同」 |

## L30-83 54:9fd3fc741f10

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章顯示移動範圍的快照、不比回傳值、10 個案例各三個緩衝區與一次呼叫 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：緩衝區長度、來源與每次呼叫的參數都與正文相同；ghidra 0x4E044-0x4E081 fd2_init_movement_range_floodfill；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：每個案例都執行完，沒有讀到沒提供的 byte | 修改 | 多了案例 `blocked_by_adjacent_unit` |
