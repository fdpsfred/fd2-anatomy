# rest_gfx_rndscene
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/gfx/rndscene.c` 中沒有其他單位列為候選的 59 筆必要紀錄，分布在十個函式：戰場圖塊合成（`fd2_composite_battle_tile_map`）、角色精靈的兩個繪製函式、蓋住角色的地形重畫、威脅標記、法術特效角色層、戰鬥者面板與 HP 條、召喚光環。本單位沒有自己的全域，也沒有 Ghidra 項目。新增四組常數（三個新 enum、`enum tile_attribute_flag` 一個新成員），其餘沿用已審核通過的名稱，少數依既有單位的做法保留字面。

**1. 戰鬥者面板的 HP 條位置：新增 `enum combat_panel_geometry`（`src/include/gfx.h`）。** 面板錨點是 `combat_bubble_pos`（object2_000539a0 已審核），座標以畫面為準（anim.h 的欄位註解「screen x／y」）。asm 中兩個函式以不同的原點畫同一塊面板：

- `fd2_render_combat_combatant_panels` 以工作區的戰場視窗原點（0x1E661-0x1E666 `[0x53A49] + 0x8088`，即畫面 (4, 4)）為基底：面板底框畫在 (x − 4, y − 4)（0x1E64F-0x1E65B），0x37 段的 HP 條畫在 (x + 3, y + 2)（0x1E681-0x1E69B）。
- `fd2_render_combatant_hp_bar_proportional` 以 0x7964（`WORK_AREA_SCREEN_OFFSET`，畫面 (0, 0)，0x1E6B1-0x1E6B6）為基底，HP 條畫在 (x + 7, y + 6)（0x1E837-0x1E848）。

兩者換到同一個原點後完全一致：面板底框的左上角就是錨點本身（畫面座標），HP 條在面板內第 7 欄、第 6 列。所以 −4 不是面板的邊距，而是把畫面座標換成視窗座標的位移，寫 `BATTLE_VIEW_SCREEN_X`／`BATTLE_VIEW_SCREEN_Y`（gfx.h 已有，值 4）；+7、+6 具名為 `COMBAT_PANEL_HP_BAR_X`、`COMBAT_PANEL_HP_BAR_Y`；+3、+2 寫成 `COMBAT_PANEL_HP_BAR_X - BATTLE_VIEW_SCREEN_X`、`COMBAT_PANEL_HP_BAR_Y - BATTLE_VIEW_SCREEN_Y`。+3（I:0001e69b:1，0x1E69B `ADD EAX,0x3`）不在本單位的候選中：它是 object2_00053a49 的候選，該紀錄（已審核）沒有認領也沒有退回；它與 +2 是同一個位置的兩個座標，本單位在「個別決定」認領。

**2. 面板錨點的欄位：`combat_bubble_pos`。** `fd2_render_combat_combatant_panels` 的第 1 個參數（0x1E61C `MOV EBX,[ESP+0x8]`）指向 2 筆 `combat_bubble_pos`：+0／+4 是第 0 筆的 x／y（0x1E656、0x1E699／0x1E64F、0x1E681），+8／+0xC 是第 1 筆的 x／y（0x1E6C4、0x1E6D3／0x1E6CC），0x1E6F8 `ADD EBX,0x8` 後把第 1 筆的位址傳給 `fd2_render_combatant_hp_bar_proportional`（params_gfx_rndscene 已寫成 `sizeof(combat_bubble_pos)`）。後者的第 4 個參數（0x1E801 `MOV EBX,[ESP+0x14]`）指向一筆：+4 是 y（0x1E837）、+0 是 x（0x1E846）。src/ 現在以 `int *` 取 `xy[0]`～`xy[3]`、`anchor[0]`／`anchor[1]`，改成 `const combat_bubble_pos *` 取欄位，位移相同。第 1 筆 x 的 −1（0x1E6C4 `CMP dword ptr [EBX+0x8],-0x1`／JZ 跳過第二個面板）沿用 rest_anim_anicombt 已定的 `COMBAT_BUBBLE_POS_NONE`。

**3. HP 條的段數：沿用 `HP_BAR_FULL_SEGMENTS`（consts_hp_bar_geometry）。** `fd2_render_combat_hp_bar_segments` 的兩個 0x45 都是 `HP_BAR_FULL_SEGMENTS - 1`（consts_hp_bar_geometry 交出事項）：

- 空條分支（0x1E757 `JLE` 到 0x1E7C2）：0x1E7C5 `CMP EBX,0x45`／`JGE 0x1E7DF`，在第 0～0x44 欄畫空段，右端蓋在第 0x45 欄（0x1E7DF-0x1E7E9 以 0x1E7C2 的 `EDI + EBX` 為位址）。
- 填滿分支：0x1E7A3 存下加 1 前的段索引 EDX，0x1E7A6 以加 1 後的索引算位址，0x1E7A9 `CMP EDX,0x45`／`JGE 0x1E7DF`；空段畫到第 0x45 欄，右端蓋在第 0x46 欄（`HP_BAR_FULL_SEGMENTS`）。

兩處的比較都是有號的（`JGE`），欄索引是 `int32`，寫成 `(int)HP_BAR_FULL_SEGMENTS - 1`：填滿分支以加 1 前的欄比較，`prev_col >= (int)HP_BAR_FULL_SEGMENTS - 1`；空條分支是 `col >= (int)HP_BAR_FULL_SEGMENTS - 1`。與有號數比大小，`(int)` 不影響指令。兩個分支的右端蓋差一欄是原版行為，不在本單位處理（推論：空條時多畫的那一欄會被呼叫者之後的比例 HP 條覆蓋或本來就看不出差異，沒有 asm 證據）。

**4. 行走相位的位移與面向：沿用 `WALK_STEP_PIXELS_PER_FRAME`（anim.h）、`FACING_*`（common.h）、`WORK_AREA_PITCH`。** `fd2_paint_char_sprite_at_world_pos` 以 0x12835 `MOVZX ESI,byte ptr [EAX+0x3]`（`runtime_char.facing`）選位移：0 時 0x12893 `MOV ECX,0x720`、1 時 0x1289F 的 −4、2 時 0x128AB 的 −0x720、其他 0x128B2 的 4，0x128E2 `IMUL EBX,ECX` 乘上 `walk_phase`（0x12839 讀 +0x04）。`fd2_paint_char_sprite_at_world_with_mode` 同樣（0x1DA48 讀 +0x03，0x1DAA8 的 −4、0x1DABC 的 4，0x1DB24 乘上 0x1DA4C 讀的 `walk_phase`；面向 0／2 用列距 `SHL 2`，params_gfx_rndscene 保留字面）。walk_phase 每畫格加 1（0x12F5F），所以每一相位是 4 像素 = `WALK_STEP_PIXELS_PER_FRAME`；0x720 是 4 條工作區像素列。寫法與 object2_00053a81 對 0x12F0C、0x131F6、0x13067、0x13376 的寫法相同：`WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH`、`-(WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH)`、`-WALK_STEP_PIXELS_PER_FRAME`、`WALK_STEP_PIXELS_PER_FRAME`。面向的比較值 1、2（0x1289A、0x128A6、0x1DAA3、0x1DAAF，以及 `fd2_redraw_terrain_tiles_under_chars` 0x12A01、0x12AB6，EBP 是 0x12A6F 讀的 +0x03）依 runtime_char 交出事項寫 `FACING_LEFT`、`FACING_UP`。

**5. 角色精靈畫在格上方 6 列：沿用 `6 * WORK_AREA_PITCH` 的寫法，6 保留字面。** 0x12937 `ADD EBX,0x75d8` 是單一立即數 = `WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH`（base_work_area_geometry 交出事項）；`fd2_composite_chars_with_spell_effect_overlay` 0x1CCCF `SUB EAX,0xab0` 是 `6 * WORK_AREA_PITCH`（src/ 已寫成 `(WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH)`）；`fd2_paint_char_sprite_at_world_with_mode` 0x1DB08 `IMUL EDX,[ESP+0x1c],0x6` 是列距乘 6，0x1DB11 從目的基底減去。三處是同一個 6 列的上移；object2_00053a49（已審核）對 0x1C403、0x1CE97、0x1DC23 寫 `6 * WORK_AREA_PITCH`、6 保留字面，本單位照做，不另取名。

**6. 角色旗標：沿用 `CHARFLAG_DEAD`、`CHARFLAG_ACTED`（common.h）。** `fd2_mark_opposing_unit_tiles` 0x145FB `TEST byte ptr [EBX+0x5],0x1`／JNZ 跳過，是 `runtime_char.flags` 的死亡位元；`fd2_paint_char_sprite_at_world_pos` 0x12945 `TEST byte ptr [ESP],0x80`（[ESP] 是 0x12841 讀的 +0x05）成立時改用灰階繪圖（0x12970 `CALL 0x4DE56`），是已行動旗標 `CHARFLAG_ACTED`。

**7. 戰場圖塊合成：沿用 `battle_tile_map`／`battle_tile` 的版面與 `BATTLE_TILE_ID_MASK`、`BATTLE_TILE_NOT_IN_RANGE`（battle.h），`tile_attribute_flag` 新增 `TILE_ATTR_ANIM_AMBIENT`，新增 `enum tile_anim_timing`。**

- 0x121A8-0x121B3：格指標 = [0x53A51] + (列 × 寬 + 欄) × 4 + 4。+4 是 `offsetof(battle_tile_map, tiles)`（D:000121b3:1），× 4 是 `sizeof(battle_tile)`；0x12228 `ADD ESI,0x4` 每欄前進一格，大小是 `sizeof(battle_tile)`（I:00012228:1），src/ 以 `battle_tile` 指標的 `tile++` 前進。
- 0x12239 `MOV AX,word ptr [ESI]`、0x1223C `AND AH,0x3`：`tile_word & 0x3FF`，寫 `BATTLE_TILE_ID_MASK`（rest_battle_battle 對 0x12E6A 的同一寫法）。
- 0x121FA `MOVZX EDX,byte ptr [ESI+0x3]`、0x121FE `CMP EDX,0xff`：`battle_tile.range_mark` 不在範圍內時照原色畫（0x1220C），否則以調色盤重映射畫（0x12220）。寫 `BATTLE_TILE_NOT_IN_RANGE`；src/ 直接比較 `uint8` 欄位 `range_mark`（與 asm 的 `MOVZX` 一致）。
- 0x12250 `TEST AL,0x8` 不成立後 0x121CB `TEST AL,0x10`：成立時圖塊編號加上 `data_fd2_graphics_chapter_ambient_palette_anim_idx` 的一半（0x121CF-0x121DB 有號除 2，0x1225F 加上）。這是 `tile_attribute.flags` 的另一個動畫位元（object2_00053a5d 交出事項），加進 `enum tile_attribute_flag`，名稱 `TILE_ATTR_ANIM_AMBIENT`。它不經過翻轉旗標 [0x53A40]，所以 enum 上方的定義註解同時改成也涵蓋環境調色盤相位（「套用」第 5 步）。
- 0x12117 `SUB EAX,[0x539F4]`、0x1211D `CMP EAX,0x2`／`JG 0x12132`：目前的 BIOS tick 比上次推進多 2 以上（有號）時推進圖塊動畫畫格計數（0x12132），即每 3 tick 推進一次；tick 倒退時也推進（0x1212A-0x12130）。具名 `TILE_ANIM_ADVANCE_TICK_GAP = 2`；差值是有號的 32 位元數，與 enum 常數比較不必轉型就是有號的 `JG`。

**8. 召喚光環：新增 `enum summon_aura_ring_layout`（`src/include/gfx.h`）。** `fd2_render_summon_aura_sprite_ring`（0x262EF）以 8 個槽畫一圈精靈：0x2630C-0x26328 把兩張 int32[8] 表（0x52420 水平位移、0x52440 列倍數）複製到堆疊，槽的畫格計數是 `data_fd2_battle_summon_spell_shared_15slot_frame_counter_array` 的第 7～14 項（0x53F5E = 0x53F42 + 7 × 4）。比照 rest_anim_anisummn 的 `enum summon_anim_layout`，槽數與精靈組張數具名：

| 常數 | 值 | asm 依據 |
| --- | --- | --- |
| `SUMMON_AURA_RING_SLOT_COUNT` | 8 | 兩張表的項數與每個槽迴圈的上限：0x26353（敵方加位移）、0x26374（命中段開始錯開計數）、0x263DB、0x2649E（後 4 槽）、0x264E8（遞增）；0x263D6、0x26440 `MOV ESI,0x8` 是 `(i + 4) % 8` 取對面槽位的除數（0x263FB-0x26405、0x26464-0x2646E `IDIV ESI`） |
| `SUMMON_AURA_RING_FRAME_COUNT` | 0xF | 每個精靈組的張數：0x263A4、0x263F2、0x2645B、0x264B1 `CMP …,0xf`／JGE 只在 0～14 時畫；畫在對面槽位時精靈索引加 0xF 改用第二組（0x26422、0x2648B `ADD EAX,0xf`），所以第二組從第 0xF 張開始 |

表的宣告 `[8]` 與堆疊陣列 `x_off[8]`、`row_mul[8]` 一併改成 `SUMMON_AURA_RING_SLOT_COUNT`（兩張表在 src/ 依第 16 則詞彙補充請求改成這兩個區域陣列的初值，不再是全域）。下列值依 rest_anim_anisummn（已審核）對同類值的處理保留字面：敵方施法者的水平位移 0x94（0x2634B，`team` 為 0 時，0x2633E-0x26345）、命中段開始的回傳值 0x1F（0x26379）、通知呼叫者的畫格 9（0x264F8，設完成旗標 0x26502）、音效畫格 5（0x2650A，0x2651E 呼叫 0x25A96）。

## 型別、長度、邊界與依據

- 有號比較與有號取餘數的地方，src/ 的常數一律寫成 `(int)常數`：0x1211D `JG`、0x26356 等 `JL`／`JGE`（槽迴圈，`int i`）、0x263AB 等 `JGE`（`int32` 畫格計數）、0x26403／0x2646C `IDIV`（`(i + 4) % (int)SUMMON_AURA_RING_SLOT_COUNT`）。這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。`+ SUMMON_AURA_RING_FRAME_COUNT` 是加法，結果再轉成 `uint32`，不轉型。
- `COMBAT_PANEL_HP_BAR_Y` 在 `fd2_render_combatant_hp_bar_proportional` 與 `(int32)stride` 相乘（0x1E83D `IMUL`），src/ 寫成 `(panel_pos->y + (int)COMBAT_PANEL_HP_BAR_Y) * (int32)stride`；`fd2_render_combat_combatant_panels` 的對應運算乘的是 `WORK_AREA_PITCH`，常數不加轉型。乘法的常數加不加 `(int)` 指令相同（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。x 方向的位移都是加法，不轉型。
- `TILE_ATTR_ANIM_AMBIENT = 0x10` 加進 Ghidra 中現為 1 byte 的 `tile_attribute_flag`（`get_enum_values` 核對：成員 4、8），0x10 放得下；`tile_attribute.flags` 以 `uint8 /* enum tile_attribute_flag */` 註明，大小不變。
- `-WALK_STEP_PIXELS_PER_FRAME` 的值是 −4（0xFFFFFFFC），指定給 `int32 pitch_delta` 與 `uint32 x_offset` 的 bit 樣式與原本相同；`-(WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH)` 是 −0x720（0xFFFFF8E0）（object2_00053a81 已以同一寫法通過關卡）。
- `WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH` = 0x8088 − 0xAB0 = 0x75D8；加到 `int32 blit_offset` 後 0x1293D `TEST`／`JL` 的有號判斷不變（寫 `(int32)` 轉型）。
- `combat_bubble_pos` 的 x、y 都是 `int32`，位移 0、4，大小 8（anim.h 的斷言），與 src/ 現在的 `int *` 索引相同。
- `sizeof(battle_tile)` = 4、`offsetof(battle_tile_map, tiles)` = 4（battle.h 的斷言），都是 `size_t`（無號），與 `uint32` 運算不改變號性。
- 本單位沒有全域，「## 全域型別」一節省略。FD2.EXE 應逐 byte 不變。

## 後續事項

followups.tsv 沒有分派給本單位的事項。已 commit 的設計紀錄中交給本單位的：

1. base_work_area_geometry「交出的事項」0x720 一項（I:00012893:1、I:000128ab:1）：成立，寫 `WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH`、`-WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH`（值等於該紀錄建議的 `4 * WORK_AREA_PITCH`，以每一相位的位移表達，與 object2_00053a81 相同）。依據：00012893, 000128ab, 000128e2。
2. base_work_area_geometry「交出的事項」0x75D8 一項（0x12937）：成立，寫 `WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH`。同一項的 0x808B 中的 +3（0x1E69B）：成立，寫 `COMBAT_PANEL_HP_BAR_X - BATTLE_VIEW_SCREEN_X`（「設計」第 1 項）。依據：00012937, 0001e69b。
3. base_work_area_geometry「交出的事項」0xAB0 一項中的 0x1CCCF：成立，`6 * WORK_AREA_PITCH`，src/ 已是這個寫法。依據：0001cccf。
4. consts_hp_bar_geometry「交出的事項」（0x1E7A9、0x1E7C5 的 0x45）：成立，兩筆都是 `HP_BAR_FULL_SEGMENTS - 1`（「設計」第 3 項）。依據：0001e7a3-0001e7a9, 0001e7c2-0001e7c5, 0001e7df。
5. object2_000539a0「交出的事項」（面板參數的 +0／+4／+8／+0xC 是 `combat_bubble_pos`，−1 哨兵由持有紀錄的單位決定）：成立，M: 九筆寫 `combat_bubble_pos.x`／`.y`，0x1E6C4 的 −1 寫 `COMBAT_BUBBLE_POS_NONE`。依據：0001e61c, 0001e6c4, 0001e6f8, 0001e801。
6. object2_000521b3「交出的事項」（處理函式的第 3 個參數 `origin_y` 實為線性位址、`y_off` 是水平位移）：0x263B4-0x263BD 把 `x_off` 與 `row_mul × 列距` 加到第 3 個參數上，成立；這是參數與區域變數的改名，依該紀錄留給第 36 張，本單位不改名。依據：000263ad-000263bd。
7. object2_00053a5d「交出的事項」（`tile_attribute.flags` 的 0x10 加進 `enum tile_attribute_flag`）：成立，具名 `TILE_ATTR_ANIM_AMBIENT`。同一項的 0x08（0x12B5C）、0x80（0x12B6B）、0x60／0x20 不是本單位的候選（`fd2_blit_animated_tile_at_pos` 在 src/gfx/blittile.c），留給 rest_gfx_blittile 與各持有單位。依據：000121cb-000121dd, 0001225f。
8. object2_00053a5d「交出的事項」（`battle_tile.flags` 的 0x40、0x80）：本單位的候選沒有這兩個位元，不適用。
9. object2_00053a81「設計」與「決定」退回本單位的 I:000121cb:1：認領，見第 7 則。
10. params_gfx_rndscene「交出的事項」（0x1DAA8、0x1DABC 寫 `-WALK_STEP_PIXELS_PER_FRAME`、`WALK_STEP_PIXELS_PER_FRAME`）：成立，照做。依據：0001daa8, 0001dabc, 0001db24。
11. runtime_char「交出的事項」（0x1289A、0x128A6、0x1DAA3、0x1DAAF、0x12A01、0x12AB6 寫 `FACING_LEFT`、`FACING_UP`）：成立，照做；同函式中與 0 比較的 `facing == 0`（0x1288F、0x12AA7 `TEST`，沒有立即數）一併寫 `FACING_DOWN`。依據：00012835, 0001289a, 000128a6, 0001da48, 0001daa3, 0001daaf, 00012a6f, 00012a01, 00012ab6。
12. consts_figani_resource「交出的事項」（`fd2_blit_indexed_sprite` 的第 1 個參數是 `anim_sheet`）：本單位沒有直接讀它的檔頭或資料塊，不適用。

## 重大翻案

- 戰鬥者面板推入的 x − 4、y − 4 不是面板的邊距：面板座標是畫面座標，減 4 是換成戰場視窗內的座標（視窗在畫面第 4 列第 4 欄），所以面板左上角就是錨點本身；src/ 註解與第 1 階段紀錄說成「底框畫在錨點往左上 4 byte」（0x1E64F-0x1E65B、0x1E661-0x1E666 以視窗原點為基底，0x1E6B6 以畫面原點為基底畫同一條 HP 條）。

## 交出的事項

- 給 rest_anim_anicombt（`fd2_animate_combat_hit_with_hp_drain`，`src/anim/anicombt.c`）：0x1E94B `ADD …,0x6`（I:0001e94b:1）與 0x1E95F 的 +7（I:0001e95f:1）是同一條 HP 條在面板內的位置，第 1 階段歸為 plain_value；可改寫成本單位新增的 `COMBAT_PANEL_HP_BAR_Y`、`COMBAT_PANEL_HP_BAR_X`（前者與 0x140 的有號乘法要寫 `(int)` 轉型）。本單位不改那兩處。依據：0001e948-0001e95f。
- 給 rest_gfx_blittile（`fd2_blit_animated_tile_at_pos`）：本單位在 `enum tile_attribute_flag` 加了 `TILE_ATTR_ANIM_AMBIENT = 0x10`（插在 `TILE_ATTR_ANIM_STEP_1` 那一行之前）；該單位若要加 0x80 等位元，沿用同一個 enum，插入的錨點避開本單位插入的那一行。依據：000121cb。
- 給 object2_00053a49 與編排者：I:0001e69b:1（0x1E69B 的 +3）是該單位的候選，該紀錄沒有認領也沒有退回；本單位在「個別決定」認領，寫 `COMBAT_PANEL_HP_BAR_X - BATTLE_VIEW_SCREEN_X`。依據：0001e699-0001e69e。
- 給第 36 張（逐函式改寫，`src/gfx/rndscene.c`，標頭是 plate 的正本，本設計不改）：`fd2_render_combat_combatant_panels` 標頭「attacker_x - 4」「0x808B = +3 into that」與 `fd2_render_combatant_hp_bar_proportional` 標頭「x + 7 left inset」「y + 6 row offset」改用 `BATTLE_VIEW_SCREEN_X`／`COMBAT_PANEL_HP_BAR_*` 的說法（「重大翻案」）；`fd2_render_combat_hp_bar_segments` 標頭「Bar max width = 0x45 (69) segments」改成 `HP_BAR_FULL_SEGMENTS` 的說法；`fd2_render_summon_aura_sprite_ring` 標頭的 8 槽、0xF 張改用本單位的常數名。依據：0001e64f-0001e69b, 0001e7a9, 0001e7c5, 000263a4。

## 套用

不依賴其他未 commit 的單位：`TILE_SIZE`、`WORK_AREA_*`、`BATTLE_VIEW_SCREEN_X`／`_Y`、`HP_BAR_FULL_SEGMENTS`、`WALK_STEP_PIXELS_PER_FRAME`、`FACING_*`、`CHARFLAG_*`、`combat_bubble_pos`、`COMBAT_BUBBLE_POS_NONE`、`battle_tile`、`battle_tile_map`、`BATTLE_TILE_ID_MASK`、`BATTLE_TILE_NOT_IN_RANGE` 都已在 HEAD 的 header。src/ 修改只換字面、改存取寫法與加常數，FD2.EXE 應逐 byte 不變（`apply.py gate` 應為 identical）；除了第 4 步寫明的替代寫法，任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號是 HEAD 的；函式標頭註解一律不改。

1. **src/include/gfx.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* VGA DAC palette: 256 entries, each with 6-bit R, G and B components. */` 之前（與上一段、與這一行之間各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Combat panel of fd2_render_combat_combatant_panels: its top left corner is
 * the combatant's combat_bubble_pos (screen coordinates), and its HP bar
 * starts COMBAT_PANEL_HP_BAR_X columns right of and COMBAT_PANEL_HP_BAR_Y
 * rows below that corner. */
