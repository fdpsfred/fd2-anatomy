# rest_anim_anicine
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 12 筆必要候選都在 `src/anim/anicine.c` 的兩個函式裡，分成兩類：

1. **`fd2_play_full_combat_cinematic`（0x28A6C）的職業、種族與形態比較（8 筆）：沿用 HEAD 已有的常數。**
   - 0x28ABD-0x28AD4 以 `runtime_char` 陣列（0x53A45）算出攻擊方（ESI）與防守方（EBX）的位址；0x28AD6-0x28ADA 把防守方 +0x07（`form_id`）存到 [ESP+0x10]，0x28ADE-0x28AE2 把攻擊方的存到 [ESP+0xC]。0x28B51-0x28B5F 依攻擊方 +0x06（`team`）是否為 0 決定「主角色」（EAX）與「另一方」（EBX）。
   - 主角色：0x28B72 以 MOVZX 讀 +0x20（`job_id`），0x28B76 `CMP EDX,0x13`／0x28B79 `JZ`；0x28B7B 讀 +0x1F（`race_id`），0x28B7F `CMP EDX,0x4`／`JZ`、0x28B84 `CMP EDX,0x5`／0x28B87 `JNZ 0x28B99`。三者任一成立而且本章的預設背景（0x52363 表）不為 0、`form_id` 不是 0x1C（0x28B90-0x28B97）時保留預設背景，否則讀腳下格屬性（0x28B99-0x28BB2）。
   - 另一方：0x28BDA-0x28BEF 是同樣的三個比較（0x28BDE 職業 0x13，0x28BE7 種族 4，0x28BEC 種族 5），0x28BF1-0x28BF8 再排除 `form_id` 0x1C。
   - 這正是 `fd2_check_char_status_immunity` 0x1F1AC-0x1F1C1 的同一組條件（consts_job_id、consts_race_id 已審核的依據），值 0x13 是 `JOB_DRAGON_KNIGHT`、4 是 `RACE_DRAGONKIN`、5 是 `RACE_DEMON`，三個常數都已在 HEAD 的 `src/include/common.h`（第 292、319 行附近），沿用。
   - 0x28C35 `CMP dword ptr [ESP+0x10],0x37`／0x28C3A `JNZ 0x28C41`：[ESP+0x10] 是防守方的 `form_id`（0x28AD6-0x28ADA），在腳本模式（0x28C15 檢查 0x540FF）下與攻擊方形態 0x1A、0x36（0x28C27、0x28C2E）並列，任一成立就把 TAI.DAT 編號改成 3（0x28C3C）。0x37 是 consts_char_id（已審核）訂的 `CHAR_LORNA_DRAGON_KNIGHT`（洛娜 + 0x32，龍騎士形態），已在 HEAD 的 `enum char_id`，沿用。
