# 扣血動畫的逐次呼叫計數

`fd2_animate_combat_hit_with_hp_drain(attacker_idx, defender_idx, panel_pos_ptr)`（`src/anim/anicombt.c`，原版 0x1E856）是時序敏感的一般 C 函式：快速模式下電腦單位的一次物理攻擊，或防守方對它的一次反擊（唯一的呼叫者 `fd2_execute_ai_physical_attack`，0x155A9、0x1560E），每一擊之後逐段重畫防守方的 HP 條，每段只等 `delay(8)`（0x1E96B）。執行的路徑取決於攻擊次數（武器的特殊效果 0x1E8B1、亂數 0x1E8CF）、攻擊前後 HP 換算的段數（0x1E8FB-0x1E93B，比較在 0x1E940），以及防守方是否倒下（0x1E978）。

驅動：第 27 章的待命快照，單位的能力值與裝備都是快照中的真實資料。每次呼叫前寫入亂數種子 `data_fd2_shared_rng_seed`，取的都是遊戲中會出現的值：0x5885 是遊戲啟動後固定的種子（快照中也是它，由來見 [`program_info/battle.md`](../../program_info/battle.md#亂數產生器-rng)），其他三個由它依 0x4E893 推進得到；`fd2_advance_rng_state` 照常執行，依序供額外攻擊、命中、暴擊與傷害浮動使用。扣掉的 HP 延續到之後的呼叫。本函式與傷害計算都不檢查雙方的距離與是否敵對，所以敵方攻擊敵方的兩次（16 對 39、43）走的路徑與敵方攻擊我方相同；陣營只決定傷害計算最後要不要算經驗值（0x1EFD2-0x1EFE2）。

| 攻擊方、防守方 | 種子（前三個亂數 % 100） | 涵蓋的路徑 |
| --- | --- | --- |
| 1、39 | 0x033B（48、33、91） | 一擊命中，HP 條縮短 |
| 1、40 | 0xA649（1、22、73） | 額外攻擊（0x1E8D4）：兩擊，第二擊倒下 |
| 15、41 | 0x033B | 連擊武器（道具 0x47，0x1E8B6）：兩擊，第二擊倒下 |
| 4、42 | 0xA649 | 抽到額外攻擊，但防守方第一擊就倒下（0x1E978），第二擊不執行 |
| 16、0 | 0x5885（15、82、5） | 沒有命中、HP 全滿：只重畫滿格的那一次 |
| 16、39 | 0x5885 | 沒有命中、HP 不滿（第一次呼叫扣過）：起始段數小於結束段數，一段也不畫（0x1E940） |
| 16、43 | 0xCA7C（2、95、57） | 額外攻擊的兩擊都沒有命中、HP 全滿：滿格重畫兩次 |
| 31、2 | 0x033B | 敵方攻擊我方，一擊命中 |

八次呼叫合起來，本函式的每條指令與每個條件跳躍的兩個方向都走到。`fd2_render_combat_hp_bar_segments` 收到的段數是 1 到 70；段數是 0 的分支（0x1E7C2-0x1E7DD）沒有走到，因為本函式的結束段數最後加 1（0x1E93B），不會傳入 0。

替身與指紋：

| 函式 | 處理 | 理由 |
| --- | --- | --- |
| `delay` | `marker` | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT |
| `fd2_animate_attack_hit_sequence` | `stub` | 有自己的計數規格（`animate_attack_hit_sequence.md`），會配置記憶體與播音效；沒有回傳值，不寫本函式讀的狀態 |
| `fd2_blit_sheet_sprite_at_offset` | `stub` | 只把精靈畫到畫面上，呼叫它的 `fd2_render_combat_hp_bar_segments` 不讀回傳值 |
| `fd2_animate_combat_hit_with_hp_drain` | 指紋取前兩個參數的值與驅動呼叫的序號 | 兩邊的單位資料與種子相同，路徑由呼叫的序列決定（扣掉的 HP 會延續） |
| `fd2_render_combat_hp_bar_segments` | 指紋取三個參數的值與驅動呼叫的序號 | 目的位址由面板座標決定，段數決定分支（0x1E757、0x1E79E）與兩個迴圈的次數（0x1E788、0x1E7A9）；同時證明兩邊畫的是同一串段數 |

傷害計算 `fd2_execute_attack_damage_calculation` 與它呼叫的函式照常執行並計入，其中的 `delay` 同樣由替身代替。傷害計算只走到一部分：攻擊方會飛（0x1ED8C）、武器提高暴擊率（0x1EE1C-0x1EE24）、武器附加中毒（0x1EE32-0x1EEB9）、傷害小於 9（0x1EF8F、0x1EFA5）的情形與經驗值計算的部分分支（0x1EFE2、0x1EFF7、0x1F005）沒有走到。面板座標用 `data_fd2_battle_combat_panel_pos_pair` 第 0 筆，也就是遊戲中先攻的一方出手時傳入的那一筆（0x155A1；反擊時傳第 1 筆，0x15603）。快照中它是 0，所以寫入 (100, 50)；座標只決定畫在哪裡，不影響路徑。

原版的 `fd2_animate_combat_hit_with_hp_drain` 與 `fd2_execute_attack_damage_calculation` 各多一條進入共用尾段的 `JMP`（0x1E987、0x1F045），以 `epilogue` 不計數。

```timing
snapshots idle 27
marker delay
stub fd2_animate_attack_hit_sequence
stub fd2_blit_sheet_sprite_at_offset
set data_fd2_battle_combat_panel_pos_pair 0x64 0x00 0x00 0x00 0x32 0x00 0x00 0x00
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_animate_combat_hit_with_hp_drain 1 39 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_animate_combat_hit_with_hp_drain 1 40 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_animate_combat_hit_with_hp_drain 15 41 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_animate_combat_hit_with_hp_drain 4 42 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_animate_combat_hit_with_hp_drain 16 0 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_animate_combat_hit_with_hp_drain 16 39 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x7C 0xCA
call fd2_animate_combat_hit_with_hp_drain 16 43 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_animate_combat_hit_with_hp_drain 31 2 &data_fd2_battle_combat_panel_pos_pair
track fd2_animate_combat_hit_with_hp_drain arg0:v arg1:v drv
track fd2_render_combat_hp_bar_segments arg0:v arg1:v arg2:v drv
epilogue fd2_animate_combat_hit_with_hp_drain
epilogue fd2_execute_attack_damage_calculation
```
