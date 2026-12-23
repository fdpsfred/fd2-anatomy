# params_gfx_rndscene
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 21 筆必要候選分成七類。新增兩個 enum（`gfx.h` 的 `enum char_sprite_paint_mode`、`spell.h` 的 `enum warp_circle_geometry`），其餘沿用已審核通過的定義，兩筆保留字面，兩筆退回。

**1. 角色精靈的繪製模式：新增 `enum char_sprite_paint_mode`（`src/include/gfx.h`）。** `fd2_paint_char_sprite_at_world_with_mode`（0x1DA16）的第 4 個參數（入口 +0x10，函式推入 4 個暫存器並 `SUB ESP,0x4` 後是 `[ESP+0x24]`）只用來分派：

- 0x1DB29 `CMP dword ptr [ESP+0x24],0x0`／0x1DB2E `JNZ`：0 時推入目的列距、目的位址、RLE 串流，0x1DB36 `CALL 0x4DEDA` `fd2_tile_blit_24x24_passthrough`，照原色畫。
- 0x1DB43 `CMP dword ptr [ESP+0x24],0x2`／0x1DB48 `JNZ 0x22BBE`：2 時多推入第 5 個參數（色），0x1DB58 `CALL 0x4DDD7` `fd2_tile_blit_24x24_solid_color`，畫成單色剪影。其他值跳到共用尾段，不畫。

三個呼叫者都成對使用：先以 2 畫剪影、顯示一個畫格，再以 0 畫回原色（`fd2_ai_pass_turn_with_heal` 0x1404A／0x140A0；`fd2_run_full_turn_cycle` 0x1A380 是要回復的角色、0x1A45B 回復後；`fd2_animate_attack_hit_sequence` 第 0 步命中時 0x1EA4C、第 1 步命中時 0x1EAFE，兩者跳到同一個 `CALL` 0x1EA59）。值的集合是封閉的 {0, 2}，具名為：

| 成員 | 值 | asm 依據 |
| --- | --- | --- |
| `CHAR_SPRITE_PAINT_NORMAL` | 0 | 0x1DB29-0x1DB36 |
| `CHAR_SPRITE_PAINT_SILHOUETTE` | 2 | 0x1DB43-0x1DB58 |

值 1 沒有任何用途（函式不處理，也沒有呼叫者傳入），不設成員。

**2. 傳送光圈的半徑：新增 `enum warp_circle_geometry`（`src/include/spell.h`）。** `fd2_render_filled_circle_band_anim`（0x22046）的第 3 個參數是圓的半徑 r（圓交給 `fd2_render_circle_anim_row` 畫兩次，第二次從圓心列起；圓心以上的帶狀區半寬是 trunc(r × 1.6)）。傳送動畫的三處呼叫都推入 0xB：`fd2_animate_warp_teleport_char` 0x2237E（瞬移後重畫一次）、`fd2_animate_warp_light_rise` 0x225EF（光柱升起的 6 個畫格）、`fd2_animate_warp_light_fade_out` 0x2269A（光柱淡出的 10 個畫格）。三處的第 1、2 個參數都是同一個光圈中心（呼叫者在 0x222EA-0x22302 算出），所以這是同一個光圈的同一個尺寸，命名 `WARP_CIRCLE_RADIUS = 0xB`。三個函式都在 src/spell/spellcin.c，常數放在 spell.h。

