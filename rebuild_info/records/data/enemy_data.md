# enemy_data
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`enemy_data` 是敵方資料表 `data_fd2_battle_enemy_data_table`（0x61AF9，68 筆；全域本身由 `object3_00060000` 定型為 `const enemy_data[68]`）的一筆 10 byte 記錄。全部存取都經由 fd2_get_enemy_data_entry（0x4E4FF：索引 × 0xA + 0x61AF9，0x4E502-0x4E512）回傳的該筆位址；表的位址只有 0x4E50C 這一個引用，存取函式有 4 個呼叫點（0x10DAC、0x1C8B4、0x1EFE8、0x2A21F），四個呼叫者的 asm 全部讀過。

索引是單位的角色編號減 0x44（`UNIT_ID_BASE`，由 `consts_char_id` 定義在 common.h）：四個呼叫點都先以 `CMP …,0x44`／`JL` 擋掉小於 0x44 的編號，再 `SUB EAX,0x44`、`PUSH EAX` 傳入（0x10D99-0x10DAB、0x1C8A7-0x1C8B3、0x1EFDF-0x1EFE7、0x2A216-0x2A21E）。

### 欄位

| 位移 | 大小 | 欄位 | 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0x00 | 1 | `race_id` | uint8 `/* enum race_id */` | 種族編號，出場時原樣複製到 `runtime_char` +0x1F（0x10DD2 `MOV DL,[EAX]`、0x10DD8 寫入）。名稱與註明沿用 `consts_race_id` |
| +0x01 | 1 | `job_id` | uint8 `/* enum job_id */` | 職業編號，出場時原樣複製到 `runtime_char` +0x20 `job_id`（0x10DDB `MOV DL,[EAX+1]`、0x10DDE 寫入）。原名 `class_id`，改成與目的欄位同名 |
| +0x02 | 2 | `hp_per_level` | uint16 | 每一級的 HP：零擴展讀 word（0x10DB4 `MOVZX EDX,word ptr [EAX+2]`），乘以出場紀錄的等級（0x10DB8-0x10DBC），結果的低 16 bit 同時寫進 `hp_current` 與 `hp_max`（0x10FE1-0x10FED）。原名 `hp` |
| +0x04 | 1 | `mp_per_level` | uint8 | 每一級的 MP：0x10DC3 `MOVZX EDX,byte ptr [EAX+4]`，乘以等級（0x10DCB），寫進 `mp_current` 與 `mp_max`（0x10FF1-0x10FF9）。原名 `mp` |
| +0x05 | 1 | `ap_per_level` | uint8 | 每一級的攻擊力：0x10DE1 `MOVZX DX,byte ptr [EAX+5]`，乘以等級（0x10DEA），低 16 bit 寫進 `runtime_char` +0x37 `base_ap`（0x10DF1）。原名 `ap` |
| +0x06 | 1 | `dp_per_level` | uint8 | 每一級的防禦力：0x10DF5 讀、0x10DFE 乘以等級、0x10E05 寫進 +0x39 `base_dp`。原名 `dp` |
| +0x07 | 1 | `dx_per_level` | uint8 | 每一級的 DX：0x10E09 讀、0x10E12 乘以等級、0x10E19 寫進 +0x3E `base_dx`。原名 `dx` |
| +0x08 | 1 | `move_range` | uint8 | 移動力，不乘等級，原樣複製到 `runtime_char` +0x3B `move_range`（0x10E1D `MOV AL,[EAX+8]`、0x10E20 寫入）。原名 `mv`，改成與目的欄位同名 |
| +0x09 | 1 | `exp_per_level` | uint8 | 擊倒這個單位的經驗值係數：三個讀取處都以 MOVZX 讀 byte 後乘以被打單位的等級（0x1C8BC-0x1C8C4、0x1F00C-0x1F015、0x2A243-0x2A24C）；物理攻擊的兩處再除以攻擊方等級（0x1F018-0x1F022、0x2A24F-0x2A259），沒有打倒時再依「傷害／HP 上限」折算（0x1C8CB-0x1C8DA、0x1F029-0x1F03C、0x2A260-0x2A275）。原名 `exp_reward` |

