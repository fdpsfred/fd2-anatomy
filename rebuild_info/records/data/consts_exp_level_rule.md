# consts_exp_level_rule
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

經驗值與等級規則的數值。本單位沒有資料項目，只有立即數：`runtime_char` +0x21 `level` 在升級結算時比較的三個等級，以及計算經驗值時加在等級上的進階職業加成。寫成兩個列舉，放在 `src/include/common.h`（`runtime_char` 所在的共用 header；用到這些值的程式分屬 src/battle/、src/spell/、src/ui_menu/ 三個子系統），Ghidra category `/fd2/common`。

分成兩個列舉的原因：0x1E 有兩個不同的意義（升級迴圈比較的等級、加在等級上的加成），Ghidra 的同一個 enum 中同值的兩個名稱只會顯示其中一個，所以不放在一起（做法與 rebuild_info/records/data/consts_job_id.md 的 `job_id_range`、consts_char_id.md 的 `char_id_range` 相同）。

### enum level_limit：升級結算比較的等級

三個值都只出現在 `fd2_process_xp_and_level_up_for_char`（0x1E292），比較的對象都是以 MOVZX 讀出的 +0x21 `level`（0x1E2BE、0x1E3EA）。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `LEVEL_XP_DISCARD` | 0x1E（30） | 升級迴圈中，升完一級後等級正好等於它，就把剩餘經驗值歸零（0x1E4F6 `CMP EAX,0x1e`、0x1E4F9 `JNZ 0x1e414` 不相等才繼續迴圈、0x1E4FF `JMP 0x1e40c`、0x1E40C `MOV dword ptr [ESP+0x4],0x0`）。所有角色都會走到這個比較：`form_id` 不是 0x1E／0x1F 的從 0x1E3FD 跳來，是 0x1E／0x1F 而等級不是 99 的從 0x1E406 跳來 |
| `LEVEL_MAX` | 0x28（40） | 進入函式時等級等於它就直接返回，不處理經驗值（0x1E2EF `CMP EAX,0x28`、0x1E2F2 `JZ 0x1317d`）；適用於 `form_id` 不是 0x1E、0x1F 的角色（0x1E2E0-0x1E2E8） |
| `LEVEL_MAX_GAIA_WARD` | 0x63（99） | `form_id` 是 0x1E（蓋亞）或 0x1F（渥德）時，取代 `LEVEL_MAX` 的同一個判定（0x1E2EA `CMP EAX,0x63`、0x1E2ED `JMP 0x1e2f2`、0x1E2F2 `JZ`）；升級迴圈中升到這個等級時也把剩餘經驗值歸零（0x1E403 `CMP EAX,0x63`、0x1E406 `JNZ 0x1e4f6`、0x1E40C） |

- 0x63 的兩筆（0x1E2EA、0x1E403）是同一個數的兩種用法（進入時的上限判定、迴圈中到頂後丟棄剩餘經驗值），都是「蓋亞／渥德的等級上限」，用同一個名稱。
- 0x1E4F6 的 0x1E 與 groups.tsv 同組的另外 8 筆（加成）意義不同，寫在「個別決定」。
- 名稱中的 GAIA、WARD 取自 assets/proper_nouns.md 的角色識別字；`form_id` 0x1E／0x1F 的常數 `CHAR_GAIA`、`CHAR_WARD` 由 consts_char_id 定義，本單位不重複。
- `LEVEL_XP_DISCARD` 只依行為命名。「30 是基礎職業原本設計的等級上限，所以進階職業的等級要加 30」是推論：兩個數同值，但 asm 中沒有把兩者連起來的指令，一般角色真正擋住升級的是 0x28（0x1E2EF）。

### enum exp_rule：計算經驗值時的等級加成

| 常數 | 值 | 意義 |
| --- | --- | --- |
| `ADVANCED_JOB_LEVEL_BONUS` | 0x1E（30） | 進階職業的單位在經驗值公式中，等級先加上這個數 |

10 處使用（以 `ADD` 加立即數 0x1e 搜尋整個程式，命中正好這 10 處），每一處都讀過 asm：