**3. 戰場視窗在畫面上的位置：沿用 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`（param_fd2_blit_rectangle 已審核的寫法）。** 0x1EA54 `PUSH 0xA0504` 是 `fd2_paint_char_sprite_at_world_with_mode` 的第 1 個參數，配 0x1EA4F `PUSH 0x140` 的目的列距；函式把第 1 個參數當成視窗原點格的左上角（0x1DB08-0x1DB13 減 6 列，再加格列 × 24 × 列距與格欄 × 24），其他呼叫者在同一個位置傳工作區的 `+ WORK_AREA_VIEW_OFFSET`。所以 0xA0504 是畫面上的戰場視窗左上角，與 `fd2_blit_rectangle` 的 0xA0504 同義。src/anim/anicombt.c 兩個 C 呼叫（第 1015、1017 行）共用這一筆 `PUSH`（0x1EAFE `PUSH 0x0` 後 0x1EB00 `JMP 0x1EA4E`），兩行都改。

**4. 行走相位的位移：保留字面 `<< 2`。** 0x1DA9E `SHL ECX,0x2` 把列距乘 4（面向 0），面向 2 先在 0x1DAB8 `NEG ECX` 再跳回同一條指令（0x1DABA `JMP 0x1DA9E`）；面向 1、3 是 0x1DAA8 的 −4 與 0x1DABC 的 +4。0x1DB21-0x1DB24 再乘上 `runtime_char.walk_phase`。行走時 walk_phase 依序寫入 1～6（0x12F5F `INC`、0x12F62 `CMP dword ptr [ESP],0x7`、0x12F7C 寫 +4），所以每一相位的 4 像素就是 `WALK_STEP_PIXELS_PER_FRAME`（6 × 4 = `TILE_SIZE`）。但這筆是移位量 2，不是 4；改寫成乘法可能改變 Watcom 的指令選擇與 0x1DABA 跳回共用 `SHL` 的合併，所以保留 `<< 2`，只在 src/ 加一行說明的註解。面向 1、3 的 ∓4 屬於 rest_gfx_rndscene，建議見「## 交出的事項」。

**5. 兩個戰鬥者面板的第二筆位置：寫 `sizeof(combat_bubble_pos)`（object2_000539a0 已審核的 struct）。** `fd2_render_combat_combatant_panels` 的第 1 個參數指向 2 筆 `combat_bubble_pos`：0x1E64F／0x1E656 讀第 0 筆的 y／x，0x1E6C4 `CMP dword ptr [EBX+0x8],-0x1`、0x1E6CC／0x1E6D3 讀第 1 筆。0x1E6F8 `ADD EBX,0x8` 後 0x1E6FB `PUSH EBX`，成為 `fd2_render_combatant_hp_bar_proportional` 的第 4 個參數（指向一筆 {x, y}），所以 +8 是跨過第 0 筆，寫 `xy_array_ptr + sizeof(combat_bubble_pos)`，與 object2_000539a0 交出事項的寫法相同。

**6. HP 條：0x1E79E 沿用 `HP_BAR_FULL_SEGMENTS`（consts_hp_bar_geometry），0x1E67A 的 0x37 保留字面。**

- 0x1E79E `CMP EBP,0x46`／0x1E7A1 有號 `JGE 0x1E7F1`：填滿段數不小於滿格段數就不補空段與右端蓋，0x46 是 `HP_BAR_FULL_SEGMENTS`。src/ 在 `fd2_render_combat_hp_bar_segments` 寫成 `filled >= (int)HP_BAR_FULL_SEGMENTS`（`filled` 是 `int32`），兩邊都是有號 int，與 `CMP EBP,0x46`／有號 `JGE` 相同。
- 0x1E67A `PUSH 0x37` 是 `fd2_render_combat_hp_bar_segments` 的第 3 個參數（填滿段數 55），只畫在第一個面板，位址是工作區 + 0x8088 + (y + 2) × 0x1C8 + x + 3（0x1E681-0x1E69B）。接著 0x1E6BC 的 `fd2_render_combatant_hp_bar_proportional` 以第 0 筆位置畫同一條 HP 條：工作區 + 0x7964 + (y + 6) × 0x1C8 + x + 7 與前者是同一個位址（0x7964 = 0x8088 − 4 × 0x1C8 − 4），而且從左端段一路畫到右端蓋，整條覆蓋；它只在 `hp_current` 為 0 時不畫（0x1E81B-0x1E825）。所以 55 段只在 HP 為 0 時留在畫面上。55 不是 HP 條的任何幾何量（滿格是 0x46），也沒有第二處使用；推論：它是預先畫的佔位填滿量，沒有可依據的名稱，保留字面。src/ 註解說它是「HP-segment bar width」，不對（見「## 重大翻案」）。

**7. 召喚光環的階段代碼：沿用 `enum spell_cast_phase`（object2_000521b3 定義，`src/include/anim.h`）。** `fd2_render_summon_aura_sprite_ring`（0x262EF）是 `data_fd2_battle_spell_cast_cinematic_phase_handler_table` 0x523B9 的第 1 項。函式推入 4 個暫存器並 `SUB ESP,0x44`，0x26358 `MOVZX EAX,byte ptr [ESP+0x68]` 讀入口 +0x14 的第 5 個參數，即呼叫端推入的階段代碼：

| 比較 | 值 | 行為 | 常數 |
| --- | --- | --- | --- |
| 0x2635D `CMP EAX,0x3` | 3 | 0x26362-0x26374 把 8 個槽的畫格計數設成 −2i，0x26379 回傳 0x1F（這一段的畫格數） | `CAST_PHASE_HIT_BEGIN` |
| 0x26383 `CMP EAX,0x4` | 4 | 0x2638C-0x26433 畫 8 個槽，不推進計數，回傳 0 | `CAST_PHASE_HIT_BACK` |
| 0x26435 `CMP EAX,0x5` | 5 | 0x2643E 起畫另一種排列的 8 個槽，再遞增全部計數，回傳完成旗標 | `CAST_PHASE_HIT_FRONT` |

行為與 enum 的說明一致（BEGIN 回傳畫格數、BACK 在施法者之前畫、FRONT 在之後畫並推進）。第 5 個參數在 src/ 是 `uint8 phase`（0x26358 只讀低 byte），而 Ghidra 的 `spell_cast_phase` 已由 params_anim_anisummn 改成 4 byte；若註明 `/* enum spell_cast_phase */`，`ghidra_apply.py` 會因 1 byte 與 4 byte 不符而拒絕，改成 `uint32` 又會改變 0x26358 的 byte 讀取。所以本設計只把三個比較的字面換成常數名，不加註明，函式標頭說明參數取 `enum spell_cast_phase` 的值（見「## 交出的事項」）。

**退回：法術效果精靈的索引 0x4A、0x4B。** `fd2_animate_spell_full_screen_flash` 0x1CAD3 `PUSH 0x4A`、0x1CAFA `PUSH 0x4B` 是 `fd2_composite_chars_with_spell_effect_overlay` 的第 4 個參數：在 `data_fd2_resource_portrait_sheet_ptr` 精靈表的位移表中取項次（src/ 的 `((int32 *)(data_fd2_resource_portrait_sheet_ptr + 6))[fx_sprite_idx]`）。object2_00053a81（已審核）已把同一張表的精靈索引全部交給 consts_ui_sprite_index 統一命名，本單位照它退回，不另取名稱。

## 型別、長度、邊界與依據

- `enum char_sprite_paint_mode`：`fd2_paint_char_sprite_at_world_with_mode` 的 `mode` 維持 `uint32`（0x1DB29、0x1DB43 以 dword 與立即數比較，只做相等比較，號性無從由 asm 區分），加註 `/* enum char_sprite_paint_mode */`。Ghidra 中這個 enum 還不存在，腳本依註明的寬度建成 4 byte；該函式的第 4 個參數現在是 `int surface`、storage `Stack[0x10]:4`，換成 4 byte 的 enum 後 storage 不變。
- `enum warp_circle_geometry`：只用於常數，沒有儲存宣告，不註明。三處都是 `PUSH imm8`（0x2237E、0x225EF、0x2269A），推入的是 dword 槽，值 0xB 換成 enum 常數後仍是同一個立即數。
- `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET` 是兩個 int enum 常數的和 0xA0504，傳給 `uint32 dst_buf` 時隱式轉換，仍是 `PUSH 0xA0504`。
- `sizeof(combat_bubble_pos)` = 8（anim.h 的 `ASSERT_SIZE(combat_bubble_pos, 8)`），`uint32 + size_t` 仍是無號加法，0x1E6F8 `ADD EBX,0x8` 不變。
- `(int)HP_BAR_FULL_SEGMENTS` 是 int 常數 0x46，與 `int32 filled` 做有號比較，立即數與號性都與 0x1E79E `CMP EBP,0x46`／0x1E7A1 `JGE` 相同。
- `CAST_PHASE_*` 與 `uint8 phase` 比較：`phase` 零擴展成 int 與 3、4、5 比較（0x26358 `MOVZX`、0x2635D／0x26383／0x26435 `CMP EAX,imm8`），與原本的字面值相同。
- 本單位沒有全域，「## 全域型別」一節省略。FD2.EXE 應逐 byte 不變。

## 後續事項

1. followups.tsv 第 200 則（傳送光圈半徑 0xB 歸類不一致：0x225EF、0x2237E 是 named_const，0x2269A 是 plain_value）：結論是三處同義，統一寫 `WARP_CIRCLE_RADIUS`。讀過三處推入序列（0x2237E-0x22388、0x225EF-0x225F6、0x2269A-0x226A1），都是 `fd2_render_filled_circle_band_anim` 的第 3 個參數，第 1、2 個參數都是同一個光圈中心。三筆在本單位的候選中都已是 named_const（records.tsv），本單位全部認領。
2. consts_hp_bar_geometry「交出的事項」第 1 項（0x1E79E 的 0x46，I:0001e79e:1）：成立，寫 `HP_BAR_FULL_SEGMENTS`，src/ 以 `(int)HP_BAR_FULL_SEGMENTS - 1 < (int32)filled_count` 表示（理由見「設計」第 6 項）。同一項的 0x1E7A9、0x1E7C5 不是本單位的候選，仍屬 rest_gfx_rndscene，該紀錄已交給它，本單位不重複。
3. consts_hp_bar_geometry「交出的事項」第 3 項（0x1E67A 的 0x37）：讀過 0x1E67A-0x1E6BC 與 callee 0x1E81B-0x1E832，0x37 是填滿段數，之後被同位置的比例 HP 條整條覆蓋（HP 為 0 時除外），保留字面；註解的錯誤交給第 36 張。
4. object2_000539a0「交出的事項」（fd2_render_combat_combatant_panels 的 I:0001e6f8:1，+8 是 `sizeof(combat_bubble_pos)`）：成立，照做（0x1E6C4-0x1E6FB）。同一項的 M: 紀錄不是本單位的候選。
5. object2_000521b3「交出的事項」與 params_anim_anisummn「交出的事項」第 1 項（0x2635D 的 3、0x26383 的 4 沿用 `enum spell_cast_phase`，參數寬度維持 4 byte）：成立。0x26435 的 5 一併寫 `CAST_PHASE_HIT_FRONT`。參數不註明 enum，理由見「設計」第 7 項；寬度問題交給第 36 張。
6. object2_00053a81「交出的事項」（精靈索引交給 consts_ui_sprite_index，0x1CAD3、0x1CAFA）：成立，I:0001cad3:0、I:0001cafa:0 退回 consts_ui_sprite_index。

## 重大翻案

- src/ 說戰鬥者面板推入的 0x37 是「HP 條的寬度」，其實它是先畫的填滿段數（55 段，滿格是 70 段），而且隨即被依實際 HP 畫的同一條 HP 條整條蓋掉，只有 HP 為 0 時才看得到（0x1E67A、0x1E6BC、0x1E81B-0x1E825）。

## 交出的事項

- 給 rest_gfx_rndscene（`fd2_paint_char_sprite_at_world_with_mode`）：0x1DAA8 `MOV ECX,0xfffffffc`（I:0001daa8:1）與 0x1DABC `MOV ECX,0x4`（I:0001dabc:1）是每一行走相位的 4 像素（`runtime_char.walk_phase` 依序為 1～6，0x12F5F-0x12F7C），建議寫 `-WALK_STEP_PIXELS_PER_FRAME`、`WALK_STEP_PIXELS_PER_FRAME`（anim.h 已有，object2_00053a81 對 0x13067、0x13376 用同樣寫法）。本單位的 0x1DA9E `SHL ECX,0x2` 保留 `<< 2`。
- 給 consts_ui_sprite_index：I:0001cad3:0、I:0001cafa:0（0x1CAD3 `PUSH 0x4A`、0x1CAFA `PUSH 0x4B`）是 `data_fd2_resource_portrait_sheet_ptr` 精靈表的項次，經 `fd2_composite_chars_with_spell_effect_overlay` 第 4 個參數傳入，src/anim/anicombt.c 第 279、284 行。
- 給第 36 張（逐函式改寫）：
  - `fd2_render_summon_aura_sprite_ring` 的第 5 個參數在 src/ 是 `uint8 phase`（`src/include/gfx.h`、src/gfx/rndscene.c；Ghidra 是 `uchar phase`），依原版 0x26358 `MOVZX EAX,byte ptr [ESP+0x68]` 只讀低 byte；處理函式表的元素型別是 `uint32`，Ghidra 的 `spell_cast_phase` 是 4 byte，寬度不同，所以不加 `/* enum spell_cast_phase */`，由函式標頭說明它取這個 enum 的值。
  - `src/gfx/rndscene.c` `fd2_render_combat_combatant_panels` 標頭第 722 行「0x37 = 55 (HP-segment bar width)」改成「填滿段數 55 的預先畫 HP 條，隨即被比例 HP 條覆蓋」的英文說明（0x1E67A、0x1E6BC）。
  - `fd2_paint_char_sprite_at_world_with_mode` 標頭第 599-602 行的 mode 0／2 改用 `enum char_sprite_paint_mode` 的名稱，並把第 578-583 行的「sub-pixel x_offset」改成「每一行走相位 WALK_STEP_PIXELS_PER_FRAME 像素的位移」（0x1DA96-0x1DABC、0x1DB21-0x1DB24）；`fd2_render_summon_aura_sprite_ring` 標頭第 1217-1225 行的 3／4／5 改用 `CAST_PHASE_*`。標頭是 plate 的正本，本設計不動它。

## 套用

不依賴其他未 commit 的單位。`SCREEN_BASE`、`BATTLE_VIEW_SCREEN_OFFSET`、`HP_BAR_FULL_SEGMENTS`、`combat_bubble_pos`、`CAST_PHASE_*` 都已在 HEAD 的 header。FD2.EXE 應逐 byte 不變（`apply.py gate` 應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號是 HEAD 的；函式標頭註解一律不改。

1. **src/include/gfx.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* fd2_tick_chapter_palette_animation steps the two chapter animation phases` 之前（與上一段之間、與這一行之間各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Render mode of fd2_paint_char_sprite_at_world_with_mode. The callers
 * flash a character by painting it as a silhouette for one frame and then
 * painting it normally again. Any other value paints nothing. */
