# fd2_cast_status_inflict_spell

判斷者：agent

## 輸入

- 第 1 個參數（施法者索引）：0。本體只把它推給兩個動畫函式（0x22D38、0x22D50），兩者都換成替身，所以值不影響要比對的東西。
- 第 2 個參數（法術編號）：0x1B。同樣只推給兩個換成替身的動畫函式（0x22D34、0x22D4C），不參與判斷。
- 第 3 個參數（目標數，0x22D77 的 `CMP EAX,[ESP+0x20]` 加 `JGE`，有號）：0、1、2、6、7、10、0x80000000、0xFFFFFFFF。0 檢查迴圈零次；負值（0x80000000、0xFFFFFFFF）檢查有號比較讓迴圈一次都不跑；7 讓第 7 項（單位 1 第二次出現）遇到可能已在第 1 項被附加的狀態；10 走完整個目標陣列。
- 第 4 個參數（目標索引 byte 陣列位址，0x22D81-0x22D87、0x22DD2、0x22DDE、0x22E16-0x22E1D）：測試緩衝區 `buf3`，內容 1、2、3、4、5、6、1、0、0x14、7。呼叫者傳的是目標索引陣列的位址，函式只以 `[基底+i]` 逐 byte 讀它，所以以緩衝區代替不改變受測的計算。0x14 在 CH02 是敵方單位，讓 fd2_apply_damage_and_award_xp 走累加經驗值的分支。
- 第 5 個參數（狀態計時在 `runtime_char` 內的 byte 位移，0x22D9F-0x22DA3 加到目標紀錄位址）：0x25、0x26、0x27，就是呼叫者傳的三個值（`status_turns[STATUS_POISON]`、`[STATUS_PARALYSIS]`、`[STATUS_SILENCE]`）。
- 單位資料：函式讀 `job_id`（0x22D9C）、`level`（0x22E04），讀寫第 5 個參數選定的狀態計時（0x22DA5、0x22E01）；fd2_apply_damage_and_award_xp 照常執行，讀寫 HP 與經驗值。單位 1～6 每次執行前以 `patch` 改寫 +0x20～+0x27（`job_id`、`level`、`status_turns[0..5]`），單位 0、7、0x14 用快照的值：
  - 職業 0x19（`JOB_MECH`）、0x1A（`JOB_UNKNOWN`）：免疫，不抽亂數（0x22DB3、0x22DB8）；職業 0x18、0x1B（免疫值的兩側）、8、0：照常判定；
  - 等級 0xFF（乘 8 後仍在 32 位元內）、1、0x63、0x14；
  - 計時 0（可附加）、2、3、0xFF（已帶狀態：不抽亂數、顯示未命中，0x22DAB）；單位 4 與 6 的三個計時值不同，同一個單位依第 5 個參數走不同的分支。
- 亂數：每次執行前把種子設成 0～15。每個通過狀態與職業檢查的目標在 0x22DBA 抽一次（有號 mod 100 與 50 比較），附加成功時 fd2_apply_damage_and_award_xp 在其中再抽一次、0x22DED 再抽一次（有號 mod 4 加 2 寫進計時），16 個種子讓成功與失敗兩種結果都出現。
- 全域：`data_fd2_battle_pending_xp_credit`（0x22E0B 讀加寫），每次執行前設成 0xFFFFFFF0，檢查 32 位元環繞。`data_fd2_battle_spell_aoe_count_and_fx_queue_idx`（0x22E2F 只讀）用快照的值，只決定要不要呼叫 fd2_animate_spell_projectile_paths 的替身；另一個分支由靜態 review 對照。
- 替身（都是畫面與音效的過場，不寫受測函式讀寫的任何位置，也不回傳受測函式用到的值）：
  - fd2_animate_spell_impact_per_target（0x22D3C）：逐畫格畫出命中特效並等待；
  - fd2_animate_status_effect_overlay_flicker（0x22D54）：狀態特效的閃爍動畫；
  - fd2_show_miss_indicator（0x22D69）：畫出未命中圖示並等待；
  - fd2_show_damage_number（0x22DE5）：畫出浮動數字並等待；
  - fd2_composite_battle_frame（0x22E27）：合成並送出戰場畫面；
  - fd2_animate_spell_projectile_paths（0x22E3C 跳到 0x22A7B 的呼叫）：法術彈道動畫。
  替身的呼叫順序兩邊要相同，所以「未命中或顯示數字」的分支逐目標被比對；顯示的數值與目標索引是替身的參數，不在比對之內，由靜態 review 對照（0x22DDE-0x22DE5、0x22D65-0x22D69、0x22E16-0x22E20）。
- 起始快照：CH02 的戰場起點（21 個單位，目標陣列用到的 0～7、0x14 都存在）。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x22D94 讀出後當陣列基底）。
- 回傳值：沒有（0x22BBE 的共用尾段不設定 EAX），`returns void`。

每章 8 × 3 × 16 = 384 次執行。

```emu
function fd2_cast_status_inflict_spell
returns void
snapshots 2
arg 0
arg 0x1B
arg 0,1,2,6,7,10,0x80000000,0xFFFFFFFF
arg buf
arg 0x25,0x26,0x27
seed 0-15
patch buf3+0=01020304050601001407                     # targets: units 1..6, unit 1 again, units 0, 0x14, 7
patch data_fd2_battle_pending_xp_credit+0=f0ffffff    # pending XP near the 32-bit wrap
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x70=08ff000000000000    # unit 1: job 8, level 0xFF, no status
patch *data_fd2_battle_runtime_char_array_ptr+0xc0=1905000000000000    # unit 2: JOB_MECH (immune)
patch *data_fd2_battle_runtime_char_array_ptr+0x110=1a05000000000000   # unit 3: JOB_UNKNOWN (immune)
patch *data_fd2_battle_runtime_char_array_ptr+0x160=18010000000300ff   # unit 4: job 0x18, poison 3, paralysis 0, silence 0xFF
patch *data_fd2_battle_runtime_char_array_ptr+0x1b0=1b63000000000000   # unit 5: job 0x1B (just past the immune jobs), level 0x63
patch *data_fd2_battle_runtime_char_array_ptr+0x200=0014000000000200   # unit 6: job 0, level 0x14, paralysis 2
stub fd2_animate_spell_impact_per_target
stub fd2_animate_status_effect_overlay_flicker
stub fd2_show_miss_indicator
stub fd2_show_damage_number
stub fd2_composite_battle_frame
stub fd2_animate_spell_projectile_paths
```