2. **`fd2_execute_combat_hit_cinematic`（0x2939D）的命中演出數值（4 筆）。**
   - 0x293E8 與 0x29A26 `MOV dword ptr [ESP+0x74],0xffffffff`：[ESP+0x74] 是交給 `fd2_blit_indexed_sprite` 第 5 個參數（`palette_op`）的防守方繪製模式（0x297F3、0x29AC7 推入），0xFFFFFFFF 是原色複製。依 param_fd2_blit_indexed_sprite（已審核）的交出事項寫 HEAD 已有的 `RLE_PALETTE_OP_PASSTHROUGH`（`src/include/gfx.h`）。
   - 0x29789 `MOV dword ptr [ESP+0x74],0x21`：命中（0x2977D-0x29782 `oc.miss_flag` 為 0）時把同一個繪製模式設成 0x21，只維持到該子畫格結束（0x29A26 恢復成 −1）。0x21 的低 16 位元不大於 0xFF，依 `fd2_rle_blit_sprite` 0x4E676-0x4E688 的分支是剪影模式：每個不透明像素都寫成色盤索引 0x21。這是固定的色盤索引，比照 `CHAPTER_END_FLASH_COLOR`、`MENU_LIST_SCROLL_BG_COLOR` 等「用途 + COLOR」的寫法，在 `src/include/anim.h` 新增 `enum hit_flash_silhouette { HIT_FLASH_SILHOUETTE_COLOR = 0x21 }`。色盤索引 0x21 在戰鬥色盤中實際是什麼顏色沒有 asm 證據，名稱不描述顏色。
   - 同一個值在 `fd2_execute_special_attack_skill`（rest_spell_spellcin 的候選 I:00027d0a:1）有相同用途：讀 0x27D02 的 byte 是 `C6 84 24 C0 00 00 00 05`（`MOV byte ptr [ESP+0xC0],0x5`，震動索引設成 5），0x27D0A 是 `C7 84 24 BC 00 00 00 21 00 00 00`（`MOV dword ptr [ESP+0xBC],0x21`），在 ANIM_FRAME_KIND_IMPACT 的畫格上，與本單位 0x29784／0x29789 同一個樣式；[ESP+0xBC] 是交給 `fd2_step_figani_pose_animation` 的 `palette_op`（`src/spell/spellcin.c` 第 1224、1239 行），該函式原樣轉交 `fd2_blit_indexed_sprite` 的 `palette_op`（`src/anim/anicine.c` 第 1263-1265 行），所以同樣是剪影色。名稱因此不用只屬於戰鬥命中演出的 `COMBAT_HIT_`，改成兩處都適用的中性名稱 `HIT_FLASH_SILHOUETTE_COLOR`（受擊閃一下的剪影色），註解涵蓋普通攻擊命中演出與特殊攻擊技能兩處；本單位只套用自己的 0x29789，0x27D0A 交給 rest_spell_spellcin 沿用（見「交出的事項」）。
   - 0x29784 `MOV ESI,0x5`：ESI 是震動位移表的索引，命中時設成 5，每個子畫格結束時不為 0 就減 1（0x29A21-0x29A25），以 [ESP+ESI*4+0x8]／[ESP+ESI*4+0x30] 讀兩張 6 項的區域表（0x2980F、0x29A4A；表由 0x293C8-0x293E4 以 `MOV ECX,0x6`／`REP MOVSD` 從 0x5255F、0x52577 複製）。5 是最後一個索引。表的項數 6 已由 object2_00052539（已審核）決定保留字面（陣列維度 [6]），本單位的 5 也保留字面，不另訂只為 5 而設的常數。`fd2_execute_special_attack_skill` 0x27D02 的震動索引 5（`src/spell/spellcin.c` 第 1223 行 `fade_steps = 5;`，索引 `data_fd2_battle_special_attack_shake_x_offset_table`）是同一種用法，依同樣理由也應保留字面，一併寫進交給 rest_spell_spellcin 的事項。
   - 0x2947B `CMP EDX,0x3`：0x2946A 呼叫 `fd2_advance_rng_state`（0x4E893），0x2946F-0x29479 以 100（`MOV EBX,0x64`）有號取餘，0x2947E `JGE 0x29488` 小於 3 時 0x29480 把剩餘攻擊次數設成 2。3 是百分比機率門檻。`src/anim/anicombt.c` 第 908 行（I:0001e8cf:1，0x1E8BE-0x1E8D4）是同一條規則：同樣呼叫 0x4E893、`MOV EBX,0x64`、`IDIV EBX`、`CMP EDX,0x3`／`JGE`、把剩餘攻擊次數設成 2。同一批未審核的 rest_anim_anicombt 紀錄把它具名為 `enum combat_extra_hit_rule { EXTRA_HIT_CHANCE_PERCENT = 3 }`（定義在 `src/include/anim.h`），本單位原本保留字面，兩份紀錄因此矛盾。依共同規則，兩份都還沒審核通過時不各自改成對方的寫法，所以本單位暫時保留字面 3，並在「交出的事項」交給編排者定案：這條規則在兩個單位是否具名，以及由哪個單位定義。編排者定案具名時，本單位的寫法應改成 `(int)EXTRA_HIT_CHANCE_PERCENT`（有號比較，0x2947E JGE）。

## 型別、長度、邊界與依據