改名的理由：

- `class_id` → `job_id`：它唯一的用途是寫進 `runtime_char.job_id`（0x10DDB-0x10DDE），是同一個編號空間。轉職的目標則是形態 `form_id`（fd2_get_class_promotion_data_entry 的參數，0x31576-0x3157A 寫進 `runtime_char.form_id`），職業另由轉職表的 `job_id` 取得（0x31571），不與這個欄位同義。
- `hp`／`mp`／`ap`／`dp`／`dx` → `*_per_level`：五個欄位都只以「乘以等級」的方式使用（上表），不是數值本身；`character_base` 的同名欄位則是直接相加的基礎值（0x10E4E-0x10E65、0x10E69-0x10EB9），兩者意義不同，名稱要分得開。
- `mv` → `move_range`：與它寫入的 `runtime_char.move_range` 同名。
- `exp_reward` → `exp_per_level`：三個讀取處都先乘以被打單位的等級，與其他乘等級的欄位用同一種寫法。

### 存取函式的回傳型別

fd2_get_enemy_data_entry 回傳的位址在全部 4 個呼叫點都只依這個版面讀取（+0～+8 在 0x10DB4-0x10E1D，+9 在 0x1C8BC、0x1F00C、0x2A243），回傳型別改成 `const enemy_data *`，呼叫端改成以欄位名讀取（與 `spell_effect` 對 fd2_get_spell_effect_entry 的做法相同）。

### 筆數常數

table.h 的 `#define ENEMY_DATA_COUNT 68` 改成 enum 常數（`enum enemy_data_count`；整數常數一律是 enum 常數）。68 是資料長度的事實：表從 0x61AF9 到下一張表 0x61DA1 共 0x2A8 = 680 byte = 68 × 10，對應單位編號 0x44–0x87。程式沒有任何指令檢查索引的上限（0x4E4FF 不檢查，四個呼叫者只擋下限），所以沒有 asm 候選使用這個值。

同檔的 `#define ADDR_ENEMY_DATA_TABLE 0x61AF9uL` 刪除：src/、tests/、tools/ 都沒有使用它，位址就是全域 `data_fd2_battle_enemy_data_table`（宣告旁已註明 0x61AF9）。

### 角色編號的分界 0x44

候選中 6 筆 0x44 都是 `UNIT_ID_BASE`（`consts_char_id` 已定義：第一個單位編號，`enemy_data` 索引 = 編號 − `UNIT_ID_BASE`），沿用同一個名稱，不另取：

- fd2_execute_attack_damage_calculation：0x1EFDB `MOVZX EAX,byte ptr [ESI+7]`（防守方 `form_id`）、0x1EFDF `CMP EAX,0x44`／0x1EFE2 `JL`、0x1EFE4 `SUB EAX,0x44`、0x1EFE7-0x1EFE8 傳給 0x4E4FF。
- fd2_calculate_combat_hit_outcome：0x2A212 `MOVZX EAX,byte ptr [EDI+7]`、0x2A216 `CMP EAX,0x44`／0x2A219 `JL`、0x2A21B `SUB EAX,0x44`、0x2A21E-0x2A21F。
- fd2_init_runtime_char_for_battle：0x10D7F 以 MOVZX 讀出場紀錄 +1 的角色編號存進 [ESP+8]，0x10D99 `CMP dword ptr [ESP+8],0x44`／0x10D9E `JL` 跳到角色表分支 0x10E28；0x10DA4 重讀同一個 byte、0x10DA8 `SUB EAX,0x44`、0x10DAB-0x10DAC。

## 型別、長度、邊界與依據

