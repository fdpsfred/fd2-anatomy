# params_battle_battle
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

傳給 src/battle/battle.c 中七個函式的參數常數，共 22 筆必要候選、13 組。依值的意義分成四類處理：

### 1. 裝備類別：新增 `enum equip_class`（common.h）

fd2_find_equipped_item_by_kind（0x1B83D）的第 2 個參數只被測試是否為 0：0x1B87A `TEST ECX,ECX`／0x1B87C `JNZ 0x1b88a`，為 0 時走 0x1B87E-0x1B888（已裝備格的道具編號 MOVZX 後 `CMP EBX,0x80`、`JL` 命中），非 0 時走 0x1B88A-0x1B897（同一個分界，`JL` 跳過、大於等於 0x80 才命中）。分界是 inventory_slot.md 定的 `EQUIP_CLASS_ARMOR_FIRST_ITEM`：0 是找武器類、非 0 是找防具類（沿用 inventory_slot.md「交出的事項」交給本單位的「武器類／防具類」說法，不是 src/ 註解中的「物理／魔法」）。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `EQUIP_CLASS_WEAPON` | 0 | 找第一個已裝備、道具編號小於 `EQUIP_CLASS_ARMOR_FIRST_ITEM` 的格（0x1B87A-0x1B888）。全部 8 個呼叫者都傳這個值 |
| `EQUIP_CLASS_ARMOR` | 1 | 任何非 0 的值：找第一個已裝備、道具編號大於等於 `EQUIP_CLASS_ARMOR_FIRST_ITEM` 的格（0x1B88A-0x1B897）。沒有任何呼叫者傳它；值 1 是設計時為這個分支取的代表值（asm 只要求非 0），不是 asm 中出現過的數 |

- 8 個呼叫點：7 筆是 `PUSH 0` 的立即數（本單位的 7 筆候選：0x14288、0x18DCE、0x1DF1E、0x1E889、0x1E9A1、0x1F14D、0x2A026），另一筆 0x1ED4F（fd2_execute_attack_damage_calculation）是 `PUSH EBP`（EBP 由 0x1ECD8 `XOR EBP,EBP` 設成 0），沒有立即數、沒有紀錄 key。src/ 這 8 處都寫成字面 `0`，套用時一起換成 `EQUIP_CLASS_WEAPON`（0x1ED4F 那一處換名稱不改編碼：常數就是 0，編譯器照舊選暫存器）。
- 7 筆的第 1 階段說明寫法略有不同，但都說「fd2_find_equipped_item_by_kind 第 2 個參數、裝備類別 0、找道具編號小於 0x80 的已裝備格（武器）」，意義相同，逐筆核對了呼叫點：0x14288（`fd2_ai_score_physical_attack`）、0x18DCE（menu.c `fd2_player_inline_action_menu_dispatch`）、0x1DF1E、0x1E889、0x1E9A1、0x1F14D、0x2A026，每一處都是 CALL 0x1B83D 之前最先推入的參數。
- 放在 `common.h`，緊接在 `enum equip_class_item_range` 之後：呼叫者分屬 src/battle/、src/anim/、src/ui_menu/，與它配對的分界常數也在 common.h。
- 函式內的 `kind == 0`／`kind != 0`（0x1B87A、0x1B88A 的 `TEST`，沒有立即數）不改，保持現有編碼。

### 2. 狀態法術附帶的傷害與治療基礎量：加進 `enum status_effect_rule`（common.h）

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `STATUS_INFLICT_DAMAGE_BASE` | 0xA（10） | fd2_cast_status_inflict_spell 對成功附加狀態的目標呼叫 fd2_apply_damage_and_award_xp 時的基礎傷害：0x22DCB-0x22DCE 擲骰（亂數 %100 小於 0x32）成立後，0x22DD0 `PUSH 0xa`（第 2 個參數）、0x22DD5 `PUSH EAX`（目標索引）、0x22DD6 CALL 0x1C81F |
| `STATUS_CURE_HEAL_BASE` | 0xA（10） | fd2_cast_status_cure_spell 對有該狀態的目標呼叫 fd2_apply_hp_heal_and_award_xp 時的基礎治療量：0x22B88-0x22B8A 狀態 byte 為 0 時跳走（顯示 miss），否則 0x22B8C `PUSH 0xa`、0x22B91 `PUSH EAX`、0x22B92 CALL 0x1C916 |

