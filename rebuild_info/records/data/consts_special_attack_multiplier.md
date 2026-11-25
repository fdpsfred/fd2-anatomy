# consts_special_attack_multiplier
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

必殺技（劍技）傷害倍率規則的數值。本單位沒有資料項目，只有 4 個立即數，全部在 fd2_execute_special_attack_skill（0x276EC）開頭的同一串判斷裡：依法術編號選一個倍率，乘上施法者的攻擊力後除以 10，得到這次必殺技的基礎傷害。寫成一個列舉，放在 `src/include/spell.h`（fd2_execute_special_attack_skill 所屬的 src/spell/ 子系統 header；4 個值只有這一個函式使用），Ghidra category `/fd2/spell`。

### enum special_attack_multiplier

| 常數 | 值 | 倍率 | 適用的法術編號 |
| --- | --- | --- | --- |
| `SPECIAL_ATTACK_MULTIPLIER_DRAGON_BREAKER` | 0xF（15） | 1.5 倍 | 0x18 破龍擊 |
| `SPECIAL_ATTACK_MULTIPLIER_BLEAK_RADIANCE_SLASH` | 0x14（20） | 2.0 倍 | 0x1C 淒煌斬 |
| `SPECIAL_ATTACK_MULTIPLIER_BLAZING_BLADE` | 0xC（12） | 1.2 倍 | 0x1D 熾炎刀 |
| `SPECIAL_ATTACK_MULTIPLIER_DEFAULT` | 0x12（18） | 1.8 倍 | 其餘（唯一呼叫者只會再傳入 0x1E 音速刃與 0x1F） |

4 處使用，每一處都讀過 asm：

| 位址 | 怎麼用 |
| --- | --- |
| 0x277BF | 0x277B5 `CMP dword ptr [ESP+0xe4],0x18`（第 2 個參數，法術編號）、0x277BD `JNZ 0x277cc`；相等時 `MOV dword ptr [ESP+0xb0],0xf`，0x277CA `JMP 0x27805` |
| 0x277D6 | 0x277CC `CMP dword ptr [ESP+0xe4],0x1c`、0x277D4 `JNZ 0x277e3`；相等時 `MOV dword ptr [ESP+0xb0],0x14`，0x277E1 `JMP 0x27805` |
| 0x277ED | 0x277E3 `CMP dword ptr [ESP+0xe4],0x1d`、0x277EB `JNZ 0x277fa`；相等時 `MOV dword ptr [ESP+0xb0],0xc`，0x277F8 `JMP 0x27805` |
| 0x277FA | 前三個比較都不相等時落到這裡：`MOV dword ptr [ESP+0xb0],0x12` |

- 四條路都匯到 0x27805：0x27805-0x27817 以第 1 個參數（EBP，施法者索引）×0x50 加 `data_fd2_battle_runtime_char_array_ptr`（[0x53A45]）得施法者的 `runtime_char`，0x2781E `MOVSX EDX,word ptr [EDX+0x48]` 有號讀取 `ap`（攻擊力），0x27822 `IMUL EDX,dword ptr [ESP+0xb0]` 乘上剛才存的倍率，0x2782A-0x27834 以 `MOV EBX,0xa`、`SAR EDX,0x1f`、`IDIV EBX` 有號除以 10，0x27836 存進 [ESP+0x94]（基礎傷害）。所以 4 個值是同一個量的 4 個取值：以十分之一為單位的傷害倍率。
- [ESP+0xB0] 這個堆疊槽在 0x27789-0x277B3 先當清空陣列的迴圈計數，0x277BF 起當倍率，0x27822 讀完倍率後在 0x27A36 又被改當目標迴圈計數；倍率只被 0x27822 讀一次。
- 基礎傷害之後的用途：0x27C26-0x27C31 對每個目標減去 +0x4A 防禦力（`MOVSX`），0x27C33-0x27C35 連同目標索引傳給 0x1C81F（fd2_apply_damage_and_award_xp）。倍率本身不再出現。
- 名稱：列舉名與前綴用本單位的主題 `special_attack_multiplier`（函式名 fd2_execute_special_attack_skill 的 special_attack）。前三個常數接 `assets/proper_nouns.md` 法術表的識別字（0x18 `DRAGON_BREAKER` 破龍擊、0x1C `BLEAK_RADIANCE_SLASH` 淒煌斬、0x1D `BLAZING_BLADE` 熾炎刀），因為 asm 是以「等於這個法術編號」選到它們。第四個值在 asm 裡是三個比較都不成立時的落空分支，不是「等於 0x1E」的比較，所以叫 `DEFAULT`，不叫 `SONIC_BLADE`。
- 第四個值實際會套用到哪些法術：fd2_execute_special_attack_skill 只有一個呼叫者（對 0x276EC 的引用只有 0x2A7FB，在 fd2_play_spell_cast_sequence 內）。該處的判斷是 0x2A7B3 `CMP EBP,0x20`、0x2A7B6 `JL 0x2a7db`（不小於 0x20 走召喚法術）；0x2A7DB `CMP EBP,0x18`、0x2A7DE `JZ 0x2a7e5`；0x2A7E0 `CMP EBP,0x1b`、0x2A7E3 `JLE 0x2a802`（有號，不大於 0x1B 走一般法術）；0x2A7E5-0x2A7FB 推入參數（0x2A7F3 `PUSH EBP` 是法術編號）並呼叫。所以傳進來的法術編號只有 0x18 與 0x1C～0x1F，落到 `DEFAULT` 的是 0x1E 音速刃與 0x1F（`assets/proper_nouns.md` 法術表的 0x1F 名稱頁空白）。0x1F 在遊戲中是否真的會被施放，本單位沒有證據，不下結論。
- 除數 10（0x2782A `MOV EBX,0xa`）第 1 階段歸為 plain_value（單位換算係數），不是本單位的候選，保留字面，不替它命名。
- 三個比較用的法術編號（0x277B5 的 0x18、0x277CC 的 0x1C、0x277E3 的 0x1D）是法術編號列舉的值，不是本單位的候選（I:000277b5:1 已由 rebuild_info/records/data/base_work_area_geometry.md 提議交給 new:consts_spell_id）；本單位不替它們命名，套用後這三處仍是字面值。