- 記錄大小 10 byte：fd2_get_enemy_data_entry 以 0xA 乘索引（0x4E505-0x4E50A）。`ASSERT_SIZE(enemy_data, 10)` 與九個 `ASSERT_OFFSET` 的值取自上表的 asm 存取位移（+0 0x10DD2、+1 0x10DDB、+2 0x10DB4、+4 0x10DC3、+5 0x10DE1、+6 0x10DF5、+7 0x10E09、+8 0x10E1D、+9 0x1C8BC）。
- +2 是 16 位元欄位：唯一的讀取是 `MOVZX EDX,word ptr [EAX+2]`（0x10DB4），零擴展，宣告成 uint16；表中的值最大 500（索引 0x3C–0x3F），1 byte 放不下。
- 其餘欄位都以 byte 讀取：乘等級的五處是 MOVZX（0x10DC3、0x10DE1、0x10DF5、0x10E09，以及 +9 的 0x1C8BC、0x1F00C、0x2A243），原樣複製的三處是 `MOV r8,[…]`（0x10DD2、0x10DDB、0x10E1D），全部宣告成 uint8。
- 表是唯讀的：0x61AF9 只有 0x4E50C 的 LEA 一個引用，四個呼叫者對回傳位址只有讀取；回傳型別用 `const enemy_data *`。
- 0x44 的號性：三處比較都是有號的 `JL`（0x10D9E、0x1EFE2、0x2A219）。src/ 三處都寫成 `>= UNIT_ID_BASE`、索引寫成 `- UNIT_ID_BASE`：battle.c 的兩處（0x1EFE2、0x2A219）左邊是 uint8 的 `form_id`，提升成 int；btl_init.c（0x10D9E）左邊是 int 的 `char_id`。enum 常數是 int，三處都是有號比較，與 asm 的 `CMP …,0x44`／`JL` 相同，不必轉型。
- `job_id` 的值域：表中出現 0x01–0x08、0x0A–0x10、0x13、0x16、0x19–0x1C。其中 0x1B（索引 0x41–0x43，單位 0x85–0x87）與 0x1C（索引 0x35，單位 0x79）超出 `enum job_id` 的 0x00–0x1A；欄位仍註明 `/* enum job_id */`（它寫入的 `runtime_char.job_id` 就是這樣註明的），列舉缺的兩個值交給 `consts_job_id`（見「交出的事項」）。
- Ghidra：struct `enemy_data` 已在 `/fd2/table`（10 byte，欄位名與 src/ 現況相同），由腳本依 header 就地改成新的欄位名，`job_id` 欄位改成 1 byte 的 enum `job_id` 型別；新 enum `enemy_data_count` 建在 `/fd2/table`。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/consts_char_id.md「交出的事項」的 enemy_data 一項（`enemy_data` 表的索引 = 角色編號 − `UNIT_ID_BASE`，0x1C8B0-0x1C8B4；I:0001c8a7:1、I:0001c8b0:1 已由該紀錄認領）：讀過 0x1C8A3-0x1C8BC，確認無誤；那兩筆不在本單位的候選中，本單位只認領同一函式的 M:0001c8bc:R（+9 的讀取）。
- 同一份紀錄給 rest_battle_battle 的一項（0x2A216 的 `CMP EAX,0x44`／0x2A219 JL 與 0x2A21B 的 `SUB EAX,0x44` 是 `UNIT_ID_BASE`）與「src/ 中同值、尚未讀 asm 的寫法」一項（fd2_execute_attack_damage_calculation 的 `> 0x43`／`- 0x44`、btl_init.c 的 `< 0x44`／`- 0x44`）：這 6 筆都在本單位的候選中，逐筆讀過 asm（0x2A212-0x2A21F、0x1EFDB-0x1EFE8、0x10D7F-0x10DAC），都是同一個分界，由本單位認領為 `UNIT_ID_BASE`。
- rebuild_info/records/data/object3_00060000.md（元素 struct 屬於同名的 struct 單位，該單位只確認全域是 `const enemy_data[68]`）：本單位設計元素 struct，全域的型別與筆數不變。

## 重大翻案