enum char_sprite_paint_mode {
    CHAR_SPRITE_PAINT_NORMAL     = 0, /* the sprite's own pixels (fd2_tile_blit_24x24_passthrough) */
    CHAR_SPRITE_PAINT_SILHOUETTE = 2  /* every opaque pixel in one colour (fd2_tile_blit_24x24_solid_color) */
};
```

2. **src/include/gfx.h** 第 480 行：`void fd2_paint_char_sprite_at_world_with_mode(uint32 ws, uint32 stride, uint32 ci, uint32 mode, uint32 color);` 改成 `void fd2_paint_char_sprite_at_world_with_mode(uint32 ws, uint32 stride, uint32 ci, uint32 /* enum char_sprite_paint_mode */ mode, uint32 color);`。第 474 行（`fd2_render_summon_aura_sprite_ring`）不改。

3. **src/include/spell.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* ---- globals ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Warp animation (fd2_animate_warp_teleport_char and its two light steps): the
 * circle at the foot of the light drawn by
 * fd2_render_filled_circle_band_anim. */
enum warp_circle_geometry {
    WARP_CIRCLE_RADIUS = 0xB /* 11 pixels: radius of the circle */
};
```

4. **src/gfx/rndscene.c**：
   - 第 614 行 `                                              uint32 char_idx, uint32 mode,` 改成 `                                              uint32 char_idx, uint32 /* enum char_sprite_paint_mode */ mode,`。
   - 第 649 行 `        x_offset = dst_stride << 2;` 改成 `        x_offset = dst_stride << 2;  /* WALK_STEP_PIXELS_PER_FRAME rows per walk phase */`；第 653 行不改。
   - 第 678 行 `    if (mode == 0) {` 改成 `    if (mode == CHAR_SPRITE_PAINT_NORMAL) {`；第 680 行 `    } else if (mode == 2) {` 改成 `    } else if (mode == CHAR_SPRITE_PAINT_SILHOUETTE) {`。
   - 第 763 行 `            defender_idx, xy_array_ptr + 8);` 改成 `            defender_idx, xy_array_ptr + sizeof(combat_bubble_pos));`。第 750 行的 `0x37` 不改。
   - 第 831 行 `        if (0x45 < (int32)filled_count) {` 改成 `        if ((int)HP_BAR_FULL_SEGMENTS - 1 < (int32)filled_count) {`。同函式其他的 0x44、0x45 不改。
   - 第 1271 行 `    if (state_code == 3) {` 改成 `    if (state_code == CAST_PHASE_HIT_BEGIN) {`；第 1279 行 `    if (state_code == 4) {` 改成 `    if (state_code == CAST_PHASE_HIT_BACK) {`；第 1310 行 `    if (state_code == 5) {` 改成 `    if (state_code == CAST_PHASE_HIT_FRONT) {`。參數 `char state_code` 不改、不加註明。