| 位址 | 函式 | 加到哪裡、加完怎麼用 |
| --- | --- | --- |
| 0x1C9AE | fd2_apply_hp_heal_and_award_xp | 0x1C99C 讀 +0x21 到 EAX；職業在 9–0x18（0x1C9A4-0x1C9AC）時 `ADD EAX,0x1e`；之後 ×0x28 × 回復量 ÷ HP 上限，加進 0x53EC8 `data_fd2_battle_pending_xp_credit`（0x1C9BA-0x1C9CF） |
| 0x221DA | fd2_cast_spell_17_teleport | 0x221C8 讀 +0x21 到 EDX；同樣的職業條件（0x221D0-0x221D8）；×10 後加進 0x53EC8（0x221DD-0x221E0） |
| 0x227A9 | fd2_cast_ap_boost_spell | 0x22793-0x22797 把 +0x21 存進 [ESP+8]；職業條件 0x2279F-0x227A7；×2 後加進 0x53EC8（0x2280A-0x22810） |
| 0x228EE | fd2_cast_dp_boost_spell | 0x228D8-0x228DC、職業條件 0x228E4-0x228EC；×2 後加進 0x53EC8（0x2294F-0x22955） |
| 0x22A1E | fd2_cast_speed_boost_spell | 0x22A09-0x22A0D 存進 [ESP]、職業條件 0x22A14-0x22A1C；×2 後加進 0x53EC8（0x22A61-0x22A66） |
| 0x22B76 | fd2_cast_status_cure_spell | 0x22B64 讀 +0x21 到 EBP、職業條件 0x22B6C-0x22B74；治癒成功的路徑 ×4 後加進 0x53EC8（0x22BAC-0x22BAF） |
| 0x22C95 | fd2_execute_reactivate_spell_id_25 | 0x22C83 讀 +0x21 到 EDX、職業條件 0x22C8B-0x22C93；×8 後加進 0x53EC8（0x22C98-0x22C9B） |
| 0x19036 | fd2_player_inline_action_menu_dispatch | 0x19029 讀 +0x21 到 EBX；只檢查職業大於 8（0x1902D-0x19034，沒有上限）；加完當除數，0x53EC8 除以它再存回（0x19039-0x19045） |
| 0x1F007 | fd2_execute_attack_damage_calculation | 攻擊方等級放在 [ESP+0x34] 的 byte；職業 9–0x18（0x1EFF0-0x1EFFC）或 `char_id` 等於 0x1C（0x1EFFE-0x1F005）時 `ADD byte ptr [ESP+0x34],0x1e`；之後當除數（0x1F018 `MOVZX EBX,byte ptr [ESP+0x34]`、0x1F022 `IDIV EBX`） |
| 0x2A23E | fd2_calculate_combat_hit_outcome | 同上，等級在 [ESP+0x38]（0x2A227-0x2A23C 的條件、0x2A24F `MOVZX EBX,byte ptr [ESP+0x38]`、0x2A259 `IDIV EBX`） |

- 前 8 處是本單位的候選（groups.tsv 值 0x1e 那一組扣掉 0x1E4F6）。第 1 階段的說明有三種寫法（「單位／角色／目標以等級 +30 計算經驗值」「施法經驗值除數的職業加值」），差別只在對象的稱呼與加完之後是當乘數還是除數；加上去的都是同一個數、同一個理由（進階職業的等級多算 30），同義，用同一個名稱。
- 0x19036 的說明與其他 7 筆不同，逐筆讀過：加成條件少了上限（consts_job_id.md 已記下），加完當除數；數值的意義相同，留在本組。
- 最後 2 處（0x1F007、0x2A23E）不在本單位的候選中，是 rest_battle_battle 的候選；它們是同一條規則（普通攻擊的經驗值以攻擊方等級為除數），由本單位認領，寫在「個別決定」，讓 10 處用同一個名稱。這兩處加的是 byte（`ADD byte ptr`），其他 8 處是 32 bit，意義不受寬度影響。
- 職業條件的寫法（`JOB_BASIC_LAST`、`JOB_ADVANCED_END`）與達克塞的 `CHAR_DAKSE` 分別由 consts_job_id、consts_char_id 定義，本單位只替加上去的數取名。
- 各公式的倍率（×0x28、×10、×2、×4、×8）與 0x1C9B5 的 0x4B 不是本單位的候選，本單位不替它們命名。

## 型別、長度、邊界與依據

