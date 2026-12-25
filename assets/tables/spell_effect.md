# data_fd2_battle_spell_effect_table

`.object3 @ 0x619FD`，36 筆 × 7 bytes = 252 bytes，以法術編號（0x00..0x23）為索引。Ghidra 型別
`spell_effect[36]`，struct `spell_effect` 定義在 `src/include/table.h`，資料在 `src/table/btltab3.c`。
第一筆（火炎術）的前 4 個 byte `32 00 5A 05` 在 `FD2.EXE` 中只出現一次，可以用來定位這張表。與檔案 offset
的換算見 [`_index.md`](_index.md)。

表結束於 0x61AF9，緊接著就是 `data_fd2_battle_enemy_data_table`，中間沒有填充。

程式只經由 `fd2_get_spell_effect_entry @ 0x4E516` 讀這張表：傳入法術編號，回傳那一筆的指標，不檢查編號範圍。

## 欄位

| 位移 | 大小 | 欄名 | 攻略縮寫 | 意義 |
|---|---|---|---|---|
| +0 | 2 | damage | DA | 攻擊法術的威力或恢復法術的恢復量，是計算的基礎值（uint16）；沒有抗性時，實際結果是它的 90% 到 99.9% |
| +2 | 1 | hit_rate | HT | 命中率 % |
| +3 | 1 | cast_range | DS | 施放距離，範圍代碼；0 表示以施法者為中心，玩家不必選格 |
| +4 | 1 | area | RN | 以選定的格為中心的影響範圍，範圍代碼 |
| +5 | 1 | mp_cost | MP | 消耗法力 |
| +6 | 1 | target_side | WH | 目標的隊伍篩選值，以我方施法者來看 |

### damage 與 hit_rate

- 攻擊法術由 `fd2_calc_magic_damage @ 0x1C75E` 讀 `damage` 與 `hit_rate`，公式見
  [`program_info/battle.md`](../../program_info/battle.md) 的「法術傷害公式」，職業的魔法抗性見
  [`job_magic_resist.md`](job_magic_resist.md)。`hit_rate` 只有這個函式讀。
- 治療術、回復術、再生術、神恩術由 `fd2_apply_heal_spell_to_target @ 0x1C8ED` 讀 `damage` 當恢復量，不判定命中，
  表中的 `hit_rate` 都是 0。
- 敵方與友軍的 AI 也以 `damage` 估算能否擊倒目標，並在分數相同時用它決定選哪個法術。

有些法術的效果不取自這兩欄：

| 法術 | 表中的值 | 實際使用的值 |
|---|---|---|
| 毒擊術、麻庳術 | damage 10、hit_rate 50 | `fd2_cast_status_inflict_spell @ 0x22D1B` 的常數：機率 50%、傷害基礎值 10 |
| 封咒術 | 都是 0 | 與毒擊術、麻庳術相同 |
| 暗邪鬼 | 都是 0 | 依序施加中毒、封咒、麻痹，各自使用同一組常數 |
| 風妖精 | 都是 0 | `fd2_execute_summon_spell_cast @ 0x27FC9` 的常數：恢復量基礎值 800 |
| 破龍擊、淒煌斬、熾炎刀、音速刃 | 都是 0 | `fd2_execute_special_attack_skill @ 0x276EC` 以施法者的 AP 計算，不判定命中 |

### 範圍代碼

`cast_range` 與 `area` 用同一種代碼，由 `fd2_compute_aoe_targets @ 0x14818` 解讀：

- 小於 0x10：從中心格向外走的步數上限，每一種地形都算 1 步。
- 0x10 以上：以中心格為準的十字形（同一橫列與同一直行），長度是代碼減 0x10。只有音速刃的 `cast_range` 用到，
  值是 0x14，也就是直線 4 格。

`cast_range` 是 0 的法術有碎岩術、地震術、裂地術、熾炎刀，和沒有名稱的 0x1F。前三個的 `area` 是 5、7、9，是全表
最大的三個值；其他法術的 `area` 都不超過 3。

兩個例外：

- 玩家施放音速刃時不看 `area`，而是收集從施法者往選定格那條直線上的敵人。
- AI 評估法術時（`fd2_ai_score_offensive_spell @ 0x1598A`）把整個 `cast_range` 當步數，不分直線。音速刃因此會被
  當成 20 步，但 AI 給它的分數一律是 0，所以不會施放。

### target_side

| 值 | 目標 | 法術 |
|---|---|---|
| 0 | 敵方（隊伍 0） | 表中其餘的法術 |
| 1 | 敵方以外的隊伍，也就是友軍與我方 | 0x0D..0x15、行動術、風妖精、破壞神 |
| 3 | 只限我方（隊伍 2） | 傳送術 |

- 敵方的 AI 施法時會反過來：0 變成 1，其他值都變成 0。友軍的 AI 照原值使用。
- 玩家施放 `cast_range` 是 0 的法術時，程式固定以敵方為目標，不讀這一欄；這些法術的值本來就是 0。

## 數值

各法術的數值見 [`assets/spells.md`](../spells.md)。編號 0x1F 沒有名稱，內容與熾炎刀（0x1D）完全相同。