- `JOB_DRAGON_KNIGHT`、`RACE_DRAGONKIN`、`RACE_DEMON` 與 MOVZX 零擴展後的 32 位元值做相等比較（`CMP EDX,imm8`，0x28B76、0x28B7F、0x28B84、0x28BDE、0x28BE7、0x28BEC），號性不影響指令。`CHAR_LORNA_DRAGON_KNIGHT` 與存在堆疊的 uint32 做相等比較（0x28C35 `CMP dword ptr [ESP+0x10],0x37`）。換成常數名後編碼不變。
- `RLE_PALETTE_OP_PASSTHROUGH` 是 −1，指派給 `uint32 sprite_palette_color` 時轉成 0xFFFFFFFF，`MOV dword ptr [ESP+0x74],0xffffffff`（0x293E8、0x29A26）不變。
- `HIT_FLASH_SILHOUETTE_COLOR` = 0x21 在本單位只用來指派給 `uint32 sprite_palette_color`（0x29789），沒有比較；enum 沒有被註明的儲存位置，Ghidra 端由 ghidra_apply.py 以放得下的最小大小建立在 `/fd2/anim`。
- 保留字面的 5（0x29784 `MOV ESI,0x5`）與 3（0x2947B `CMP EDX,0x3`，有號比較，`% 100` 的結果在 0..99）不變。
- 本單位沒有全域、沒有 struct 欄位候選，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有內容。已 commit 的其他設計紀錄「交出的事項」中點名本單位的各項：

1. `rebuild_info/records/data/consts_char_id.md`（I:00028c35:1，0x28C35）：成立。讀過 0x28AD6-0x28ADA 與 0x28C15-0x28C3C，[ESP+0x10] 是防守方的 `form_id`，寫 `CHAR_LORNA_DRAGON_KNIGHT`。
2. `rebuild_info/records/data/consts_job_id.md`（`p_spotlight->job_id != 0x13`、`p_terrain->job_id == 0x13`，0x28B76、0x28BDE）：成立。兩處都是 MOVZX 讀 +0x20 後與 0x13 相等比較，與 0x1F1B0 同一條件，寫 `JOB_DRAGON_KNIGHT`。
3. `rebuild_info/records/data/consts_race_id.md`（I:00028b7f:1、I:00028b84:1、I:00028be7:1、I:00028bec:1）：成立。四處都是 MOVZX 讀 +0x1F 後與 4、5 相等比較（0x28B7B-0x28B87、0x28BE3-0x28BEF），寫 `RACE_DRAGONKIN`、`RACE_DEMON`。
4. `rebuild_info/records/data/param_fd2_blit_indexed_sprite.md`（I:000293e8:1、I:00029a26:1，0x293E8、0x29A26）：成立。[ESP+0x74] 在 0x297F3、0x29AC7 推入當 `fd2_blit_indexed_sprite` 第 5 個參數，寫 `RLE_PALETTE_OP_PASSTHROUGH`。
5. `rebuild_info/records/data/consts_figani_resource.md`（M:0002ba4c:R，0x2BA4C）：這筆已由 consts_figani_resource 自己在「個別決定」認領（`anim_sheet.frame_count`），不在本單位候選中，本單位不重複認領、沒有要做的事。同節對 `fd2_animate_spell_hit_cinematic` 參數名的意見交給第 36 張，不屬於資料物件設計。
6. `rebuild_info/records/data/consts_figani_resource.md`（持有 fd2_blit_indexed_sprite 呼叫者紀錄的單位，0x2935B）：本單位的候選沒有直接讀精靈表檔頭或資料塊的指令，沒有要沿用或補充的欄位名稱。
7. `rebuild_info/records/data/base_composite_area.md`（0x2BA4F 的 0x49C0；0x297DD 起命中震動版面的 0x190、0x3EA8）：這些紀錄不在本單位候選中，0x49C0（I:0002ba4f:1）與 0x3EA8、0x190 由 params_anim_anicine、param_fd2_blit_indexed_sprite、param_fd2_blit_rectangle 持有並決定（HEAD 已是 `HIT_SHAKE_AREA_*`），本單位沒有要做的事。
8. `rebuild_info/records/data/base_screen_dimensions.md`（D:000292bc:1、D:00029309:1）：已由 base_screen_dimensions 認領，本單位不必處理。

## 重大翻案