enum combat_panel_geometry {
    COMBAT_PANEL_HP_BAR_X = 7, /* first column of the HP bar in the panel */
    COMBAT_PANEL_HP_BAR_Y = 6  /* row of the HP bar in the panel */
};
```

2. **src/include/gfx.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* Font glyph geometry. fd2_blit_glyph_1bpp_with_outline draws one glyph of` 之前（與上一段、與這一行之間各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* fd2_composite_battle_tile_map advances the free-running tile-animation
 * frame counter once the BIOS tick is more than TILE_ANIM_ADVANCE_TICK_GAP
 * ticks past the last advance (every third tick), or has gone back. */
enum tile_anim_timing {
    TILE_ANIM_ADVANCE_TICK_GAP = 2
};
```

3. **src/include/gfx.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* Tile pointer table passed to fd2_blit_scaled_tile_map_view as` 之前（與上一段、與這一行之間各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* fd2_render_summon_aura_sprite_ring draws a ring of
 * SUMMON_AURA_RING_SLOT_COUNT sprites, one per slot, whose frame counters are
 * data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[7..14]. A
 * slot draws sprite (group start + frame counter) while
 * 0 <= frame counter < SUMMON_AURA_RING_FRAME_COUNT; the two sprite groups
 * start at 0 and SUMMON_AURA_RING_FRAME_COUNT. */
