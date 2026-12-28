# fd2_ai_score_physical_attack

判斷者：agent

## 輸入

- 第 1 個參數（行動單位的角色索引，0x14258）：0～20。函式以它取 AP、DP、座標、移動力與職業（0x1426E、0x14276、0x142C2-0x142C9、0x142E8），傳給 fd2_find_equipped_item_by_kind（0x1428B）、fd2_get_inventory_slot_item_id（0x142A1）、fd2_check_char_is_flying（0x142D5、0x143CD）與 fd2_mark_char_occupant_tiles_for_team（0x14354）。兩張起始快照的前 21 個單位涵蓋：
  - 沒有裝備武器（0x14293 的 `CMP EAX,-1`、`JZ`，直接回傳 0）：CH02 的 5～10（唯一裝備中的格是 0x80，不是武器）、CH26 的 1 與 15（沒有裝備中的格）。這條路徑不呼叫 fd2_get_inventory_slot_item_id。
  - 武器射程（道具表 +0xB、+0xC，0x142B2-0x142BA，傳給 fd2_compute_aoe_targets）：CH02 的武器都是 1～1 或 1～2（2 號的 0x14），CH26 有 1～1、1～2（3、4、10、12、19、20 號）與 2～5（5、8 號的 0x32）。值取自兩張快照的道具表。
  - 飛行與否（0x142DF 選移動表、0x143D7 決定是否套用行動單位的地形修正）：CH02 的 21 個單位都不飛行；CH26 的 1、13、15（種族 4、5）與 3、10、12（職業 0x13）飛行。
  - 目標的地形修正（0x14540）、可擊殺（0x1447F 的 `JLE` 不成立，分數類 0x12）、一般命中（分數類 8）與傷害不大於 2（0x1458C 的 `JLE` 成立，分數類 0）、目標能反擊（fd2_check_can_default_attack_target 回傳 1，0x1449E）、目標的角色編號是 0（0x144B1，1.5 倍）：在 CH02、陣營 0 走到。可擊殺是單位 3、4 對單位 1，分數類 0 是單位 1 對單位 1、3、4，目標的角色編號是 0 的是單位 0、2 的執行，一般命中有多組。
- 第 2 個參數（陣營，0x14316）：0～2。為 0 時以「不是敵方」篩選目標（0x1431D），並傳給 fd2_mark_opposing_unit_tiles（0x14329）與 fd2_mark_char_occupant_tiles_for_team（0x14354）；三個呼叫點（`fd2_enemy_turn_action_dispatcher` 兩處、`fd2_attack_action_dispatch` 一處）傳的都是行動單位的隊伍（0x13B5D、0x13E24、0x14F09 推入的 EDI），隊伍的值是 0～2，全部取。
- 其他讀到的遊戲資料用快照的值：地圖與圖塊屬性、各單位的座標與能力值、移動消耗表、地形的 AP 與 DP 修正表（0x143F1、0x14413、0x1455B、0x14573）、道具表。
- 亂數：不抽。不執行的函式：無；`malloc`（0x142F9、0x1430A、0x1437C）與 `free`（0x145A3、0x145AF、0x145BB）在模擬器中照常執行，配置在快照的 near heap。
- 起始快照：CH02 與 CH26 的戰場起點。CH02 有三種隊伍、沒有武器的單位與可擊殺的組合；CH26 有飛行單位、遠距武器與四位數的能力值。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x14266、0x14523）、`data_fd2_battle_tile_map_ptr` 與 `data_fd2_tile_attribute_table_ptr`（0x14337、0x14331 推給洪水填充，0x1436C 推給 fd2_battle_reset_tile_transient_state）；路徑搜尋三張表的指標 `data_fd2_battle_pathfind_battle_tile_map_ptr`、`data_fd2_battle_pathfind_move_cost_table_ptr`、`data_fd2_battle_pathfind_tile_attribute_table_ptr` 由 fd2_init_movement_range_floodfill 寫入，記成指標欄位比對。
- 回傳值：一律 0（0x145C3 `XOR EAX,EAX`），比 32 位元。結果寫在 `data_fd2_battle_ai_best_physical_*`（0x1427E、0x144DD-0x144F4），由遊戲資料寫入的比對涵蓋。洪水填充的 `data_fd2_battle_pathfind_step_stack` 依例外紀錄 `pathfind-step-stack-scratch.md` 不比寫入。
- 指令上限：CH02 每次最多約 133 萬步；CH26 的 3、10、12 號（職業 0x13 飛行，移動力 8～9）陣營 1、2 時最多約 668 萬步，上限設 2000 萬。

每章 21 × 3 = 63 次執行。

```emu
function fd2_ai_score_physical_attack
returns value
snapshots 2,26
arg 0-20
arg 0-2
maxsteps 20000000
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_battle_tile_map_ptr
owner data_fd2_tile_attribute_table_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_table_ptr+0
pointer data_fd2_battle_pathfind_battle_tile_map_ptr+0
pointer data_fd2_battle_pathfind_move_cost_table_ptr+0
pointer data_fd2_battle_pathfind_tile_attribute_table_ptr+0
```
