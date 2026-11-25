# consts_job_id
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

職業編號是 `runtime_char` +0x20 `job_id` 的值（0x00–0x1A，共 27 個，名稱取自 assets/proper_nouns.md「職業」）。同一個編號也是 `class_promotion_data_entry.job_id`（0x615FE 的轉職表每筆第 1 個 byte，0x31569-0x31573 寫進 +0x20）以及職業可用道具表、移動消耗表的列索引。本單位把這個空間寫成兩個列舉，放在 `src/include/common.h`（`runtime_char` 所在的共用 header；戰鬥、法術、選單、過場多個子系統都比較這些值），Ghidra category `/fd2/common`。

### enum job_id：編號本身

27 個職業全部列出，常數名是 `JOB_` 加對照表的識別字（`JOB_DRAGON` = 0x00 … `JOB_UNKNOWN` = 0x1A）。名稱是對照表的封閉事實（FDTXT.DAT 名稱頁），不需要逐個判斷；其他單位之後退回的同類常數可以直接取用，不必再改 header。

本單位候選中以單一職業使用的三個值（全部讀過 asm）：

| 常數 | 值 | 用途與位址 |
| --- | --- | --- |
| `JOB_DRAGON_KNIGHT` | 0x13 | fd2_check_char_status_immunity：0x1F1AC 以 MOVZX 讀 +0x20，0x1F1B0 與 0x13 比較，0x1F1B3 相等就跳到 0x1F1C3 回 1（與種族 4／5 並列的條件，0x1F1B5-0x1F1C1） |
| `JOB_MECH` | 0x19 | fd2_cast_status_inflict_spell：0x22D9C 讀 +0x20 到 DL，0x22DAD 零擴展，0x22DB0 與 0x19 比較，0x22DB3 相等就跳到 0x22E16（不擲亂數，直接顯示未命中） |
| `JOB_UNKNOWN` | 0x1A | 同上的第二個相等比較（0x22DB5、0x22DB8） |

### enum job_id_range：編號空間的分界

分界值另放一個列舉，不與 `job_id` 的成員同值並列（Ghidra 的 enum 中同值的兩個名稱只會顯示其中一個；做法與 rebuild_info/records/data/consts_char_id.md 的 `char_id_range` 相同）。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `JOB_BASIC_LAST` | 0x08 | 最後一個基礎職業（武者）。`job_id` 有號大於它才進入「等級加 0x1E」的分支：8 個函式的 `CMP reg,0x8`／`JLE`（0x1C9A4-0x1C9A7、0x221D0-0x221D3、0x2279F-0x227A2、0x228E4-0x228E7、0x22A14-0x22A17、0x22B6C-0x22B6F、0x22C8B-0x22C8E、0x19031-0x19034） |
| `JOB_ADVANCED_END` | 0x19 | 進階職業範圍的結尾（不含）：最後一個進階職業是 0x18 武聖，0x19 是機兵。`job_id` 有號小於它才加 0x1E：7 個函式的 `CMP reg,0x19`／`JGE`（0x1C9A9-0x1C9AC、0x221D5-0x221D8、0x227A4-0x227A7、0x228E9-0x228EC、0x22A19-0x22A1C、0x22B71-0x22B74、0x22C90-0x22C93） |
| `JOB_COUNT` | 27 | 職業編號的個數（0x00–0x1A）。取代 common.h 原有的 `#define JOB_COUNT 27`；沒有任何 asm 候選使用它，值是對照表的封閉事實 |

- 「基礎／進階」的命名依據：轉職表 0x615FE 的 36 筆（read_memory 0x615FE，72 byte）第 1 個 byte 全部落在 9–0x18（09 0A 09 0A 0B 0B 0B 0B 0C 0D 0E 0E 10 0C 0D 10 0A 0F 11 12 15 12 13 13 13 13 14 16 16 16 18 14 16 18 12 17），也就是轉職後的職業正好是 9–0x18 這一段；1–8 是轉職前的職業。知識庫（program_info/spell.md、assets/enemies.md）也把 9–0x18 叫進階職業。
- 兩個邊界一起出現的 7 處是同一條規則：對象的等級（+0x21）在職業 9–0x18 時加 0x1E，再用來算經驗值。加上去的 0x1E 屬 consts_exp_level_rule（見「交出的事項」）。
- 0x19031（fd2_player_inline_action_menu_dispatch）只有下界：`CMP EAX,0x8`／`JLE 0x19039`，沒有與 0x19 的比較，所以在那裡職業 0x19、0x1A 也加 0x1E。這個 8 與其他 7 處的 8 是同一個意義（最後一個基礎職業），留在同一組，寫成 `JOB_BASIC_LAST`。
- 刪除 common.h 的 `#define JOB_ID_MAX 0x1A`：src/ 沒有任何使用處，值與 `JOB_UNKNOWN` 重複，也沒有 asm 依據；整數常數依 ADR 0002 不用 `#define`。