5. **src/battle/btl_aitg.c**（`fd2_ai_pass_turn_with_heal`）：第 362 行 `        ws_buf, WORK_AREA_PITCH, char_idx, 2, 0xfd);` 改成 `        ws_buf, WORK_AREA_PITCH, char_idx, CHAR_SPRITE_PAINT_SILHOUETTE, 0xfd);`；第 369 行 `        ws_buf, WORK_AREA_PITCH, char_idx, 0, 0);` 改成 `        ws_buf, WORK_AREA_PITCH, char_idx, CHAR_SPRITE_PAINT_NORMAL, 0);`。

6. **src/battle/btl_turn.c**（`fd2_run_full_turn_cycle`）：第 475 行 `                WORK_AREA_PITCH, (uint32)i, 2, 0xFD);` 改成 `                WORK_AREA_PITCH, (uint32)i, CHAR_SPRITE_PAINT_SILHOUETTE, 0xFD);`；第 504 行 `                WORK_AREA_PITCH, (uint32)i, 0, 0);` 改成 `                WORK_AREA_PITCH, (uint32)i, CHAR_SPRITE_PAINT_NORMAL, 0);`。

7. **src/anim/anicombt.c**（`fd2_animate_attack_hit_sequence`）：
   - 第 1015 行 `            fd2_paint_char_sprite_at_world_with_mode(0xa0504, SCREEN_PITCH, defender_idx, 2, 0xfd);` 改成兩行：
     `            fd2_paint_char_sprite_at_world_with_mode(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,`
     `                                                     defender_idx, CHAR_SPRITE_PAINT_SILHOUETTE, 0xfd);`
   - 第 1017 行 `            fd2_paint_char_sprite_at_world_with_mode(0xa0504, SCREEN_PITCH, defender_idx, 0, 0);` 改成兩行：
     `            fd2_paint_char_sprite_at_world_with_mode(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,`
     `                                                     defender_idx, CHAR_SPRITE_PAINT_NORMAL, 0);`
   - 第 279、284 行的 `0x4a`、`0x4b` 不改（退回 consts_ui_sprite_index）。

