# fd2_execute_reactivate_spell_id_25

判斷者：agent

## 輸入

- 第 1 個參數（施法者索引）：0、3。本體把它傳給 fd2_deduct_caster_mp（0x22C29，照常執行，扣該單位的 `mp_current`），並推給兩個不讀它的動畫函式（換成替身）；兩個值檢查扣 MP 的對象跟著參數走。
- 第 2 個參數（目標數，0x22C5F 的 `CMP EBX,EDI` 加 `JGE`，有號）：0、1、2、6、7、10、0x80000000、0xFFFFFFFF。0 檢查迴圈零次；負值（0x80000000、0xFFFFFFFF）檢查有號比較讓迴圈一次都不跑；7 讓第 7 項（單位 1 第二次出現）遇到自己剛清掉的已行動位元；10 走完整個目標陣列。
- 第 3 個參數（目標索引 byte 陣列位址，0x22C63 的 `MOVZX ECX,byte [ESI+EBX]`）：測試緩衝區 `buf2`，內容 1、2、3、4、5、6、1、0、0x14、7。呼叫者傳的是目標索引陣列的位址，函式只逐 byte 讀它，所以以緩衝區代替不改變受測的計算。
- 單位資料：函式讀加寫 `flags`（0x22C79 的 `TEST`、0x22C7F 的 `AND`），讀 `level`（0x22C83）、`job_id`（0x22C87）。單位 1～6 每次執行前以 `patch` 改寫，涵蓋每個邊界；單位 0、7、0x14 用快照的值：
  - `flags` 0x80（只有已行動位元）、0xFF 與 0x81（清除後其他位元要保留）、0xC0（已行動）、0x7F 與 0（未行動：顯示未命中，0x22C7D）；
  - 職業 8、9、0x18、0x19（0x22C8E 的 `JLE` 與 0x22C93 的 `JGE`，有號）與 0x10、0；
  - 等級 0xFF（加 30 後乘 8 仍在 32 位元內）、1。
- 全域：`data_fd2_battle_pending_xp_credit`（0x22C9B 讀加寫），每次執行前設成 0xFFFFFFF0，檢查 32 位元環繞。`data_fd2_battle_spell_aoe_count_and_fx_queue_idx` 由函式在 0x22C19 歸 0，不需設定。
- 亂數：函式與照常執行的 callee 都不抽亂數，不設定種子。
- 照常執行的 callee：fd2_deduct_caster_mp（0x22C29，只讀法術效果表、寫施法者的 `mp_current`）與 fd2_show_miss_indicator（0x22C56，只依單位座標與戰場視窗寫浮動數字佇列與佇列長度）。後者照常執行，佇列長度在收尾（0x22CAD）決定要不要呼叫投射路徑動畫，所以兩個分支都被比對；CH02 的單位有在視窗內與視窗外的。
- 替身（都是畫面與音效的過場，不寫受測函式讀寫的任何位置，也不回傳受測函式用到的值）：
  - fd2_animate_spell_impact_per_target（0x22C39）：逐畫格畫出命中特效並等待；
  - fd2_animate_status_effect_overlay_flicker（0x22C49）：狀態特效的閃爍動畫；
  - fd2_composite_battle_frame（0x22CA5）：合成並送出戰場畫面；
  - fd2_animate_spell_projectile_paths（0x22CB6）：畫出佇列中的浮動標記。
  替身的呼叫順序兩邊要相同，所以佇列長度不為 0 時才呼叫投射路徑動畫的條件被比對。
- 起始快照：CH02 的戰場起點（21 個單位，目標陣列用到的 0～7、0x14 都存在）。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x22C72 讀出後當陣列基底）。
- 回傳值：沒有（0x22CBB-0x22CBE 不設定 EAX），`returns void`。

每章 2 × 8 = 16 次執行。

```emu
function fd2_execute_reactivate_spell_id_25
returns void
snapshots 2
arg 0,3
arg 0,1,2,6,7,10,0x80000000,0xFFFFFFFF
arg buf
patch buf2+0=01020304050601001407                     # targets: units 1..6, unit 1 again, units 0, 0x14, 7
patch data_fd2_battle_pending_xp_credit+0=f0ffffff    # pending XP near the 32-bit wrap
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x55=80      # unit 1: flags acted only
patch *data_fd2_battle_runtime_char_array_ptr+0x70=08ff    # unit 1: job 8 (no bonus), level 0xFF
patch *data_fd2_battle_runtime_char_array_ptr+0xa5=ff      # unit 2: flags all bits
patch *data_fd2_battle_runtime_char_array_ptr+0xc0=0901    # unit 2: job 9 (first advanced), level 1
patch *data_fd2_battle_runtime_char_array_ptr+0xf5=81      # unit 3: flags acted + bit 0
patch *data_fd2_battle_runtime_char_array_ptr+0x110=1863   # unit 3: job 0x18 (last advanced), level 0x63
patch *data_fd2_battle_runtime_char_array_ptr+0x145=7f     # unit 4: flags all but acted (miss)
patch *data_fd2_battle_runtime_char_array_ptr+0x160=1905   # unit 4: job 0x19 (past the advanced range)
patch *data_fd2_battle_runtime_char_array_ptr+0x195=00     # unit 5: flags 0 (miss)
patch *data_fd2_battle_runtime_char_array_ptr+0x1b0=100a   # unit 5: job 0x10, level 10
patch *data_fd2_battle_runtime_char_array_ptr+0x1e5=c0     # unit 6: flags acted + bit 6
patch *data_fd2_battle_runtime_char_array_ptr+0x200=0014   # unit 6: job 0, level 0x14
stub fd2_animate_spell_impact_per_target
stub fd2_animate_status_effect_overlay_flicker
stub fd2_composite_battle_frame
stub fd2_animate_spell_projectile_paths
```
