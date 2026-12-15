# params_spell_spelleff
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 28 筆必要候選都是推入 src/spell/spelleff.c 中法術效果函式的立即數，分兩類：27 筆是法術編號（退回 `consts_spell_id`），1 筆是風妖精群體治療的基礎治療量（本單位認領，新增一個常數）。本單位沒有全域、沒有 Ghidra 資料項目，followups.tsv 沒有線索。

### 法術編號：退回 consts_spell_id

27 筆都是 `PUSH imm8`，逐筆核對推入順序後確定是被呼叫函式的法術編號參數：

- fd2_apply_use_effect_dispatch（0x20C6F）：0x20D05 `PUSH 0x14`、0x20D4E `PUSH 0x15`（經 0x20D50 `JMP 0x20D07`）是 0x20D0E `CALL 0x22AF6`（fd2_cast_status_cure_spell）的第 2 個參數（其前推入的是 0x25／0x26 的狀態位移、目標陣列 EBP、目標數，其後 0x20D07 推入施法者）；0x20E7E `PUSH 0x1B` 是 0x20E87 `CALL 0x22D1B`（fd2_cast_status_inflict_spell）的第 2 個參數；0x20D57（0x11）、0x20D84（0x12）、0x20D9E（0x13）、0x20ED5、0x20EF2（0xD）是最先推入、經 0x20D6A 共用尾段在 0x20D72 `CALL 0x21082` 的第 7 個參數，0x20F2D（0x13）是 0x20F4B `CALL 0x21082` 的第 7 個參數。fd2_apply_item_stat_modifier_with_anim（0x21082）把第 7 個參數（0x21096／0x210AB `PUSH [ESP+0x28]`）當第 2 個參數交給 0x1C4CC 與 0x1C2DA 兩個動畫函式，與 fd2_cast_group_hp_heal_spell 0x211BC／0x211CC 推入法術編號 0xD 的位置相同，所以是法術編號。
- fd2_cast_spell_14_dispatch／15／16／1a／1b：0x22A99（0x14）、0x22BDA（0x15，0x22BDC `JMP 0x22A9B`）是 0x22A9F `CALL 0x22AA8`（fd2_apply_status_effect_with_anim）的第 2 個參數；0x22BF5（0x16）、0x22CD3（0x1A，0x22CD5 `JMP 0x22BF7`）、0x22E55（0x1B，0x22E57 `JMP 0x22BF7`）是 0x22BFB `CALL 0x22CDA`（fd2_cast_status_inflict_spell_wrapper）的第 2 個參數。
- fd2_execute_summon_spell_cast（0x28586 起）：0x28586 `PUSH 0x20` 是 0x28594 `CALL 0x2111A`（fd2_apply_attack_spell_damage）最先推入的第 4 個參數，0x2111A 把它（0x2112C `MOV EBP,[ESP+0x20]`）當第 2 個參數交給 0x1C4CC、0x1CAC7 與 fd2_calc_magic_damage（0x2116E `PUSH EBP`、0x21176 `CALL 0x1C75E`）；0x2865E（0x1A）、0x28680（0x16）、0x286A2（0x1B）是 0x28664、0x28686、0x286A8 `CALL 0x22D1B` 的第 2 個參數。
- fd2_spell_handler_id_0～8：0x21218（0）、0x2135D（1）、0x21376（2）、0x2138F（3）、0x214A6（8）推入後由 0x2121A 推入施法者、0x2121E `CALL 0x21227`（fd2_execute_offensive_targeted_spell）；0x213A8（4）、0x2145B（5）、0x21474（6）、0x2148D（7）推入後由 0x213AA 推入施法者、0x213AE `CALL 0x213B7`（fd2_execute_offensive_full_screen_flash_spell）。兩者都是第 2 個參數，即法術編號。

它們是法術編號列舉的值，`src/` 還沒有這個列舉；單位清單中已有 `consts_spell_id`（法術編號的常數），與 params_anim_anispell、params_battle_battle 已審核的處理相同，一律退回該單位，本單位不定義法術常數。

### 風妖精的群體治療量：新增 enum summon_spell_rule

fd2_execute_summon_spell_cast 在法術編號 0x21（風妖精，`SYLPH`）的分支清除各目標三個狀態 byte 之後（0x285AC-0x285DA 迴圈），0x285DC `PUSH 0x320` 再推入目標陣列、目標數、施法者，0x285ED `CALL 0x211A4`（fd2_cast_group_hp_heal_spell）。0x320 是第 4 個參數：fd2_cast_group_hp_heal_spell 0x211DE `PUSH [ESP+0x20]`（4 個 PUSH 與返回位址之後的第 4 個參數）、0x211E7 `CALL 0x1C916` 把它當 fd2_apply_hp_heal_and_award_xp 的 `base_heal`。0x1C916 的公式是 base×9/10（0x1C947-0x1C95C）加 (亂數 %100)×base/1000（0x1C960-0x1C980），再以 hp_max 為上限（0x1C988-0x1C98D）；base 為 800 時治療量是 720 加 0～79。