- 兩個被呼叫者用同一個公式把基礎量換成公式量：fd2_apply_damage_and_award_xp 0x1C850-0x1C867 算 base×9/10，0x1C869-0x1C891 加上 (亂數 %100)×base/1000；fd2_apply_hp_heal_and_award_xp 0x1C947-0x1C980 相同。base = 10 時是 9 + (0～99)×10/1000 = 9，也就是公式量恆為 9。公式量之後還有上下限：傷害在 0x1C897 從 HP 扣掉後，0x1C899-0x1C89D（`TEST EDI,EDI`／`JGE`／`XOR EDI,EDI`）讓 HP 不低於 0；治療在 0x1C984-0x1C986 加到 HP 後，0x1C988-0x1C98D（`CMP EDI,[ESP]`／`JLE`／`MOV EDI,[ESP]`，[ESP] 是 0x1C940-0x1C944 讀出的 `runtime_char` +0x42 HP 上限）讓 HP 不超過上限，所以實際增減的 HP 可能少於 9。名稱寫 `_BASE`（傳給公式的基礎量），header 註解寫明公式量是 9。
- 兩個值相同但是兩條規則（附加狀態的傷害、解除狀態的治療），分別具名。放進 consts_status_effect_rule 已建的 `enum status_effect_rule`（「狀態效果規則的數值」），不另開 enum。
- 這兩個函式的呼叫者包括法術（0x14、0x15、0x16、0x1B 等）與道具使用效果（fd2_apply_use_effect_dispatch），所以名稱不帶法術名。

### 3. 迷你狀態面板的畫面位置：`PIXEL_ADDR(0, SCREEN_PITCH, x, y)`

fd2_render_mini_char_status_panel_by_team（0x2A289）依目標的 `team`（0x2A2A7 讀 `runtime_char` +0x06）選面板位移：`TEAM_ENEMY`（0）時 0x2A2B0 `MOV EAX,0xc080`，否則 0x2A2B7 `MOV EAX,0x5ab`；第 25 章（0x2A2BC 比 0x18）而且角色索引是 0x11（0x2A2C5）時 0x2A2CC 再改成 0xC080。0x2A2D5 推入的列距是 0x140（`SCREEN_PITCH`），0x2A2DA 把位移加到第 1 個參數（目的緩衝區）上，成為 fd2_render_mini_char_status_panel 的第 1 個參數。所以位移是 320 寬緩衝區中的像素位置，依 src_conventions「畫面位址」寫成 `PIXEL_ADDR(0, SCREEN_PITCH, x, y)`（基底是參數，位移寫成以 0 為基底的像素位址，沿用 object2_00053a49.md 的寫法）：

| 值 | 寫法 | 畫面位置 |
| --- | --- | --- |
| 0xC080 | `PIXEL_ADDR(0, SCREEN_PITCH, 0, 154)` | 154 × 320 + 0 = 0xC080：左下（敵方單位與第 25 章的例外） |
| 0x5AB | `PIXEL_ADDR(0, SCREEN_PITCH, 171, 4)` | 4 × 320 + 171 = 0x5AB：右上（其他隊伍） |

x 必須小於 320，所以這兩個分解是唯一的。不另訂 enum：兩個位置各只用在這個函式，`PIXEL_ADDR` 已說出位置；巨集的結果是常數運算式，編碼仍是 `MOV EAX,imm32`。

### 4. 退回與保留字面