- `src/anim/anicine.c` `fd2_play_full_combat_cinematic` 標頭註解把預設背景的條件寫成「job 0x13, or archetype 4/5 with portrait != 0x1C」，其實 4／5 是種族（龍人、魔族），而且排除形態 0x1C 的條件同時套用在職業與種族兩者上（0x28B72-0x28B97、0x28BDA-0x28BF8）。

## 交出的事項

- 給編排者：請定案「3% 多打一下」這條規則的寫法。`src/anim/anicine.c` 第 812 行（I:0002947b:1，本單位，0x2946A-0x29480）與 `src/anim/anicombt.c` 第 908 行（I:0001e8cf:1，rest_anim_anicombt，0x1E8BE-0x1E8D4）的 asm 相同：呼叫 `fd2_advance_rng_state`（0x4E893）、`MOV EBX,0x64`、有號 `IDIV EBX`、`CMP EDX,0x3`／`JGE`，小於 3 時把剩餘攻擊次數設成 2。兩份紀錄都沒審核通過，目前 rest_anim_anicombt 具名（在 `src/include/anim.h` 新增 `enum combat_extra_hit_rule { EXTRA_HIT_CHANCE_PERCENT = 3 }`，插在 `enum floating_damage_queue` 結尾之後），本單位保留字面 3。要定案的是：(1) 兩處是否具名；(2) 具名時由哪個單位定義 enum（另一個單位寫明前置單位，或兩份紀錄寫出逐字相同的整段並以 HEAD 中不會被改動的固定錨點插入）。定案具名時，本單位要改的是：決定表 `expr:INT_SREM`／0x3 那一列改成 `EXTRA_HIT_CHANCE_PERCENT`、第 812 行改成 `if (fd2_advance_rng_state() % 100 < (int)EXTRA_HIT_CHANCE_PERCENT) {`、第 811 行註解 `/* 3% bonus-hit roll keys off the RNG return value (see header note). */` 改成 `/* EXTRA_HIT_CHANCE_PERCENT bonus-hit roll keys off the RNG return value (see header note). */`。依據：0002946a-00029480, 0001e8be-0001e8d4。
- 給 rest_spell_spellcin，位置 `src/spell/spellcin.c` `fd2_execute_special_attack_skill` 第 1223-1224 行（I:00027d0a:1 與 0x27D02 的震動索引）：0x27D0A `MOV dword ptr [ESP+0xBC],0x21` 是在撞擊畫格把目標畫成剪影的色盤索引，與本單位 0x29789 同值同義，請沿用本單位在 `src/include/anim.h` 新增的 `HIT_FLASH_SILHOUETTE_COLOR`，不要另取名稱：第 1224 行 `                palette_color_or_neg1 = 0x21;` 改成 `                palette_color_or_neg1 = HIT_FLASH_SILHOUETTE_COLOR;`。0x27D02 `MOV byte ptr [ESP+0xC0],0x5`（第 1223 行 `fade_steps = 5;`）是 6 項震動表的最後一個索引，與本單位 0x29784 同一用法，保留字面 5。enum 的定義段（下面逐字相同）由兩個單位各自以「檔中還沒有就插在 `/* ---- globals ---- */` 之前；已有就確認逐字相同後跳過，不同就回報 blocked」的方式套用，順序無關：

```c
/* Palette index a battle cinematic draws the struck target in on an impact
 * frame (fd2_execute_combat_hit_cinematic and
 * fd2_execute_special_attack_skill): passed as the palette_op of
 * fd2_blit_indexed_sprite, a value <= 0xFF turns every opaque pixel into it
 * (silhouette). */
enum hit_flash_silhouette {
    HIT_FLASH_SILHOUETTE_COLOR = 0x21  /* palette index */
};
```

  依據：00027d02-00027d0a, 00029784-00029789, 00029a26。

## 套用

src/ 修改（只換常數名、加一個 enum 與改註解，FD2.EXE 應逐 byte 不變）：

1. `src/include/anim.h`：rest_spell_spellcin 也會用這一段。檔中還沒有這一段就插在 `/* ---- globals ---- */` 這一行之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Palette index a battle cinematic draws the struck target in on an impact
 * frame (fd2_execute_combat_hit_cinematic and
 * fd2_execute_special_attack_skill): passed as the palette_op of
 * fd2_blit_indexed_sprite, a value <= 0xFF turns every opaque pixel into it
 * (silhouette). */