- 職業編號不只 0x00–0x1A 這 27 個：敵方資料表裡女村民、男村民、卡納恩三世的職業是 0x1B，沼澤怪物的職業是 0x1C，出場時原樣寫進單位的職業欄位，所以 common.h 與 consts_job_id 紀錄說的「職業編號共 27 個（0x00–0x1A）」少了兩個（0x10DDB-0x10DDE 複製職業；表中索引 0x41–0x43 與 0x35 的第 2 個 byte）。
- src/table/table.c 的註解說 fd2_get_enemy_data_entry 的索引是「肖像／職業編號減 0x44」，其實是單位的角色編號減 0x44，與職業無關（0x10DA4-0x10DAC、0x1EFDB-0x1EFE8）。

## 交出的事項

- **consts_job_id**：`enum job_id` 與 `JOB_COUNT`（27，註解「0x00-0x1A」）沒有涵蓋 0x1B、0x1C。這兩個值由敵方資料表帶進 `runtime_char.job_id`：索引 0x41–0x43（單位 0x85 女村民、0x86 男村民、0x87 卡納恩三世）的 +1 是 0x1B，索引 0x35（單位 0x79 沼澤怪物）的 +1 是 0x1C；fd2_init_runtime_char_for_battle 在 0x10DDB-0x10DDE 原樣複製。請決定是否為這兩個值命名、`JOB_COUNT` 的註解怎麼寫（每職業的表有 28 或 29 列，見 table.h `data_fd2_battle_job_allowed_items_table[29]` 的註解）。
- **character_base**（struct 單位）：`character_base` +1 `class_id` 與 +7 `mv` 和本單位改名前的欄位同名同用途：0x10E81 `MOV CL,[EDI+1]`、0x10E84 寫進 `runtime_char` +0x20 `job_id`；0x10EA7 `MOV DL,[EDI+7]`、0x10EAA 寫進 +0x3B `move_range`。本單位把 `enemy_data` 的兩欄改名為 `job_id`、`move_range`，請該單位設計時採同樣的名稱（或提出不同的裁決）。
- **第 36 張（逐函式改寫）**：
  - src/battle/btl_init.c fd2_init_runtime_char_for_battle：原版把出場紀錄 +1 的角色編號零擴展後存成 dword 區域變數（0x10D7F-0x10D86），以有號的 `CMP dword ptr [ESP+8],0x44`／`JL` 比較（0x10D99-0x10D9E），傳給 0x4E4FF 前從紀錄重讀一次（0x10DA4）。src/ 寫成 `(uint32)record_char_id < 0x44`（無號比較）；推論重建版在這裡的跳躍號性與原版不同，本單位沒有比對重建版的 asm，改寫時核對並改成有號比較 `< (int)UNIT_ID_BASE`。
  - 同一函式：+2 的讀取在原版是零擴展（0x10DB4 `MOVZX EDX,word ptr [EAX+2]`），src/ 寫成 `*(int16 *)`；本次為了 FD2.EXE 不變保留成 `*(const int16 *)&pEnemy->hp_per_level`，改寫時改成直接讀 `pEnemy->hp_per_level`。
  - src/battle/battle.c fd2_calculate_combat_hit_outcome 與 fd2_execute_attack_damage_calculation：條件改成與 asm 相同的 `>= (int)UNIT_ID_BASE`（0x2A216／0x2A219、0x1EFDF／0x1EFE2 的 `CMP EAX,0x44`／`JL`）；本次為了 FD2.EXE 不變寫成 `> (int)UNIT_ID_BASE - 1`。
  - 函式標頭註解中的舊說法改成新的名稱：src/table/table.c fd2_get_enemy_data_entry 的「(portrait/class id - 0x44)」「RA, CL, HP…EX(exp reward @+9)」；src/battle/battle.c 三個函式的「portrait_id >= 0x44」「enemy[+9](per-level EX)」「the enemy's exp_reward」「enemy[9]」；src/battle/btl_init.c 的「enemy data (id >= 0x44, scaled by level)」可保留。本次不動標頭註解（Ghidra 的 plate 因此不變）。
- **第 39 張（知識庫翻新）**：assets/tables/enemy_data.md 與 assets/tables/_index.md 的欄位名對照（`class_id`、`hp`、`mp`、`ap`、`dp`、`dx`、`mv`、`exp_reward`）改成本紀錄的新欄位名；assets/tables/enemy_data.md 的「Ghidra type `enemy_entry[68]`」改成 `enemy_data[68]`。