8. **src/spell/spellcin.c**：第 687 行（`fd2_animate_warp_teleport_char`）`    fd2_render_filled_circle_band_anim(src_x, src_y, 0xb, 0, BATTLE_VIEW_HEIGHT, radius);` 的 `0xb` 改成 `WARP_CIRCLE_RADIUS`；第 829 行（`fd2_animate_warp_light_rise`）`        fd2_render_filled_circle_band_anim(src_x, src_y, 0xb, top_y_param,` 的 `0xb` 改成 `WARP_CIRCLE_RADIUS`；第 888 行（`fd2_animate_warp_light_fade_out`）`        fd2_render_filled_circle_band_anim(src_x, src_y, 0xb, 0, BATTLE_VIEW_HEIGHT,` 的 `0xb` 改成 `WARP_CIRCLE_RADIUS`。註解（第 607、854 行）不改。

9. tests/：`tests/testglob.c` 第 1548 行的空函式 `fd2_paint_char_sprite_at_world_with_mode(uint32 w, uint32 s, uint32 c, uint32 m, uint32 co)` 與原型相容，不必改；本設計新增的名稱在 tests/ 中沒有引用。

Ghidra 的 enum `char_sprite_paint_mode`（`/fd2/gfx`，4 byte）與 `warp_circle_geometry`（`/fd2/spell`）由 `ghidra_apply.py` 依 header 建立，`fd2_paint_char_sprite_at_world_with_mode` 第 4 個參數的型別由它依原型改成 4 byte 的 `char_sprite_paint_mode`（storage `Stack[0x10]:4` 不變）。

