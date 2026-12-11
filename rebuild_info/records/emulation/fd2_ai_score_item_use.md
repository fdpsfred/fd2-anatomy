# fd2_ai_score_item_use

判斷者：agent

## 輸入

- 第 1 個參數（施放者的角色索引）：0～20。函式以它取施放者的座標（0x156BC、0x156C7）與背包（0x1571A），並傳給 fd2_count_occupied_inventory_slots（0x156E4）。兩張起始快照都至少有 21 個單位（CH02 正好 21 個、CH26 有 57 個），0～20 涵蓋玩家、NPC 與敵方三種隊伍的單位、聚在一起與落單的位置；函式本身不看施放者的隊伍。
- 第 2 個參數（行動方的隊伍值）：0、1、2。函式只判斷是不是 0（0x15849），0 時把道具的 `target_side` 反轉（0x15854-0x15860），非 0 時原樣使用（0x1578B）；1 與 2 走同一條路，兩個都取是為了確認沒有其他用到這個值的地方。
- 施放者的背包（`runtime_char.inventory`，+0x0A 起 8 格，每格旗標與道具編號）：戰場起點的單位身上幾乎沒有可使用的道具，所以每次執行前以 `patch` 改寫部分單位的背包，其餘單位用快照的值（CH26 的單位 17、18 原本就帶 6 個 0x66）。道具依 `item_effect` 的欄位挑選，讓每條分支都走到：
  - 洪水填充型的 `cast_range`（0x15735 的 `JLE` 成立、0x15798 的 `JLE` 成立）：0xC0（回復，射程 1、範圍 0）、0x66（回復，射程 4、範圍 2）、0x3D（回復且不消耗，射程 3、範圍 2）、0x0B 與 0x63（法術傷害，射程 3、範圍 1）、0x1D（法術傷害，射程 3、範圍 2）、0x33、0x38（射程 2）、0xC3、0xD3。
  - 直線型的 `cast_range`（0x1573A-0x1573C 把範圍改成 1、排除半徑 1，0x1579A-0x157B5 走直線掃描）：0x4F（`cast_range` 0x1F，全表唯一的直線型道具），放在單位 0、3、11、16，以及單位 2 的空格。
  - 沒有使用效果（0x15744 的 `JZ` 成立）：單位 3 的 0x00。
  - 有使用效果但 fd2_score_item_candidate 給 0 分的道具（0x15806 的 `JLE` 成立），含 `cast_range` 0（只有施放者自己那一格）：單位 4 的 0xD4、0xC6、0x39、0xD2、0x65、0xC4、0xCE（使用效果不在計分的種類內），中間夾一個有分數的 0x38；這個單位同時是 8 格全滿的情形。
  - 非空格數為 0 的提早返回（0x156F2）：單位 1 的 8 格全空。
  - 迴圈只讀前「非空格數」格、不看旗標（0x1570A-0x1571A）：單位 2 的第 0 格是空格但留著道具編號 0x4F、第 1 格才是 0xC0，非空格數 1，讀到的是第 0 格的 0x4F。
  - 裝備中的格（旗標 0x40）也算非空格：單位 3 的第 0 格。