## 套用

src/ 的修改只有欄位改名、註解、常數的宣告形式、存取函式的回傳型別，以及呼叫端把位移索引與字面值換成欄位名與常數名；不改任何運算。FD2.EXE 預期不變，以 `apply.py gate` 判定。函式標頭註解一律不動（Ghidra 的 plate 因此不變）。行號以本紀錄寫成時的 src/ 為準，已移動時以「函式名加原文」定位。

1. `src/include/table.h`：
   - `enemy_data` 的區塊註解、定義與斷言整段替換。替換前：

```c
/* ========================================================================
 * enemy_data  (10 bytes)
 *
 * .object3 table @ 0x61AF9, 68 entries.
 * Layout from assets/tables/enemy_data.md.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0 */ /* enum race_id */
    uint8  class_id;            /* +1 */
    uint16 hp;                  /* +2 */
    uint8  mp;                  /* +4 */
    uint8  ap;                  /* +5 */
    uint8  dp;                  /* +6 */
    uint8  dx;                  /* +7 */
    uint8  mv;                  /* +8 */
    uint8  exp_reward;          /* +9 */
} enemy_data;

ASSERT_OFFSET(enemy_data, race_id,    0);
ASSERT_OFFSET(enemy_data, class_id,   1);
ASSERT_OFFSET(enemy_data, hp,         2);
ASSERT_OFFSET(enemy_data, mp,         4);
ASSERT_OFFSET(enemy_data, ap,         5);
ASSERT_OFFSET(enemy_data, dp,         6);
ASSERT_OFFSET(enemy_data, dx,         7);
ASSERT_OFFSET(enemy_data, mv,         8);
ASSERT_OFFSET(enemy_data, exp_reward, 9);
ASSERT_SIZE(enemy_data, 10);
```

     替換後：

```c
/* ========================================================================
 * enemy_data  (10 bytes)
 *
 * .object3 table @ 0x61AF9, ENEMY_DATA_COUNT entries, indexed by
 * (unit id - UNIT_ID_BASE); read only through fd2_get_enemy_data_entry.
 * fd2_init_runtime_char_for_battle builds a unit from its entry and the
 * level of its spawn record: the *_per_level fields are multiplied by that
 * level, the other fields are copied as they are.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0  copied to runtime_char.race_id */ /* enum race_id */
    uint8  job_id;              /* +1  copied to runtime_char.job_id */ /* enum job_id */
    uint16 hp_per_level;        /* +2  x level = hp_max and the starting hp_current */
    uint8  mp_per_level;        /* +4  x level = mp_max and the starting mp_current */
    uint8  ap_per_level;        /* +5  x level = runtime_char.base_ap */
    uint8  dp_per_level;        /* +6  x level = runtime_char.base_dp */
    uint8  dx_per_level;        /* +7  x level = runtime_char.base_dx */
    uint8  move_range;          /* +8  copied to runtime_char.move_range */
    uint8  exp_per_level;       /* +9  x the unit's level = EXP for defeating it */
} enemy_data;

ASSERT_OFFSET(enemy_data, race_id,       0);
ASSERT_OFFSET(enemy_data, job_id,        1);
ASSERT_OFFSET(enemy_data, hp_per_level,  2);
ASSERT_OFFSET(enemy_data, mp_per_level,  4);
ASSERT_OFFSET(enemy_data, ap_per_level,  5);
ASSERT_OFFSET(enemy_data, dp_per_level,  6);
ASSERT_OFFSET(enemy_data, dx_per_level,  7);
ASSERT_OFFSET(enemy_data, move_range,    8);
ASSERT_OFFSET(enemy_data, exp_per_level, 9);
ASSERT_SIZE(enemy_data, 10);

/* Number of entries of data_fd2_battle_enemy_data_table: one per unit id
 * 0x44-0x87. */
enum enemy_data_count {
    ENEMY_DATA_COUNT = 68
};
```

   - 刪除 `#define ENEMY_DATA_COUNT        68` 這一行（同一段的 `CHARACTER_BASE_COUNT`、`CHARACTER_GROWTH_COUNT`、`SPELL_LEARNING_COUNT` 不動）。
   - 刪除 `#define ADDR_ENEMY_DATA_TABLE           0x61AF9uL` 這一行（其他 `ADDR_*` 不動）。
   - 原型 `uint8 *fd2_get_enemy_data_entry(int idx);` 改成 `const enemy_data *fd2_get_enemy_data_entry(int idx);`。
   - `extern const enemy_data  data_fd2_battle_enemy_data_table[68];` 不動；`character_base` 的 `class_id`、`mv` 不動（屬於 `character_base` 單位）。
