# fd2_execute_attack_damage_calculation

判斷者：agent

## 輸入

- 第 1 個參數（攻擊方的角色索引，0x1ECE1）：0～20。函式以它取攻擊方的 AP、命中、職業、等級、隊伍與角色編號（0x1ED08、0x1ED28、0x1ED38、0x1ED41、0x1EFD2、0x1EFFE），並傳給 fd2_find_equipped_item_by_kind（0x1ED54）、fd2_get_inventory_slot_item_id（0x1ED61）與 fd2_check_char_is_flying（0x1ED82）。
- 第 2 個參數（防守方的角色索引，0x1ECF8）：0～20。函式讀它的 DP、HP、HP 上限、迴避、等級與形態編號（0x1ED10-0x1ED30、0x1ED48、0x1EFDB），寫它的 HP（0x1EFCE）與中毒回合（0x1EE5D）。兩個參數取全部組合（含自己打自己），兩張起始快照的前 21 個單位涵蓋：
  - 三種隊伍互為攻守。CH02 的 0～4 是玩家、5～10 是 NPC、11～20 是敵方；CH26 的 0～15 是玩家、16～20 是敵方。經驗值那一段只在攻擊方是玩家（0x1EFD6 的 `CMP EAX,2`）而且防守方的形態編號有號不小於 0x44（0x1EFDF-0x1EFE2 的 `JL`）時執行，兩邊都走到。
  - 沒有裝備武器的攻擊方：CH02 的 5～10 第 0 格裝備的是 0x80（不是武器），CH26 的 1 與 15 沒有任何裝備中的格，fd2_find_equipped_item_by_kind 回傳 −1，fd2_get_inventory_slot_item_id 讀到 `runtime_char` +0x09 的 0，當成 0 號道具（0x1ED54-0x1ED6A）。
  - 飛行與否（0x1ED8C、0x1EDD1 的兩個 `JNE`）：CH02 的 21 個單位都不飛行，兩段地形修正都執行；CH26 的 1（種族 5）、13 與 15（種族 4）、3、10、12（職業 0x13）飛行，跳過各自那一邊的地形修正（0x1EDA2-0x1EDBF、0x1EDE7-0x1EE04）。
  - AP 小於 DP（0x1EF8D 的 `JGE` 不成立，基礎傷害歸 0，0x1EFA5 的 `JE` 成立而不抽浮動的亂數）：CH02 的 NPC（AP 3）打任何人。
  - 命中值小於迴避值（0x1EED1-0x1EED7：命中減迴避是負值，有號比較下亂數的餘數不會小於它，未命中）：CH02 的 NPC（命中 3）打迴避 4 以上的單位；CH26 的 1 與 15（命中 60、96）打迴避較高的單位。
  - 打倒與沒打倒（0x1EFC0 的 `JGE`、0x1F02E 的 `JE`）：CH02 的 0、2、3、4 號（AP 48 以上）命中 HP 28、DP 4 的敵方就打倒，1 號（AP 17）打不倒。
  - 進階職業的等級加成（0x1EFF4-0x1F007）：職業編號大於 8 且小於 0x19 的攻擊方在 CH26（0x11、0x0D、0x15、0x13、0x14、0x09、0x16、0x10、0x0F）；CH02 的玩家職業都不大於 8 或等於 0x19（3 號），走角色編號那一條比較。
- 攻擊方的武器（`runtime_char.inventory`，由兩個 callee 讀）：快照中的武器都沒有特效，所以以 `patch` 把四個單位的第 0 格改成裝備中的特效武器（旗標 0x40；兩張快照的這四個單位第 0 格都排在其他裝備中的格之前，fd2_find_equipped_item_by_kind 取到的就是它）：
  - 11 號：0x0E（`special_type` 2 中毒，機率 30）。0x1EE29 的 `JNE` 不成立，抽一次亂數與機率比較（0x1EE43-0x1EE47 兩邊都走到），中毒時再抽一次決定回合數並寫防守方 +0x25。
  - 14 號：0x04（中毒，機率 10）。
  - 12 號：0x2B（`special_type` 4 暴擊加成，加 80）。0x1EE1A 的 `JNE` 不成立，暴擊率加上武器的值（0x1EE1C-0x1EE20），暴擊（0x1EEF9 的 `JGE` 不成立、DP 減半 0x1EF5D-0x1EF6A）在這個單位經常發生；其他單位依職業暴擊率表（0x1EE0C）偶爾發生。
  - 13 號：0x47（`special_type` 3 連擊）。函式只比較 4 與 2（0x1EE17、0x1EE29），其他值不處理。
