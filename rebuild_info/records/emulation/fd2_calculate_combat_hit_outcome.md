# fd2_calculate_combat_hit_outcome

判斷者：agent

## 輸入

- 第 1 個參數（攻擊方的角色索引，0x29FB8）：0～20。函式以它取攻擊方的 AP、命中、職業、等級、隊伍、形態與角色編號（0x29FDF、0x29FFF、0x2A00F、0x2A018、0x2A209、0x2A227、0x2A235），並傳給 fd2_find_equipped_item_by_kind（0x2A02C）、fd2_get_inventory_slot_item_id（0x2A039）與 fd2_check_char_is_flying（0x2A05A）。
- 第 2 個參數（防守方的角色索引，0x29FCF）：0～20。函式讀它的 DP、HP、HP 上限、迴避、等級與形態編號（0x29FE7-0x2A00B、0x2A01F、0x2A212），寫它的中毒回合（0x2A12F）；HP 不寫。兩個參數取全部組合（含自己打自己），兩張起始快照的前 21 個單位涵蓋：
  - 三種隊伍互為攻守。CH02 的 0～4 是隊伍 2、5～10 是隊伍 1、11～20 是隊伍 0；CH26 的 0～15 是隊伍 2、16～20 是隊伍 0。經驗值那一段只在攻擊方的隊伍是 2（0x2A20D 的 `CMP EAX,2`）而且防守方的形態編號不小於 0x44（0x2A216-0x2A219 的 `JL`）時執行：CH02 的 5～20 與 CH26 的 16～20 形態編號都不小於 0x44，兩邊都走到。
  - 沒有裝備武器的攻擊方：CH02 的 5～10 唯一裝備中的格是 0x80（不是武器），CH26 的 1 與 15 沒有任何裝備中的格，fd2_find_equipped_item_by_kind 回傳 −1，fd2_get_inventory_slot_item_id 讀到 `runtime_char` +0x09 的 0，當成 0 號道具（0x2A026-0x2A04E）。這是這次改動直接影響的路徑。
  - 飛行與否（0x2A064、0x2A0AA 的兩個 `JNZ`）：CH02 的 21 個單位都不飛行，兩段地形修正都執行；CH26 的 1（種族 5）、13 與 15（種族 4）、3、10、12（職業 0x13）飛行，跳過各自那一邊的地形修正（0x2A066-0x2A098、0x2A0AC-0x2A0DD）。
  - 命中值小於迴避值（0x2A158-0x2A162：命中減迴避是負值，有號比較下亂數的餘數不會小於它，未命中，輸出第 0 項保持 1）：CH02 的 5～10（命中 3）打迴避 4 以上的單位；CH26 的 1 與 15（命中 60、96）打迴避較高的單位。
  - 傷害歸 0（0x2A1BE 的 `JGE` 不成立）與浮動範圍為 0（0x2A1DE 的 `JZ` 成立而不抽亂數）：CH02 的 5～10（AP 3）打任何人。
  - 防守方 HP 減到 0 以下與否（0x2A1FF 的 `JGE`）以及經驗值依剩餘 HP 縮放與否（0x2A265 的 `JZ`）：CH02 的 0、2、3、4（AP 48 以上）命中 HP 28、DP 4 的 11～20 就打倒，1（AP 17）打不倒。
  - 進階職業的等級加成（0x2A227-0x2A23E）：職業編號大於 8 且小於 0x19 的攻擊方在 CH26（0x11、0x0D、0x15、0x13、0x14、0x09、0x16、0x10、0x0F）；CH02 隊伍 2 的職業都不大於 8 或等於 0x19（3 號），走角色編號那一條比較。