2. `src/table/table.c` fd2_get_enemy_data_entry：`uint8 *fd2_get_enemy_data_entry(int idx)` 改成 `const enemy_data *fd2_get_enemy_data_entry(int idx)`；`return (uint8 *)&data_fd2_battle_enemy_data_table[idx];` 改成 `return &data_fd2_battle_enemy_data_table[idx];`。
3. `src/table/btltab3.c`：`data_fd2_battle_enemy_data_table` 定義前的註解（不是函式標頭）中：
   - ` * fully mapped: race_id+0, class_id+1, hp(uint16)+2, mp+4, ap+5, dp+6, dx+7,` 與下一行 ` * mv+8, exp_reward+9). Indexed by (enemy portrait id - 0x44) via accessor` 兩行改成下面三行：

```c
 * fully mapped: race_id+0, job_id+1, hp_per_level(uint16)+2, mp_per_level+4,
 * ap_per_level+5, dp_per_level+6, dx_per_level+7, move_range+8,
 * exp_per_level+9). Indexed by (unit id - UNIT_ID_BASE) via accessor
```

   - ` * HP/MP/AP/DP/DX = field * level, and +9 (exp_reward) is multiplied by the` 改成 ` * HP/MP/AP/DP/DX = field * level, and +9 (exp_per_level) is multiplied by the`。
   - 初始值不動。
4. `src/battle/btl_init.c` fd2_init_runtime_char_for_battle（只改函式本體）：
   - `uint8  *pEnemy;` 改成 `const enemy_data *pEnemy;`。
   - `if ((uint32)record_char_id < 0x44) {` 改成 `if ((uint32)record_char_id < UNIT_ID_BASE) {`。
   - `pEnemy = fd2_get_enemy_data_entry((int)((uint32)record_char_id - 0x44));` 改成 `pEnemy = fd2_get_enemy_data_entry((int)((uint32)record_char_id - UNIT_ID_BASE));`。
   - `total_HP = (uint16)((uint16)level * *(int16 *)(pEnemy + 2));` 改成 `total_HP = (uint16)((uint16)level * *(const int16 *)&pEnemy->hp_per_level);`。
   - `total_MP = (uint16)((uint16)level * (uint16)pEnemy[4]);` 改成 `total_MP = (uint16)((uint16)level * (uint16)pEnemy->mp_per_level);`。
   - `pSlot[0x1f] = pEnemy[0];` 改成 `pSlot[0x1f] = pEnemy->race_id;`。
   - `pSlot[0x20] = pEnemy[1];` 改成 `pSlot[0x20] = pEnemy->job_id;`。
   - `*(uint16 *)(pSlot + 0x37) = (uint16)((uint16)level * (uint16)pEnemy[5]);` 改成 `*(uint16 *)(pSlot + 0x37) = (uint16)((uint16)level * (uint16)pEnemy->ap_per_level);`。
   - `*(uint16 *)(pSlot + 0x39) = (uint16)((uint16)level * (uint16)pEnemy[6]);` 改成 `*(uint16 *)(pSlot + 0x39) = (uint16)((uint16)level * (uint16)pEnemy->dp_per_level);`。
   - `*(uint16 *)(pSlot + 0x3e) = (uint16)((uint16)level * (uint16)pEnemy[7]);` 改成 `*(uint16 *)(pSlot + 0x3e) = (uint16)((uint16)level * (uint16)pEnemy->dx_per_level);`。
   - `pSlot[0x3b] = pEnemy[8];` 改成 `pSlot[0x3b] = pEnemy->move_range;`。
   - 角色表分支的 `pBase`、`pGrowth` 不動。