### 欄位註明

- `runtime_char.job_id`（common.h，uint8）與 `class_promotion_data_entry.job_id`（table.h，uint8）加上 `/* enum job_id */`。
- `fd2_get_job_allowed_items_table_entry(int job_id)` 與 `fd2_get_movement_cost_table_for_job(int job_id)` 的參數不加：Ghidra 的一個 enum 只有一種大小，`job_id` 依欄位是 1 byte，4 byte 的參數無法對應（與 consts_char_id.md 對 uint32 參數的處理相同）。

## 型別、長度、邊界與依據

- 值域 0x00–0x1A，1 byte 放得下。`runtime_char.job_id` 的讀取都是零擴展（MOVZX：0x1C9A0、0x221CC、0x2279B、0x228E0、0x22A10、0x22B68、0x22C87、0x1902D、0x1F1AC；0x22D9C 以 `MOV DL` 讀 1 byte 後 0x22DAD `MOVZX EAX,DL`），維持 uint8。
- 本設計沒有任何宣告成 enum 型別的儲存，版面不受影響。Ghidra 端 `job_id` 依兩個 uint8 欄位的註明建立成 1 byte；`job_id_range` 沒有被任何儲存註明，由腳本取放得下的最小大小。
- 號性：大小比較全部是有號跳躍（JLE／JGE，位址見上表）。9.5a 把沒有負值成員的 enum 常數當無號（src_conventions.md「enum 常數用在有號比較時要轉型」），所以 src/ 寫成 `(int)JOB_BASIC_LAST`、`(int)JOB_ADVANCED_END`。相等比較（0x1F1B3、0x22DB3、0x22DB8 的 JZ）不受常數號性影響，直接寫常數名。
- 邊界的方向照 asm：`CMP x,0x8`／`JLE` 跳過 = `job_id > 8`；`CMP x,0x19`／`JGE` 跳過 = `job_id < 0x19`。src/ 現有的寫法（`> 8`、`8 <`、`< 0x19`）方向與立即數都已和 asm 相同，只把字面值換成常數名。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「交出的事項」：進階職業範圍的邊界 8 與 0x19（0x1C9A4／0x1C9A9 等 8 個函式共 16 筆，加上 0x19031 的 8）。逐筆讀過 asm：實際是 7 個函式各一對邊界（0x1C9A4／0x1C9A9、0x221D0／0x221D5、0x2279F／0x227A4、0x228E4／0x228E9、0x22A14／0x22A19、0x22B6C／0x22B71、0x22C8B／0x22C90，共 14 筆），加上 0x19031 只有下界的 1 筆，寫成 `JOB_BASIC_LAST`、`JOB_ADVANCED_END`。該項的「8 個函式共 16 筆」是筆數誤算：第 8 個函式 fd2_cast_status_inflict_spell 的 0x22DB0（0x19）與 0x22DB5（0x1A）不是範圍邊界，是兩個相等比較（0x22DB3、0x22DB8 的 JZ），寫成 `JOB_MECH`、`JOB_UNKNOWN`；這與第 1 階段紀錄 I:00022db0:1（「職業編號 0x19（機兵）：狀態無效的職業之一」）、runtime_char.md 對這筆的個別決定、知識庫 program_info/spell.md（job_id 0x19／0x1A 不會中狀態）一致，沒有推翻任何既有說法。同一段指令加上去的 30（0x1C9AE 等）屬 consts_exp_level_rule，見「交出的事項」。
- rebuild_info/records/data/runtime_char.md「決定」退回的 0x13（0x1F1B0）：龍騎士，`JOB_DRAGON_KNIGHT`。
- rebuild_info/records/data/object3_00060000.md「交出的事項」：`class_promotion_data_entry.job_id`（0x31571-0x31573 寫進 `runtime_char` 的 `job_id`）加 `/* enum job_id */`，已列入「套用」；`data_fd2_battle_job_allowed_items_table`、`data_fd2_battle_movement_cost_table` 的列索引是職業編號，但兩個存取函式的參數是 4 byte 的 int，不加註明（理由見「設計」）。

