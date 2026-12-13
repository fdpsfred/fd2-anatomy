# fd2_cast_ap_boost_spell

判斷者：agent

## 輸入

- 第 1 個參數（施法者索引）：0。函式只把它原樣推給兩個動畫函式（0x22740、0x22756），兩者都換成替身，所以取值不影響結果。
- 第 2 個參數（目標數，有號）：0～42、0x80000000、0xFFFFFFFF。迴圈以 `CMP EBP,[ESP+0x24]`／`JGE` 有號比較（0x2276F），0 與負數都是 0 次；1～21 逐一涵蓋 CH02 的每個單位，22～42 讓同一批單位第二次被施法，這時計時已不為 0，走未命中分支（0x227BA）。浮動數字佇列每個目標用 4 格，42 個目標最多 168 格，在佇列容量 200 之內。
- 第 3 個參數（目標索引 byte 陣列）：測試緩衝區 `buf2`，內容是 0～20 兩次（`buf2+0`～`buf2+0x29`）。函式以 `MOVZX` 讀每一項乘 0x50 加到 `data_fd2_battle_runtime_char_array_ptr`（0x2277D-0x22791），呼叫者傳的是戰場單位索引陣列，函式只以 byte 讀它，所以以緩衝區代替不改變受測的計算。
- 單位資料：函式讀 `level`（0x22793）、`job_id`（0x2279B）、`status_turns[STATUS_AP_UP]`（0x227AE）、`ap`（0x227D3），寫 `status_turns[STATUS_AP_UP]`（0x227D0）與 `ap`（0x22806）。單位 1～7 每次執行前以 `patch` 改寫，涵蓋每個邊界：
  - 職業 8、9、0x18、0x19（0x2279B 一帶的 `JLE` 與 `JGE`，有號）配上等級 0xFF、1、0x32、0x14；
  - ap 0xFFFF（增加量 9831，16 位元加法進位丟掉）、0（增加量 1）、20（1.0 + 20 × 0.15 落在整數 4 附近，檢查截斷）、0x8000、7（1.05 截斷成 2）、0x6666；
  - 單位 6 的計時起始為 3：第一次就走未命中分支，不抽亂數、不加經驗值。
- 亂數：每次執行前把種子設成 0～15（每個套用增益的目標在 0x227BC 抽一次）。
- 全域：`data_fd2_battle_spell_aoe_count_and_fx_queue_idx` 每次執行前寫成 0（兩個法術呼叫者與召喚、道具路徑在呼叫前都把它設成 0），fd2_show_damage_number 與 fd2_show_miss_indicator 照常執行、寫入浮動數字佇列並增加它，這些寫入都比對；`data_fd2_battle_pending_xp_credit`（0x22810 讀加寫）用快照的值。
- 替身（四個都是畫面、等待與音效的過場，不寫受測函式讀寫的單位欄位、佇列與經驗值）：
  - fd2_animate_spell_impact_per_target（0x22740）：逐格畫法術命中動畫、等 BIOS tick、播音效；
  - fd2_animate_status_effect_overlay_flicker（0x22756）：配置快照、畫剪影並閃爍、等 BIOS tick、播音效；
  - fd2_composite_battle_frame（0x2281D，與 fd2_cast_ap_boost_spell 共用的收尾）：合成戰場畫面；
  - fd2_animate_spell_projectile_paths（0x22825，同上）：播放佇列中的浮動數字並等待。替身的呼叫順序兩邊要相同。
- 起始快照：CH02 與 CH20 的戰場起點；兩章的單位 0、8～20 用快照的值。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x2278B 讀出後當陣列基底）。沒有回傳值，`void`。

每章 45 × 16 = 720 次執行。

```emu
function fd2_cast_ap_boost_spell
returns void
snapshots 2,20
arg 0
arg 0-42,0x80000000,0xFFFFFFFF
arg buf
seed 0-15
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch data_fd2_battle_spell_aoe_count_and_fx_queue_idx+0=00000000
patch buf2+0=000102030405060708090a0b0c0d0e0f1011121314000102030405060708090a0b0c0d0e0f1011121314
patch *data_fd2_battle_runtime_char_array_ptr+0x70=08ff        # unit 1: job 8 (no bonus), level 0xFF
patch *data_fd2_battle_runtime_char_array_ptr+0x98=ffff        # unit 1: ap 0xFFFF, the sum wraps
patch *data_fd2_battle_runtime_char_array_ptr+0x72=00          # unit 1: timer 0
patch *data_fd2_battle_runtime_char_array_ptr+0xc0=0901        # unit 2: job 9 (first advanced), level 1
patch *data_fd2_battle_runtime_char_array_ptr+0xe8=0000        # unit 2: ap 0, bonus 1
patch *data_fd2_battle_runtime_char_array_ptr+0xc2=00
patch *data_fd2_battle_runtime_char_array_ptr+0x110=1832       # unit 3: job 0x18 (last advanced)
patch *data_fd2_battle_runtime_char_array_ptr+0x138=1400       # unit 3: ap 20
patch *data_fd2_battle_runtime_char_array_ptr+0x112=00
patch *data_fd2_battle_runtime_char_array_ptr+0x160=1914       # unit 4: job 0x19 (past the advanced range)
patch *data_fd2_battle_runtime_char_array_ptr+0x188=0080       # unit 4: ap 0x8000
patch *data_fd2_battle_runtime_char_array_ptr+0x162=00
patch *data_fd2_battle_runtime_char_array_ptr+0x1d8=0700       # unit 5: ap 7, 1.05 truncates to 2
patch *data_fd2_battle_runtime_char_array_ptr+0x1b2=00
patch *data_fd2_battle_runtime_char_array_ptr+0x202=03         # unit 6: timer already running
patch *data_fd2_battle_runtime_char_array_ptr+0x250=1000       # unit 7: job 0x10, level 0
patch *data_fd2_battle_runtime_char_array_ptr+0x278=6666       # unit 7: ap 0x6666
patch *data_fd2_battle_runtime_char_array_ptr+0x252=00
stub fd2_animate_spell_impact_per_target
stub fd2_animate_status_effect_overlay_flicker
stub fd2_composite_battle_frame
stub fd2_animate_spell_projectile_paths
```