這是一條遊戲規則數值（風妖精的基礎治療量），依 src_conventions「整數常數一律是 enum 常數」具名。另一個呼叫者 fd2_apply_use_effect_dispatch 傳的是道具的 `effect_param`（0x20CCD `PUSH [ESP+0x68]`），不是常數，所以這個值只屬於召喚法術。名稱：`SUMMON_SYLPH_HEAL_BASE`，放在新的 `enum summon_spell_rule`（召喚法術的規則數值），與 `enum status_effect_rule` 的 `STATUS_CURE_HEAL_BASE` 同一種寫法。放在 `src/include/spell.h`（使用者 fd2_execute_summon_spell_cast 在 src/spell/spellcin.c），Ghidra category `/fd2/spell`。

## 型別、長度、邊界與依據

- 本單位只新增一個 enum 常數，不改任何儲存型別、不加 `/* enum */` 註記。0x285DC 是 `PUSH imm32`（0x320 放不進 imm8），交給 fd2_cast_group_hp_heal_spell 的 `int base_heal`（0x211DE `PUSH dword ptr [ESP+0x20]` 原樣轉給 0x1C916，0x1C947 讀出後經 0x1C959 `SAR EDX,0x1f` 以有號 `IDIV` 運算）；值是正數，被呼叫者 0x1C95C、0x1C971、0x1C980 的有號 `IDIV`／`IMUL` 不受號性影響。enum 常數換掉字面 `800` 後 Watcom 9.5a 產生同一個立即數，FD2.EXE 不變。
- `enum summon_spell_rule` 只有一個成員 0x320，ghidra_apply.py 依 header 建立；沒有參數、欄位或全域宣告成這個 enum，所以不涉及 Ghidra 端 enum 大小與參數大小的對應。

## 後續事項

followups.tsv 沒有線索。已 commit 的設計紀錄中沒有交給 params_spell_spelleff 的事項（以單位名稱與本單位 28 筆候選的位址搜尋 rebuild_info/records/data/ 的「## 交出的事項」，沒有結果）。

## 重大翻案

無。

## 交出的事項

- 給 consts_spell_id：本單位 27 筆法術編號（位址與值見「## 決定」，依據見「## 設計」）都是推入法術效果函式法術編號參數的 `PUSH imm8`，已在本紀錄退回。另外 fd2_apply_use_effect_dispatch 0x21015 `CMP EAX,0x16` 成立時 0x21024 `PUSH EAX` 把效果代碼 0x16 直接當法術編號（封咒術）推給 fd2_cast_status_inflict_spell（經 0x21025 `JMP 0x20E80`），這不是立即數、不在本單位候選中，具名時請留意效果代碼與法術編號在這一處同值。

## 套用

src/ 的修改只是新增一個 enum 與把一個字面值換成值相同的 enum 常數，FD2.EXE 預期完全不變（`apply.py gate` 應判定 identical）。不依賴任何前置單位。tests/ 沒有使用這個字面值的 C 程式碼，不必改。

1. `src/include/spell.h`：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* ---- globals ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。其他單位（例如 params_gfx_rndscene 的 `enum warp_circle_geometry`）也插在同一行之前，彼此不重疊，先後順序不限：

```c
/* Rule values of the summon spells (fd2_execute_summon_spell_cast). */
enum summon_spell_rule {
    SUMMON_SYLPH_HEAL_BASE = 0x320  /* 800: base_heal of the group HP heal of 風妖精 (spell 0x21), passed to fd2_cast_group_hp_heal_spell; the heal formula makes it 720 + (rng % 100) * 800 / 1000 before HP is capped at hp_max */
};
```

2. `src/spell/spellcin.c` fd2_execute_summon_spell_cast：第 1564 行（第 1563 行 `        fd2_cast_group_hp_heal_spell(caster_idx, n_targets,` 的下一行）`            (uint32)target_id_array, 800);` 改成 `            (uint32)target_id_array, SUMMON_SYLPH_HEAL_BASE);`。行號已移動時以這兩行原文定位。
3. 27 筆法術編號的字面值不動（退回 consts_spell_id）。

### 手動