5. `src/battle/battle.c`（只改函式本體）：
   - fd2_apply_damage_and_award_xp：`uint8 *enemy_entry;` 改成 `const enemy_data *enemy_entry;`；`xp_value = (uint32)enemy_entry[9]` 改成 `xp_value = (uint32)enemy_entry->exp_per_level`。
   - fd2_calculate_combat_hit_outcome（第 301、394-401 行）：`uint8 *enemy_entry;` 改成 `const enemy_data *enemy_entry;`；`if (pAttacker[6] == TEAM_PLAYER && pDefender[7] > 0x43) {` 改成 `if (pAttacker[6] == TEAM_PLAYER && pDefender[7] > (int)UNIT_ID_BASE - 1) {`；`enemy_entry = fd2_get_enemy_data_entry(pDefender[7] - 0x44);` 改成 `enemy_entry = fd2_get_enemy_data_entry(pDefender[7] - (int)UNIT_ID_BASE);`；`((uint32)def_level * (uint32)enemy_entry[9])` 改成 `((uint32)def_level * (uint32)enemy_entry->exp_per_level)`。
   - fd2_execute_attack_damage_calculation（第 864、966-973 行）：`uint8 *enemy_entry;` 改成 `const enemy_data *enemy_entry;`；`if (pAttacker[6] == TEAM_PLAYER && pDefender[7] > 0x43) {` 改成 `if (pAttacker[6] == TEAM_PLAYER && pDefender[7] > (int)UNIT_ID_BASE - 1) {`；`enemy_entry = fd2_get_enemy_data_entry(pDefender[7] - 0x44);` 改成 `enemy_entry = fd2_get_enemy_data_entry(pDefender[7] - (int)UNIT_ID_BASE);`；`((uint32)enemy_entry[9] * (uint32)defender_level)` 改成 `((uint32)enemy_entry->exp_per_level * (uint32)defender_level)`。
   - 這兩個函式中的 `pAttacker[0x20] > 8 && pAttacker[0x20] < 0x19`、`pAttacker[8] == 0x1c` 不屬於本單位，維持套用時的原文。
6. `tests/table/table.c` test_enemy_data_entry：`uint8 *result = fd2_get_enemy_data_entry(5);` 改成 `const uint8 *result = (const uint8 *)fd2_get_enemy_data_entry(5);`；`uint8 *expected = (uint8 *)data_fd2_battle_enemy_data_table + 5 * 0xA;` 改成 `const uint8 *expected = (const uint8 *)data_fd2_battle_enemy_data_table + 5 * 0xA;`。
7. 關卡：`apply.py gate` 應為 identical。若判定 `changed`，照 workflow 的規定回報，不要自行改寫法。

Ghidra：struct `/fd2/table/enemy_data` 由 `ghidra_apply.py` 依 header 就地改成新的欄位名（`job_id` 欄位成為 enum `job_id` 型別），並在 `/fd2/table` 建立 enum `enemy_data_count`。

### 手動

