# consts_race_id
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

種族編號是 `runtime_char` +0x1F `race_id` 的值（0x01–0x0A，共 10 個，名稱取自 assets/proper_nouns.md「種族」）。同一個編號也是 `character_base.race_id` 與 `enemy_data.race_id`（兩張基礎資料表每筆的第 1 個 byte）：fd2_init_runtime_char_for_battle 在 0x10DD2 以 `MOV DL,[EAX]` 讀 enemy_data +0（EAX 是 0x10DAC 呼叫 0x4E4FF 取得的 enemy_data 記錄）、0x10DD8 寫進 +0x1F；0x10E78 以 `MOV CL,[EDI]` 讀 character_base +0（EDI 是 0x10E2C 呼叫 0x4E4E8 取得的 character_base 記錄）、0x10E7E 寫進 +0x1F。

本單位把這個空間寫成一個列舉 `enum race_id`，放在 `src/include/common.h`（`runtime_char` 所在的共用 header；戰鬥、選單、繪製多個子系統都比較這些值），Ghidra category `/fd2/common`。

10 個種族全部列出，常數名是 `RACE_` 加對照表的識別字（`RACE_HUMAN` = 0x01 … `RACE_DRAGON` = 0x0A）。名稱是對照表的封閉事實（FDTXT.DAT 名稱頁），不需要逐個判斷；其他單位之後退回的同類常數可以直接取用，不必再改 header。對照表沒有 0x00，本列舉也不定義。

本單位候選中使用的三個值（6 筆全部讀過 asm）：

| 常數 | 值 | 用途與位址 |
| --- | --- | --- |
| `RACE_DRAGONKIN` | 0x04 | fd2_check_char_is_flying：0x1F1B5 以 MOVZX 讀 +0x1F，0x1F1B9 與 4 比較，0x1F1BC 相等就跳到 0x1F1C3 回 1（前面 0x1F1A3-0x1F1AA 先排除 `form_id` 0x1C；與職業 0x13 並列，0x1F1AC-0x1F1B3） |
| `RACE_DEMON` | 0x05 | 同一函式的下一個比較：0x1F1BE 與 5 比較，0x1F1C1 不相等就跳到 0x1F1C9 回 0，相等落到 0x1F1C3 回 1 |
| `RACE_DRAGON` | 0x0A | 4 處，都是「種族是龍的單位不算一般單位」：fd2_game_main_loop 0x11905-0x1190C（游標選到的單位是龍就跳到 0x11AA3 回 0，不開指令）、0x11A09-0x11A10（是龍就不呼叫 0x17AED 開狀態畫面）；fd2_count_active_chars_for_team_filter 0x1B634-0x1B63B（是龍就跳回 0x1B608 不計入人數）；fd2_render_terrain_info_hud_panel 0x1AE37-0x1AE3E（是龍而且 0x1AE40-0x1AE47 的 +0x06 隊伍等於 1 時跳到共用結尾 0x1317D，不畫角色圖與 HP） |

- 4 處 0x0A 的前一道檢查都是 `form_id`（+0x07）等於 0x79 就同樣跳過（0x118FC、0x11A00、0x1B62F、0x1AE2E），0x79 屬於 form_id／char_id 的值，不是本單位的常數。
- 0x1AE3B 的寫法與其他三處不同（JNZ 而不是 JZ，還要再看隊伍），但比較的對象同樣是 +0x1F、值同樣是種族 0x0A，同義，留在同一組。

### 欄位註明

`runtime_char.race_id`（common.h，uint8）、`enemy_data.race_id` 與 `character_base.race_id`（table.h，uint8）加上 `/* enum race_id */`。三個欄位都是 1 byte，Ghidra 的 `race_id` 建立成 1 byte。

`fd2_load_chapter_portraits_and_dump_tmp(uint32 spawn_group)` 與 `fd2_animate_party_addition_with_appear_effect(uint32 target_race_id)` 的參數不加註明：它們不是種族編號，而是出場群組。前者 0x10B5B `MOV EDI,dword ptr [ESP+0x10]` 讀進參數，與 0x10BE4 `MOVZX EAX,byte ptr [EAX+0x15]` 讀出的出場紀錄 `char_spawn_record.spawn_group` 做相等比較（0x10BE8 `CMP EAX,EDI`、0x10BEA `JNZ`）；後者在 0x329FE `PUSH dword ptr [ESP+0x24]` 把自己的參數原樣交給前者（0x32A02 `CALL 0x10B4E`）。

## 型別、長度、邊界與依據

