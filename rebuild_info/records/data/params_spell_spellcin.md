# params_spell_spellcin
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 `src/spell/spellcin.c` 中候選不到 40 筆的函式的參數常數。必要候選 33 筆分成四類：

1. **法術編號（27 筆，退回 consts_spell_id）。** 這些值都是遊戲的法術 ID，屬於法術編號的列舉；src/ 目前沒有法術編號的 enum（`src/include/table.h` 只有 `SPELL_COUNT`），已有多個單位（base_work_area_geometry、consts_special_attack_multiplier、params_anim_anicine、object2_000514ca 等）把法術編號退回 `consts_spell_id`，本單位同樣退回，由該單位統一命名。逐筆讀過的 asm：
   - `fd2_cast_earthquake_spell_with_screen_shake` 的第 2 個參數：0x21539 `PUSH 0xa`（碎岩術）後 0x2153F `CALL 0x21548`；0x21893 `PUSH 0xb`（地震術）、0x21AD2 `PUSH 0xc`（裂地術）推入後 `JMP 0x2153B` 併入同一個呼叫。
   - `fd2_execute_variant_b_heal_cast` 的第 2 個參數：0x21B09 `PUSH 0xd`（治療術）後 0x21B0F `CALL 0x21B18`；0x21BC9 `PUSH 0xe`、0x2214C `PUSH 0xf`、0x22183 `PUSH 0x10` 推入後 `JMP 0x21B0B`。
   - `fd2_execute_special_attack_skill` 拿第 2 個參數 `[ESP+0xE4]` 比較：0x277B5 的 0x18（破龍擊）、0x277CC 的 0x1C（淒煌斬）、0x277E3 的 0x1D（熾炎刀）選傷害倍率；0x27982、0x27AA3（`SETNZ`）、0x27B85、0x27C6D 的 0x1C 決定淒煌斬的特殊畫法。
   - `fd2_execute_summon_spell_cast` 拿第 2 個參數 `[ESP+0x50]` 比較：0x28278、0x28346、0x285A1 的 0x21（風妖精）；0x2827F、0x2831E、0x285F4 的 0x22（破壞神）；0x282A0、0x2837C、0x2864D 的 0x23（暗邪鬼）；0x28352、0x28375、0x2857F 的 0x20（熾天使）。0x2836F `SUB AL,0x20` 是 `spell_id - 0x20`，以第一個召喚法術熾天使的編號為基準得出 0～3 的召喚索引，仍是法術編號 0x20，同樣退回。
2. **角色離開地圖的座標 0xFF（4 筆，認領）。** `fd2_animate_warp_teleport_char` 的第 2、第 3 個參數是寫入 `runtime_char.pos_x`、`pos_y` 的新座標（src/spell/spellcin.c 第 682、683 行）。`fd2_cast_spell_17_teleport` 在 0x221EF、0x221F4 推兩個 0xFF 後 0x221FD 呼叫它，把傳送目標先移出地圖，再於 0x2223F 以目的地座標第二次呼叫；`fd2_chapter_27_end` 在 0x25413、0x25418 推兩個 0xFF、0x2541F 呼叫，把 slot 1 的角色移出地圖（之後不再放回）。兩處的 x、y 是同一個值、同一個用途，在 `src/include/common.h` 新增 `enum battle_pos_sentinel` 的 `BATTLE_POS_OFF_MAP = 0xFF`（`runtime_char` 定義在 common.h，呼叫端分屬 spell 與 field 兩個子系統）。
3. **收縮動畫起始列的除數 5（1 筆，認領）。** `fd2_animate_warp_out_collapse` 的畫格計數 EBX 從 5 起（0x225AB `MOV EBX,0x5`），每畫格 0x22634 `DEC EBX`、0x22635 `TEST EBX,EBX` / `JGE` 倒數到 0；0x225DD `MOV ECX,0x5`、0x225E4-0x225E9 `SAR EDX,0x1F` / `IDIV ECX` 以有號除法算 src_y / 5，0x225EB `IMUL EAX,EBX` 乘上畫格計數，0x225EE 推入成為 `fd2_render_filled_circle_band_anim` 的第 4 個參數（帶狀區起始列）。除數必須等於畫格計數的起始值，第一格的起始列才落在 src_y、最後一格落在 0，所以兩個 5 是同一個量：最後一格（第一個畫的畫格）的索引。在 `src/include/spell.h` 新增 `enum warp_out_collapse_anim` 的 `WARP_OUT_COLLAPSE_LAST_FRAME = 5`。0x225AB 的起始值是 rest_spell_spellcin 的候選（I:000225ab:1），本單位不改它，在「交出的事項」交給該單位沿用。
4. **召喚精靈圖的 FDOTHER.DAT 資源編號與法術編號的差 0x21（1 筆，認領）。** 0x2811A `MOV EAX,[ESP+0x50]`（spell_id）、0x2811E `ADD EAX,0x21`、0x28121 推入成為 0x28129 `CALL 0x111BA`（`fd2_load_dat_resource`）的第 3 個參數，檔名是 0x28124 推入的 0x51A4D（`data_fd2_string_resource_filename_fdother_dat`），回傳值 0x28131 存進 EDI 當召喚精靈圖。法術 0x20～0x23 因此對應 FDOTHER.DAT 資源 0x41～0x44。這個值是「資源編號 − 法術編號」的差，不是法術編號也不是單一資源編號，在 `src/include/rsrc.h` 新增 `enum fdother_summon_sprite` 的 `FDOTHER_SUMMON_SPRITE_SPELL_BIAS = 0x21`，放在 FDOTHER.DAT 資源編號的 enum 旁邊。它在 groups.tsv 與三筆法術 ID 0x21 同組，在「## 個別決定」另外處理。

