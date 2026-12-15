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
   - 這正是 `fd2_check_char_is_flying` 0x1F1AC-0x1F1C1 的同一組條件（consts_job_id、consts_race_id 已審核的依據），值 0x13 是 `JOB_DRAGON_KNIGHT`、4 是 `RACE_DRAGONKIN`、5 是 `RACE_DEMON`，三個常數都已在 HEAD 的 `src/include/common.h`（第 292、319 行附近），沿用。
   - 0x28C35 `CMP dword ptr [ESP+0x10],0x37`／0x28C3A `JNZ 0x28C41`：[ESP+0x10] 是防守方的 `form_id`（0x28AD6-0x28ADA），在腳本模式（0x28C15 檢查 0x540FF）下與攻擊方形態 0x1A、0x36（0x28C27、0x28C2E）並列，任一成立就把 TAI.DAT 編號改成 3（0x28C3C）。0x37 是 consts_char_id（已審核）訂的 `CHAR_LORNA_DRAGON_KNIGHT`（洛娜 + 0x32，龍騎士形態），已在 HEAD 的 `enum char_id`，沿用。
2. **`fd2_execute_combat_hit_cinematic`（0x2939D）的命中演出數值（4 筆）。**
   - 0x293E8 與 0x29A26 `MOV dword ptr [ESP+0x74],0xffffffff`：[ESP+0x74] 是交給 `fd2_blit_indexed_sprite` 第 5 個參數（`palette_op`）的防守方繪製模式（0x297F3、0x29AC7 推入），0xFFFFFFFF 是原色複製。依 param_fd2_blit_indexed_sprite（已審核）的交出事項寫 HEAD 已有的 `RLE_PALETTE_OP_PASSTHROUGH`（`src/include/gfx.h`）。
   - 0x29789 `MOV dword ptr [ESP+0x74],0x21`：命中（0x2977D-0x29782 `oc.miss_flag` 為 0）時把同一個繪製模式設成 0x21，只維持到該子畫格結束（0x29A26 恢復成 −1）。0x21 的低 16 位元不大於 0xFF，依 `fd2_rle_blit_sprite` 0x4E676-0x4E688 的分支是剪影模式：每個不透明像素都寫成色盤索引 0x21。這是固定的色盤索引，比照 `CHAPTER_END_FLASH_COLOR`、`MENU_LIST_SCROLL_BG_COLOR` 等「用途 + COLOR」的寫法，在 `src/include/anim.h` 新增 `enum hit_flash_silhouette { HIT_FLASH_SILHOUETTE_COLOR = 0x21 }`。色盤索引 0x21 在戰鬥色盤中實際是什麼顏色沒有 asm 證據，名稱不描述顏色。
   - 同一個值在 `fd2_execute_special_attack_skill`（rest_spell_spellcin 的候選 I:00027d0a:1）有相同用途：讀 0x27D02 的 byte 是 `C6 84 24 C0 00 00 00 05`（`MOV byte ptr [ESP+0xC0],0x5`，震動索引設成 5），0x27D0A 是 `C7 84 24 BC 00 00 00 21 00 00 00`（`MOV dword ptr [ESP+0xBC],0x21`），在 ANIM_FRAME_KIND_IMPACT 的畫格上，與本單位 0x29784／0x29789 同一個樣式；[ESP+0xBC] 是交給 `fd2_step_figani_pose_animation` 的 `palette_op`（`src/spell/spellcin.c` 第 1224、1239 行），該函式原樣轉交 `fd2_blit_indexed_sprite` 的 `palette_op`（`src/anim/anicine.c` 第 1263-1265 行），所以同樣是剪影色。名稱因此不用只屬於戰鬥命中演出的 `COMBAT_HIT_`，改成兩處都適用的中性名稱 `HIT_FLASH_SILHOUETTE_COLOR`（受擊閃一下的剪影色），註解涵蓋普通攻擊命中演出與特殊攻擊技能兩處；本單位只套用自己的 0x29789，0x27D0A 交給 rest_spell_spellcin 沿用（見「交出的事項」）。
   - 0x29784 `MOV ESI,0x5`：ESI 是震動位移表的索引，命中時設成 5，每個子畫格結束時不為 0 就減 1（0x29A21-0x29A25），以 [ESP+ESI*4+0x8]／[ESP+ESI*4+0x30] 讀兩張 6 項的區域表（0x2980F、0x29A4A；表由 0x293C8-0x293E4 以 `MOV ECX,0x6`／`REP MOVSD` 從 0x5255F、0x52577 複製）。5 是最後一個索引。表的項數 6 已由 object2_00052539（已審核）決定保留字面（陣列維度 [6]），本單位的 5 也保留字面，不另訂只為 5 而設的常數。`fd2_execute_special_attack_skill` 0x27D02 的震動索引 5（`src/spell/spellcin.c` 第 1223 行 `fade_steps = 5;`，索引 `data_fd2_battle_special_attack_shake_x_offset_table`）是同一種用法，依同樣理由也應保留字面，一併寫進交給 rest_spell_spellcin 的事項（此全域已由請求第 33 則刪除，改成 `fd2_execute_special_attack_skill` 的區域陣列 `shake_x` 的初值）。
   - 0x2947B `CMP EDX,0x3`：0x2946A 呼叫 `fd2_advance_rng_state`（0x4E893），0x2946F-0x29479 以 100（`MOV EBX,0x64`）有號取餘，0x2947E `JGE 0x29488` 小於 3 時 0x29480 把剩餘攻擊次數設成 2。3 是百分比機率門檻（3% 多打一下）。`src/anim/anicombt.c` 第 908 行（I:0001e8cf:1，0x1E8BE-0x1E8D4）是同一條規則：同樣呼叫 0x4E893、`MOV EBX,0x64`、`IDIV EBX`、`CMP EDX,0x3`／0x1E8D2 `JGE`、0x1E8D4 把剩餘攻擊次數設成 2。編排者定案兩處都具名，共用定義 `enum combat_extra_hit_rule { EXTRA_HIT_CHANCE_PERCENT = 3 }` 在 `src/include/anim.h` 的 `enum floating_damage_queue` 結尾之後，註解列出擲骰所在的兩個函式 `fd2_animate_combat_hit_with_hp_drain` 與 `fd2_execute_combat_hit_cinematic`（見「套用」第 1 項）。本單位的寫法是 `(int)EXTRA_HIT_CHANCE_PERCENT`。