- **法術編號 → consts_spell_id**：fd2_deduct_caster_mp 第 2 個參數的 0x9、0x12（2 筆）、0x13、0x17、0x19，fd2_calc_magic_damage 第 2 個參數的 0x9（0x214E7），以及 fd2_calc_magic_damage 內與法術編號比較的 0x9、0xD（0x1C7C6、0x1C7D0）。fd2_deduct_caster_mp（0x1CA89）以這個參數查 `spell_effect` 表取 `mp_cost`，fd2_calc_magic_damage 以它查表並比較；都是法術編號，法術編號的常數屬於單位 consts_spell_id（object3_00060000.md 的結論，`SPELL_` 前綴加 assets/proper_nouns.md 的識別字）。各筆的法術與注意事項見「交出的事項」。
- **runtime_char 角色槽 8**：fd2_chapter_event_handler_15__ch6_char_cond 0x347E3 `PUSH 0x8` 傳給 fd2_check_char_is_dead（0x3453E，以參數乘 0x50 索引 `runtime_char` 陣列），0x347EF `JNZ` 已死亡就跳過對話。是第 6 章出場資料決定的戰場角色槽編號，不是全域角色編號；runtime_char.md 對 fd2_check_char_is_dead 第 1 個參數的同類值（包括同一章 0x34823 的 0x8）都決定保留字面，本單位沿用，寫成 `8`（src/ 的現有寫法）。

## 型別、長度、邊界與依據

- 新增與加入的都是整數常數，依 src_conventions 寫成 enum 常數。
- `enum equip_class` 標在 fd2_find_equipped_item_by_kind 的參數上：`uint32 /* enum equip_class */ kind`（src/include/battle.h 原型與 src/battle/battle.c 定義）。參數寬度不變（4 byte 堆疊參數，0x1B87A 以 32 bit `TEST ECX,ECX` 測試）；號性與比較無關（只測是否為 0）。Ghidra 端由 `ghidra_apply.py` 依 header 在 `/fd2/common` 建立 4 byte 的 `equip_class` enum，並把 fd2_find_equipped_item_by_kind（0x1B83D）第 2 個參數的型別改成它（原型在 HEAD 與工作目錄間不同，`/* enum equip_class */` 參數套用 4 byte 的 enum 型別）；參數仍是 4 byte 堆疊參數，storage 與呼叫慣例不變。
- `STATUS_INFLICT_DAMAGE_BASE`、`STATUS_CURE_HEAL_BASE` 只用在 `PUSH`（參數是 fd2_apply_damage_and_award_xp 的 `uint32 base_damage` 與 fd2_apply_hp_heal_and_award_xp 的 `int base_heal`；後者在 0x1C947 讀出、乘 9 後以 0x1C959 `SAR EDX,0x1f`／0x1C95C `IDIV` 有號除以 10），沒有任何儲存宣告成 `enum status_effect_rule`。被呼叫者以有號 `IMUL`／`IDIV` 計算（0x1C865、0x1C891、0x1C95C、0x1C980），10 是正數，號性不影響。
- `PIXEL_ADDR(0, SCREEN_PITCH, x, y)` 展開成 `(0) + (y) * (SCREEN_PITCH) + (x)`，存進 `uint32 screen_off`；`SCREEN_PITCH` 是 0x140 的 enum 常數，運算式摺成 0xC080／0x5AB，與字面值同一個立即數。
- 本單位沒有 src/ 全域、沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項（以單位名稱 `params_battle_battle` 與候選的 key、位址搜尋 rebuild_info/records/data/）：

- rebuild_info/records/data/inventory_slot.md「交出的事項」params_battle_battle 一項（fd2_find_equipped_item_by_kind 第 2 個參數，8 個呼叫者 0x14288、0x18DCE、0x1DF1E、0x1E889、0x1E9A1、0x1ED4F、0x1F14D、0x2A026）：核對成立。0x1B87A-0x1B897 只測參數是否為 0，0 找編號小於 0x80（武器類）、非 0 找 0x80 以上（防具類）；0x1ED4F 是 `PUSH EBP`（0 存在暫存器）。寫成 `enum equip_class`（`EQUIP_CLASS_WEAPON`／`EQUIP_CLASS_ARMOR`），沿用「武器類／防具類」的說法，見「設計」第 1 部分。
- 其他紀錄中沒有點名本單位、本單位位址或候選 key 的項目。