- 值域 0x01–0x0A，1 byte 放得下。5 處讀取（供 6 個比較使用）都是零擴展（MOVZX：0x1F1B5、0x11905、0x11A09、0x1B634、0x1AE37；0x1F1B5 讀進 EAX 的值同時供 0x1F1B9 的 `CMP EAX,4` 與 0x1F1BE 的 `CMP EAX,5` 兩個比較使用，中間沒有再讀一次），兩處初始化寫入都是 1 byte（0x10DD8、0x10E7E 的 `MOV byte ptr`），維持 uint8。
- 本設計沒有任何宣告成 enum 型別的儲存，版面不受影響。
- 號性：6 個比較全部是相等比較（JZ／JNZ：0x1F1BC、0x1F1C1、0x1190C、0x11A10、0x1B63B、0x1AE3E），沒有大小比較，常數的號性不影響產生的指令，src/ 直接寫常數名、不必轉型。
- 邊界：程式沒有檢查種族編號的範圍；顯示時直接以 `race_id + 0x8C` 當文字頁（runtime_char.md，0x181FB-0x181FF），所以不定義個數或上下界常數（沒有 asm 依據）。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「決定」退回的三組（位置 m:f:runtime_char.race_id，值 0x4、0x5、0xa；0x1F1B9、0x1F1BE、0x11909、0x11A0D、0x1AE3B、0x1B638）：逐筆讀過 asm，都是與 +0x1F 的相等比較，寫成 `RACE_DRAGONKIN`、`RACE_DEMON`、`RACE_DRAGON`。
- 其他已 commit 的設計紀錄的「交出的事項」沒有點名本單位或本單位候選位址的項目。

## 重大翻案

- src/ 註解把 fd2_count_active_chars_for_team_filter 跳過的單位說成「boss／特殊單位」，其實跳過的是種族為「龍」的單位（火龍、雷龍、暗黑龍這一類）：隊伍人數統計不把龍算進去（0x1B634-0x1B63B）。
- src/ 註解把 fd2_check_char_is_flying 的條件說成「archetype_flag 4 或 5」，其實是種族為「龍人」或「魔族」（加上職業龍騎士）的單位被這個函式判為免疫（0x1F1B5-0x1F1C1）。

## 交出的事項

- **rest_anim_anicine**：fd2_play_full_combat_cinematic 與 +0x1F 比較的 4、5（I:00028b7f:1、I:00028b84:1、I:00028be7:1、I:00028bec:1；src/anim/anicine.c 的 `race_id != 4`、`race_id != 5`、`race_id == 4`、`race_id == 5`）推論是同一組種族值，該單位讀 asm 後沿用 `RACE_DRAGONKIN`、`RACE_DEMON` 或退回本單位（本單位沒有讀那一段 asm）。
- **rest_ui_menu_menufld**：fd2_open_tactical_overview_zoom 與 +0x1F 比較的 0x0A（I:0002024a:1；src/ui_menu/menufld.c 的 `rt->race_id != 0x0a`）推論是 `RACE_DRAGON`，該單位讀 asm 後沿用或退回本單位。
- **params_rsrc_rsrc（或擁有該參數的單位）**：`fd2_load_chapter_portraits_and_dump_tmp` 的參數是 `uint32 spawn_group`（出場群組，0x10B5B、0x10BE4-0x10BEA），不是種族編號。`fd2_animate_party_addition_with_appear_effect` 的參數在 src/ 叫 `target_race_id`，src/anim/aniui.c 的註解又說成「joining recruit / party-slot id」，兩者都不對：它在 0x329FE 原樣轉推給 `fd2_load_chapter_portraits_and_dump_tmp`，同樣是出場群組；這個參數名與註解由擁有該函式的單位更正。
- **第 36 張（逐函式改寫）**：
  - src/battle/btl_turn.c fd2_count_active_chars_for_team_filter 標頭註解的「archetype_flag != 10 (exclude boss / special unit)」改成 race_id != RACE_DRAGON（種族龍不計入）。
  - src/battle/battle.c fd2_check_char_is_flying 標頭註解的「archetype_flag 4 or 5」改成 race_id 是 RACE_DRAGONKIN 或 RACE_DEMON。
  - src/gfx/rndstat.c fd2_render_terrain_info_hud_panel 標頭註解的「not an archetype-10 enemy」改成「種族龍而且隊伍是 1（TEAM_NPC）」（0x1AE3B-0x1AE47）；同檔「name/archetype/job」「page = archetype_flag + 0x8C」的 archetype 改成 race。