- 攻擊方的角色編號（`runtime_char` +0x08，0x1EFFE-0x1F005）：把 4 號改成 0x1C。CH02 的 4 號職業是 2（不大於 8），0x1F005 的 `JNE` 不成立而得到等級加成；其餘職業不在加成範圍的玩家（CH02 的 0～3）角色編號不是 0x1C，不加。CH26 的 4 號職業是 0x19，同樣走到這條比較。
- 其他讀到的遊戲資料用快照的值：兩個單位的座標與所在圖塊（fd2_read_tile_attribute_at_pos）、地形的 AP 與 DP 修正表（0x1EDA7、0x1EDEC）、職業暴擊率表（0x1EE0C）、道具表、敵方資料表（fd2_get_enemy_data_entry，0x1EFE8）。
- 亂數（fd2_advance_rng_state；中毒判定 0x1EE32、中毒回合 0x1EE49、命中 0x1EEBC、暴擊 0x1EEE4、傷害浮動 0x1EFA7）：種子 0～31。每次執行最多抽五次，32 個種子讓命中與否、暴擊與否、中毒與否在同一組攻守上各自出現。
- 不執行的函式（兩邊的入口都改成直接返回）：
  - `fd2_set_full_vga_palette_to_color`（0x1EE66、0x1EE99）與 `fd2_set_vga_palette_range_with_add`（0x1EE81、0x1EEB4、0x1EF04、0x1EF1F、0x1EF3A、0x1EF55）：中毒與暴擊時的全畫面閃色，寫的是 VGA 的 I/O 埠，模擬器做不到；它們的回傳值沒有被使用，也不寫函式之後讀的遊戲資料。兩個都是 cdecl（呼叫後 `ADD ESP,0xC`），以 `RET` 返回。
  - `delay`（0x1EE70、0x1EE8B、0x1EEA3、0x1EF0E、0x1EF29、0x1EF44）：閃色之間的等待，只影響時間；cdecl（呼叫後 `ADD ESP,4`）。
- 起始快照：CH02 與 CH26 的戰場起點。CH02 有三種隊伍與沒有武器的 NPC，數值小；CH26 有飛行單位、進階職業與四位數的能力值。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x1ECEF 讀出當陣列基底，防守方的 HP 與中毒回合寫在它所指的區塊）、`data_fd2_battle_tile_map_ptr` 與 `data_fd2_tile_attribute_flags_buffer_ptr`（fd2_read_tile_attribute_at_pos 讀）。
- 回傳值：防守方在這次攻擊後的 HP（0x1F041），比 32 位元。其他結果寫在防守方的 `runtime_char`（+0x40、+0x25）、`data_fd2_battle_last_hit_or_miss_flag`（0x1ECDA、0x1EEDD）、`data_fd2_battle_pending_xp_credit`（0x1F024、0x1F03C）與亂數種子，由遊戲資料寫入的比對涵蓋。

每章 21 × 21 × 32 = 14112 次執行。

```emu
function fd2_execute_attack_damage_calculation
returns value
snapshots 2,26
arg 0-20
arg 0-20
seed 0-31
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_battle_tile_map_ptr
owner data_fd2_tile_attribute_flags_buffer_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_flags_buffer_ptr+0
patch fd2_set_full_vga_palette_to_color+0=c3     # RET: VGA port writes only
patch fd2_set_vga_palette_range_with_add+0=c3    # RET: VGA port writes only
patch delay+0=c3                                 # RET: waits only
patch *data_fd2_battle_runtime_char_array_ptr+0x37a=400e   # unit 11 slot 0: equipped 0x0E (poison, 30%)
patch *data_fd2_battle_runtime_char_array_ptr+0x3ca=402b   # unit 12 slot 0: equipped 0x2B (critical bonus 80)
patch *data_fd2_battle_runtime_char_array_ptr+0x41a=4047   # unit 13 slot 0: equipped 0x47 (double attack)
patch *data_fd2_battle_runtime_char_array_ptr+0x46a=4004   # unit 14 slot 0: equipped 0x04 (poison, 10%)
patch *data_fd2_battle_runtime_char_array_ptr+0x148=1c     # unit 4: char_id 0x1C
```