## 重大翻案

- src/battle/battle.c 中 fd2_find_equipped_item_by_kind 的註解把第 2 個參數說成「physical／magical（spellbook）」，實際上 0 是找武器類、非 0 是找防具類（道具編號 0x80 以上是防具，不是法術書）（0x1B87A-0x1B897）。這一點 inventory_slot.md 已指出，本單位以參數的常數名定案。
- src/spell/spelleff.c fd2_cast_status_cure_spell 的註解說「heal +10 HP」，10 其實是傳給治療公式的基礎量：公式 base×9/10 + (亂數 %100)×base/1000 在 base = 10 時公式量恆為 9，治療後的 HP 再被壓在 HP 上限（0x22B8C、0x1C947-0x1C980、0x1C988-0x1C98D），所以實際回復最多 9 點。附加狀態時的傷害同樣是公式量恆為 9 而不是 10，扣完後 HP 不低於 0（0x22DD0、0x1C850-0x1C891、0x1C899-0x1C89D）。

## 交出的事項

- **consts_spell_id**：本單位退回 9 筆法術編號，各筆的法術（依 assets/proper_nouns.md）：
  - I:000214d9:0、I:000214e7:0：法術 0x09 咒殺術（`DEATH_CURSE`），fd2_execute_offensive_single_target_spell_id_9 分別傳給 fd2_deduct_caster_mp 與 fd2_calc_magic_damage（0x214D9、0x214E7）。
  - I:000226fe:0：法術 0x12 魔鎧術（`MAGIC_ARMOR`），但所在的是法術 0x11 魔刃術的處理函式 fd2_cast_spell_11_ap_boost（法術處理函式表 0x51D45 的第 0x11 項指向 0x226EA；0x226FE `PUSH 0x12`）。法術效果表第 0x11、0x12 項（0x61A74、0x61A7B）的 `mp_cost` 都是 5，扣的 MP 相同。常數要照原版的值寫成魔鎧術的名稱，不能改成魔刃術。
  - I:00022843:0：法術 0x12 魔鎧術，fd2_cast_spell_12_dp_boost（0x22843）。
  - I:00022974:0：法術 0x13 風行術（`HASTE`），fd2_cast_spell_13_speed_boost（0x22974）。
  - I:000221a5:0：法術 0x17 傳送術（`TELEPORT`），fd2_cast_spell_17_teleport（0x221A5）。
  - I:00022c23:0：法術 0x19 行動術（`REACTIVATE`），fd2_execute_reactivate_spell_id_25（0x22C23）。
  - I:0001c7c6:1、I:0001c7d0:1：fd2_calc_magic_damage 0x1C7C6 `CMP [ESP+0x88],0x9`／`JLE` 與 0x1C7D0 `CMP [ESP+0x88],0xd`／`JGE`（都是有號跳躍）：法術編號大於 0x09（咒殺術）而且小於 0x0D（治療術），也就是 0x0A 碎岩術、0x0B 地震術、0x0C 裂地術，才呼叫 0x1F183 fd2_check_char_is_flying 判定目標是不是飛行單位。原版的兩個比較值就是 9 與 0xD，名稱沿用法術編號時要保持值與 `>`／`<` 的形式，並依 src_conventions 加 `(int)` 轉型（有號跳躍）。