無。`enum summon_spell_rule` 由 ghidra_apply.py 依 header 建立在 `/fd2/spell`。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_apply_item_stat_modifier_with_anim#6 | 0xd | 2 | - | 00020ed5, 00020ef2, 00020d72, 00021096, 000210ab | → consts_spell_id：法術編號 0x0D 治療術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數（交給動畫函式的法術編號） |
| param:fd2_apply_item_stat_modifier_with_anim#6 | 0x13 | 2 | - | 00020d9e, 00020f2d, 00020d72, 00020f4b, 00021096 | → consts_spell_id：法術編號 0x13 風行術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數 |
| param:fd2_cast_status_inflict_spell#1 | 0x1b | 2 | - | 00020e7e, 00020e87, 000286a2, 000286a8 | → consts_spell_id：法術編號 0x1B 麻庳術，fd2_cast_status_inflict_spell 第 2 個參數 |
| param:fd2_apply_attack_spell_damage#3 | 0x20 | 1 | - | 00028586, 00028594, 0002112c, 00021176 | → consts_spell_id：法術編號 0x20 熾天使，fd2_apply_attack_spell_damage 第 4 個參數 |
| param:fd2_apply_item_stat_modifier_with_anim#6 | 0x11 | 1 | - | 00020d57, 00020d72, 00021096 | → consts_spell_id：法術編號 0x11 魔刃術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數 |
| param:fd2_apply_item_stat_modifier_with_anim#6 | 0x12 | 1 | - | 00020d84, 00020d97, 00020d72 | → consts_spell_id：法術編號 0x12 魔鎧術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數 |
| param:fd2_apply_status_effect_with_anim#1 | 0x14 | 1 | - | 00022a99, 00022a9f | → consts_spell_id：法術編號 0x14 解毒術，fd2_apply_status_effect_with_anim 第 2 個參數 |
| param:fd2_apply_status_effect_with_anim#1 | 0x15 | 1 | - | 00022bda, 00022bdc, 00022a9f | → consts_spell_id：法術編號 0x15 袪麻術，fd2_apply_status_effect_with_anim 第 2 個參數 |
| param:fd2_cast_group_hp_heal_spell#3 | 0x320 | 1 | SUMMON_SYLPH_HEAL_BASE | 000285dc, 000285ed, 000211de, 000211e7, 0001c947-0001c98d | 風妖精群體治療的基礎治療量 800 |
| param:fd2_cast_status_cure_spell#1 | 0x14 | 1 | - | 00020d05, 00020d0e | → consts_spell_id：法術編號 0x14 解毒術，fd2_cast_status_cure_spell 第 2 個參數 |
| param:fd2_cast_status_cure_spell#1 | 0x15 | 1 | - | 00020d4e, 00020d50, 00020d0e | → consts_spell_id：法術編號 0x15 袪麻術，fd2_cast_status_cure_spell 第 2 個參數 |
| param:fd2_cast_status_inflict_spell#1 | 0x16 | 1 | - | 00028680, 00028686 | → consts_spell_id：法術編號 0x16 封咒術，fd2_cast_status_inflict_spell 第 2 個參數 |
| param:fd2_cast_status_inflict_spell#1 | 0x1a | 1 | - | 0002865e, 00028664 | → consts_spell_id：法術編號 0x1A 毒擊術，fd2_cast_status_inflict_spell 第 2 個參數 |
| param:fd2_cast_status_inflict_spell_wrapper#1 | 0x16 | 1 | - | 00022bf5, 00022bfb | → consts_spell_id：法術編號 0x16 封咒術，fd2_cast_status_inflict_spell_wrapper 第 2 個參數 |
| param:fd2_cast_status_inflict_spell_wrapper#1 | 0x1a | 1 | - | 00022cd3, 00022cd5, 00022bfb | → consts_spell_id：法術編號 0x1A 毒擊術，fd2_cast_status_inflict_spell_wrapper 第 2 個參數 |
| param:fd2_cast_status_inflict_spell_wrapper#1 | 0x1b | 1 | - | 00022e55, 00022e57, 00022bfb | → consts_spell_id：法術編號 0x1B 麻庳術，fd2_cast_status_inflict_spell_wrapper 第 2 個參數 |
| param:fd2_execute_offensive_full_screen_flash_spell#1 | 0x4 | 1 | - | 000213a8, 000213ae | → consts_spell_id：法術編號 4 電擊術，fd2_execute_offensive_full_screen_flash_spell 第 2 個參數 |
| param:fd2_execute_offensive_full_screen_flash_spell#1 | 0x5 | 1 | - | 0002145b, 0002145d, 000213ae | → consts_spell_id：法術編號 5 落雷術，fd2_execute_offensive_full_screen_flash_spell 第 2 個參數 |
| param:fd2_execute_offensive_full_screen_flash_spell#1 | 0x6 | 1 | - | 00021474, 00021476, 000213ae | → consts_spell_id：法術編號 6 轟雷術，fd2_execute_offensive_full_screen_flash_spell 第 2 個參數 |
| param:fd2_execute_offensive_full_screen_flash_spell#1 | 0x7 | 1 | - | 0002148d, 0002148f, 000213ae | → consts_spell_id：法術編號 7 神雷術，fd2_execute_offensive_full_screen_flash_spell 第 2 個參數 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x0 | 1 | - | 00021218, 0002121e | → consts_spell_id：法術編號 0 火炎術，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x1 | 1 | - | 0002135d, 0002135f, 0002121e | → consts_spell_id：法術編號 1 烈炎術，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x2 | 1 | - | 00021376, 00021378, 0002121e | → consts_spell_id：法術編號 2 炎龍術，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x3 | 1 | - | 0002138f, 00021391, 0002121e | → consts_spell_id：法術編號 3 天火術，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x8 | 1 | - | 000214a6, 000214a8, 0002121e | → consts_spell_id：法術編號 8 聖光彈，fd2_execute_offensive_targeted_spell 第 2 個參數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00020d05:0 | - | → consts_spell_id：法術編號 0x14 解毒術，fd2_cast_status_cure_spell 第 2 個參數 |
| I:00020d4e:0 | - | → consts_spell_id：法術編號 0x15 袪麻術，fd2_cast_status_cure_spell 第 2 個參數 |
| I:00020d57:0 | - | → consts_spell_id：法術編號 0x11 魔刃術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數 |
| I:00020d84:0 | - | → consts_spell_id：法術編號 0x12 魔鎧術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數 |
| I:00020d9e:0 | - | → consts_spell_id：法術編號 0x13 風行術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數 |
| I:00020e7e:0 | - | → consts_spell_id：法術編號 0x1B 麻庳術，fd2_cast_status_inflict_spell 第 2 個參數 |
| I:00020ed5:0 | - | → consts_spell_id：法術編號 0x0D 治療術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數（交給動畫函式的法術編號） |
| I:00020ef2:0 | - | → consts_spell_id：法術編號 0x0D 治療術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數（交給動畫函式的法術編號） |
| I:00020f2d:0 | - | → consts_spell_id：法術編號 0x13 風行術，fd2_apply_item_stat_modifier_with_anim 第 7 個參數 |
| I:00021218:0 | - | → consts_spell_id：法術編號 0 火炎術，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| I:0002135d:0 | - | → consts_spell_id：法術編號 1 烈炎術，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| I:00021376:0 | - | → consts_spell_id：法術編號 2 炎龍術，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| I:0002138f:0 | - | → consts_spell_id：法術編號 3 天火術，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| I:000213a8:0 | - | → consts_spell_id：法術編號 4 電擊術，fd2_execute_offensive_full_screen_flash_spell 第 2 個參數 |
| I:0002145b:0 | - | → consts_spell_id：法術編號 5 落雷術，fd2_execute_offensive_full_screen_flash_spell 第 2 個參數 |
| I:00021474:0 | - | → consts_spell_id：法術編號 6 轟雷術，fd2_execute_offensive_full_screen_flash_spell 第 2 個參數 |
| I:0002148d:0 | - | → consts_spell_id：法術編號 7 神雷術，fd2_execute_offensive_full_screen_flash_spell 第 2 個參數 |
| I:000214a6:0 | - | → consts_spell_id：法術編號 8 聖光彈，fd2_execute_offensive_targeted_spell 第 2 個參數 |
| I:00022a99:0 | - | → consts_spell_id：法術編號 0x14 解毒術，fd2_apply_status_effect_with_anim 第 2 個參數 |
| I:00022bda:0 | - | → consts_spell_id：法術編號 0x15 袪麻術，fd2_apply_status_effect_with_anim 第 2 個參數 |
| I:00022bf5:0 | - | → consts_spell_id：法術編號 0x16 封咒術，fd2_cast_status_inflict_spell_wrapper 第 2 個參數 |
| I:00022cd3:0 | - | → consts_spell_id：法術編號 0x1A 毒擊術，fd2_cast_status_inflict_spell_wrapper 第 2 個參數 |
| I:00022e55:0 | - | → consts_spell_id：法術編號 0x1B 麻庳術，fd2_cast_status_inflict_spell_wrapper 第 2 個參數 |
| I:00028586:0 | - | → consts_spell_id：法術編號 0x20 熾天使，fd2_apply_attack_spell_damage 第 4 個參數 |
| I:000285dc:0 | SUMMON_SYLPH_HEAL_BASE | 風妖精群體治療的基礎治療量 800 |
| I:0002865e:0 | - | → consts_spell_id：法術編號 0x1A 毒擊術，fd2_cast_status_inflict_spell 第 2 個參數 |
| I:00028680:0 | - | → consts_spell_id：法術編號 0x16 封咒術，fd2_cast_status_inflict_spell 第 2 個參數 |
| I:000286a2:0 | - | → consts_spell_id：法術編號 0x1B 麻庳術，fd2_cast_status_inflict_spell 第 2 個參數 |
