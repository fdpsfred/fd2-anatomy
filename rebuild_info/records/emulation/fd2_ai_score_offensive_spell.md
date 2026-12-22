# fd2_ai_score_offensive_spell

判斷者：agent

## 輸入

- 第 1 個參數（施法者的角色索引）：0～20。函式以它取施法者的座標（0x159C9、0x159D0）、目前 MP（0x159E9）與封咒狀態（0x15A0E），並傳給 fd2_build_usable_spell_list（0x159F6）。兩張起始快照都至少有 21 個單位（CH02 正好 21 個、CH26 有 57 個），0～20 涵蓋玩家、NPC 與敵方三種隊伍的單位、聚在一起與落單的位置；函式本身不看施法者的隊伍。
- 第 2 個參數（行動方的隊伍值）：0、1、2。函式只判斷是不是 0（0x15B40），0 時把法術的 `target_side` 反轉（0x15B4B-0x15B57、0x15A8D），非 0 時原樣使用（0x15A91）；1 與 2 走同一條路，兩個都取是為了確認沒有其他用到這個值的地方。
- 施法者已學的法術（`runtime_char.spells_known_bitmap`，+0x1A 起 5 byte）、目前 MP（+0x44）與封咒狀態（`status_turns[STATUS_SILENCE]`，+0x27）：以 `patch` 改寫部分單位，讓每條分支都走到，其餘單位用快照的值。法術依 `spell_effect` 的欄位挑選：
  - 單位 0：火炎術 0x00（MP 2、射程 5）、電擊術 0x04（射程 4、範圍 1）、治療術 0x0D、0x11（輔助）、0x1D（`cast_range` 0，只有施法者自己那一格）、音速刃 0x1E（`cast_range` 0x14：0x15A4F 整個 byte 當步數上限，洪水填充 20 步），MP 255。
  - 單位 1：沒有法術（0x15A08 的提早返回，不呼叫 free）。
  - 單位 2：學會火炎術但封咒狀態 3（0x15A14 的提早返回）。
  - 單位 3：0x00、0x01、0x0D、0x0E，MP 3：0x15A41 的有號比較兩邊都走到（MP 消耗 2、3 的可用，6、10 的跳過），也走到 MP 消耗等於目前 MP 的邊界。
  - 單位 4：只有回復法術 0x0D、0x0E，MP 255。
  - 單位 5：0x00～0x0B 共 12 個法術（陣列剛好填滿；`spell_ids` 是 12 byte，0x159F1），MP 500。
- 目標的 HP（`hp_current`、`hp_max`，由 fd2_score_spell_candidate 讀）：戰場起點的單位都是滿 HP，回復法術一律 0 分、攻擊法術的「可打倒」只發生在低 HP 的目標，所以把單位 1、2、3、4、12、13、17、18 改成 10/90、30/90、45/90、46/90、10/90、40/90、20/90、31/90，讓分數高低不同、0x15AE8 的 `JG` 與 0x15AEA 的 `JNZ` 兩邊都走到，同分時 0x15AF3 以 damage 比較。逐目標的計分規則由 fd2_score_spell_candidate 自己的輸入清單負責，這裡只要分數有變化。
- 同分比較用的 damage（框架 −0x20）不初始化（0x15AEF 讀、0x15B1A 寫）：在還沒有任何候選取代最佳分數之前出現同分（第一個有目標的候選分數為 0，例如單位 4 的回復法術在目標都是滿 HP 的格子上），比較的是這個堆疊槽原有的內容。兩邊的槽都在框架 −0x20，模擬時讀到的是各自快照中同一個相對位置（入口 ESP − 0x20）的內容。
- 其他讀到的遊戲資料用快照的值：每個單位的座標、旗標與隊伍（fd2_compute_aoe_targets、fd2_check_char_is_flying）、tile map 與圖塊屬性（洪水填充）、地圖寬高、法術表。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH02 與 CH26 的戰場起點。CH02 是小地圖（27×21）、單位分成幾群；CH26 是大地圖（31×47）、57 個單位，有本來就會法術的敵方單位。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x159C1 讀出當陣列基底）、`data_fd2_battle_tile_map_ptr`（0x15A49、0x15A78、0x15AB6 讀出傳給洪水填充與 fd2_battle_reset_tile_transient_state）、`data_fd2_tile_attribute_flags_buffer_ptr`（0x15A43 傳給洪水填充）；洪水填充把這三個區塊與消耗表的位址存進 `data_fd2_battle_pathfind_battle_tile_map_ptr`、`data_fd2_battle_pathfind_move_cost_table_ptr`、`data_fd2_battle_pathfind_tile_attribute_table_ptr`，所以這三個全域也是指標欄位。malloc 的格座標緩衝區不屬於任何擁有者，只計數。
- 回傳值：兩條返回路徑都是 0（0x15B6D），比 32 位元。結果寫在 `data_fd2_battle_ai_best_spell_score`、`_target_x`、`_target_y`、`_id`（0x1599B、0x15AF5-0x15B12），由遊戲資料寫入的比對涵蓋。
- 洪水填充在 `data_fd2_battle_pathfind_step_stack` 留下的內容兩邊不同，依例外紀錄 `exceptions/pathfind-step-stack-scratch.md` 不比對寫入。
- 格座標緩衝區溢出是原版行為，照樣保留：malloc 只配置 0x190 byte（200 格，0x159D8），fd2_collect_unmarked_tile_positions（0x15A68）寫入時不檢查格數。CH26 起點的第 14 號單位（未改寫，用快照中原有的法術）洪水填充到 412 格、寫了 824 byte，蓋掉後面堆積區塊的標頭，0x15B65 的 free 依被蓋掉的標頭把堆積區塊位址寫到由格座標 byte 組成的位址 0x28092810、0x280B280E。兩邊寫入的位址相同，寫入的值是各自的堆積區塊位址（隨堆積佈局不同）；這兩個位址在快照 RAM 之外、不屬於任何擁有者或配置區，`tools/emu` 把它們當成野位址只計數不比對（`tools/emu/compare.md`「分類與比對」）。這是只讀 asm 與模擬得到的結果，實際遊玩時是否發生、有什麼後果沒有在原版 runtime 驗證，所以只記在 functions/ 紀錄的痕跡候選，不列進 program_info/known_bugs.md（該檔只收成因與後果都已確認的 bug）。
- 指令上限：12 個法術的單位在大地圖上每個可施法格都要重設整張 tile map，放寬到 60000000。