- **第 36 張（逐函式改寫）**：
  - src/battle/battle.c fd2_render_mini_char_status_panel_by_team 標頭註解的「Chapter 24 / char 0x11 (Sumeti)」：0x2A2BC 比較的章節編號 0x18 是第 25 章（`CH25`），0x2A2C5 比較的 0x11 是 `runtime_char` 陣列的角色槽，不是角色編號（assets/proper_nouns.md 也把「Sumeti」列為待修正寫法）。另外 team 為 0 是 `TEAM_ENEMY`，註解的「enemy→lower, ally→upper」中 upper 是所有非 0 隊伍（0x2A2AC-0x2A2B7）。
  - src/spell/spell.c fd2_cast_spell_11_ap_boost 的註解「cost-table index 0x12 (not 0x11 -- intentional cost-table mapping)」：0x12 是傳給 fd2_deduct_caster_mp 的法術編號（查 `spell_effect` 表的 `mp_cost`），沒有證據說明是刻意的；asm 只能確定第 0x11、0x12 項的 `mp_cost` 都是 5，所以結果相同（0x226FE、表 0x61A74／0x61A7B）。
  - src/spell/spelleff.c fd2_cast_status_cure_spell 標頭註解「heal +10 HP」改成基礎量 `STATUS_CURE_HEAL_BASE`、公式量恆為 9、治療後 HP 不超過上限（0x22B8C、0x1C947-0x1C980、0x1C988-0x1C98D）。
- **第 39 張（知識庫翻新）**：解除狀態的法術與道具（解毒術、袪麻術及對應道具）成功時的治療公式量恆為 9（治療後 HP 不超過 HP 上限，0x1C988-0x1C98D），附加狀態成功時的傷害公式量恆為 9（傷害後 HP 不低於 0，0x1C899-0x1C89D），所以實際增減的 HP 可能少於 9（0x22B8C、0x22DD0、0x1C850-0x1C891、0x1C947-0x1C980）；知識庫若寫成 10 或沒有寫，依此修正。

## 套用

只把字面值換成常數名並新增 enum，FD2.EXE 應逐 byte 不變；使 FD2.EXE 改變時還原並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；已移動時以「函式名加原文」定位，只換本紀錄指明的那個字面值。

### 1. src/include/common.h

(a) 在下面這兩行（HEAD 已有）

```c
    EQUIP_CLASS_ARMOR_FIRST_ITEM = 0x80  /* item ids below it are the weapon class, ids from it on the armor class */
};
```

之後、`/* Index into runtime_char.status_turns; each entry counts the turns left. */` 之前插入（前後各空一行）：

```c
/* Kind argument of fd2_find_equipped_item_by_kind: the equip class to look
 * for. The function only tests the argument for zero. */
enum equip_class {
    EQUIP_CLASS_WEAPON = 0,  /* equipped item with an id below EQUIP_CLASS_ARMOR_FIRST_ITEM */
    EQUIP_CLASS_ARMOR  = 1   /* any non-zero value: equipped item with an id of EQUIP_CLASS_ARMOR_FIRST_ITEM or above; no caller passes it */
};
```

(b) `enum status_effect_rule` 中的一行

```c
    STATUS_DX_UP_BONUS = 0xF /* 15: added to both hit and evade while status_turns[STATUS_DX_UP] is not 0 */
```

換成

```c
    STATUS_DX_UP_BONUS         = 0xF, /* 15: added to both hit and evade while status_turns[STATUS_DX_UP] is not 0 */
    STATUS_INFLICT_DAMAGE_BASE = 0xA, /* 10: base_damage fd2_cast_status_inflict_spell passes to fd2_apply_damage_and_award_xp when the status takes hold; the damage formula makes it 9 before HP is floored at 0 */
    STATUS_CURE_HEAL_BASE      = 0xA  /* 10: base_heal fd2_cast_status_cure_spell passes to fd2_apply_hp_heal_and_award_xp for a cured unit; the heal formula makes it 9 before HP is capped at hp_max */
```

### 2. src/include/battle.h

- 第 160 行：`uint32 fd2_find_equipped_item_by_kind(uint32 char_idx, uint32 kind);` → `uint32 fd2_find_equipped_item_by_kind(uint32 char_idx, uint32 /* enum equip_class */ kind);`