## 型別、長度、邊界與依據

- 4 個常數是整數常數，依 src_conventions.md 寫成 enum 常數。沒有任何儲存宣告成 `enum special_attack_multiplier`：倍率只存在一個 32 bit 的堆疊區域變數（[ESP+0xB0]，0x277BF、0x277D6、0x277ED、0x277FA 都是 `MOV dword ptr`），src/ 的區域變數 `multiplier` 是 `uint32`，維持不變；所以沒有 `/* enum */` 註明，版面不受影響。Ghidra 端的 enum 由腳本取放得下的最小大小。
- 使用方式只有「存進 32 bit 區域變數」再被 0x27822 的 32 bit `IMUL` 讀取；`MOV dword ptr [ESP+0xb0],imm32` 不受常數號性影響，換成 enum 常數後指令應相同，以關卡確認。
- 號性：被乘數是有號擴展的 `ap`（0x2781E `MOVSX`），乘積以 `IDIV`（0x27834）有號除以 10，向零捨去；沒有上下限檢查。這是 fd2_execute_special_attack_skill 的運算式，不是常數的屬性，套用時不改運算式。
- 邊界：倍率的選擇只看第 2 個參數是否等於 0x18、0x1C、0x1D（0x277BD、0x277D4、0x277EB 都是 `JNZ`），其餘任何值都得到 0x12。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「決定」退回的四組（位置都是 `m:f:runtime_char.ap`，值 0xc、0xf、0x12、0x14，各 1 筆；位址 0x277ED、0x277BF、0x277FA、0x277D6）：四筆都讀過 asm，是同一個倍率的四個取值，寫成 `enum special_attack_multiplier` 的四個常數，見「決定」。其他已提交的設計紀錄的「交出的事項」沒有點名本單位或這四個位址的項目。

## 重大翻案

- src/spell/spellcin.c 中 fd2_execute_special_attack_skill 的標頭註解把法術編號配錯名稱（寫成 0x18 淒煌斬、0x1C 熾炎刀、0x1D 音速刃、0x1E 預設）；依 `assets/proper_nouns.md` 法術表，正確的是 0x18 破龍擊（1.5 倍）、0x1C 淒煌斬（2.0 倍，分 8 段扣血的那一招）、0x1D 熾炎刀（1.2 倍）、0x1E 音速刃（落到預設的 1.8 倍）。編號與倍率的對應以 asm 為準（0x277B5-0x277FA）；編號對應的中文名稱來自對照表，asm 本身不含名稱。

## 交出的事項

- **第 36 張（逐函式改寫）**：src/spell/spellcin.c fd2_execute_special_attack_skill 的標頭註解，「0x18 (淒煌斬), 0x1C (熾炎刀, multi-hit variant), 0x1D (音速刃), 0x1E (default fallback)」的名稱配錯，改寫時依 `assets/proper_nouns.md` 改成 0x18 破龍擊、0x1C 淒煌斬、0x1D 熾炎刀、0x1E 音速刃與 0x1F 落到預設值；「Damage: multiplier = {0x18:15, 0x1C:20, 0x1D:12, default:18}[spell_id]」改用 `enum special_attack_multiplier` 的常數名（0x277B5-0x277FA）。
- **第 36 張（逐函式改寫）**：同函式中 `portrait_x3 = (int32)(int16)caster_char->ap * multiplier;` 借用了名稱與用途不符的區域變數 `portrait_x3` 暫存「攻擊力×倍率」（0x2781E-0x27822 的乘積在 EDX，沒有落在堆疊槽），改名或改寫成單一運算式在改寫函式時處理。
- **new:consts_spell_id**（法術編號列舉；單位清單中還沒有這個單位，base_work_area_geometry.md 已提議）：fd2_execute_special_attack_skill 中 0x277CC 的 0x1C（I:000277cc:1）、0x277E3 的 0x1D（I:000277e3:1）與 0x277B5 的 0x18 是同一類的法術編號比較，不是倍率，本單位沒有認領。