每章 21 × 3 = 63 次執行。

```emu
function fd2_ai_score_offensive_spell
returns value
snapshots 2,26
arg 0-20
arg 0-2
maxsteps 60000000
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_battle_tile_map_ptr
owner data_fd2_tile_attribute_flags_buffer_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_flags_buffer_ptr+0
pointer data_fd2_battle_pathfind_battle_tile_map_ptr+0
pointer data_fd2_battle_pathfind_move_cost_table_ptr+0
pointer data_fd2_battle_pathfind_tile_attribute_table_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x1a=1120620000   # unit 0 spells: 0x00, 0x04, 0x0D, 0x11, 0x1D, 0x1E
patch *data_fd2_battle_runtime_char_array_ptr+0x27=00   # unit 0 not silenced
patch *data_fd2_battle_runtime_char_array_ptr+0x44=ff00   # unit 0 MP 255
patch *data_fd2_battle_runtime_char_array_ptr+0x6a=0000000000   # unit 1 spells: none
patch *data_fd2_battle_runtime_char_array_ptr+0xba=0100000000   # unit 2 spells: 0x00
patch *data_fd2_battle_runtime_char_array_ptr+0xc7=03   # unit 2 silenced
patch *data_fd2_battle_runtime_char_array_ptr+0xe4=ff00   # unit 2 MP 255
patch *data_fd2_battle_runtime_char_array_ptr+0x10a=0360000000   # unit 3 spells: 0x00, 0x01, 0x0D, 0x0E
patch *data_fd2_battle_runtime_char_array_ptr+0x117=00   # unit 3 not silenced
patch *data_fd2_battle_runtime_char_array_ptr+0x134=0300   # unit 3 MP 3
patch *data_fd2_battle_runtime_char_array_ptr+0x15a=0060000000   # unit 4 spells: 0x0D, 0x0E
patch *data_fd2_battle_runtime_char_array_ptr+0x167=00   # unit 4 not silenced
patch *data_fd2_battle_runtime_char_array_ptr+0x184=ff00   # unit 4 MP 255
patch *data_fd2_battle_runtime_char_array_ptr+0x1aa=ff0f000000   # unit 5 spells: 0x00-0x0B
patch *data_fd2_battle_runtime_char_array_ptr+0x1b7=00   # unit 5 not silenced
patch *data_fd2_battle_runtime_char_array_ptr+0x1d4=f401   # unit 5 MP 500
patch *data_fd2_battle_runtime_char_array_ptr+0x90=0a005a00   # unit 1: hp_current 10, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0xe0=1e005a00   # unit 2: hp_current 30, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x130=2d005a00   # unit 3: hp_current 45, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x180=2e005a00   # unit 4: hp_current 46, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x400=0a005a00   # unit 12: hp_current 10, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x450=28005a00   # unit 13: hp_current 40, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x590=14005a00   # unit 17: hp_current 20, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x5e0=1f005a00   # unit 18: hp_current 31, hp_max 90
```