### 3. src/battle/battle.c

- 第 325 行（fd2_calculate_combat_hit_outcome）：`weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, 0);` → `weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON);`
- 第 427 行（fd2_render_mini_char_status_panel_by_team）：`screen_off = 0xC080;` → `screen_off = PIXEL_ADDR(0, SCREEN_PITCH, 0, 154);`
- 第 429 行：`screen_off = 0x05AB;` → `screen_off = PIXEL_ADDR(0, SCREEN_PITCH, 171, 4);`
- 第 433 行：`screen_off = 0xC080;` → `screen_off = PIXEL_ADDR(0, SCREEN_PITCH, 0, 154);`（第 431-432 行的 `0x18`、`0x11` 不改）
- 第 736 行（fd2_check_can_counter_attack）：`weapon_slot = fd2_find_equipped_item_by_kind(defender_idx, 0);` → `weapon_slot = fd2_find_equipped_item_by_kind(defender_idx, EQUIP_CLASS_WEAPON);`
- 第 782 行（fd2_check_can_default_attack_target）：`weapon_slot = fd2_find_equipped_item_by_kind(char_idx, 0);` → `weapon_slot = fd2_find_equipped_item_by_kind(char_idx, EQUIP_CLASS_WEAPON);`
- 第 884 行（fd2_execute_attack_damage_calculation，0x1ED4F 的 `PUSH EBP`）：`weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, 0);` → `weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON);`
- 第 998 行（定義）：`uint32 fd2_find_equipped_item_by_kind(uint32 char_idx, uint32 kind)` → `uint32 fd2_find_equipped_item_by_kind(uint32 char_idx, uint32 /* enum equip_class */ kind)`。函式內文與標頭註解不改。

### 4. 其他呼叫者

- src/anim/anicombt.c 第 899 行（fd2_animate_combat_hit_with_hp_drain）與第 994 行（fd2_animate_attack_hit_sequence）：`weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, 0);` → `weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON);`（第 942 行的標頭註解不改）
- src/battle/btl_aisc.c 第 500 行（fd2_ai_score_physical_attack）：`slot = fd2_find_equipped_item_by_kind(caster_idx, 0);` → `slot = fd2_find_equipped_item_by_kind(caster_idx, EQUIP_CLASS_WEAPON);`
- src/ui_menu/menu.c 第 518 行（fd2_player_inline_action_menu_dispatch）：`weapon_slot = fd2_find_equipped_item_by_kind(char_idx, 0);` → `weapon_slot = fd2_find_equipped_item_by_kind(char_idx, EQUIP_CLASS_WEAPON);`
- src/spell/spelleff.c 第 1105 行（fd2_cast_status_inflict_spell）：`damage = fd2_apply_damage_and_award_xp((uint32)target_id, 10);` → `damage = fd2_apply_damage_and_award_xp((uint32)target_id, STATUS_INFLICT_DAMAGE_BASE);`
- src/spell/spelleff.c 第 388 行（fd2_cast_status_cure_spell，第 387 行 `heal = (uint32)fd2_apply_hp_heal_and_award_xp(` 的下一行）：`(uint32)target_id, 10);` → `(uint32)target_id, STATUS_CURE_HEAL_BASE);`

### 5. 檢查

- 每個 `.c` 只 include `fd2.h`，由它帶入 `common.h` 與 `gfx.h`（`PIXEL_ADDR`、`SCREEN_PITCH`），不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）；若不同就還原並回報 blocked。
- 法術編號（`0x9`、`0x12`、`0x13`、`0x17`、`0x19`、`> 9`、`< 0xd`）與 chevt1.c 的 `fd2_check_char_is_dead(8)` 不改。

