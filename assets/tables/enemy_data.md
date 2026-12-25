# data_fd2_battle_enemy_data_table

`.object3 @ 0x61AF9`，68 筆，每筆 10 bytes，共 680 bytes，是單位編號 0x44～0x87 的種族、職業與每等級的能力係數。型別是
`enemy_data[68]`，struct 定義在 `src/include/table.h`，資料在 `src/table/btltab3.c`。緊接在表後的 0x61DA1 是
`data_fd2_battle_character_base_table`。與檔案 offset 的換算見 [`_index.md`](_index.md)。

單位的名稱與數值列在 [`assets/enemies.md`](../enemies.md)。

## 欄位

| offset | size | 欄位 | 內容 |
|---|---|---|---|
| +0 | 1 | `race_id` | 種族，見 [`assets/races.md`](../races.md) |
| +1 | 1 | `job_id` | 職業，見 [`assets/jobs.md`](../jobs.md) |
| +2 | 2 | `hp_per_level` | 每等級的 HP，無號 16 位元 |
| +4 | 1 | `mp_per_level` | 每等級的 MP |
| +5 | 1 | `ap_per_level` | 每等級的 AP，不含裝備 |
| +6 | 1 | `dp_per_level` | 每等級的 DP，不含裝備 |
| +7 | 1 | `dx_per_level` | 每等級的 DX |
| +8 | 1 | `move_range` | 移動力 |
| +9 | 1 | `exp_per_level` | 每等級的經驗值，打這個單位得到的經驗值由它算出 |

攻略本的縮寫依序是 RA（`race_id`）、CL（`job_id`）、HP、MP、AP、DP、DX、MV（`move_range`）、EX（`exp_per_level`）。

名稱以 `_per_level` 結尾的欄位都是係數，要乘上單位的等級才是實際數值。其餘三欄在單位出場時原樣複製，與等級無關。

`job_id` 除了一般的職業，還有兩個特別的編號：索引 0x41～0x43（女村民、男村民、卡納恩三世）是 0x1B，職業名稱頁是
空白；索引 0x35（沼澤怪物）是 0x1C，職業名稱頁是「？？？」。

`move_range` 是 0 的單位有四個：火龍（索引 0x24）、雷龍（0x25）、光束砲座（0x2D）、暗黑龍（0x3B）。

## 索引

索引是單位編號減 0x44（`UNIT_ID_BASE`）。取得一筆的函式是 `fd2_get_enemy_data_entry @ 0x4E4FF`，它不檢查範圍；
四個呼叫者都先確認編號不小於 0x44。編號小於 0x44 的角色不用這張表，出場數值取自
[`character_base.md`](character_base.md) 與 [`character_growth.md`](character_growth.md)。

## 讀取端

| 函式 | 索引的來源 | 用途 |
|---|---|---|
| `fd2_init_runtime_char_for_battle @ 0x10C50` | 出場紀錄的 `char_id` | 單位出場時讀 +0～+8，算出初始數值 |
| `fd2_apply_damage_and_award_xp @ 0x1C81F` | 目標的 `form_id` | 讀 `exp_per_level`，計算法術等非物理攻擊傷害的經驗值 |
| `fd2_execute_attack_damage_calculation @ 0x1ECC7` | 目標的 `form_id` | 讀 `exp_per_level`，計算物理攻擊的經驗值 |
| `fd2_calculate_combat_hit_outcome @ 0x29F72` | 目標的 `form_id` | 讀 `exp_per_level`，計算物理攻擊的經驗值 |

出場數值與經驗值的算法、移動力的用途見 [`program_info/battle.md`](../../program_info/battle.md) 的「出場數值 pipeline」。

## 範例

索引 0（單位 0x44，友軍的士兵）的 10 bytes 是 `01 02 12 00 00 05 02 01 04 1E`：種族 1、職業 2、HP 係數 18、MP 係數 0、
AP 係數 5、DP 係數 2、DX 係數 1、移動力 4、經驗值係數 30。第 1 章的友軍士兵是 2 級，所以出場時
HP 是 36、MP 是 0，不含裝備的 AP 是 10、DP 是 4，DX 是 2，移動力是 4。