enum summon_aura_ring_layout {
    SUMMON_AURA_RING_SLOT_COUNT  = 8,   /* slots: entries of the two ring tables */
    SUMMON_AURA_RING_FRAME_COUNT = 0xF  /* frames of each sprite group (sprites 0..14, 15..29) */
};
```

4. **src/include/gfx.h** 第 465、466 行：`extern const int32 data_fd2_battle_summon_aura_ring_8slot_x_offset_table[8];     /* 0x52420 */` 的 `[8]` 改成 `[SUMMON_AURA_RING_SLOT_COUNT]`；`extern const int32 data_fd2_battle_summon_aura_ring_8slot_row_multiplier_table[8];    /* 0x52440 */` 的 `[8]` 改成 `[SUMMON_AURA_RING_SLOT_COUNT]`。其餘文字不動。

5. **src/include/battle.h**：在 `enum tile_attribute_flag {` 之後、HEAD 已有的一行 `    TILE_ATTR_ANIM_STEP_1 = 0x04,  /* drawn as tile id + flip flag */` 之前插入一行（檔中已有這一行就跳過）：

```c
    TILE_ATTR_ANIM_AMBIENT = 0x10, /* drawn as tile id + data_fd2_graphics_chapter_ambient_palette_anim_idx / 2; tested only when TILE_ATTR_ANIM_STEP_2 is clear */
```

   同一步再改 enum 上方的註解（0x10 不經過 [0x53A40] 的翻轉旗標：0x121CB `TEST AL,0x10` 成立後 0x121CF-0x121DB 把 [0x53C0B] 有號除 2，0x121DD 跳到 0x1225F `ADD EBX,EAX` 加到圖塊編號）。以 HEAD 的文字為準：檔中是換前的兩行就換成換後的兩行；已是換後的文字就跳過；是其他文字就停下回報 blocked。

   換前：

```c
/* Bits of tile_attribute.flags that animate a tile: the tile is drawn as
 * another tile id depending on data_fd2_graphics_bg_anim_flip_flag (0 or 1). */
```

   換後：

```c
/* Bits of tile_attribute.flags that animate a tile: the tile is drawn as
 * another tile id depending on data_fd2_graphics_bg_anim_flip_flag (0 or 1)
 * or on the ambient palette phase. */
```

6. **src/table/btltab.c** 第 639 行 `const int32 data_fd2_battle_summon_aura_ring_8slot_x_offset_table[8] = {` 的 `[8]` 改成 `[SUMMON_AURA_RING_SLOT_COUNT]`。**src/table/btltab2.c** 第 24 行 `const int32 data_fd2_battle_summon_aura_ring_8slot_row_multiplier_table[8] =` 的 `[8]` 改成 `[SUMMON_AURA_RING_SLOT_COUNT]`。

7. **src/gfx/rndscene.c**，`fd2_paint_char_sprite_at_world_pos`：
   - 第 297 行 `    if (facing == 0) {` → `    if (facing == FACING_DOWN) {`
   - 第 298 行 `        pitch_delta = 0x720;` → `        pitch_delta = WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH;`
   - 第 299 行 `    } else if (facing == 1) {` → `    } else if (facing == FACING_LEFT) {`
   - 第 300 行 `        pitch_delta = -4;` → `        pitch_delta = -WALK_STEP_PIXELS_PER_FRAME;`
   - 第 301 行 `    } else if (facing == 2) {` → `    } else if (facing == FACING_UP) {`
   - 第 302 行 `        pitch_delta = -0x720;` → `        pitch_delta = -WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH;`
   - 第 304 行 `        pitch_delta = 4;` → `        pitch_delta = WALK_STEP_PIXELS_PER_FRAME;`
   - 第 331 行 `    blit_offset += 0x75d8;` → `    blit_offset += (int32)(WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH);`
   - 第 334 行 `        if ((pchar->flags & 0x80) == 0) {` → `        if ((pchar->flags & CHARFLAG_ACTED) == 0) {`

8. **src/gfx/rndscene.c**，`fd2_redraw_terrain_tiles_under_chars`：第 395 行 `            if (facing == 0) {` → `            if (facing == FACING_DOWN) {`；第 398 行 `                if (facing == 1) {` → `                if (facing == FACING_LEFT) {`；第 400 行 `                } else if (facing == 2) {` → `                } else if (facing == FACING_UP) {`。

9. **src/gfx/rndscene.c**，`fd2_mark_opposing_unit_tiles`：第 439 行 `        if ((pchar->flags & 1) == 0) {` → `        if ((pchar->flags & CHARFLAG_DEAD) == 0) {`。

10. **src/gfx/rndscene.c**，`fd2_paint_char_sprite_at_world_with_mode`：第 648 行 `    if (facing == 0) {` → `    if (facing == FACING_DOWN) {`；第 650 行 `    } else if (facing == 1) {` → `    } else if (facing == FACING_LEFT) {`；第 651 行 `        x_offset = 0xfffffffc;          /* -4 */` → `        x_offset = -WALK_STEP_PIXELS_PER_FRAME;`；第 652 行 `    } else if (facing == 2) {` → `    } else if (facing == FACING_UP) {`；第 655 行 `        x_offset = 4;` → `        x_offset = WALK_STEP_PIXELS_PER_FRAME;`。第 649、653 行與第 672 行的 `dst_stride * 6` 不改。

11. **src/gfx/rndscene.c**，`fd2_render_combat_combatant_panels`：
   - 第 732 行 `    int *xy;` → `    const combat_bubble_pos *pos;`
   - 第 735 行 `    xy = (int *)xy_array_ptr;` → `    pos = (const combat_bubble_pos *)xy_array_ptr;`
   - 第 746 行 `        (uint32)(xy[0] - 4), (uint32)(xy[1] - 4), 0x30);` → `        (uint32)(pos[0].x - BATTLE_VIEW_SCREEN_X), (uint32)(pos[0].y - BATTLE_VIEW_SCREEN_Y), 0x30);`
   - 第 748、749 行
     `    hp_seg_dst = (uint32)data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET + 3) +`
     `                 (uint32)((xy[1] + 2) * WORK_AREA_PITCH) + (uint32)xy[0];`
     改成
     `    hp_seg_dst = (uint32)data_fd2_graphics_work_area_ptr +`
     `                 (WORK_AREA_VIEW_OFFSET + (COMBAT_PANEL_HP_BAR_X - BATTLE_VIEW_SCREEN_X)) +`
     `                 (uint32)((pos[0].y + (COMBAT_PANEL_HP_BAR_Y - BATTLE_VIEW_SCREEN_Y)) * WORK_AREA_PITCH) +`
     `                 (uint32)pos[0].x;`
   - 第 756 行 `    if (xy[2] != -1) {` → `    if (pos[1].x != COMBAT_BUBBLE_POS_NONE) {`
   - 第 760 行 `            (uint32)(xy[2] - 4), (uint32)(xy[3] - 4), 0x30);` → `            (uint32)(pos[1].x - BATTLE_VIEW_SCREEN_X), (uint32)(pos[1].y - BATTLE_VIEW_SCREEN_Y), 0x30);`
   - 第 750 行的 `0x37` 與第 763 行不改。

12. **src/gfx/rndscene.c**，`fd2_render_combat_hp_bar_segments`：第 814 行 `        for (; seg_addr = dst_addr + seg, (int32)seg < 0x45; seg = seg + 1) {` 的 `0x45` 改成 `(int)HP_BAR_FULL_SEGMENTS - 1`；第 836 行 `            if (0x44 < (int32)seg) {` → `            if ((int32)seg >= (int)HP_BAR_FULL_SEGMENTS - 1) {`。建置後 FD2.EXE 若因第 836 行改變，把該行改成 `            if ((int)HP_BAR_FULL_SEGMENTS - 2 < (int32)seg) {`（與 HEAD 的比較形式相同、常數同為 0x44）再建置；仍改變才還原並回報。

13. **src/gfx/rndscene.c**，`fd2_render_combatant_hp_bar_proportional`：
   - 第 882 行 `    int *anchor;` → `    const combat_bubble_pos *anchor;`
   - 第 892 行 `    anchor = (int *)anchor_xy_ptr;` → `    anchor = (const combat_bubble_pos *)anchor_xy_ptr;`
   - 第 896、897 行
     `    bar_addr = (uint32)((anchor[1] + 6) * (int32)stride) + dst_buf +`
     `               (uint32)anchor[0] + 7;`
     改成
     `    bar_addr = (uint32)((anchor->y + (int)COMBAT_PANEL_HP_BAR_Y) * (int32)stride) + dst_buf +`
     `               (uint32)anchor->x + COMBAT_PANEL_HP_BAR_X;`

14. **src/gfx/rndscene.c**，`fd2_render_summon_aura_sprite_ring`：
   - 第 1250 行 `    int x_off[8];` → `    int x_off[SUMMON_AURA_RING_SLOT_COUNT];`；第 1251 行 `    int row_mul[8];` → `    int row_mul[SUMMON_AURA_RING_SLOT_COUNT];`
   - 第 1266、1272、1293、1325、1338 行的 `i < 8` 改成 `i < (int)SUMMON_AURA_RING_SLOT_COUNT`（五行，其餘文字不動）。
   - 第 1298、1316 行 `                j = (i + 4) % 8;` → `                j = (i + 4) % (int)SUMMON_AURA_RING_SLOT_COUNT;`
   - 第 1284、1297、1315、1329 行的 `< 0xf)` 改成 `< (int)SUMMON_AURA_RING_FRAME_COUNT)`（四行）。
   - 第 1302、1320 行 `                        i + 7] + 0xf),` → `                        i + 7] + SUMMON_AURA_RING_FRAME_COUNT),`
   - 第 1267 行的 `0x94`、第 1276 行的 `0x1f`、第 1342 行的 `9`、第 1346 行的 `5`、第 1280、1311 行的 `i < 4`、`i + 7`、`0x50` 不改。

15. **src/gfx/rndscene.c**，`fd2_composite_battle_tile_map`：
   - 第 1522 行 `        if (cur_tick - data_fd2_battle_tile_anim_last_advance_tick > 2 ||` → `        if (cur_tick - data_fd2_battle_tile_anim_last_advance_tick > (int)TILE_ANIM_ADVANCE_TICK_GAP ||`
   - 第 1544 行 `                      win_origin_x) * 4 + (uint32)data_fd2_battle_tile_map_ptr + 4;` → `                      win_origin_x) * sizeof(battle_tile) + (uint32)data_fd2_battle_tile_map_ptr + offsetof(battle_tile_map, tiles);`
   - 第 1547 行 `            tile_id = (uint32)(*(uint16 *)pTile_meta & 0x3ff);` → `            tile_id = (uint32)(*(uint16 *)pTile_meta & BATTLE_TILE_ID_MASK);`
   - 第 1554 行 `            } else if ((tile_attr_flags & 0x10) != 0) {` → `            } else if ((tile_attr_flags & TILE_ATTR_ANIM_AMBIENT) != 0) {`
   - 第 1567 行 `            if (*(int8 *)(pTile_meta + 3) == -1) {` → `            if (*(uint8 *)(pTile_meta + 3) == BATTLE_TILE_NOT_IN_RANGE) {`。建置後 FD2.EXE 若因這一行改變，改寫成 `            if (*(int8 *)(pTile_meta + 3) == (int8)BATTLE_TILE_NOT_IN_RANGE) {` 再建置；仍改變才還原並回報。
   - 第 1576 行 `            pTile_meta += 4;` → `            pTile_meta += sizeof(battle_tile);`

16. tests/：本設計新增的名稱與改動的宣告在 tests/ 中沒有引用（`fd2_render_combat_combatant_panels`、`fd2_render_combatant_hp_bar_proportional` 的原型不變），不必改。

Ghidra 的 enum `combat_panel_geometry`、`tile_anim_timing`、`summon_aura_ring_layout`（`/fd2/gfx`，新建取最小大小）與 `tile_attribute_flag` 的新成員（`/fd2/battle`，維持 1 byte）由 `ghidra_apply.py` 依 header 處理；沒有參數、回傳或欄位的型別改變。

### 手動

- 無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_render_summon_aura_sprite_ring:iVar1 | 0x8 | 7 | SUMMON_AURA_RING_SLOT_COUNT | 0002630c-00026328, 00026353, 00026374, 000263d6, 000263db, 00026403, 00026440, 0002646c, 0002649e, 000264e8 | 光環的槽數：兩張每槽表的項數、槽迴圈的上限、取對面槽位的除數；七筆同義 |
| m:g:data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[] | 0xf | 6 | SUMMON_AURA_RING_FRAME_COUNT | 000263a4, 000263f2, 00026422, 0002645b, 0002648b, 000264b1 | 每個精靈組的張數：繪製上限與第二組的起點是同一個量 |
| m:b:ptr:f:runtime_char[]+0x3 | 0x1 | 3 | FACING_LEFT | 00012835, 0001289a, 0001da48, 0001daa3, 00012a6f, 00012a01 | runtime_char.facing 的向左 |
| m:b:ptr:f:runtime_char[]+0x3 | 0x2 | 3 | FACING_UP | 00012835, 000128a6, 0001da48, 0001daaf, 00012a6f, 00012ab6 | runtime_char.facing 的向上 |
| m:b:ptr:f:runtime_char[]+0x4 | 0x4 | 2 | WALK_STEP_PIXELS_PER_FRAME | 000128b2, 000128e2, 0001dabc, 0001db24 | 每一行走相位向右 4 像素 |
| m:b:ptr:f:runtime_char[]+0x4 | 0xfffffffc | 2 | -WALK_STEP_PIXELS_PER_FRAME | 0001289f, 000128e2, 0001daa8, 0001db24 | 每一行走相位向左 4 像素 |
| expr:INT_ADD | 0x7 | 1 | COMBAT_PANEL_HP_BAR_X | 0001e846, 0001e848, 0001e84c | HP 條在面板內的第 7 欄（畫面原點） |
| expr:INT_ADD | 0xab0 | 1 | 6 * WORK_AREA_PITCH | 0001cccb-0001ccd4 | 角色精靈畫在格上方 6 列；src/ 已是這個寫法 |
| expr:INT_ADD | 0x75d8 | 1 | WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH | 00012937, 0001293d, 00012956 | 視窗原點格往上 6 列的角色精靈位置 |
| expr:INT_SUB | 0x2 | 1 | TILE_ANIM_ADVANCE_TICK_GAP | 00012117, 0001211d, 00012120, 00012132 | 圖塊動畫推進的 tick 門檻 |
| local:fd2_render_combat_hp_bar_segments:empty_iter | 0x45 | 1 | HP_BAR_FULL_SEGMENTS - 1 | 0001e757, 0001e7c2, 0001e7c5, 0001e7df | 空條分支的空段欄數；src/ 寫成 (int)HP_BAR_FULL_SEGMENTS - 1 |
| local:fd2_render_combat_hp_bar_segments:fill_iter | 0x45 | 1 | HP_BAR_FULL_SEGMENTS - 1 | 0001e7a3, 0001e7a6, 0001e7a9, 0001e7df | 填滿分支最後一個空段的欄位；src/ 寫成 (int32)seg >= (int)HP_BAR_FULL_SEGMENTS - 1 |
| m:b:m:g:data_fd2_battle_runtime_char_array_ptr+0x5 | 0x1 | 1 | CHARFLAG_DEAD | 000145fb, 000145ff | runtime_char.flags 的死亡位元 |
| m:b:param:fd2_render_combat_combatant_panels#0+0x0 | 0x4 | 1 | BATTLE_VIEW_SCREEN_X | 0001e656, 0001e658, 0001e661-0001e666 | 畫面 x 換成視窗內的 x（視窗在畫面第 4 欄） |
| m:b:param:fd2_render_combat_combatant_panels#0+0x4 | 0x2 | 1 | COMBAT_PANEL_HP_BAR_Y - BATTLE_VIEW_SCREEN_Y | 0001e681, 0001e684, 0001e692 | HP 條的第 6 列換成視窗內的列 |
| m:b:param:fd2_render_combat_combatant_panels#0+0x4 | 0x4 | 1 | BATTLE_VIEW_SCREEN_Y | 0001e64f, 0001e652, 0001e661-0001e666 | 畫面 y 換成視窗內的 y（視窗在畫面第 4 列） |
| m:b:param:fd2_render_combat_combatant_panels#0+0x8 | 0x4 | 1 | BATTLE_VIEW_SCREEN_X | 0001e6d3, 0001e6d6, 0001e6df-0001e6e4 | 第二個面板，同上 |
| m:b:param:fd2_render_combat_combatant_panels#0+0x8 | 0xffffffff | 1 | COMBAT_BUBBLE_POS_NONE | 0001e6c4, 0001e6c8 | 第 1 筆 combat_bubble_pos 不用 |
| m:b:param:fd2_render_combat_combatant_panels#0+0xc | 0x4 | 1 | BATTLE_VIEW_SCREEN_Y | 0001e6cc, 0001e6cf, 0001e6df-0001e6e4 | 第二個面板，同上 |
| m:b:param:fd2_render_combatant_hp_bar_proportional#3+0x4 | 0x6 | 1 | COMBAT_PANEL_HP_BAR_Y | 0001e837, 0001e83a, 0001e83d | HP 條在面板內的第 6 列（畫面原點） |
| m:b:ptr:f:battle_tile[]+0x4 | 0x3 | 1 | BATTLE_TILE_ID_MASK | 00012239, 0001223c, 0001223f | tile_word 的圖塊編號遮罩（編譯器只對高 byte AND 0x3） |
| m:b:ptr:f:battle_tile[]+0x7 | 0xff | 1 | BATTLE_TILE_NOT_IN_RANGE | 000121fa, 000121fe, 00012204 | battle_tile.range_mark 不在範圍內 |
| m:b:ptr:f:runtime_char[]+0x4 | 0x720 | 1 | WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH | 00012893, 000128e2 | 每一行走相位向下 4 列 |
| m:b:ptr:f:runtime_char[]+0x4 | 0xfffff8e0 | 1 | -(WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH) | 000128ab, 000128e2 | 每一行走相位向上 4 列 |
| m:b:ptr:f:runtime_char[]+0x5 | 0x80 | 1 | CHARFLAG_ACTED | 00012841, 00012945, 00012949, 00012970 | 已行動，改用灰階繪圖 |
| m:f:tile_attribute.flags | 0x10 | 1 | TILE_ATTR_ANIM_AMBIENT | 000121cb, 000121cf-000121dd, 0001225f | 圖塊編號加上環境調色盤相位的一半 |
| m:g:data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[] | 0x5 | 1 | 5 | 0002650a, 00026512, 0002651e | 音效畫格，比照 rest_anim_anisummn 保留字面 |
| m:g:data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[] | 0x9 | 1 | 9 | 000264f8, 00026500, 00026502 | 通知呼叫者的畫格，比照 rest_anim_anisummn 保留字面 |
| m:stack[] | 0x94 | 1 | 0x94 | 0002633e-00026345, 0002634b | 敵方施法者的水平位移，比照 rest_anim_anisummn 保留字面 |
| ret:fd2_render_summon_aura_sprite_ring | 0x1f | 1 | 0x1f | 00026379, 0002637e | 命中段開始的回傳值（下一段的畫格數），比照 rest_anim_anisummn 保留字面 |
| stack:fd2_paint_char_sprite_at_world_with_mode | 0x6 | 1 | 6 | 0001db08, 0001db11 | 角色精靈上移 6 列的列數，比照 object2_00053a49 保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:000121b3:1 | offsetof(battle_tile_map, tiles) | tile map 檔頭之後的格陣列 |
| I:00012228:1 | sizeof(battle_tile) | 格指標前進一格 |
| M:0001e64f:R | combat_bubble_pos.y | 第 0 筆的 y |
| M:0001e656:R | combat_bubble_pos.x | 第 0 筆的 x |
| M:0001e681:R | combat_bubble_pos.y | 第 0 筆的 y |
| M:0001e699:R | combat_bubble_pos.x | 第 0 筆的 x |
| I:0001e69b:1 | COMBAT_PANEL_HP_BAR_X - BATTLE_VIEW_SCREEN_X | HP 條的第 7 欄換成視窗內的欄；原為 object2_00053a49 的候選，該紀錄沒有認領 |
| M:0001e6c4:R | combat_bubble_pos.x | 第 1 筆的 x（與 COMBAT_BUBBLE_POS_NONE 比較） |
| M:0001e6cc:R | combat_bubble_pos.y | 第 1 筆的 y |
| M:0001e6d3:R | combat_bubble_pos.x | 第 1 筆的 x |
| M:0001e837:R | combat_bubble_pos.y | 第 4 個參數指向的一筆的 y |
| M:0001e846:R | combat_bubble_pos.x | 第 4 個參數指向的一筆的 x |
| I:0001e94b:1 | COMBAT_PANEL_HP_BAR_Y | 扣血動畫的 HP 條：面板內的第 6 列（畫面原點） |
| I:0001e95f:1 | COMBAT_PANEL_HP_BAR_X | 扣血動畫的 HP 條：面板內的第 7 欄（畫面原點） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001211d:1 | TILE_ANIM_ADVANCE_TICK_GAP | 圖塊動畫推進的 tick 門檻 |
| D:000121b3:1 | offsetof(battle_tile_map, tiles) | tile map 檔頭之後的格陣列 |
| I:000121cb:1 | TILE_ATTR_ANIM_AMBIENT | 圖塊編號加上環境調色盤相位的一半 |
| I:000121fe:1 | BATTLE_TILE_NOT_IN_RANGE | battle_tile.range_mark 不在範圍內 |
| I:00012228:1 | sizeof(battle_tile) | 格指標前進一格 |
| I:0001223c:1 | BATTLE_TILE_ID_MASK | tile_word 的圖塊編號遮罩（編譯器只對高 byte AND 0x3） |
| I:00012893:1 | WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH | 每一行走相位向下 4 列 |
| I:0001289a:1 | FACING_LEFT | runtime_char.facing 的向左 |
| I:0001289f:1 | -WALK_STEP_PIXELS_PER_FRAME | 每一行走相位向左 4 像素 |
| I:000128a6:1 | FACING_UP | runtime_char.facing 的向上 |
| I:000128ab:1 | -(WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH) | 每一行走相位向上 4 列 |
| I:000128b2:1 | WALK_STEP_PIXELS_PER_FRAME | 每一行走相位向右 4 像素 |
| I:00012937:1 | WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH | 視窗原點格往上 6 列的角色精靈位置 |
| I:00012945:1 | CHARFLAG_ACTED | 已行動，改用灰階繪圖 |
| I:00012a01:1 | FACING_LEFT | runtime_char.facing 的向左 |
| I:00012ab6:1 | FACING_UP | runtime_char.facing 的向上 |
| I:000145fb:1 | CHARFLAG_DEAD | runtime_char.flags 的死亡位元 |
| I:0001cccf:1 | 6 * WORK_AREA_PITCH | 角色精靈畫在格上方 6 列；src/ 已是這個寫法 |
| I:0001daa3:1 | FACING_LEFT | runtime_char.facing 的向左 |
| I:0001daa8:1 | -WALK_STEP_PIXELS_PER_FRAME | 每一行走相位向左 4 像素 |
| I:0001daaf:1 | FACING_UP | runtime_char.facing 的向上 |
| I:0001dabc:1 | WALK_STEP_PIXELS_PER_FRAME | 每一行走相位向右 4 像素 |
| I:0001db08:2 | 6 | 角色精靈上移 6 列的列數，比照 object2_00053a49 保留字面 |
| M:0001e64f:R | combat_bubble_pos.y | 第 0 筆的 y |
| I:0001e652:1 | BATTLE_VIEW_SCREEN_Y | 畫面 y 換成視窗內的 y（視窗在畫面第 4 列） |
| M:0001e656:R | combat_bubble_pos.x | 第 0 筆的 x |
| I:0001e658:1 | BATTLE_VIEW_SCREEN_X | 畫面 x 換成視窗內的 x（視窗在畫面第 4 欄） |
| M:0001e681:R | combat_bubble_pos.y | 第 0 筆的 y |
| I:0001e684:1 | COMBAT_PANEL_HP_BAR_Y - BATTLE_VIEW_SCREEN_Y | HP 條的第 6 列換成視窗內的列 |
| M:0001e699:R | combat_bubble_pos.x | 第 0 筆的 x |
| I:0001e69b:1 | COMBAT_PANEL_HP_BAR_X - BATTLE_VIEW_SCREEN_X | HP 條的第 7 欄換成視窗內的欄；原為 object2_00053a49 的候選，該紀錄沒有認領 |
| I:0001e6c4:1 | COMBAT_BUBBLE_POS_NONE | 第 1 筆 combat_bubble_pos 不用 |
| M:0001e6c4:R | combat_bubble_pos.x | 第 1 筆的 x（與 COMBAT_BUBBLE_POS_NONE 比較） |
| M:0001e6cc:R | combat_bubble_pos.y | 第 1 筆的 y |
| I:0001e6cf:1 | BATTLE_VIEW_SCREEN_Y | 第二個面板，同上 |
| M:0001e6d3:R | combat_bubble_pos.x | 第 1 筆的 x |
| I:0001e6d6:1 | BATTLE_VIEW_SCREEN_X | 第二個面板，同上 |
| I:0001e7a9:1 | HP_BAR_FULL_SEGMENTS - 1 | 填滿分支最後一個空段的欄位；src/ 寫成 (int32)seg >= (int)HP_BAR_FULL_SEGMENTS - 1 |
| I:0001e7c5:1 | HP_BAR_FULL_SEGMENTS - 1 | 空條分支的空段欄數；src/ 寫成 (int)HP_BAR_FULL_SEGMENTS - 1 |
| M:0001e837:R | combat_bubble_pos.y | 第 4 個參數指向的一筆的 y |
| I:0001e83a:1 | COMBAT_PANEL_HP_BAR_Y | HP 條在面板內的第 6 列（畫面原點） |
| M:0001e846:R | combat_bubble_pos.x | 第 4 個參數指向的一筆的 x |
| I:0001e848:1 | COMBAT_PANEL_HP_BAR_X | HP 條在面板內的第 7 欄（畫面原點） |
| I:0001e94b:1 | COMBAT_PANEL_HP_BAR_Y | 扣血動畫的 HP 條：面板內的第 6 列（畫面原點） |
| I:0001e95f:1 | COMBAT_PANEL_HP_BAR_X | 扣血動畫的 HP 條：面板內的第 7 欄（畫面原點） |
| I:0002634b:1 | 0x94 | 敵方施法者的水平位移，比照 rest_anim_anisummn 保留字面 |
| I:00026353:1 | SUMMON_AURA_RING_SLOT_COUNT | 光環的槽數：兩張每槽表的項數、槽迴圈的上限、取對面槽位的除數；七筆同義 |
| I:00026374:1 | SUMMON_AURA_RING_SLOT_COUNT | 光環的槽數：兩張每槽表的項數、槽迴圈的上限、取對面槽位的除數；七筆同義 |
| I:00026379:1 | 0x1f | 命中段開始的回傳值（下一段的畫格數），比照 rest_anim_anisummn 保留字面 |
| I:000263a4:1 | SUMMON_AURA_RING_FRAME_COUNT | 每個精靈組的張數：繪製上限與第二組的起點是同一個量 |
| I:000263d6:1 | SUMMON_AURA_RING_SLOT_COUNT | 光環的槽數：兩張每槽表的項數、槽迴圈的上限、取對面槽位的除數；七筆同義 |
| I:000263db:1 | SUMMON_AURA_RING_SLOT_COUNT | 光環的槽數：兩張每槽表的項數、槽迴圈的上限、取對面槽位的除數；七筆同義 |
| I:000263f2:1 | SUMMON_AURA_RING_FRAME_COUNT | 每個精靈組的張數：繪製上限與第二組的起點是同一個量 |
| I:00026422:1 | SUMMON_AURA_RING_FRAME_COUNT | 每個精靈組的張數：繪製上限與第二組的起點是同一個量 |
| I:00026440:1 | SUMMON_AURA_RING_SLOT_COUNT | 光環的槽數：兩張每槽表的項數、槽迴圈的上限、取對面槽位的除數；七筆同義 |
| I:0002645b:1 | SUMMON_AURA_RING_FRAME_COUNT | 每個精靈組的張數：繪製上限與第二組的起點是同一個量 |
| I:0002648b:1 | SUMMON_AURA_RING_FRAME_COUNT | 每個精靈組的張數：繪製上限與第二組的起點是同一個量 |
| I:0002649e:1 | SUMMON_AURA_RING_SLOT_COUNT | 光環的槽數：兩張每槽表的項數、槽迴圈的上限、取對面槽位的除數；七筆同義 |
| I:000264b1:1 | SUMMON_AURA_RING_FRAME_COUNT | 每個精靈組的張數：繪製上限與第二組的起點是同一個量 |
| I:000264e8:1 | SUMMON_AURA_RING_SLOT_COUNT | 光環的槽數：兩張每槽表的項數、槽迴圈的上限、取對面槽位的除數；七筆同義 |
| I:000264f8:1 | 9 | 通知呼叫者的畫格，比照 rest_anim_anisummn 保留字面 |
| I:0002650a:1 | 5 | 音效畫格，比照 rest_anim_anisummn 保留字面 |