## 重大翻案

- 知識庫 program_info/spell.md 說行動選單把累計經驗值除以「等級（進階職業再加 30）」，其實那一處只檢查職業編號大於 8、沒有上限，所以職業 0x19 機兵與 0x1A ？？？在那裡也會加 30；其他 7 處（回復、輔助法術）才有「小於 0x19」的上限（0x19031-0x19036 對照 0x1C9A4-0x1C9AE）。

## 交出的事項

- **consts_exp_level_rule**：職業 9–0x18 的等級加成 0x1E 在 0x1C9AE、0x221DA、0x227A9、0x228EE、0x22A1E、0x22B76、0x22C95、0x19036 共 8 處；條件已由本紀錄寫成 `job_id > (int)JOB_BASIC_LAST && job_id < (int)JOB_ADVANCED_END`（0x19036 那一處只有前半）。該單位已把 0x1E 寫成 `ADVANCED_JOB_LEVEL_BONUS`（rebuild_info/records/data/consts_exp_level_rule.md），沒有為職業範圍另取常數；兩邊的寫法一致。
- **rest_battle_battle**：普通攻擊的經驗值除數有同一組職業邊界，兩個函式、四筆，都是該單位的必要候選（本單位讀過這兩段 asm）：
  - fd2_execute_attack_damage_calculation：0x1EFF0 `MOVZX EDX,byte ptr [EDI+0x20]`（攻擊方的 `job_id`）、0x1EFF4 `CMP EDX,0x8`／0x1EFF7 `JLE 0x1EFFE`（I:0001eff4:1）、0x1EFF9 `CMP EDX,0x19`／0x1EFFC `JL 0x1F007`（I:0001eff9:1）。src/battle/battle.c 第 968 行 `pAttacker[0x20] > 8 && pAttacker[0x20] < 0x19`。
  - fd2_calculate_combat_hit_outcome：0x2A227 `MOVZX EDX,byte ptr [EBP+0x20]`、0x2A22B `CMP EDX,0x8`／0x2A22E `JLE 0x2A235`（I:0002a22b:1）、0x2A230 `CMP EDX,0x19`／0x2A233 `JL 0x2A23E`（I:0002a230:1）。src/battle/battle.c 第 396 行，原文相同。
  - 兩處的意義與本單位的 7 對邊界相同：職業 9–0x18 就跳到 `ADD byte ptr [ESP+..],0x1E`（0x1F007、0x2A23E）；不在這一段時才落到 0x1EFFE／0x2A235 比較 `char_id` 與 0x1C（達克塞，consts_char_id）。兩個比較都是有號跳躍（JLE、JL），所以沿用 `(int)JOB_BASIC_LAST`、`(int)JOB_ADVANCED_END`：`pAttacker[0x20] > (int)JOB_BASIC_LAST && pAttacker[0x20] < (int)JOB_ADVANCED_END`。常數已由本單位宣告在 common.h，該單位不必另取名稱，也不必退回本單位。
- **src/ 中同值、本單位沒有讀 asm 的寫法**（推論是職業編號，由擁有該紀錄的單位讀 asm 後沿用 `enum job_id` 的名稱或退回本單位）：src/anim/anicine.c fd2_play_full_combat_cinematic 的 `p_spotlight->job_id != 0x13`、`p_terrain->job_id == 0x13`（`JOB_DRAGON_KNIGHT`，rest_anim_anicine）；傳給 `fd2_get_movement_cost_table_for_job` 的職業（params_table_table；consts_char_id.md 記下 0x18902 用 0x10、0x116C4 用 1，對應 `JOB_GLADIATOR`、`JOB_SWORDSMAN`）。
- **第 36 張（逐函式改寫）**：
  - src/spell/spelleff.c 多個函式標頭註解的「intermediate class (9..0x18)」改成 advanced job 與常數名；fd2_cast_status_inflict_spell 標頭的「boss/immune class (0x19 or 0x1A)」改成 機兵／？？？ 兩個職業。
  - src/ui_menu/status.c fd2_item_command_menu_dispatch 標頭註解的「job_id 0x18 (Magician)」是錯的：那裡比較的是 `char_id` 0x18 希爾法（consts_char_id.md，0x1BDCC-0x1BDD3），不是職業。
  - src/battle/battle.c fd2_check_char_status_immunity 標頭的「job_id==0x13」改成常數名。