- **第 39 張（知識庫翻新）**：assets/races.md 等知識庫補上種族值在程式中的四個用途：龍人與魔族免疫（0x1F1B5-0x1F1C1）、龍不能被游標選取或開狀態畫面（0x11905-0x1190C、0x11A09-0x11A10）、龍不計入隊伍人數（0x1B634-0x1B63B）、隊伍 1 的龍不顯示在地形資訊面板（0x1AE37-0x1AE47）。

## 套用

只把字面值換成常數名、加註明；FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準，已移動時以「函式名加原文」定位。

### 1. src/include/common.h

緊接在 `#pragma pack(1)`（它的下一個宣告是 `inventory_slot` 的 `typedef struct`）那一行之前插入（前面若已有 `enum job_id`／`enum job_id_range`，放在它們之後），後面留一個空行：

```c
/* Race ids: the values of runtime_char.race_id, copied from
 * character_base.race_id / enemy_data.race_id (race name page = race_id + 0x8C). */
enum race_id {
    RACE_HUMAN       = 0x01, /* 人類 */
    RACE_ELF         = 0x02, /* 精靈 */
    RACE_LEOPARDFOLK = 0x03, /* 豹人 */
    RACE_DRAGONKIN   = 0x04, /* 龍人 */
    RACE_DEMON       = 0x05, /* 魔族 */
    RACE_MACHINE     = 0x06, /* 機械 */
    RACE_ELEMENTAL   = 0x07, /* 元素 */
    RACE_ORC         = 0x08, /* 獸人 */
    RACE_OTHER       = 0x09, /* 其他 */
    RACE_DRAGON      = 0x0A  /* 龍 */
};
```

`runtime_char` 的欄位行尾加上註明：

```c
    uint8  race_id;             /* +0x1F */ /* enum race_id */
```

### 2. src/include/table.h

`enemy_data` 的欄位行尾加上註明：

```c
    uint8  race_id;             /* +0 */ /* enum race_id */
```

`character_base` 的欄位行尾加上註明：

```c
    uint8  race_id;             /* +0  */ /* enum race_id */
```

### 3. src/battle/battle.c

fd2_check_char_is_flying（第 246-247 行）：`|| rc->race_id == 4` → `|| rc->race_id == RACE_DRAGONKIN`；`|| rc->race_id == 5)) {` → `|| rc->race_id == RACE_DEMON)) {`。

### 4. src/battle/btl_turn.c

fd2_count_active_chars_for_team_filter（第 817 行）：`pc->race_id != 10) {` → `pc->race_id != RACE_DRAGON) {`。

### 5. src/ui_menu/menu.c

fd2_game_main_loop 內兩處（第 226-227 行與第 274-275 行），都是 `data_fd2_battle_runtime_char_array_ptr[sel].race_id` 換行後的 `!= 10)) {` → `!= RACE_DRAGON)) {`。

### 6. src/gfx/rndstat.c

fd2_render_terrain_info_hud_panel（第 850 行）：`if (rc->race_id == 10 && rc->team == TEAM_NPC) {` → `if (rc->race_id == RACE_DRAGON && rc->team == TEAM_NPC) {`。

### 7. 其他

- tests/ 沒有引用這些字面值的原始碼，不需修改。
- src/anim/anicine.c 與 src/ui_menu/menufld.c 的同值字面值屬於其他單位，本次不動。
- 建置後 FD2.EXE 應與套用前逐 byte 相同。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.race_id | 0xa | 4 | RACE_DRAGON | 00011909,00011a0d,0001ae3b,0001b638 | 種族龍；4 處都是與 +0x1F 的相等比較 |
| m:f:runtime_char.race_id | 0x4 | 1 | RACE_DRAGONKIN | 0001f1b5,0001f1b9,0001f1bc | 種族龍人 |
| m:f:runtime_char.race_id | 0x5 | 1 | RACE_DEMON | 0001f1b5,0001f1be,0001f1c1 | 種族魔族 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00011909:1 | RACE_DRAGON | 種族龍；4 處都是與 +0x1F 的相等比較 |
| I:00011a0d:1 | RACE_DRAGON | 種族龍；4 處都是與 +0x1F 的相等比較 |
| I:0001ae3b:1 | RACE_DRAGON | 種族龍；4 處都是與 +0x1F 的相等比較 |
| I:0001b638:1 | RACE_DRAGON | 種族龍；4 處都是與 +0x1F 的相等比較 |
| I:0001f1b9:1 | RACE_DRAGONKIN | 種族龍人 |
| I:0001f1be:1 | RACE_DEMON | 種族魔族 |