## 型別、長度、邊界與依據

- `JOB_DRAGON_KNIGHT`、`RACE_DRAGONKIN`、`RACE_DEMON` 與 MOVZX 零擴展後的 32 位元值做相等比較（`CMP EDX,imm8`，0x28B76、0x28B7F、0x28B84、0x28BDE、0x28BE7、0x28BEC），號性不影響指令。`CHAR_LORNA_DRAGON_KNIGHT` 與存在堆疊的 uint32 做相等比較（0x28C35 `CMP dword ptr [ESP+0x10],0x37`）。換成常數名後編碼不變。
- `RLE_PALETTE_OP_PASSTHROUGH` 是 −1，指派給 `uint32 sprite_palette_color` 時轉成 0xFFFFFFFF，`MOV dword ptr [ESP+0x74],0xffffffff`（0x293E8、0x29A26）不變。
- `HIT_FLASH_SILHOUETTE_COLOR` = 0x21 在本單位只用來指派給 `uint32 sprite_palette_color`（0x29789），沒有比較；enum 沒有被註明的儲存位置，Ghidra 端由 ghidra_apply.py 以放得下的最小大小建立在 `/fd2/anim`。
- 保留字面的 5（0x29784 `MOV ESI,0x5`）不變。
- `EXTRA_HIT_CHANCE_PERCENT` = 3 只在 0x2947B `CMP EDX,0x3` 與 `% 100` 的餘數比較；asm 是 0x29476 `SAR EDX,0x1F`／0x29479 `IDIV EBX` 的有號取餘與 0x2947E `JGE` 的有號比較。src/ 第 813 行左邊是 `uint32`（`fd2_advance_rng_state` 在 `src/include/battle.h` 宣告回傳 `uint32`），`(int)EXTRA_HIT_CHANCE_PERCENT` 與原本的字面 3 一樣是 int 常數 3，在比較中轉成無號的方式相同，換名後編碼不變。`fd2_advance_rng_state` 回傳 16 位元種子零擴展的值（`src/battle/battle.c` 第 21-29 行），在 0..0xFFFF，有號與無號取餘結果相同。enum 沒有被註明的儲存位置，Ghidra 端由 ghidra_apply.py 建立在 `/fd2/anim`。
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
9. 跨單位一致性檢查（編排者定案「3% 多打一下」具名，I:0002947b:1，0x2947B）：成立。重讀 0x2946A-0x29480 與 0x1E8BE-0x1E8D4，兩處都是 `CALL 0x4E893`、`MOV EDX,EAX`、`MOV EBX,0x64`、`SAR EDX,0x1F`、`IDIV EBX`、`CMP EDX,0x3`、`JGE`、小於 3 時把剩餘攻擊次數（[ESP+0x4C]／[ESP+0x4]）設成 2，是同一條規則。本單位改寫成 `(int)EXTRA_HIT_CHANCE_PERCENT`，定義段照編排者的定稿逐字寫進「套用」。
10. 跨單位一致性檢查（編排者定案 `enum combat_extra_hit_rule` 註解第 2 行，0x1E8D2、0x2946A-0x29480）：成立。重讀 byte：0x2946A `E8 24 54 02 00`（`CALL 0x4E893`）、0x2947B `83 FA 03`（`CMP EDX,0x3`）、0x2947E `7D 08`（`JGE`）、0x29480 `C7 44 24 4C 02 00 00 00`（剩餘攻擊次數設成 2），都在 `fd2_execute_combat_hit_cinematic`（Ghidra 函式本體 0x2939D-0x29C8F）裡；0x1E8D2 `7D 08`（`JGE`，前面 0x1E8CF `83 FA 03`）在 `fd2_animate_combat_hit_with_hp_drain`（0x1E856-0x1E98B）裡。所以註解列的兩個函式應是 `fd2_animate_combat_hit_with_hp_drain` 與 `fd2_execute_combat_hit_cinematic`，不是 `fd2_play_full_combat_cinematic`（它只是呼叫 `fd2_execute_combat_hit_cinematic`）。依定案把 `src/include/anim.h` 該註解第 2 行改成逐字 ` * (fd2_animate_combat_hit_with_hp_drain, fd2_execute_combat_hit_cinematic). */`，見「套用」第 1 項。