- fd2_get_enemy_data_entry（0x4E4FF）的回傳型別從 `undefined *` 改成 `enemy_data *`（參數與呼叫慣例不動）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:b:ptr:f:runtime_char[]+0x7 | 0x44 | 4 | UNIT_ID_BASE | 0001efdb,0001efdf,0001efe2,0001efe4,0001efe8,0002a212,0002a216,0002a219,0002a21b,0002a21f | 防守方 form_id 與第一個單位編號比較（有號 JL，src/ 寫 (int)UNIT_ID_BASE），減去它得到 enemy_data 索引；沿用 consts_char_id 定義的常數 |
| m:b:expr:INT_ADD+0x84 | 0x44 | 2 | UNIT_ID_BASE | 00010d7f,00010d99,00010d9e,00010da4,00010da8,00010dac | 出場紀錄的角色編號與第一個單位編號比較，減去它得到 enemy_data 索引；沿用 consts_char_id 定義的常數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00010db4:R | enemy_data.hp_per_level | 零擴展讀 word，乘以等級 |
| M:00010dc3:R | enemy_data.mp_per_level | 乘以等級 |
| M:00010dd2:R | enemy_data.race_id | 複製到 runtime_char.race_id |
| M:00010ddb:R | enemy_data.job_id | 複製到 runtime_char.job_id；原名 class_id |
| M:00010de1:R | enemy_data.ap_per_level | 乘以等級，寫進 runtime_char.base_ap |
| M:00010df5:R | enemy_data.dp_per_level | 乘以等級，寫進 runtime_char.base_dp |
| M:00010e09:R | enemy_data.dx_per_level | 乘以等級，寫進 runtime_char.base_dx |
| M:00010e1d:R | enemy_data.move_range | 不乘等級，複製到 runtime_char.move_range；原名 mv |
| M:0001c8bc:R | enemy_data.exp_per_level | 乘以被打單位的等級；原名 exp_reward |
| M:0001f00c:R | enemy_data.exp_per_level | 乘以防守方等級、除以攻擊方等級 |
| M:0002a243:R | enemy_data.exp_per_level | 乘以防守方等級、除以攻擊方等級 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010d99:1 | UNIT_ID_BASE | 出場紀錄的角色編號與第一個單位編號比較，減去它得到 enemy_data 索引；沿用 consts_char_id 定義的常數 |
| I:00010da8:1 | UNIT_ID_BASE | 出場紀錄的角色編號與第一個單位編號比較，減去它得到 enemy_data 索引；沿用 consts_char_id 定義的常數 |
| M:00010db4:R | enemy_data.hp_per_level | 零擴展讀 word，乘以等級 |
| M:00010dc3:R | enemy_data.mp_per_level | 乘以等級 |
| M:00010dd2:R | enemy_data.race_id | 複製到 runtime_char.race_id |
| M:00010ddb:R | enemy_data.job_id | 複製到 runtime_char.job_id；原名 class_id |
| M:00010de1:R | enemy_data.ap_per_level | 乘以等級，寫進 runtime_char.base_ap |
| M:00010df5:R | enemy_data.dp_per_level | 乘以等級，寫進 runtime_char.base_dp |
| M:00010e09:R | enemy_data.dx_per_level | 乘以等級，寫進 runtime_char.base_dx |
| M:00010e1d:R | enemy_data.move_range | 不乘等級，複製到 runtime_char.move_range；原名 mv |
| M:0001c8bc:R | enemy_data.exp_per_level | 乘以被打單位的等級；原名 exp_reward |
| I:0001efdf:1 | UNIT_ID_BASE | 防守方 form_id 與第一個單位編號比較（有號 JL，src/ 寫 (int)UNIT_ID_BASE），減去它得到 enemy_data 索引；沿用 consts_char_id 定義的常數 |
| I:0001efe4:1 | UNIT_ID_BASE | 防守方 form_id 與第一個單位編號比較（有號 JL，src/ 寫 (int)UNIT_ID_BASE），減去它得到 enemy_data 索引；沿用 consts_char_id 定義的常數 |
| M:0001f00c:R | enemy_data.exp_per_level | 乘以防守方等級、除以攻擊方等級 |
| I:0002a216:1 | UNIT_ID_BASE | 防守方 form_id 與第一個單位編號比較（有號 JL，src/ 寫 (int)UNIT_ID_BASE），減去它得到 enemy_data 索引；沿用 consts_char_id 定義的常數 |
| I:0002a21b:1 | UNIT_ID_BASE | 防守方 form_id 與第一個單位編號比較（有號 JL，src/ 寫 (int)UNIT_ID_BASE），減去它得到 enemy_data 索引；沿用 consts_char_id 定義的常數 |
| M:0002a243:R | enemy_data.exp_per_level | 乘以防守方等級、除以攻擊方等級 |