- 四個常數都是整數常數，依 src_conventions.md 寫成 enum 常數。沒有任何儲存宣告成這兩個 enum：`runtime_char.level` 是數值（uint8，讀取都是 MOVZX：0x1E2BE、0x1E37A、0x1E3EA、0x1C99C、0x221C8、0x22793、0x228D8、0x22A09、0x22B64、0x22C83、0x19029），不是列舉值，所以不加 `/* enum */` 註明，版面不受影響。Ghidra 端兩個 enum 由腳本取放得下的最小大小。
- 比較的號性：三個等級比較都只看相等與否（0x1E2F2 `JZ`、0x1E406 `JNZ`、0x1E4F9 `JNZ`），不受 enum 常數號性影響，src/ 直接寫常數名、不必轉型。
- `ADVANCED_JOB_LEVEL_BONUS` 只用在加法（8 處 32 bit 的 `ADD`、2 處 8 bit 的 `ADD byte ptr`），加法的指令不受常數號性影響。src/ 中被加的變數是 uint32（`level_mod`、`base_dmg`、`status_value`、`ap_divisor`）或 uint8（`atk_level`、`attacker_level`）；常數換成 enum 常數後指令應相同，以關卡確認。
- 邊界：
  - `LEVEL_MAX`、`LEVEL_MAX_GAIA_WARD` 是相等比較，不是「大於等於」：等級正好等於上限才返回（0x1E2F2）。等級只在本函式的 0x1E440 `INC byte ptr [ESI+0x21]` 加一。
  - 升級迴圈每輪：0x1E414 `CMP dword ptr [ESP+0x4],0x64`、0x1E419 `JL 0x1e504`（剩餘經驗值有號小於 100 就結束）→ 0x1E440 等級加一 → 0x1E3EE 剩餘經驗值減 100 → 0x1E3F3-0x1E406 與 0x1E4F6-0x1E4FF 的歸零判定。一般角色升到 30 時剩餘經驗值歸零、迴圈結束；下一次結算從 30 開始，升到 31 之後不再命中，一路可以升到 40。一般角色沒有「升到 40 時歸零」的判定：升到 40 之後迴圈仍會繼續（剩餘經驗值夠的話升到 41 以上），只有下一次進入函式時等級正好等於 40 才會被 0x1E2EF 擋下（這是讀 asm 的結論；實際上一次結算能不能跨過 40，取決於入帳經驗值的上限，那是 0x11959 的事，見「交出的事項」）。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「交出的事項」（進階職業範圍一項）：同一段指令加上去的 30（0x1C9AE 等）退給本單位，並要求與 consts_job_id 對照，讓「職業 9～0x18 的等級加 30」的寫法一致。結論：8 處全部讀過 asm（位址見「設計」的表），加上去的數寫成 `ADVANCED_JOB_LEVEL_BONUS`；條件沿用 consts_job_id 的 `JOB_BASIC_LAST`、`JOB_ADVANCED_END`，本單位沒有另取職業範圍的常數。
- rebuild_info/records/data/runtime_char.md「決定」退回的三組（`m:f:runtime_char.level` 值 0x1e 共 9 筆、0x28 共 1 筆、0x63 共 2 筆）：都已決定，見「決定」與「個別決定」。0x1e 那一組其實有兩種意義：8 筆是加成，0x1E4F6 的 1 筆是升級迴圈比較的等級。
- rebuild_info/records/data/consts_job_id.md「交出的事項」（consts_exp_level_rule 一項）：0x1C9AE、0x221DA、0x227A9、0x228EE、0x22A1E、0x22B76、0x22C95、0x19036 共 8 處的 0x1E，沿用它寫好的職業條件。結論同上；0x19036 只有下界（0x19031-0x19034）也核對過。
- rebuild_info/records/data/consts_job_id.md「交出的事項」（rest_battle_battle 一項）與 consts_char_id.md 讀過的 0x2A235-0x2A23E：本單位讀過 0x2A227-0x2A23E 與 0x1EFF0-0x1F007，兩處都是「職業 9–0x18，或 `char_id` 等於 0x1C」時把攻擊方等級加 0x1E，本單位認領加上去的 0x1E（0x1F007、0x2A23E）；同一段的 8、0x19、0x1C 不屬於本單位。

## 重大翻案

- 知識庫 program_info/known_bugs.md 第 2 項的「現象」與 program_info/battle.md 說「升到 30 級時剩餘經驗值歸零」只發生在一般角色，其實蓋亞與渥德（等級上限 99 的兩個角色）升到 30 級時也一樣會歸零：他們只有等級正好是 99 時走另一條路，其他等級都會接著比較 30（0x1E403-0x1E406 跳到 0x1E4F6-0x1E4FF）。
- 第 1 階段紀錄與 runtime_char.md 把 9 筆 0x1E 歸成同一組，其實其中 0x1E4F6 那一筆不是進階職業的等級加成，而是升級迴圈比較的等級 30（0x1E4F6 是 `CMP`，其他 8 筆是 `ADD`）。