## 重大翻案

- `src/anim/anicine.c` `fd2_play_full_combat_cinematic` 標頭註解把預設背景的條件寫成「job 0x13, or archetype 4/5 with portrait != 0x1C」，其實 4／5 是種族（龍人、魔族），而且排除形態 0x1C 的條件同時套用在職業與種族兩者上（0x28B72-0x28B97、0x28BDA-0x28BF8）。

## 交出的事項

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

本次只列相對於已套用狀態要改的部分（`enum combat_extra_hit_rule` 的定義、`anicine.c` 第 802-803 行的 `EXTRA_HIT_CHANCE_PERCENT` 改寫與先前的其他項目都已在 HEAD）。只改一行註解，FD2.EXE 應逐 byte 不變。

1. `src/include/anim.h`（`enum combat_extra_hit_rule` 上方的註解，HEAD 第 286 行）：rest_anim_anicombt 依同一定案也改同一行。檔中這一行已是 ` * (fd2_animate_combat_hit_with_hp_drain, fd2_execute_combat_hit_cinematic). */` 就跳過；否則把整行 ` * (fd2_animate_combat_hit_with_hp_drain, fd2_play_full_combat_cinematic). */` 換成 ` * (fd2_animate_combat_hit_with_hp_drain, fd2_execute_combat_hit_cinematic). */`。改完後該段應逐字是：

```c
/* Chance in percent that a physical attack strikes one extra time
 * (fd2_animate_combat_hit_with_hp_drain, fd2_execute_combat_hit_cinematic). */
enum combat_extra_hit_rule {
    EXTRA_HIT_CHANCE_PERCENT = 3
};
```

2. tests/ 沒有引用這段註解，不用改。
3. 改完 build，依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」確認 FD2.EXE 不變。Ghidra 中 `combat_extra_hit_rule` 的描述若由 ghidra_apply.py 依 header 註解同步，照常執行即可，不另列手動項目。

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
| expr:INT_SREM | 0x3 | 1 | EXTRA_HIT_CHANCE_PERCENT | 0002946a-00029480, 0001e8be-0001e8d4 | 亂數 % 100 小於 3 時剩餘攻擊次數設成 2（3% 多打一下）；與 rest_anim_anicombt 的 0x1E8CF 同一條規則，編排者定案具名，src/ 寫成 (int)EXTRA_HIT_CHANCE_PERCENT |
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
| I:0002947b:1 | EXTRA_HIT_CHANCE_PERCENT | 亂數 % 100 小於 3 時剩餘攻擊次數設成 2（3% 多打一下）；與 rest_anim_anicombt 的 0x1E8CF 同一條規則，編排者定案具名，src/ 寫成 (int)EXTRA_HIT_CHANCE_PERCENT |
| I:00029784:1 | 5 | 震動表（6 項，項數保留字面）的最後一個索引，保留字面 |
| I:00029789:1 | HIT_FLASH_SILHOUETTE_COLOR | 命中後一個子畫格把防守方畫成色盤索引 0x21 的剪影；特殊攻擊技能 0x27D0A 同值同義，交 rest_spell_spellcin 沿用 |
| I:00029a26:1 | RLE_PALETTE_OP_PASSTHROUGH | 防守方繪製模式的初值與每個子畫格結束時的恢復值：原色複製 |