- 目標的 HP（`hp_current`、`hp_max`，由 fd2_score_item_candidate 讀）：戰場起點的單位都是滿 HP，回復道具一律 0 分，所以把單位 1、2、3、4、12、13、17、18 改成 10/90、30/90、45/90、46/90、10/90、40/90、20/90、31/90，讓回復道具有分數、法術傷害道具有「可打倒」與「打不倒」兩種目標，分數高低不同的候選才會讓 0x15806 的有號比較兩邊都走到、並出現同分保留先找到者的情形。逐目標的計分規則由 fd2_score_item_candidate 自己的輸入清單負責，這裡只要分數有變化。
- 其他讀到的遊戲資料用快照的值：每個單位的座標、旗標與隊伍（fd2_compute_aoe_targets、fd2_scan_chars_along_line_with_team_filter）、tile map 與圖塊屬性（範圍的洪水填充）、地圖寬高、游標的世界座標（直線掃描借用後還原）、道具表與法術表。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH02 與 CH26 的戰場起點。CH02 是小地圖（27×21）、單位分成幾群；CH26 是大地圖（31×47）、57 個單位，整局差分的案例 ch26_end_turn 也在這一章進入本函式。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x156B1 讀出當陣列基底）、`data_fd2_battle_tile_map_ptr`（0x15772、0x157DE 讀出傳給 fd2_battle_reset_tile_transient_state，範圍標記寫在它所指的區塊）、`data_fd2_tile_attribute_flags_buffer_ptr`（fd2_compute_aoe_targets 傳給洪水填充）；洪水填充把這三個區塊與消耗表的位址存進 `data_fd2_battle_pathfind_battle_tile_map_ptr`、`data_fd2_battle_pathfind_move_cost_table_ptr`、`data_fd2_battle_pathfind_tile_attribute_table_ptr`，所以這三個全域也是指標欄位。malloc 的瞄準格緩衝區不屬於任何擁有者，只計數。
- 回傳值：兩條返回路徑都是 0（0x156F2、0x15876），比 32 位元。結果寫在 `data_fd2_battle_ai_best_item_score`、`_target_x`、`_target_y`、`_slot`（0x1568F、0x15808-0x15823），由遊戲資料寫入的比對涵蓋。
- 洪水填充在 `data_fd2_battle_pathfind_step_stack` 留下的內容兩邊不同，依例外紀錄 `exceptions/pathfind-step-stack-scratch.md` 不比對寫入。
- 指令上限：8 格全滿的單位在大地圖上每個瞄準格都要重設整張 tile map，放寬到 30000000。

每章 21 × 3 = 63 次執行。

```emu
function fd2_ai_score_item_use
returns value
snapshots 2,26
arg 0-20
arg 0-2
maxsteps 30000000
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_battle_tile_map_ptr
owner data_fd2_tile_attribute_flags_buffer_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_flags_buffer_ptr+0
pointer data_fd2_battle_pathfind_battle_tile_map_ptr+0
pointer data_fd2_battle_pathfind_move_cost_table_ptr+0
pointer data_fd2_battle_pathfind_tile_attribute_table_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0xa=00c00066003d000b004f80ff80ff80ff   # unit 0 inventory: 5 items: 0xC0, 0x66, 0x3D, 0x0B, 0x4F
patch *data_fd2_battle_runtime_char_array_ptr+0x5a=80ff80ff80ff80ff80ff80ff80ff80ff   # unit 1 inventory: no item
patch *data_fd2_battle_runtime_char_array_ptr+0xaa=804f00c080ff80ff80ff80ff80ff80ff   # unit 2 inventory: slot 0 empty with id 0x4F, slot 1 holds 0xC0
patch *data_fd2_battle_runtime_char_array_ptr+0xfa=404f001d000080ff80ff80ff80ff80ff   # unit 3 inventory: equipped 0x4F, 0x1D, 0x00
patch *data_fd2_battle_runtime_char_array_ptr+0x14a=00d400c60038003900d2006500c400ce   # unit 4 inventory: 8 items: 0xD4, 0xC6, 0x38, 0x39, 0xD2, 0x65, 0xC4, 0xCE
patch *data_fd2_battle_runtime_char_array_ptr+0x19a=000b006380ff80ff80ff80ff80ff80ff   # unit 5 inventory: 0x0B, 0x63
patch *data_fd2_battle_runtime_char_array_ptr+0x37a=00c0000b004f80ff80ff80ff80ff80ff   # unit 11 inventory: 0xC0, 0x0B, 0x4F
patch *data_fd2_battle_runtime_char_array_ptr+0x3ca=0066003d80ff80ff80ff80ff80ff80ff   # unit 12 inventory: 0x66, 0x3D
patch *data_fd2_battle_runtime_char_array_ptr+0x50a=004f003300c380ff80ff80ff80ff80ff   # unit 16 inventory: 0x4F, 0x33, 0xC3
patch *data_fd2_battle_runtime_char_array_ptr+0x64a=00d3000b80ff80ff80ff80ff80ff80ff   # unit 20 inventory: 0xD3, 0x0B
patch *data_fd2_battle_runtime_char_array_ptr+0x90=0a005a00   # unit 1: hp_current 10, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0xe0=1e005a00   # unit 2: hp_current 30, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x130=2d005a00   # unit 3: hp_current 45, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x180=2e005a00   # unit 4: hp_current 46, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x400=0a005a00   # unit 12: hp_current 10, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x450=28005a00   # unit 13: hp_current 40, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x590=14005a00   # unit 17: hp_current 20, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x5e0=1f005a00   # unit 18: hp_current 31, hp_max 90
```