## 交出的事項

- **rest_battle_battle**：I:0001f007:1（fd2_execute_attack_damage_calculation 0x1F007）與 I:0002a23e:1（fd2_calculate_combat_hit_outcome 0x2A23E）已由本單位認領成 `ADVANCED_JOB_LEVEL_BONUS`，該單位的「決定」把這兩筆寫成 `-`、說明以 `→ consts_exp_level_rule` 開頭。
- **rest_battle_btl_turn**：fd2_process_xp_and_level_up_for_char 的 0x64（I:0001e3ee:1 的 0x1E3EE `SUB dword ptr [ESP+0x4],0x64`、I:0001e414:1 的 0x1E414 `CMP dword ptr [ESP+0x4],0x64`／0x1E419 `JL`）是「每升一級所需的經驗值 100」，屬於經驗值規則。本單位沒有認領：src/btl_turn.c 現在把迴圈條件寫成 `remaining_xp > 99`，換成常數要改寫成 `>= 100` 的形式，會不會改變 FD2.EXE 要由該單位以關卡確認。該單位可以在 `enum exp_rule` 加一個成員（提議 `XP_PER_LEVEL = 100`），或把兩筆退回本單位。
- **object2_00053a81**：fd2_game_main_loop 0x11959 `CMP dword ptr [0x53ec8],0x63`（I:00011959:1，第 1 階段說明是「每次行動入帳經驗值的上限 99」）也是經驗值規則的數值，但它不是等級：不要用 `LEVEL_MAX_GAIA_WARD`（同值 0x63，意義不同）。本單位沒有讀 0x11959 前後的 asm，沒有認領；該單位可以在 `enum exp_rule` 加成員或退回本單位。
- **第 36 張（逐函式改寫）**：
  - src/battle/btl_turn.c fd2_process_xp_and_level_up_for_char 的標頭註解「A per-call cap forces an early exit at level 30 (normal) or 99 (hero)」不準確：等級 30 的歸零對所有角色都成立，含蓋亞與渥德（0x1E406 跳到 0x1E4F6）；「already at level cap (portrait 0x1E/0x1F hero -> 99; others -> 0x28)」改用 `LEVEL_MAX_GAIA_WARD`、`LEVEL_MAX` 與角色名。
  - src/battle/battle.c fd2_execute_attack_damage_calculation 標頭註解的「mid-tier jobs (9..24) or char_id 0x1C add +0x1E」改用 `ADVANCED_JOB_LEVEL_BONUS` 與 consts_job_id、consts_char_id 的名稱。
  - src/ui_menu/menu.c fd2_player_inline_action_menu_dispatch 的區域變數 `ap_divisor` 其實是經驗值的除數（等級加上加成，0x19029-0x19043），與 AP 無關；src/spell/spelleff.c fd2_cast_spell_17_teleport 的 `base_dmg`、fd2_execute_reactivate_spell_id_25 的 `status_value` 也都是加成後的等級（0x221C8-0x221DD、0x22C83-0x22C98）。區域變數改名在改寫函式時處理。
- **第 39 張（知識庫翻新）**：program_info/known_bugs.md 第 2 項「現象」的「一般角色（`portrait_id` 不是主角索爾系 0x1E/0x1F 的角色）」與 program_info/battle.md「一般角色升到 30 級時」改成所有角色（0x1E406、0x1E4F6-0x1E4FF）；known_bugs.md 把 `form_id` 0x1E／0x1F 叫「主角索爾系」，consts_char_id.md 已裁決是蓋亞與渥德；兩份文件可以加註常數名 `LEVEL_XP_DISCARD`、`LEVEL_MAX`、`LEVEL_MAX_GAIA_WARD`、`ADVANCED_JOB_LEVEL_BONUS`。

## 套用

只把字面值換成常數名，FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準（consts_char_id、consts_job_id 尚未套用）；已移動或同一行已被其他單位改過時，以「函式名加原文」定位，只換本紀錄指明的那個字面值，同一行的其他字面值（8、0x19、0x1C、0x1E／0x1F 的 `portrait_id` 比較）不動。