- **第 39 張（知識庫翻新）**：program_info/spell.md 行動選單節流的說明改成「職業編號大於 8 就加 30（沒有上限）」（0x19031-0x19036）。同一份文件「狀態施加」一段已有「job_id 0x19／0x1A 不會中狀態」的規則（0x22DB0-0x22DB8），內容不必改，只把「boss/免疫職」的稱呼改成職業名 機兵（`JOB_MECH`）／？？？（`JOB_UNKNOWN`）。

## 套用

只把字面值換成常數名、加註明、把一個 `#define` 改成 enum 常數；FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準，已移動時以「函式名加原文」定位。

### 1. src/include/common.h

緊接在 `#pragma pack(1)`（它的下一個宣告是 `inventory_slot` 的 `typedef struct`）那一行之前插入（前面若已有 `enum char_id`／`enum char_id_range`，放在它們之後）：

```c
/* Job ids: the values of runtime_char.job_id and class_promotion_data_entry.job_id,
 * also the row index of the per-job tables. */
enum job_id {
    JOB_DRAGON           = 0x00, /* 龍 */
    JOB_SWORDSMAN        = 0x01, /* 劍士 */
    JOB_WARRIOR          = 0x02, /* 戰士 */
    JOB_KNIGHT           = 0x03, /* 騎士 */
    JOB_ARCHER           = 0x04, /* 弓兵 */
    JOB_MAGE             = 0x05, /* 法師 */
    JOB_CLERIC           = 0x06, /* 僧侶 */
    JOB_THIEF            = 0x07, /* 盜賊 */
    JOB_FIGHTER          = 0x08, /* 武者 */
    JOB_SWORD_MASTER     = 0x09, /* 劍聖 */
    JOB_HOLY_WARRIOR     = 0x0A, /* 聖戰士 */
    JOB_HOLY_KNIGHT      = 0x0B, /* 聖騎士 */
    JOB_SNIPER           = 0x0C, /* 狙擊手 */
    JOB_ARCHMAGE         = 0x0D, /* 大法師 */
    JOB_PRIEST           = 0x0E, /* 祭師 */
    JOB_DRAGON_SWORDSMAN = 0x0F, /* 龍劍士 */
    JOB_GLADIATOR        = 0x10, /* 鬥士 */
    JOB_HERO             = 0x11, /* 英雄 */
    JOB_MAGIC_WARRIOR    = 0x12, /* 魔戰士 */
    JOB_DRAGON_KNIGHT    = 0x13, /* 龍騎士 */
    JOB_SHARPSHOOTER     = 0x14, /* 神射手 */
    JOB_SUMMONER         = 0x15, /* 召喚師 */
    JOB_SAINT            = 0x16, /* 聖者 */
    JOB_NINJA            = 0x17, /* 忍者 */
    JOB_WAR_SAINT        = 0x18, /* 武聖 */
    JOB_MECH             = 0x19, /* 機兵 */
    JOB_UNKNOWN          = 0x1A  /* ？？？ */
};

/* Boundaries inside the job_id number space. Jobs 0x09-0x18 are the advanced
 * jobs (the ones a promotion leads to); their level counts 30 higher in the
 * EXP rules. */
enum job_id_range {
    JOB_BASIC_LAST   = 0x08,  /* last basic job; job_id above it starts the advanced jobs */
    JOB_ADVANCED_END = 0x19,  /* one past the last advanced job */
    JOB_COUNT        = 27     /* number of job ids (0x00-0x1A) */
};
```

`runtime_char` 的欄位行尾加上註明：

```c
    uint8  job_id;              /* +0x20 */ /* enum job_id */
```

刪除下面三行（連同其後的一個空行；`/* Chapter count */` 一段不動）：

```c
/* Job / class count */
#define JOB_COUNT               27
#define JOB_ID_MAX              0x1A
```

### 2. src/include/table.h

`class_promotion_data_entry` 的欄位行尾加上註明：

```c
    uint8  job_id;              /* +0  job after the promotion */ /* enum job_id */
```

### 3. src/battle/battle.c