### 手動

- 無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_paint_char_sprite_at_world_with_mode#3 | 0x0 | 4 | CHAR_SPRITE_PAINT_NORMAL | 0001db29, 0001db2e, 0001db36, 000140a0, 0001a45b, 0001eafe | 繪製模式 0：照原色畫，把剪影畫回原色 |
| param:fd2_paint_char_sprite_at_world_with_mode#3 | 0x2 | 4 | CHAR_SPRITE_PAINT_SILHOUETTE | 0001db43, 0001db48, 0001db58, 0001404a, 0001a380, 0001ea4c | 繪製模式 2：單色剪影 |
| param:fd2_render_filled_circle_band_anim#2 | 0xb | 3 | WARP_CIRCLE_RADIUS | 0002237e, 000225ef, 0002269a, 000226a1 | 傳送光圈的圓半徑 11 像素，三處是同一個光圈 |
| param:fd2_composite_chars_with_spell_effect_overlay#3 | 0x4a | 1 | - | 0001cad3, 0001cae8 | → consts_ui_sprite_index：portrait 精靈表的精靈項次，object2_00053a81 已把同一張表的索引交給該單位統一命名 |
| param:fd2_composite_chars_with_spell_effect_overlay#3 | 0x4b | 1 | - | 0001cafa, 0001cb05 | → consts_ui_sprite_index：portrait 精靈表的精靈項次，object2_00053a81 已把同一張表的索引交給該單位統一命名 |
| param:fd2_paint_char_sprite_at_world_with_mode#0 | 0xa0504 | 1 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 0001ea4f, 0001ea54, 0001ea59, 0001db08-0001db13 | 戰場視窗在畫面上的左上角（第 4 列第 4 欄） |
| param:fd2_paint_char_sprite_at_world_with_mode#1 | 0x2 | 1 | 2 | 0001da9e, 0001dab8, 0001daba, 0001db24, 00012f5f, 00012f62 | 移位量 2：列距 × 4（WALK_STEP_PIXELS_PER_FRAME 列），保留 `<< 2` |
| param:fd2_render_combat_combatant_panels#0 | 0x8 | 1 | sizeof(combat_bubble_pos) | 0001e6c4, 0001e6f8, 0001e6fb, 0001e710 | 跨過第 0 筆 combat_bubble_pos，指向第 1 筆 |
| param:fd2_render_combat_hp_bar_segments#2 | 0x37 | 1 | 0x37 | 0001e67a, 0001e69f, 0001e6bc, 0001e81b, 0001e823 | 預先畫的填滿段數 55，隨即被比例 HP 條覆蓋，保留字面 |
| param:fd2_render_combat_hp_bar_segments#2 | 0x46 | 1 | HP_BAR_FULL_SEGMENTS | 0001e79e, 0001e7a1 | 滿格段數；src/ 寫成 (int)HP_BAR_FULL_SEGMENTS - 1 < (int32)filled_count |
| param:fd2_render_summon_aura_sprite_ring#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 00026358, 0002635d, 00026362, 00026379 | 命中段開始：回傳畫格數 0x1F |
| param:fd2_render_summon_aura_sprite_ring#4 | 0x4 | 1 | CAST_PHASE_HIT_BACK | 00026358, 00026383, 0002638c | 命中段下層：畫環，不推進計數 |
| param:fd2_render_summon_aura_sprite_ring#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 00026358, 00026435, 0002643e | 命中段上層：畫環並推進計數，回傳完成旗標 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001404a:0 | CHAR_SPRITE_PAINT_SILHOUETTE | 繪製模式 2：單色剪影 |
| I:000140a0:0 | CHAR_SPRITE_PAINT_NORMAL | 繪製模式 0：照原色畫，把剪影畫回原色 |
| I:0001a380:0 | CHAR_SPRITE_PAINT_SILHOUETTE | 繪製模式 2：單色剪影 |
| I:0001a45b:0 | CHAR_SPRITE_PAINT_NORMAL | 繪製模式 0：照原色畫，把剪影畫回原色 |
| I:0001cad3:0 | - | → consts_ui_sprite_index：portrait 精靈表的精靈項次，object2_00053a81 已把同一張表的索引交給該單位統一命名 |
| I:0001cafa:0 | - | → consts_ui_sprite_index：portrait 精靈表的精靈項次，object2_00053a81 已把同一張表的索引交給該單位統一命名 |
| I:0001da9e:1 | 2 | 移位量 2：列距 × 4（WALK_STEP_PIXELS_PER_FRAME 列），保留 `<< 2` |
| I:0001db29:1 | CHAR_SPRITE_PAINT_NORMAL | 繪製模式 0：照原色畫，把剪影畫回原色 |
| I:0001db43:1 | CHAR_SPRITE_PAINT_SILHOUETTE | 繪製模式 2：單色剪影 |
| I:0001e67a:0 | 0x37 | 預先畫的填滿段數 55，隨即被比例 HP 條覆蓋，保留字面 |
| I:0001e6f8:1 | sizeof(combat_bubble_pos) | 跨過第 0 筆 combat_bubble_pos，指向第 1 筆 |
| I:0001e79e:1 | HP_BAR_FULL_SEGMENTS | 滿格段數；src/ 寫成 (int)HP_BAR_FULL_SEGMENTS - 1 < (int32)filled_count |
| I:0001ea4c:0 | CHAR_SPRITE_PAINT_SILHOUETTE | 繪製模式 2：單色剪影 |
| I:0001ea54:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 戰場視窗在畫面上的左上角（第 4 列第 4 欄） |
| I:0001eafe:0 | CHAR_SPRITE_PAINT_NORMAL | 繪製模式 0：照原色畫，把剪影畫回原色 |
| I:0002237e:0 | WARP_CIRCLE_RADIUS | 傳送光圈的圓半徑 11 像素，三處是同一個光圈 |
| I:000225ef:0 | WARP_CIRCLE_RADIUS | 傳送光圈的圓半徑 11 像素，三處是同一個光圈 |
| I:0002269a:0 | WARP_CIRCLE_RADIUS | 傳送光圈的圓半徑 11 像素，三處是同一個光圈 |
| I:0002635d:1 | CAST_PHASE_HIT_BEGIN | 命中段開始：回傳畫格數 0x1F |
| I:00026383:1 | CAST_PHASE_HIT_BACK | 命中段下層：畫環，不推進計數 |
| I:00026435:1 | CAST_PHASE_HIT_FRONT | 命中段上層：畫環並推進計數，回傳完成旗標 |