### 1. src/include/common.h

在 `/* Chapter count */` 那一行之前插入（前後各空一行；consts_job_id 套用後這個位置在 `#pragma pack()` 之後、`/* Chapter count */` 之前，不論 `JOB_COUNT` 的 `#define` 是否已刪除都一樣）：

```c
/* Levels that fd2_process_xp_and_level_up_for_char compares runtime_char.level
 * with. */
enum level_limit {
    LEVEL_XP_DISCARD    = 0x1E, /* 30: a level-up that lands on this level drops the EXP left over */
    LEVEL_MAX           = 0x28, /* 40: a unit at this level gains no more EXP */
    LEVEL_MAX_GAIA_WARD = 0x63  /* 99: replaces LEVEL_MAX for 蓋亞 and 渥德 */
};

/* EXP formula values. */
enum exp_rule {
    ADVANCED_JOB_LEVEL_BONUS = 0x1E /* 30: added to the level of a unit with an advanced job before the level enters an EXP formula */
};
```

### 2. src/battle/btl_turn.c，fd2_process_xp_and_level_up_for_char

- 第 924 行：`at_level_cap = (pCharArray[char_idx].level == 99);` → `at_level_cap = (pCharArray[char_idx].level == LEVEL_MAX_GAIA_WARD);`
- 第 926 行：`at_level_cap = (pCharArray[char_idx].level == 0x28);` → `at_level_cap = (pCharArray[char_idx].level == LEVEL_MAX);`
- 第 982 行：`pCharArray[char_idx].level == 99) ||` → `pCharArray[char_idx].level == LEVEL_MAX_GAIA_WARD) ||`
- 第 983 行：`pCharArray[char_idx].level == 0x1E) {` → `pCharArray[char_idx].level == LEVEL_XP_DISCARD) {`
- 不改：同函式的 `while (remaining_xp > 99)`（第 943 行）與 `remaining_xp - 100`（它們是每級 100 經驗值，不是等級，見「交出的事項」）；第 923、981 行與 `portrait_id` 比較的 0x1E、0x1F（consts_char_id 的 `CHAR_GAIA`、`CHAR_WARD`）；標頭註解。

### 3. `+ 0x1e` 換成 `+ ADVANCED_JOB_LEVEL_BONUS`

下表每個函式中正好有一個「變數 = 變數 + 0x1e（或 0x1E）;」的敘述，把其中的字面值換成 `ADVANCED_JOB_LEVEL_BONUS`，其餘不動：

| 檔案 | 函式 | 行 | 原文 | 改成 |
| --- | --- | --- | --- | --- |
| src/battle/battle.c | fd2_apply_hp_heal_and_award_xp | 89 | `level_mod = level_mod + 0x1e;` | `level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;` |
| src/battle/battle.c | fd2_calculate_combat_hit_outcome | 398 | `atk_level = atk_level + 0x1E;` | `atk_level = atk_level + ADVANCED_JOB_LEVEL_BONUS;` |
| src/battle/battle.c | fd2_execute_attack_damage_calculation | 970 | `attacker_level = attacker_level + 0x1e;` | `attacker_level = attacker_level + ADVANCED_JOB_LEVEL_BONUS;` |
| src/spell/spelleff.c | fd2_cast_status_cure_spell | 381 | `level_mod = level_mod + 0x1e;` | `level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;` |
| src/spell/spelleff.c | fd2_cast_spell_17_teleport | 418 | `base_dmg = base_dmg + 0x1e;` | `base_dmg = base_dmg + ADVANCED_JOB_LEVEL_BONUS;` |
| src/spell/spelleff.c | fd2_cast_ap_boost_spell | 715 | `level_mod = level_mod + 0x1e;` | `level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;` |
| src/spell/spelleff.c | fd2_cast_dp_boost_spell | 810 | `level_mod = level_mod + 0x1e;` | `level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;` |
| src/spell/spelleff.c | fd2_cast_speed_boost_spell | 905 | `level_mod = level_mod + 0x1e;` | `level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;` |
| src/spell/spelleff.c | fd2_execute_reactivate_spell_id_25 | 985 | `status_value = status_value + 0x1e;` | `status_value = status_value + ADVANCED_JOB_LEVEL_BONUS;` |
| src/ui_menu/menu.c | fd2_player_inline_action_menu_dispatch | 594 | `ap_divisor = ap_divisor + 0x1e;` | `ap_divisor = ap_divisor + ADVANCED_JOB_LEVEL_BONUS;` |