- fd2_apply_hp_heal_and_award_xp（第 88 行）：`if ((8 < rc[target_idx].job_id) && (rc[target_idx].job_id < 0x19)) {` → `if (((int)JOB_BASIC_LAST < rc[target_idx].job_id) && (rc[target_idx].job_id < (int)JOB_ADVANCED_END)) {`
- fd2_check_char_status_immunity（第 245 行）：`&& (rc->job_id == 0x13` → `&& (rc->job_id == JOB_DRAGON_KNIGHT`

### 4. src/spell/spelleff.c

下面六處原文相同（只有縮排不同），每一處都把 `target_rc->job_id > 8 && target_rc->job_id < 0x19` 改成 `target_rc->job_id > (int)JOB_BASIC_LAST && target_rc->job_id < (int)JOB_ADVANCED_END`：

- fd2_cast_status_cure_spell（第 380 行）
- fd2_cast_spell_17_teleport（第 417 行）
- fd2_cast_ap_boost_spell（第 714 行）
- fd2_cast_dp_boost_spell（第 809 行）
- fd2_cast_speed_boost_spell（第 904 行）
- fd2_execute_reactivate_spell_id_25（第 984 行）

另外：

- fd2_cast_status_inflict_spell（第 1103 行）：`target_rc->job_id != 0x19 && target_rc->job_id != 0x1a &&` → `target_rc->job_id != JOB_MECH && target_rc->job_id != JOB_UNKNOWN &&`

### 5. src/ui_menu/menu.c

- fd2_player_inline_action_menu_dispatch（第 593 行）：`if (pCharArray[char_idx].job_id > 8) {` → `if (pCharArray[char_idx].job_id > (int)JOB_BASIC_LAST) {`

### 6. tests/ 與驗證

`JOB_COUNT` 與 `JOB_ID_MAX` 在 src/、tests/、tools/ 都沒有使用處（以識別字搜尋整個 repo，只有 common.h 的定義與 .scratch 的議題文字），tests/ 不需修改。建置後以 `tools/data_design/apply.py gate` 判定，預期 `identical`。任何一處改寫後 codegen 不同，套用者把該處恢復原狀並回報受阻，不自行換寫法。

Ghidra：`enum job_id`（1 byte）、`enum job_id_range` 的建立，以及 `runtime_char` +0x20、`class_promotion_data_entry` +0 兩個欄位改成 `job_id` 型別，都由 ghidra_apply.py 依 header 套用；沒有手動項目。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.job_id | 0x8 | 8 | JOB_BASIC_LAST | 00019031, 00019034, 0001c9a4, 0001c9a7, 000221d0, 000221d3, 0002279f, 000227a2, 000228e4, 000228e7, 00022a14, 00022a17, 00022b6c, 00022b6f, 00022c8b, 00022c8e | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| m:f:runtime_char.job_id | 0x19 | 8 | JOB_ADVANCED_END | 0001c9a9, 0001c9ac, 000221d5, 000221d8, 000227a4, 000227a7, 000228e9, 000228ec, 00022a19, 00022a1c, 00022b71, 00022b74, 00022c90, 00022c93 | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| m:f:runtime_char.job_id | 0x13 | 1 | JOB_DRAGON_KNIGHT | 0001f1ac, 0001f1b0, 0001f1b3 | job_id 等於 0x13 就回 1 |
| m:f:runtime_char.job_id | 0x1a | 1 | JOB_UNKNOWN | 00022db5, 00022db8 | job_id 等於 0x1A 就不擲亂數、顯示未命中 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00022db0:1 | JOB_MECH | 0x22DB0 `CMP EAX,0x19` 後 0x22DB3 是 JZ（相等比較），不是範圍邊界：職業機兵不會中狀態法術 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00019031:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:0001c9a4:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:0001c9a9:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:0001f1b0:1 | JOB_DRAGON_KNIGHT | job_id 等於 0x13 就回 1 |
| I:000221d0:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:000221d5:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:0002279f:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:000227a4:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:000228e4:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:000228e9:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:00022a14:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:00022a19:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:00022b6c:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:00022b71:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:00022c8b:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:00022c90:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:00022db0:1 | JOB_MECH | 0x22DB0 `CMP EAX,0x19` 後 0x22DB3 是 JZ（相等比較），不是範圍邊界：職業機兵不會中狀態法術 |
| I:00022db5:1 | JOB_UNKNOWN | job_id 等於 0x1A 就不擲亂數、顯示未命中 |