enum hit_flash_silhouette {
    HIT_FLASH_SILHOUETTE_COLOR = 0x21  /* palette index */
};
```

2. `src/anim/anicine.c`（`fd2_play_full_combat_cinematic`）：
   - 第 398 行 `    if ((((p_spotlight->job_id != 0x13) && (p_spotlight->race_id != 4)) &&` 改成 `    if ((((p_spotlight->job_id != JOB_DRAGON_KNIGHT) && (p_spotlight->race_id != RACE_DRAGONKIN)) &&`。
   - 第 399 行 `         (p_spotlight->race_id != 5)) ||` 改成 `         (p_spotlight->race_id != RACE_DEMON)) ||`。
   - 第 422 行 `    if ((((p_terrain->job_id == 0x13) || (p_terrain->race_id == 4)) ||` 改成 `    if ((((p_terrain->job_id == JOB_DRAGON_KNIGHT) || (p_terrain->race_id == RACE_DRAGONKIN)) ||`。
   - 第 423 行 `         (p_terrain->race_id == 5)) &&` 改成 `         (p_terrain->race_id == RACE_DEMON)) &&`。
   - 第 441 行 `            (defender_portrait == 0x37)) {` 改成 `            (defender_portrait == CHAR_LORNA_DRAGON_KNIGHT)) {`。
   - 標頭註解第 316-317 行兩行一起換掉：原文
     ` * but for immune (job 0x13, or archetype 4/5 with portrait != 0x1C)`
     ` * classes whose under-foot tile is wrong, use the per-chapter override`
     改成下面三行（第 318-319 行不動）：
     ` * but for chars that are JOB_DRAGON_KNIGHT, RACE_DRAGONKIN or RACE_DEMON`
     ` * and whose form_id is not CHAR_DAKSE, whose under-foot tile is wrong,`
     ` * use the per-chapter override`
     換完後 316-320 行連讀是「... but for chars that are JOB_DRAGON_KNIGHT, RACE_DRAGONKIN or RACE_DEMON and whose form_id is not CHAR_DAKSE, whose under-foot tile is wrong, use the per-chapter override byte data_fd2_chapter_combat_cinematic_mode_per_chapter[chapter] when that byte is non-zero.」（條件依據 0x28B72-0x28B97、0x28BDA-0x28BF8）。
   - 標頭註解第 323 行 ` * portraits (attacker 0x1A/0x36 or defender 0x37).` 改成 ` * portraits (attacker CHAR_SAINT_KOLAS / CHAR_ARES_DRAGON_KNIGHT or defender CHAR_LORNA_DRAGON_KNIGHT).`。
3. `src/anim/anicine.c`（`fd2_execute_combat_hit_cinematic`）：
   - 第 796 行 `    sprite_palette_color = 0xFFFFFFFF;` 改成 `    sprite_palette_color = RLE_PALETTE_OP_PASSTHROUGH;`。
   - 第 917 行 `                    sprite_palette_color = 0x21;` 改成 `                    sprite_palette_color = HIT_FLASH_SILHOUETTE_COLOR;`。
   - 第 1012 行 `                sprite_palette_color = 0xFFFFFFFF;` 改成 `                sprite_palette_color = RLE_PALETTE_OP_PASSTHROUGH;`。
   - 第 811-812 行（註解與 `% 100 < 3`）與第 916 行的 `shake_idx = 5;` 不動（811-812 行待編排者定案，見「交出的事項」）。
4. tests/ 沒有引用這些字面值或名稱，不用改。

行號以 HEAD 為準；每一行都以上面寫出的整行原文定位，只換該行。

### 手動

- 無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_execute_combat_hit_cinematic:sprite_palette_color | 0xffffffff | 2 | RLE_PALETTE_OP_PASSTHROUGH | 000293e8, 00029a26, 000297f3, 00029ac7 | 防守方繪製模式的初值與每個子畫格結束時的恢復值：原色複製 |
| m:b:ptr:f:runtime_char[]+0x1f | 0x4 | 2 | RACE_DRAGONKIN | 00028b7b-00028b82, 00028be3-00028bea | +0x1F 零擴展後與 4 相等比較，與 0x1F1B9 同一條件 |
| m:b:ptr:f:runtime_char[]+0x1f | 0x5 | 2 | RACE_DEMON | 00028b84-00028b87, 00028bec-00028bef | +0x1F 零擴展後與 5 相等比較，與 0x1F1BE 同一條件 |
| m:b:ptr:f:runtime_char[]+0x20 | 0x13 | 2 | JOB_DRAGON_KNIGHT | 00028b72-00028b79, 00028bda-00028be1 | +0x20 零擴展後與 0x13 相等比較，與 0x1F1B0 同一條件 |
| expr:INT_SREM | 0x3 | 1 | 3 | 0002946a-00029480, 0001e8be-0001e8d4 | 亂數 % 100 小於 3 時剩餘攻擊次數設成 2；與 rest_anim_anicombt 的 0x1E8CF 同一條規則，是否具名交編排者定案（見交出的事項），暫時保留字面 |
| local:fd2_execute_combat_hit_cinematic:iVar4 | 0x5 | 1 | 5 | 00029784, 0002980f, 00029a21-00029a25, 00029a4a | 震動表（6 項，項數保留字面）的最後一個索引，保留字面 |
| local:fd2_execute_combat_hit_cinematic:sprite_palette_color | 0x21 | 1 | HIT_FLASH_SILHOUETTE_COLOR | 00029789, 000297f3, 0004e676-0004e688, 00027d0a | 命中後一個子畫格把防守方畫成色盤索引 0x21 的剪影；特殊攻擊技能 0x27D0A 同值同義，交 rest_spell_spellcin 沿用 |
| m:b:ptr:f:runtime_char[]+0x7 | 0x37 | 1 | CHAR_LORNA_DRAGON_KNIGHT | 00028ad6-00028ada, 00028c35-00028c3c | 防守方 form_id 等於 0x37（洛娜的龍騎士形態）時 TAI.DAT 編號改成 3 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00028b76:1 | JOB_DRAGON_KNIGHT | +0x20 零擴展後與 0x13 相等比較，與 0x1F1B0 同一條件 |
| I:00028b7f:1 | RACE_DRAGONKIN | +0x1F 零擴展後與 4 相等比較，與 0x1F1B9 同一條件 |
| I:00028b84:1 | RACE_DEMON | +0x1F 零擴展後與 5 相等比較，與 0x1F1BE 同一條件 |
| I:00028bde:1 | JOB_DRAGON_KNIGHT | +0x20 零擴展後與 0x13 相等比較，與 0x1F1B0 同一條件 |
| I:00028be7:1 | RACE_DRAGONKIN | +0x1F 零擴展後與 4 相等比較，與 0x1F1B9 同一條件 |
| I:00028bec:1 | RACE_DEMON | +0x1F 零擴展後與 5 相等比較，與 0x1F1BE 同一條件 |
| I:00028c35:1 | CHAR_LORNA_DRAGON_KNIGHT | 防守方 form_id 等於 0x37（洛娜的龍騎士形態）時 TAI.DAT 編號改成 3 |
| I:000293e8:1 | RLE_PALETTE_OP_PASSTHROUGH | 防守方繪製模式的初值與每個子畫格結束時的恢復值：原色複製 |
| I:0002947b:1 | 3 | 亂數 % 100 小於 3 時剩餘攻擊次數設成 2；與 rest_anim_anicombt 的 0x1E8CF 同一條規則，是否具名交編排者定案（見交出的事項），暫時保留字面 |
| I:00029784:1 | 5 | 震動表（6 項，項數保留字面）的最後一個索引，保留字面 |
| I:00029789:1 | HIT_FLASH_SILHOUETTE_COLOR | 命中後一個子畫格把防守方畫成色盤索引 0x21 的剪影；特殊攻擊技能 0x27D0A 同值同義，交 rest_spell_spellcin 沿用 |
| I:00029a26:1 | RLE_PALETTE_OP_PASSTHROUGH | 防守方繪製模式的初值與每個子畫格結束時的恢復值：原色複製 |
