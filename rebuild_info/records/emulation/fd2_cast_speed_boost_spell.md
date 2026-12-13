# fd2_cast_speed_boost_spell

判斷者：agent

## 輸入

- 第 1 個參數（施法者索引）：0。本體只把它推給兩個動畫函式（0x229B2、0x229C8），兩者都換成替身，所以值不影響要比對的東西。
- 第 2 個參數（目標數，0x229E5 的 `CMP EBP,[ESP+0x1C]` 加 `JGE`，有號）：0、1、2、6、7、10、0x80000000、0xFFFFFFFF。0 檢查迴圈零次；負值（0x80000000、0xFFFFFFFF）檢查有號比較讓迴圈一次都不跑；7 讓第 7 項（單位 1 第二次出現）遇到自己剛設好的計時；10 走完整個目標陣列。
- 第 3 個參數（目標索引 byte 陣列位址，0x229EF-0x229F3、0x22A26-0x22A2A）：測試緩衝區 `buf2`，內容 1、2、3、4、5、6、1、0、0x14、7。呼叫者傳的是目標索引陣列的位址，函式只以 `[基底+EBP]` 逐 byte 讀它，所以以緩衝區代替不改變受測的計算。
- 單位資料：函式讀 `job_id`（0x22A10）、`level`（0x22A09）、`status_turns[STATUS_DX_UP]`（0x22A22），寫 `status_turns[STATUS_DX_UP]`（0x22A44），讀加寫 `hit`（0x22A47）、`evade`（0x22A4C）。單位 1～6 每次執行前以 `patch` 改寫，涵蓋每個邊界；單位 0、7、0x14 用快照的值：
  - 職業 8、9、0x18、0x19（0x22A14 的 `JLE` 與 0x22A19 的 `JGE`，有號）與 0x10、0；
  - 等級 0xFF（加 30 後乘 2 仍在 32 位元內）、1；
  - 計時 0（設定）、3 與 0xFF（已有增益：不抽亂數、顯示未命中，0x22A2E）；
  - `hit` 0xFFF8、`evade` 0xFFF1、`hit` 0xFFFF（加 15 後 16 位元環繞，0x22A47、0x22A4C 沒有上限檢查）。
- 亂數：每次執行前把種子設成 0～15（每個計時為 0 的目標在 0x22A30 抽一次，有號 mod 4 加 2 寫進計時）。
- 全域：`data_fd2_battle_pending_xp_credit`（0x22A66 讀加寫），每次執行前設成 0xFFFFFFF0，檢查 32 位元環繞。
- 替身（都是畫面與音效的過場，不寫受測函式讀寫的任何位置，也不回傳受測函式用到的值）：
  - fd2_animate_spell_impact_per_target（0x229B6）：逐畫格畫出命中特效並等待；
  - fd2_animate_status_effect_overlay_flicker（0x229CC）：狀態特效的閃爍動畫；
  - fd2_show_miss_indicator（0x229DC）：畫出未命中圖示並等待；
  - fd2_show_damage_number（0x22A59）：畫出浮動數字並等待；
  - fd2_composite_battle_frame（0x22A73）：合成並送出戰場畫面；
  - fd2_animate_spell_projectile_paths（0x22A7B）：法術彈道動畫。
  替身的呼叫順序兩邊要相同，所以「已有增益時顯示未命中、否則顯示數字」的分支逐目標被比對；顯示的數值與目標索引是替身的參數，不在比對之內，由靜態 review 對照（0x22A51-0x22A57、0x229D8-0x229DB）。
- 起始快照：CH02 的戰場起點（21 個單位，目標陣列用到的 0～7、0x14 都存在）。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x22A01 讀出後當陣列基底）。
- 回傳值：沒有（0x22BBE 的共用尾段不設定 EAX），`returns void`。

每章 8 × 16 = 128 次執行。

```emu
function fd2_cast_speed_boost_spell
returns void
snapshots 2
arg 0
arg 0,1,2,6,7,10,0x80000000,0xFFFFFFFF
arg buf
seed 0-15
patch buf2+0=01020304050601001407                     # targets: units 1..6, unit 1 again, units 0, 0x14, 7
patch data_fd2_battle_pending_xp_credit+0=f0ffffff    # pending XP near the 32-bit wrap
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x70=08ff000000    # unit 1: job 8 (no bonus), level 0xFF, timer 0
patch *data_fd2_battle_runtime_char_array_ptr+0x9c=f8fff1ff      # unit 1: hit 0xFFF8, evade 0xFFF1 (both wrap)
patch *data_fd2_battle_runtime_char_array_ptr+0xc0=0901000000    # unit 2: job 9 (first advanced), level 1, timer 0
patch *data_fd2_battle_runtime_char_array_ptr+0xec=64003200      # unit 2: hit 100, evade 50
patch *data_fd2_battle_runtime_char_array_ptr+0x110=1863000000   # unit 3: job 0x18 (last advanced), level 0x63, timer 0
patch *data_fd2_battle_runtime_char_array_ptr+0x13c=ffff0000     # unit 3: hit 0xFFFF, evade 0
patch *data_fd2_battle_runtime_char_array_ptr+0x160=1905000000   # unit 4: job 0x19 (past the advanced range), timer 0
patch *data_fd2_battle_runtime_char_array_ptr+0x1b0=100a000003   # unit 5: job 0x10, timer 3 (already buffed)
patch *data_fd2_battle_runtime_char_array_ptr+0x200=00140000ff   # unit 6: job 0, timer 0xFF (already buffed)
stub fd2_animate_spell_impact_per_target
stub fd2_animate_status_effect_overlay_flicker
stub fd2_show_miss_indicator
stub fd2_show_damage_number
stub fd2_composite_battle_frame
stub fd2_animate_spell_projectile_paths
```
