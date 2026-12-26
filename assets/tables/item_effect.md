# data_fd2_battle_item_effect_table

`.object3 @ 0x602AD`，215 筆 × 23 bytes = 4945 bytes，以道具編號（0x00..0xD6）為索引，最後 1 byte 在 0x615FD。
Ghidra 型別 `item_effect[215]`，struct `item_effect` 定義在 `src/include/table.h`，資料在 `src/table/btltab3.c`。
與檔案 offset 的換算見 [`_index.md`](_index.md)。

程式只經由 `fd2_get_item_effect_entry @ 0x4E56C` 讀這張表：傳入道具編號，回傳那一筆的指標（編號 × 0x17 + 0x602AD），
不檢查編號範圍。所以程式中「回傳指標 +k」就是下表的 +k。

## 欄位

| 位移 | 大小 | 欄名 | 攻略縮寫 | 意義 |
|---|---|---|---|---|
| +0 | 1 | type | TY | 道具類型，代碼見「道具類型」 |
| +1 | 2 | ap | AP | 裝備時加到攻擊力（int16） |
| +3 | 2 | ht | HT | 裝備時加到命中率（int16） |
| +5 | 2 | dp | DP | 裝備時加到防禦力（int16） |
| +7 | 2 | ev | EV | 裝備時加到迴避率（int16） |
| +9 | 1 | special_type | S1 | 武器的附加屬性，代碼見「附加屬性」 |
| +10 | 1 | special_chance | S2 | 附加屬性的機率 % |
| +11 | 1 | range_min | R1 | 武器的最小攻擊距離 |
| +12 | 1 | range_max | R2 | 武器的最大攻擊距離 |
| +13 | 1 | use_effect | K1 | 使用效果，代碼見「使用效果」；0 表示不能使用 |
| +14 | 2 | use_param | K2、K3 | 使用效果的參數，是數量或法術編號（int16） |
| +16 | 1 | cast_range | K4 | 使用時從使用者起算的距離，範圍代碼 |
| +17 | 1 | target_side | K5 | 使用對象的隊伍篩選值，只有 AI 讀 |
| +18 | 1 | area | K6 | 以選定的格為中心的影響範圍，範圍代碼 |
| +19 | 2 | price | MM | 買價（uint16）；賣價是買價 × 3 / 4，捨去小數 |
| +21 | 1 | player_target_side | — | 使用對象的隊伍篩選值，只有玩家的道具指令讀；每一筆都與 target_side 相同 |
| +22 | 1 | unknown_16 | — | 沒有程式讀取，每一筆都是 0，見 [cut_content/items.md 的 C094](../../cut_content/items.md#c094-道具資料最後一個全部是-0-的欄位) |

### 道具類型

| type | 常數 | 種類 | 道具編號 |
|---|---|---|---|
| 0x01 | `ITEM_TYPE_SWORD` | 刀劍；另有雷神鞭、怪物的火燄、冰燄、黑暗波，以及沒有正式名稱的編號 | 00-13, 63, 67, 6A-7A, 7D-7E |
| 0x03 | `ITEM_TYPE_SPEAR` | 槍矛 | 14-1F |
| 0x04 | `ITEM_TYPE_AXE` | 斧鎚 | 20-2B |
| 0x05 | `ITEM_TYPE_BOW` | 弓 | 2C-33, 61-62, 68 |
| 0x06 | `ITEM_TYPE_STAFF` | 棍杖 | 34-3D, 65 |
| 0x07 | `ITEM_TYPE_CLAW` | 爪與指環 | 3E-47, 69 |
| 0x08 | `ITEM_TYPE_MECH_ARM` | 機械手臂 | 48-4B |
| 0x09 | — | 光束劍 | 4C |
| 0x0A | — | 狙擊槍 | 4D |
| 0x0B | — | 光束槍 | 4E |
| 0x0C | — | 光束炮 | 4F |
| 0x0D | — | 拳頭 | 50 |
| 0x0E | — | 利爪 | 51 |
| 0x0F | — | 觸手 | 52 |
| 0x10 | — | 巨岩手臂 | 53 |
| 0x11 | — | 激水炮 | 54 |
| 0x12 | — | 風牙斬 | 55 |
| 0x13 | — | 魔燄波 | 56 |
| 0x14 | — | 空雷震 | 57 |
| 0x15 | `ITEM_TYPE_CLOTHES` | 布衣類，另有巨岩鎧、魔岩鎧 | 7B, 7F-83, BB |
| 0x16 | `ITEM_TYPE_LEATHER_ARMOR` | 皮甲類 | 84-8F |
| 0x17 | `ITEM_TYPE_MAIL_ARMOR` | 鎖甲與鱗甲 | 90-9B |
| 0x18 | `ITEM_TYPE_PLATE_ARMOR` | 鎧甲 | 7C, 9C-A3 |
| 0x19 | `ITEM_TYPE_ROBE` | 袍 | A4-AB, BD-BE |
| 0x1A | `ITEM_TYPE_MARTIAL_WEAR` | 武道服類 | AC-B1, BC |
| 0x1B | `ITEM_TYPE_MECH_ARMOR` | 機械裝甲 | B2-B5, BF |
| 0x1C | — | 硬皮、青色硬皮 | B6-B7 |
| 0x1D | — | 龍鱗 | B8 |
| 0x1E | — | 勒皮 | B9 |
| 0x1F | — | 虛無護甲 | BA |
| 0x20 | `ITEM_TYPE_CONSUMABLE` | 消耗品 | 5E-60, 66, C0-C8, CE-CF |
| 0x21 | `ITEM_TYPE_GEM` | 寶石 | C9-CC |
| 0x22 | `ITEM_TYPE_SPECIAL` | 轉職與劇情道具，以及五種「之眼」 | 58-5D, 64, CD, D0-D6 |

- 0x14 以下是武器，0x15..0x1F 是防具，0x20 以上不是裝備。
- 職業能不能裝備，是由 `fd2_check_job_can_equip_item @ 0x1C1C3` 拿 `type` 比對該職業的可裝備類型，見
  [`job_allowed_items.md`](job_allowed_items.md)。
- 尋找單位目前裝備的武器或防具時不看 `type`：`fd2_find_equipped_item_by_kind @ 0x1B83D` 的第 2 個參數是 0 就找
  道具編號小於 0x80 的裝備（武器），不是 0 就找 0x80 以上的裝備（防具）。

### 附加屬性

| special_type | 常數 | 效果 |
|---|---|---|
| 0 | — | 沒有 |
| 2 | `ITEM_SPECIAL_POISON` | 攻擊時有 `special_chance`% 的機率讓對方中毒 2～5 回合，沒有打中也可能中毒 |
| 3 | `ITEM_SPECIAL_DOUBLE_ATTACK` | 連續攻擊兩次，不看 `special_chance` |
| 4 | `ITEM_SPECIAL_CRIT_BONUS` | 把 `special_chance` 加到攻擊者的暴擊率 |

傷害計算的完整順序見 [`program_info/battle.md`](../../program_info/battle.md)。

### 使用距離、範圍與對象

`cast_range` 與 `area` 的範圍代碼和法術表相同，見 [`spell_effect.md`](spell_effect.md) 的「範圍代碼」。
`cast_range` 是 0..4，只有光束炮是 0x1F，也就是直線 15 格；`area` 是 0..2，只有光束炮是 4。

- 玩家用光束炮時，在自己所在的橫列或直行上、15 格以內選一格，影響那一格周圍 4 步內的敵人。
- AI 用光束炮時不看 `area` 與 `target_side`，而是選一個方向，影響那條直線 15 格內所有不屬於敵方的單位
  （`fd2_ai_score_item_use @ 0x1567E`、`fd2_execute_ai_item_use @ 0x15055`）。

`target_side` 與 `player_target_side` 都以我方使用者來看：

| 值 | 對象 |
|---|---|
| 0 | 敵方（隊伍 0） |
| 1 | 敵方以外的隊伍，也就是友軍與我方 |
| 5 | 選不到任何單位；`use_effect` 是 0 的道具都是這個值，能使用的道具都不是 |

敵方的 AI 使用道具時會反過來：0 變成 1，其他值都變成 0。友軍的 AI 照原值使用。

## 使用效果

`fd2_apply_use_effect_dispatch @ 0x20C6F` 依 `use_effect` 執行效果。0x01..0x04 沒有道具使用，也沒有對應的處理。

| use_effect | 常數 | 效果 | use_param | 用完後 | 道具 |
|---|---|---|---|---|---|
| 0x05 | `USE_EFFECT_HEAL_HP` | 恢復 HP | 恢復量基礎值 | 消失 | 修理套件、藥草、回復劑、再生藥、神聖之水 |
| 0x06 | `USE_EFFECT_CURE_POISON` | 解除中毒，並恢復 9 HP | 不使用 | 消失 | 解毒劑 |
| 0x07 | `USE_EFFECT_CURE_PARALYSIS` | 解除麻痺，並恢復 9 HP | 不使用 | 消失 | 退麻劑 |
| 0x08 | `USE_EFFECT_RAISE_AP` | 永久提高基本攻擊力 | 增加量 | 消失 | 力量藥水 |
| 0x09 | `USE_EFFECT_RAISE_DP` | 永久提高基本防禦力 | 增加量 | 消失 | 耐力藥水 |
| 0x0A | `USE_EFFECT_RAISE_DX` | 永久提高基本 DX | 增加量 | 消失 | 速度藥水 |
| 0x0B | `USE_EFFECT_RESTORE_MP` | 恢復 MP；對 MP 上限是 0 的單位無效 | 恢復量基礎值 | 消失 | 魔法水、水晶粒 |
| 0x0C | `USE_EFFECT_DX_UP` | 命中率與迴避率各加 15，持續 2～5 回合 | 不使用 | 保留 | 星之眼 |
| 0x0D | `USE_EFFECT_HEAL_HP_KEEP_ITEM` | 恢復 HP | 恢復量基礎值 | 保留 | 光之斧、力之杖、光之杖、光之眼 |
| 0x0E | `USE_EFFECT_PARALYZE` | 50% 機率造成 9 點傷害並麻痺 2～5 回合 | 不使用 | 保留 | 暗之眼 |
| 0x0F | `USE_EFFECT_DP_UP` | 防禦力加上目前值的 15% 再加 1，持續 2～5 回合 | 不使用 | 保留 | 冰之眼 |
| 0x10 | `USE_EFFECT_AP_UP` | 攻擊力加上目前值的 15% 再加 1，持續 2～5 回合 | 不使用 | 保留 | 火之眼 |
| 0x11 | `USE_EFFECT_RAISE_HP_MAX` | 永久提高 HP 上限 | 增加量 | 消失 | 生命之實 |
| 0x12 | `USE_EFFECT_RAISE_MP_MAX` | 永久提高 MP 上限 | 增加量 | 消失 | 魔力水晶 |
| 0x13 | `USE_EFFECT_RAISE_MOVE_RANGE` | 永久提高移動力 | 增加量 | 消失 | 風精之羽 |
| 0x14 | `USE_EFFECT_SPELL_DAMAGE` | 攻擊法術的傷害 | 法術編號 | 保留 | 炎龍劍、魔法杖、龍之杖 |
| 0x15 | `USE_EFFECT_FLASH_SPELL_DAMAGE` | 與 0x14 相同，只有動畫不同 | 法術編號 | 保留 | 戰神戟、閃電鎚、風神弓、雷神鞭 |
| 0x16 | `USE_EFFECT_SILENCE` | 50% 機率造成 9 點傷害並封咒 2～5 回合 | 不使用 | 保留 | 封咒杖 |
| 0x17 | `USE_EFFECT_TELEPORT` | 把一個單位傳送到選定的格 | 不使用 | 保留 | 傳送法杖 |
| 0x18 | `USE_EFFECT_BEAM_SPELL_DAMAGE` | 與 0x14 相同，只有 AI 的評分不同（見 [known_bugs.md](../../program_info/known_bugs.md)） | 法術編號 | 保留 | 光束炮 |

- **恢復量**：HP 與 MP 都是基礎值的 90% 加上 0～9.9% 的隨機量，不超過上限。0x06 與 0x07 的基礎值固定是 10，
  算出來一定是 9；沒有中毒或麻痺的單位不會恢復 HP，但道具一樣會消失。
- **永久提高**：只加在第一個對象身上，沒有上限檢查。
- **暫時提高**（0x0C、0x0F、0x10）：對象已經有同一種狀態時無效，不會疊加。
- **麻痺與封咒**：對象已經有同一種狀態，或職業是機兵、？？？時一定無效。傷害不會讓 HP 低於 0。
- **攻擊法術**：命中率與威力都取自 `use_param` 指定的法術，不扣使用者的 MP；公式見
  [`program_info/battle.md`](../../program_info/battle.md) 的「法術傷害公式」。
- **傳送法杖**：玩家使用時，使用者必須是希爾法，而且 MP 上限至少 20，否則不會生效。使用後扣掉傳送術的 20 MP，
  但不檢查目前的 MP 夠不夠。
- AI 只替 0x05、0x0D、0x14、0x15、0x18 評分，其他效果一律是 0 分，評分方式見
  [`program_info/battle.md`](../../program_info/battle.md)。

## 數值

各道具的攻防加成與效果見 [`assets/items.md`](../items.md)，全部 215 筆的原始數值在 `src/table/btltab3.c`。
