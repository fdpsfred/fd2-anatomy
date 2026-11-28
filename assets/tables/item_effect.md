# data_fd2_battle_item_effect_table

`.object3 @ 0x602AD`，215 entries × 23 bytes = 4945 bytes（最後 1 byte 在 `0x615FD`）。entry 0（短劍）前 5 byte
`01 0A 00 5F 00` 可當定位 anchor。位址空間換算見 `assets/tables/_index.md`。

Ghidra type `item_effect[215]`（`/fd2/table`）；C struct `item_effect` 定義在 `src/include/table.h`。
Accessor `fd2_get_item_effect_entry(item_id)` @ 0x4E56C 回傳 `const item_effect *`，也就是
`&table[item_id]`（`item_id × 0x17 + 0x602AD`）；所有讀取都經由它，程式碼中「回傳指標 +k」就是
struct 的 +k。

## struct layout（23 B）

| offset | size | table.h 欄名 | 攻略縮寫 | 意義 |
|---|---|---|---|---|
| +0  | 1 | type | TY | 物品類型（`enum item_type`；裝備類 / 消耗品分類，見 `assets/items.md`）|
| +1  | 2 | ap | AP | 攻擊力增值（有號 i16 LE）|
| +3  | 2 | ht | HT | 命中率增值（有號 i16）|
| +5  | 2 | dp | DP | 防禦力增值（有號 i16）|
| +7  | 2 | ev | EV | 速度 / 迴避增值（有號 i16）|
| +9  | 1 | special_type | S1 | 附加屬性（`enum item_special_type`：02 = 中毒，03 = 雙擊，04 = 把機率加進暴擊率）|
| +10 | 1 | special_chance | S2 | 附加屬性機率 % |
| +11 | 1 | range_min | R1 | 最小攻擊距離 |
| +12 | 1 | range_max | R2 | 最大攻擊距離 |
| +13 | 1 | use_effect | K1 | 使用效果碼（`enum item_use_effect`；0 = 不能使用）|
| +14 | 2 | use_param | K2、K3 | 使用參數（數量或法術 ID），一個 16 位元欄位（i16 LE）|
| +16 | 1 | cast_range | K4 | 從使用者起算的施放距離，範圍代碼（與 `spell_effect.cast_range` 同一種編碼）；敵方 AI 在代碼 ≥ 0x10 時改以（代碼 − 0x10）步做直線掃描。表中的值是 0～4 與光束炮的 0x1F |
| +17 | 1 | target_side | K5 | 作用對象的隊伍篩選值（00 = 敵，01 = 己；不能使用的道具是 05，選不到任何單位）。只有敵方 AI 讀 |
| +18 | 1 | area | K6 | 以選定格為中心的影響範圍，範圍代碼（表中的值是 0、1、2 與光束炮的 4）|
| +19 | 2 | price | MM | 價格（u16 LE）；買價 = price，賣價 = price × 3 / 4 |
| +21 | 1 | player_target_side | — | 與 target_side 逐筆相同的隊伍篩選值；只有玩家的道具指令讀 |
| +22 | 1 | unknown_16 | — | 沒有任何程式讀取；215 筆都是 0 |

`type(+0)` 是裝備限制的比對鍵：`fd2_check_job_can_equip_item @ 0x1C1C3` 拿它去比對
`job_allowed_items` 表的白名單（見 `job_allowed_items.md`）。`price(+0x13)` 是商店買 / 賣
流程讀的價格欄（`src/ui_menu/shop.c`）。

## entry sample

| entry | bytes（節錄）| 解析 |
|---|---|---|
| 00 短劍 | `01 0A 00 5F 00 ...` | type=1 ap=10 ht=95 price=50 |
| 01 闊劍 | `01 14 00 5F 00 ...` | type=1 ap=20 ht=95 price=250 |

## 全 215 entries

數值見 `assets/items.md`。