- 攻擊方的武器（`runtime_char.inventory`，由兩個 callee 讀）：快照中裝備中的武器都沒有特效（`special_type` 0），所以以 `patch` 把四個單位的第 0 格改成裝備中的特效武器（旗標 0x40；這四個單位的第 0 格在兩張快照都排在其他格之前，fd2_find_equipped_item_by_kind 取到的就是它）。道具表的值取自兩張快照（`item_effect` +9 `special_type`、+10 `special_chance`）：
  - 11 號：0x0E（`special_type` 2 中毒，機率 30）。0x2A0FF 的 `JNZ` 不成立，抽一次亂數與機率比較（0x2A115-0x2A119 兩邊都走到），中毒時再抽一次決定回合數，寫防守方 +0x25 與輸出第 2 項。
  - 14 號：0x04（中毒，機率 10）。
  - 12 號：0x2B（`special_type` 4 暴擊加成，加 80）。0x2A0F3 的 `JNZ` 不成立，暴擊率加上武器的值（0x2A0F5-0x2A0F9），暴擊（0x2A183 的 `JGE` 不成立，DP 減半並寫輸出第 1 項，0x2A185-0x2A196）在這個單位經常發生；其他單位依職業暴擊率表（0x2A0E5）偶爾發生。
  - 13 號：0x47（`special_type` 3 連擊）。0x2A13E 的 `JNZ` 不成立，寫輸出第 4 項（0x2A140）。
- 攻擊方的角色編號（`runtime_char` +0x08，0x2A235-0x2A23C）：把 4 號改成 0x1C。CH02 的 4 號職業是 2（不大於 8），0x2A23C 的 `JNZ` 不成立而得到等級加成；CH02 的 0～3 角色編號不是 0x1C，不加。CH26 的 4 號職業是 0x19，同樣走到這條比較。
- 第 3 個參數（輸出，0x29F83）：測試提供的緩衝區。函式寫它的 6 個 32 位元欄（0x29F8F-0x29FB1、0x2A132、0x2A140、0x2A168、0x2A196、0x2A27E），不讀；以 `bufN+位移` 比對。
- 其他讀到的遊戲資料用快照的值：兩個單位的座標與所在圖塊（fd2_read_tile_attribute_at_pos）、地形的 AP 與 DP 修正表（0x2A080、0x2A0C5）、職業暴擊率表（0x2A0E5）、道具表、敵方資料表（fd2_get_enemy_data_entry，0x2A21F）。
- 亂數（fd2_advance_rng_state；中毒判定 0x2A104、中毒回合 0x2A11B、命中 0x2A147、暴擊 0x2A16E、傷害浮動 0x2A1E0）：種子 0～31。每次執行最多抽五次，32 個種子讓命中與否、暴擊與否、中毒與否在同一組攻守上各自出現。
- 不執行的函式：無。函式不碰 VGA 埠、不等待，callee 都在模擬器中照常執行。
- 起始快照：CH02 與 CH26 的戰場起點。CH02 有三種隊伍與沒有武器的單位，數值小；CH26 有飛行單位、進階職業與四位數的能力值。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x29FC6 讀出當陣列基底，防守方的中毒回合寫在它所指的區塊）、`data_fd2_battle_tile_map_ptr` 與 `data_fd2_tile_attribute_flags_buffer_ptr`（fd2_read_tile_attribute_at_pos 讀）。
- 回傳值：無（`RET` 前 EAX 是剛寫進輸出第 5 項的傷害值，唯一的呼叫者 fd2_execute_combat_hit_cinematic 在 0x294C8 呼叫後直接 `ADD ESP,0xC`、接著讀自己的區域變數，不使用 EAX；以 `void` 不比）。結果寫在輸出緩衝區、防守方的 `runtime_char` +0x25、`data_fd2_battle_pending_xp_credit`（0x2A25B、0x2A275）與亂數種子，由遊戲資料寫入的比對涵蓋。

每章 21 × 21 × 32 = 14112 次執行。

```emu
function fd2_calculate_combat_hit_outcome
returns void
snapshots 2,26
arg 0-20
arg 0-20
arg buf
seed 0-31
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_battle_tile_map_ptr
owner data_fd2_tile_attribute_flags_buffer_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_flags_buffer_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x37a=400e   # unit 11 slot 0: equipped 0x0E (poison, 30%)
patch *data_fd2_battle_runtime_char_array_ptr+0x3ca=402b   # unit 12 slot 0: equipped 0x2B (critical bonus 80)
patch *data_fd2_battle_runtime_char_array_ptr+0x41a=4047   # unit 13 slot 0: equipped 0x47 (double attack)
patch *data_fd2_battle_runtime_char_array_ptr+0x46a=4004   # unit 14 slot 0: equipped 0x04 (poison, 10%)
patch *data_fd2_battle_runtime_char_array_ptr+0x148=1c     # unit 4: char_id 0x1C
```