## 型別、長度、邊界與依據

- `BATTLE_POS_OFF_MAP` = 0xFF：當 uint32 參數以 `PUSH 0xff` 傳遞（0x221EF、0x221F4、0x25413、0x25418），被呼叫端截成 uint8 寫入 `pos_x`／`pos_y`，沒有比較，不涉及號性；enum 常數摺成同樣的 `PUSH imm`。0xFF 是 uint8 座標的最大值。「它不是任何戰場地圖上的格」是推論：程式沒有任何地方拿 0xFF 與座標比較（全程式 `CMP ...,0xff` 的指令都不是座標），被呼叫端 0x22253 只拿它與目的地格比較（src/spell/spellcin.c 第 674 行），沒有讀過地圖大小的上限證據。
- `WARP_OUT_COLLAPSE_LAST_FRAME` = 5：原版是有號 `IDIV`（0x225E6 `SAR EDX,0x1F`、0x225E9 `IDIV ECX`）。9.5a 把沒有負值成員的 enum 常數當成無號，`(int)src_y / WARP_OUT_COLLAPSE_LAST_FRAME` 會變成無號除法，所以寫成 `(int)src_y / (int)WARP_OUT_COLLAPSE_LAST_FRAME`。
- `FDOTHER_SUMMON_SPRITE_SPELL_BIAS` = 0x21：與 uint32 `spell_id` 相加，產生同樣的 `ADD EAX,0x21`（0x2811E），沒有號性問題。
- 三個都是新的 enum，各只有一個成員，值都放得下任何大小的 enum；由 `ghidra_apply.py` 依 header 在 Ghidra 建立，沒有參數、欄位或全域以 `/* enum */` 註明它們。
- 依據：0x2218A-0x22252（`fd2_cast_spell_17_teleport` 全部指令）、0x25402-0x25424（`fd2_chapter_27_end` 的呼叫）、0x22547-0x22651（`fd2_animate_warp_out_collapse` 全部指令）、0x2810C-0x28131（召喚精靈圖的載入）、上列法術編號的每個比較與推入。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。以單位名稱 params_spell_spellcin 與本單位候選的 key、位址搜尋已 commit 的設計紀錄的「## 交出的事項」，沒有交給本單位的事項；consts_special_attack_multiplier 紀錄「交出的事項」給 new:consts_spell_id 的那一則（0x277CC、0x277E3）與 base_work_area_geometry 紀錄（0x277B5）提到本單位的三筆候選，結論與本單位一致：這三筆是法術編號，退回 consts_spell_id。

## 重大翻案

無

## 交出的事項