Ghidra 的 `enum equip_class` 與 `enum status_effect_rule` 新增的兩個成員（`/fd2/common`）由 `ghidra_apply.py` 依 header 建立；它也依第 2、3 步改過的原型，把 fd2_find_equipped_item_by_kind（0x1B83D）第 2 個參數的型別改成 4 byte 的 `equip_class`。本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_find_equipped_item_by_kind#1 | 0x0 | 7 | EQUIP_CLASS_WEAPON | 0001b87a-0001b888, 0001b88a-0001b897, 00014288, 00018dce, 0001df1e, 0001e889, 0001e9a1, 0001f14d, 0002a026 | 裝備類別：0 找武器類（編號小於 EQUIP_CLASS_ARMOR_FIRST_ITEM 的已裝備格） |
| param:fd2_calc_magic_damage#1 | 0x9 | 2 | - | 0001c7c6-0001c7ce, 000214e7-000214ed | → consts_spell_id 法術編號 0x09 咒殺術：0x214E7 是傳給 fd2_calc_magic_damage 的法術編號，0x1C7C6 是函式內飛行單位判定範圍的下界（不含，有號 JLE） |
| param:fd2_deduct_caster_mp#1 | 0x12 | 2 | - | 000226fe-00022704, 00022843-00022849 | → consts_spell_id 法術編號 0x12 魔鎧術；0x226FE 在法術 0x11 的處理函式中，照原版寫魔鎧術（見交出的事項） |
| param:fd2_render_mini_char_status_panel_by_team#0 | 0xc080 | 2 | PIXEL_ADDR(0, SCREEN_PITCH, 0, 154) | 0002a2a7-0002a2b5, 0002a2bc-0002a2cc, 0002a2d1-0002a2df | 迷你狀態面板在 320 寬緩衝區的位置 (0,154)：敵方單位與第 25 章角色槽 0x11 |
| param:fd2_apply_damage_and_award_xp#1 | 0xa | 1 | STATUS_INFLICT_DAMAGE_BASE | 00022dcb-00022dd6, 0001c850-0001c891, 0001c899-0001c89d | 附加狀態成功時的基礎傷害，公式量恆為 9（傷害後 HP 不低於 0） |
| param:fd2_apply_hp_heal_and_award_xp#1 | 0xa | 1 | STATUS_CURE_HEAL_BASE | 00022b88-00022b92, 0001c947-0001c980, 0001c988-0001c98d | 解除狀態時的基礎治療量，公式量恆為 9（治療後 HP 不超過 HP 上限） |
| param:fd2_calc_magic_damage#1 | 0xd | 1 | - | 0001c7d0-0001c7d8 | → consts_spell_id 法術編號 0x0D 治療術：fd2_calc_magic_damage 飛行單位判定範圍的上界（不含，有號 JGE） |
| param:fd2_check_char_is_dead#0 | 0x8 | 1 | 8 | 000347e3-000347ef, 0003453e | 保留字面：第 6 章出場資料決定的 runtime_char 角色槽編號，沿用 runtime_char.md 對同類值的決定 |
| param:fd2_deduct_caster_mp#1 | 0x9 | 1 | - | 000214d9-000214df | → consts_spell_id 法術編號 0x09 咒殺術 |
| param:fd2_deduct_caster_mp#1 | 0x13 | 1 | - | 00022974-0002297a | → consts_spell_id 法術編號 0x13 風行術 |
| param:fd2_deduct_caster_mp#1 | 0x17 | 1 | - | 000221a5-000221ab | → consts_spell_id 法術編號 0x17 傳送術 |
| param:fd2_deduct_caster_mp#1 | 0x19 | 1 | - | 00022c23-00022c29 | → consts_spell_id 法術編號 0x19 行動術 |
| param:fd2_render_mini_char_status_panel_by_team#0 | 0x5ab | 1 | PIXEL_ADDR(0, SCREEN_PITCH, 171, 4) | 0002a2ac-0002a2b7, 0002a2d1-0002a2df | 迷你狀態面板在 320 寬緩衝區的位置 (171,4)：非敵方單位 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00014288:0 | EQUIP_CLASS_WEAPON | 裝備類別：0 找武器類（編號小於 EQUIP_CLASS_ARMOR_FIRST_ITEM 的已裝備格） |
| I:00018dce:0 | EQUIP_CLASS_WEAPON | 裝備類別：0 找武器類（編號小於 EQUIP_CLASS_ARMOR_FIRST_ITEM 的已裝備格） |
| I:0001c7c6:1 | - | → consts_spell_id 法術編號 0x09 咒殺術：0x214E7 是傳給 fd2_calc_magic_damage 的法術編號，0x1C7C6 是函式內飛行單位判定範圍的下界（不含，有號 JLE） |
| I:0001c7d0:1 | - | → consts_spell_id 法術編號 0x0D 治療術：fd2_calc_magic_damage 飛行單位判定範圍的上界（不含，有號 JGE） |
| I:0001df1e:0 | EQUIP_CLASS_WEAPON | 裝備類別：0 找武器類（編號小於 EQUIP_CLASS_ARMOR_FIRST_ITEM 的已裝備格） |
| I:0001e889:0 | EQUIP_CLASS_WEAPON | 裝備類別：0 找武器類（編號小於 EQUIP_CLASS_ARMOR_FIRST_ITEM 的已裝備格） |
| I:0001e9a1:0 | EQUIP_CLASS_WEAPON | 裝備類別：0 找武器類（編號小於 EQUIP_CLASS_ARMOR_FIRST_ITEM 的已裝備格） |
| I:0001f14d:0 | EQUIP_CLASS_WEAPON | 裝備類別：0 找武器類（編號小於 EQUIP_CLASS_ARMOR_FIRST_ITEM 的已裝備格） |
| I:000214d9:0 | - | → consts_spell_id 法術編號 0x09 咒殺術 |
| I:000214e7:0 | - | → consts_spell_id 法術編號 0x09 咒殺術：0x214E7 是傳給 fd2_calc_magic_damage 的法術編號，0x1C7C6 是函式內飛行單位判定範圍的下界（不含，有號 JLE） |
| I:000221a5:0 | - | → consts_spell_id 法術編號 0x17 傳送術 |
| I:000226fe:0 | - | → consts_spell_id 法術編號 0x12 魔鎧術；0x226FE 在法術 0x11 的處理函式中，照原版寫魔鎧術（見交出的事項） |
| I:00022843:0 | - | → consts_spell_id 法術編號 0x12 魔鎧術；0x226FE 在法術 0x11 的處理函式中，照原版寫魔鎧術（見交出的事項） |
| I:00022974:0 | - | → consts_spell_id 法術編號 0x13 風行術 |
| I:00022b8c:0 | STATUS_CURE_HEAL_BASE | 解除狀態時的基礎治療量，公式量恆為 9（治療後 HP 不超過 HP 上限） |
| I:00022c23:0 | - | → consts_spell_id 法術編號 0x19 行動術 |
| I:00022dd0:0 | STATUS_INFLICT_DAMAGE_BASE | 附加狀態成功時的基礎傷害，公式量恆為 9（傷害後 HP 不低於 0） |
| I:0002a026:0 | EQUIP_CLASS_WEAPON | 裝備類別：0 找武器類（編號小於 EQUIP_CLASS_ARMOR_FIRST_ITEM 的已裝備格） |
| I:0002a2b0:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0, 154) | 迷你狀態面板在 320 寬緩衝區的位置 (0,154)：敵方單位與第 25 章角色槽 0x11 |
| I:0002a2b7:1 | PIXEL_ADDR(0, SCREEN_PITCH, 171, 4) | 迷你狀態面板在 320 寬緩衝區的位置 (171,4)：非敵方單位 |
| I:0002a2cc:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0, 154) | 迷你狀態面板在 320 寬緩衝區的位置 (0,154)：敵方單位與第 25 章角色槽 0x11 |
| I:000347e3:0 | 8 | 保留字面：第 6 章出場資料決定的 runtime_char 角色槽編號，沿用 runtime_char.md 對同類值的決定 |