## 套用

只把字面值換成常數名，FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；已移動時以「函式名加原文」定位，只換本紀錄指明的字面值。

### 1. src/include/spell.h

在 `/* Types, constants, globals and prototypes of the src/spell/ subsystem. */` 那一行之後、`/* ---- globals ---- */` 那一行之前插入（前後各空一行）：

```c
/* Damage multiplier of a special attack, in tenths: fd2_execute_special_attack_skill
 * picks one by spell id, base damage = caster ap * multiplier / 10 (signed). */
enum special_attack_multiplier {
    SPECIAL_ATTACK_MULTIPLIER_DRAGON_BREAKER       = 0xF,  /* 1.5x: spell 0x18 破龍擊 */
    SPECIAL_ATTACK_MULTIPLIER_BLEAK_RADIANCE_SLASH = 0x14, /* 2.0x: spell 0x1C 淒煌斬 */
    SPECIAL_ATTACK_MULTIPLIER_BLAZING_BLADE        = 0xC,  /* 1.2x: spell 0x1D 熾炎刀 */
    SPECIAL_ATTACK_MULTIPLIER_DEFAULT              = 0x12  /* 1.8x: any other spell id (the caller passes 0x1E 音速刃 and 0x1F) */
};
```

### 2. src/spell/spellcin.c，fd2_execute_special_attack_skill

- 第 1102 行：`multiplier = 0xf;` → `multiplier = SPECIAL_ATTACK_MULTIPLIER_DRAGON_BREAKER;`
- 第 1104 行：`multiplier = 0x14;` → `multiplier = SPECIAL_ATTACK_MULTIPLIER_BLEAK_RADIANCE_SLASH;`
- 第 1106 行：`multiplier = 0xc;` → `multiplier = SPECIAL_ATTACK_MULTIPLIER_BLAZING_BLADE;`
- 第 1108 行：`multiplier = 0x12;` → `multiplier = SPECIAL_ATTACK_MULTIPLIER_DEFAULT;`
- 不改：第 1101、1103、1105 行的 `spell_id == 0x18`、`spell_id == 0x1c`、`spell_id == 0x1d`（法術編號，不屬於本單位）、第 1113 行的 `/ 10`、區域變數 `multiplier` 的型別 `uint32`、標頭註解。

### 3. 其他

- src/spell/spellcin.c include `fd2.h`，由它帶入 `spell.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `special_attack_multiplier`（`/fd2/spell`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.ap | 0xf | 1 | SPECIAL_ATTACK_MULTIPLIER_DRAGON_BREAKER | 000277b5-000277bf, 0002781e-00027836 | 法術 0x18 破龍擊的傷害倍率 15（十分之一為單位，1.5 倍） |
| m:f:runtime_char.ap | 0x14 | 1 | SPECIAL_ATTACK_MULTIPLIER_BLEAK_RADIANCE_SLASH | 000277cc-000277d6, 0002781e-00027836 | 法術 0x1C 淒煌斬的傷害倍率 20（2.0 倍） |
| m:f:runtime_char.ap | 0xc | 1 | SPECIAL_ATTACK_MULTIPLIER_BLAZING_BLADE | 000277e3-000277ed, 0002781e-00027836 | 法術 0x1D 熾炎刀的傷害倍率 12（1.2 倍） |
| m:f:runtime_char.ap | 0x12 | 1 | SPECIAL_ATTACK_MULTIPLIER_DEFAULT | 000277b5-000277fa, 0002781e-00027836, 0002a7b3-0002a7fb | 其餘法術編號的傷害倍率 18（1.8 倍）；唯一呼叫者只會再傳入 0x1E 音速刃與 0x1F |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000277bf:1 | SPECIAL_ATTACK_MULTIPLIER_DRAGON_BREAKER | 法術 0x18 破龍擊的傷害倍率 15（十分之一為單位，1.5 倍） |
| I:000277d6:1 | SPECIAL_ATTACK_MULTIPLIER_BLEAK_RADIANCE_SLASH | 法術 0x1C 淒煌斬的傷害倍率 20（2.0 倍） |
| I:000277ed:1 | SPECIAL_ATTACK_MULTIPLIER_BLAZING_BLADE | 法術 0x1D 熾炎刀的傷害倍率 12（1.2 倍） |
| I:000277fa:1 | SPECIAL_ATTACK_MULTIPLIER_DEFAULT | 其餘法術編號的傷害倍率 18（1.8 倍）；唯一呼叫者只會再傳入 0x1E 音速刃與 0x1F |