- 給 consts_spell_id：本單位退回的 27 筆法術編號。`fd2_cast_earthquake_spell_with_screen_shake` 第 2 個參數 0xA、0xB、0xC（0x21539、0x21893、0x21AD2）；`fd2_execute_variant_b_heal_cast` 第 2 個參數 0xD、0xE、0xF、0x10（0x21B09、0x21BC9、0x2214C、0x22183）；`fd2_execute_special_attack_skill` 拿 spell_id 比較的 0x18（0x277B5）、0x1C（0x277CC、0x27982、0x27AA3、0x27B85、0x27C6D）、0x1D（0x277E3）；`fd2_execute_summon_spell_cast` 拿 spell_id 比較的 0x20（0x28352、0x28375、0x2857F）、0x21（0x28278、0x28346、0x285A1）、0x22（0x2827F、0x2831E、0x285F4）、0x23（0x282A0、0x2837C、0x2864D），以及 0x2836F `SUB AL,0x20` 的召喚索引基準 0x20（寫成 `spell_id - <熾天使的常數>`）。
- 給 rest_spell_spellcin：`fd2_animate_warp_out_collapse` 0x225AB `MOV EBX,0x5` 的畫格計數起始值（I:000225ab:1）與 0x225DD 的除數是同一個量，本單位在 `src/include/spell.h` 定義了 `WARP_OUT_COLLAPSE_LAST_FRAME = 5`；src/spell/spellcin.c 的 `for (frame_iter = 5; frame_iter >= 0; frame_iter--)` 應改成 `frame_iter = WARP_OUT_COLLAPSE_LAST_FRAME`（0x22635 的 `JGE` 是 `frame_iter >= 0` 與 0 比較，不受 enum 號性影響；改後以關卡確認）。

## 套用

本單位不依賴其他單位先套用。

1. `src/include/common.h`：檔中還沒有下面這一段，就插在 `/* Race ids: the values of runtime_char.race_id, copied from` 這一行之前（中間空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

   ```c
   /* Tile coordinate written to runtime_char.pos_x and pos_y to take a character
    * off the battle map: fd2_cast_spell_17_teleport moves the target there
    * before the second warp, fd2_chapter_27_end moves slot 1 there for good. */
   enum battle_pos_sentinel {
       BATTLE_POS_OFF_MAP = 0xFF
   };
   ```

2. `src/include/spell.h`：檔中還沒有下面這一段，就插在 `/* ---- globals ---- */` 這一行之前（中間空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

   ```c
   /* fd2_animate_warp_out_collapse counts frame_iter down from the last frame to
    * 0; the band top is (src_y / WARP_OUT_COLLAPSE_LAST_FRAME) * frame_iter
    * (signed), so the first frame drawn starts at src_y and the last at 0. */
   enum warp_out_collapse_anim {
       WARP_OUT_COLLAPSE_LAST_FRAME = 5
   };
   ```

3. `src/include/rsrc.h`：檔中還沒有下面這一段，就插在 `/* Fixed resource indices of BG.DAT (data_fd2_string_resource_filename_bg_dat).` 這一行之前（中間空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

   ```c
   /* FDOTHER.DAT holds the summon sprite sheets of spells 0x20-0x23 at indices
    * 0x41-0x44: fd2_execute_summon_spell_cast loads index
    * spell_id + FDOTHER_SUMMON_SPRITE_SPELL_BIAS. */
   enum fdother_summon_sprite {
       FDOTHER_SUMMON_SPRITE_SPELL_BIAS = 0x21
   };
   ```