battle.c 第 398、970 行的變數是 uint8（原版是 `ADD byte ptr`，0x2A23E、0x1F007）；換成常數後若 FD2.EXE 改變，把該行寫成 `(uint8)(<變數> + ADVANCED_JOB_LEVEL_BONUS)` 仍不相同時，還原該行並回報。

### 4. 其他

- 四個 .c 檔都 include `fd2.h`，由它帶入 `common.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 不改的地方：各檔註解中的 0x1E、99、0x28；src/ui_menu/promote.c 的 `memset(selection_state, 0, 0x1e)`、src/battle/btl_init.c 的 `pSlot[0x1e]` 等同值而無關的字面值。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `level_limit`、`exp_rule`（`/fd2/common`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.level | 0x1e | 9 | ADVANCED_JOB_LEVEL_BONUS | 0001c9ae, 000221da, 000227a9, 000228ee, 00022a1e, 00022b76, 00022c95, 00019036 | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| m:f:runtime_char.level | 0x63 | 2 | LEVEL_MAX_GAIA_WARD | 0001e2ea, 0001e2f2, 0001e403, 0001e406 | 蓋亞與渥德的等級上限 99：進入時的判定與升級迴圈中到頂後歸零 |
| m:f:runtime_char.level | 0x28 | 1 | LEVEL_MAX | 0001e2ef, 0001e2f2 | 其他角色的等級上限 40：等級等於它就不處理經驗值 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001e4f6:1 | LEVEL_XP_DISCARD | 升級迴圈中升到等級 30 就把剩餘經驗值歸零（0x1E4F6 `CMP`、0x1E4F9、0x1E4FF、0x1E40C）；不是加成 |
| I:0001f007:1 | ADVANCED_JOB_LEVEL_BONUS | 不在候選中：普通攻擊的經驗值除數，攻擊方等級（byte）加 30（0x1EFF0-0x1F007、0x1F018、0x1F022） |
| I:0002a23e:1 | ADVANCED_JOB_LEVEL_BONUS | 不在候選中：fd2_calculate_combat_hit_outcome 的同一條規則，攻擊方等級（byte）加 30（0x2A227-0x2A23E、0x2A24F、0x2A259） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00019036:1 | ADVANCED_JOB_LEVEL_BONUS | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| I:0001c9ae:1 | ADVANCED_JOB_LEVEL_BONUS | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| I:0001e2ea:1 | LEVEL_MAX_GAIA_WARD | 蓋亞與渥德的等級上限 99：進入時的判定與升級迴圈中到頂後歸零 |
| I:0001e2ef:1 | LEVEL_MAX | 其他角色的等級上限 40：等級等於它就不處理經驗值 |
| I:0001e403:1 | LEVEL_MAX_GAIA_WARD | 蓋亞與渥德的等級上限 99：進入時的判定與升級迴圈中到頂後歸零 |
| I:0001e4f6:1 | LEVEL_XP_DISCARD | 升級迴圈中升到等級 30 就把剩餘經驗值歸零（0x1E4F6 `CMP`、0x1E4F9、0x1E4FF、0x1E40C）；不是加成 |
| I:0001f007:1 | ADVANCED_JOB_LEVEL_BONUS | 不在候選中：普通攻擊的經驗值除數，攻擊方等級（byte）加 30（0x1EFF0-0x1F007、0x1F018、0x1F022） |
| I:000221da:1 | ADVANCED_JOB_LEVEL_BONUS | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| I:000227a9:1 | ADVANCED_JOB_LEVEL_BONUS | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| I:000228ee:1 | ADVANCED_JOB_LEVEL_BONUS | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| I:00022a1e:1 | ADVANCED_JOB_LEVEL_BONUS | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| I:00022b76:1 | ADVANCED_JOB_LEVEL_BONUS | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| I:00022c95:1 | ADVANCED_JOB_LEVEL_BONUS | 進階職業的單位在經驗值公式中等級先加 30；9 筆中 0x1E4F6 的 1 筆意義不同，寫在「個別決定」 |
| I:0002a23e:1 | ADVANCED_JOB_LEVEL_BONUS | 不在候選中：fd2_calculate_combat_hit_outcome 的同一條規則，攻擊方等級（byte）加 30（0x2A227-0x2A23E、0x2A24F、0x2A259） |