4. `src/spell/spelleff.c` 的 `fd2_cast_spell_17_teleport`：第一次 `fd2_animate_warp_teleport_char(` 呼叫的第二行（本紀錄寫成時是第 424 行）`        (uint32)target_id, 0xff, 0xff,` 改成 `        (uint32)target_id, BATTLE_POS_OFF_MAP, BATTLE_POS_OFF_MAP,`（0x221F4、0x221EF）。
5. `src/field/chend2.c` 的 `fd2_chapter_27_end`：`fd2_animate_warp_teleport_char(` 呼叫的第二行（本紀錄寫成時是第 799 行）`        1, 0xFF, 0xFF,` 改成 `        1, BATTLE_POS_OFF_MAP, BATTLE_POS_OFF_MAP,`（0x25418、0x25413）。只換兩個 0xFF，第一個參數 1 不動。
6. `src/spell/spellcin.c` 的 `fd2_animate_warp_out_collapse`：`        top_y_param = ((int)src_y / 5) * frame_iter;`（本紀錄寫成時是第 828 行）改成 `        top_y_param = ((int)src_y / (int)WARP_OUT_COLLAPSE_LAST_FRAME) * frame_iter;`（0x225DD）。同一函式的 `for (frame_iter = 5; ...` 不是本單位的候選，不動。
7. `src/spell/spellcin.c` 的 `fd2_execute_summon_spell_cast`：`pSummon_sprite = (uint32)fd2_load_dat_resource(` 呼叫的第三行（本紀錄寫成時是第 1427 行）`        spell_id + 0x21);` 改成 `        spell_id + FDOTHER_SUMMON_SPRITE_SPELL_BIAS);`（0x2811E）。同一函式其他的 0x20～0x23 是法術編號，不動。
8. 三個 .c 都只 include `fd2.h`，由它帶入 common.h、spell.h 與 rsrc.h，不需改 include。
9. tests/ 不需修改：本設計沒有改名。
10. FD2.EXE 預期逐 byte 不變（enum 常數摺成相同的 `PUSH imm`、`MOV ECX,imm`、`ADD EAX,imm`，除法因轉型保持有號），以 `apply.py gate` 判定（應為 identical）。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_execute_special_attack_skill#1 | 0x1c | 5 | - | 000277cc, 00027982, 00027aa3, 00027b85, 00027c6d | → consts_spell_id：法術編號 0x1C 淒煌斬，拿 spell_id 比較 |
| param:fd2_execute_summon_spell_cast#1 | 0x20 | 4 | - | 00028352, 0002836f, 00028375, 0002857f | → consts_spell_id：法術編號 0x20 熾天使，比較與召喚索引的基準 |
| param:fd2_execute_summon_spell_cast#1 | 0x21 | 4 | - | 00028278, 00028346, 000285a1 | → consts_spell_id：法術編號 0x21 風妖精，拿 spell_id 比較；0x2811E 的資源差另見個別決定 |
| param:fd2_execute_summon_spell_cast#1 | 0x22 | 3 | - | 0002827f, 0002831e, 000285f4 | → consts_spell_id：法術編號 0x22 破壞神，拿 spell_id 比較 |
| param:fd2_execute_summon_spell_cast#1 | 0x23 | 3 | - | 000282a0, 0002837c, 0002864d | → consts_spell_id：法術編號 0x23 暗邪鬼，拿 spell_id 比較 |
| param:fd2_animate_warp_teleport_char#1 | 0xff | 2 | BATTLE_POS_OFF_MAP | 000221f4, 000221fd, 00025418, 0002541f | 寫入 pos_x 的離開地圖座標 |
| param:fd2_animate_warp_teleport_char#2 | 0xff | 2 | BATTLE_POS_OFF_MAP | 000221ef, 000221fd, 00025413, 0002541f | 寫入 pos_y 的離開地圖座標 |
| param:fd2_animate_warp_out_collapse#4 | 0x5 | 1 | WARP_OUT_COLLAPSE_LAST_FRAME | 000225ab, 000225dd, 000225e9, 000225eb, 00022635 | 有號除數，等於畫格計數的起始值；寫成 (int) 轉型 |
| param:fd2_cast_earthquake_spell_with_screen_shake#1 | 0xa | 1 | - | 00021539, 0002153f | → consts_spell_id：法術編號 0xA 碎岩術 |
| param:fd2_cast_earthquake_spell_with_screen_shake#1 | 0xb | 1 | - | 00021893, 00021895 | → consts_spell_id：法術編號 0xB 地震術 |
| param:fd2_cast_earthquake_spell_with_screen_shake#1 | 0xc | 1 | - | 00021ad2, 00021ad4 | → consts_spell_id：法術編號 0xC 裂地術 |
| param:fd2_execute_special_attack_skill#1 | 0x18 | 1 | - | 000277b5, 000277bf | → consts_spell_id：法術編號 0x18 破龍擊 |
| param:fd2_execute_special_attack_skill#1 | 0x1d | 1 | - | 000277e3, 000277ed | → consts_spell_id：法術編號 0x1D 熾炎刀 |
| param:fd2_execute_variant_b_heal_cast#1 | 0xd | 1 | - | 00021b09, 00021b0f | → consts_spell_id：法術編號 0xD 治療術 |
| param:fd2_execute_variant_b_heal_cast#1 | 0xe | 1 | - | 00021bc9, 00021bcb | → consts_spell_id：法術編號 0xE 回復術 |
| param:fd2_execute_variant_b_heal_cast#1 | 0xf | 1 | - | 0002214c, 0002214e | → consts_spell_id：法術編號 0xF 再生術 |
| param:fd2_execute_variant_b_heal_cast#1 | 0x10 | 1 | - | 00022183, 00022185 | → consts_spell_id：法術編號 0x10 神恩術 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002811e:1 | FDOTHER_SUMMON_SPRITE_SPELL_BIAS | 召喚精靈圖的 FDOTHER.DAT 資源編號減法術編號（0x2811E、0x28124、0x28129），不是法術編號 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00021539:0 | - | → consts_spell_id：法術編號 0xA 碎岩術 |
| I:00021893:0 | - | → consts_spell_id：法術編號 0xB 地震術 |
| I:00021ad2:0 | - | → consts_spell_id：法術編號 0xC 裂地術 |
| I:00021b09:0 | - | → consts_spell_id：法術編號 0xD 治療術 |
| I:00021bc9:0 | - | → consts_spell_id：法術編號 0xE 回復術 |
| I:0002214c:0 | - | → consts_spell_id：法術編號 0xF 再生術 |
| I:00022183:0 | - | → consts_spell_id：法術編號 0x10 神恩術 |
| I:000221ef:0 | BATTLE_POS_OFF_MAP | 寫入 pos_y 的離開地圖座標 |
| I:000221f4:0 | BATTLE_POS_OFF_MAP | 寫入 pos_x 的離開地圖座標 |
| I:000225dd:1 | WARP_OUT_COLLAPSE_LAST_FRAME | 有號除數，等於畫格計數的起始值；寫成 (int) 轉型 |
| I:00025413:0 | BATTLE_POS_OFF_MAP | 寫入 pos_y 的離開地圖座標 |
| I:00025418:0 | BATTLE_POS_OFF_MAP | 寫入 pos_x 的離開地圖座標 |
| I:000277b5:1 | - | → consts_spell_id：法術編號 0x18 破龍擊 |
| I:000277cc:1 | - | → consts_spell_id：法術編號 0x1C 淒煌斬，拿 spell_id 比較 |
| I:000277e3:1 | - | → consts_spell_id：法術編號 0x1D 熾炎刀 |
| I:00027982:1 | - | → consts_spell_id：法術編號 0x1C 淒煌斬，拿 spell_id 比較 |
| I:00027aa3:1 | - | → consts_spell_id：法術編號 0x1C 淒煌斬，拿 spell_id 比較 |
| I:00027b85:1 | - | → consts_spell_id：法術編號 0x1C 淒煌斬，拿 spell_id 比較 |
| I:00027c6d:1 | - | → consts_spell_id：法術編號 0x1C 淒煌斬，拿 spell_id 比較 |
| I:0002811e:1 | FDOTHER_SUMMON_SPRITE_SPELL_BIAS | 召喚精靈圖的 FDOTHER.DAT 資源編號減法術編號（0x2811E、0x28124、0x28129），不是法術編號 |
| I:00028278:1 | - | → consts_spell_id：法術編號 0x21 風妖精，拿 spell_id 比較；0x2811E 的資源差另見個別決定 |
| I:0002827f:1 | - | → consts_spell_id：法術編號 0x22 破壞神，拿 spell_id 比較 |
| I:000282a0:1 | - | → consts_spell_id：法術編號 0x23 暗邪鬼，拿 spell_id 比較 |
| I:0002831e:1 | - | → consts_spell_id：法術編號 0x22 破壞神，拿 spell_id 比較 |
| I:00028346:1 | - | → consts_spell_id：法術編號 0x21 風妖精，拿 spell_id 比較；0x2811E 的資源差另見個別決定 |
| I:00028352:1 | - | → consts_spell_id：法術編號 0x20 熾天使，比較與召喚索引的基準 |
| I:0002836f:1 | - | → consts_spell_id：法術編號 0x20 熾天使，比較與召喚索引的基準 |
| I:00028375:1 | - | → consts_spell_id：法術編號 0x20 熾天使，比較與召喚索引的基準 |
| I:0002837c:1 | - | → consts_spell_id：法術編號 0x23 暗邪鬼，拿 spell_id 比較 |
| I:0002857f:1 | - | → consts_spell_id：法術編號 0x20 熾天使，比較與召喚索引的基準 |
| I:000285a1:1 | - | → consts_spell_id：法術編號 0x21 風妖精，拿 spell_id 比較；0x2811E 的資源差另見個別決定 |
| I:000285f4:1 | - | → consts_spell_id：法術編號 0x22 破壞神，拿 spell_id 比較 |
| I:0002864d:1 | - | → consts_spell_id：法術編號 0x23 暗邪鬼，拿 spell_id 比較 |
