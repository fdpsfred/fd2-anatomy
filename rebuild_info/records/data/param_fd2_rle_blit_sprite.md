# param_fd2_rle_blit_sprite
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_rle_blit_sprite`（0x4E63D，手寫組語函式）的第 6 個參數 `palette_op` 是編碼過的調色操作。0x4E676 `MOV EAX,[EBP+0x1C]` 取出後，0x4E679 `CMP EAX,-0x1`／0x4E67C `JZ 0x4E68C`：等於 −1 時走原色複製迴圈（0x4E68C 起，來源 byte 原樣寫入）；不等於時 0x4E67E `CMP AX,0xff`／0x4E682 `JA 0x4E772`：低 16 bit（無號）大於 0xFF 走疊色迴圈，否則 0x4E688 `MOV AH,AL` 後跳到 0x4E6FB 的單色剪影迴圈。

本單位的必要候選只有第 6 個參數的兩種值（種子 `param:fd2_rle_blit_sprite#3`、`#4` 的立即數已由 `base_screen_buffer`、`base_screen_dimensions`、`base_composite_area`、`base_work_area_geometry` 認領，本單位沒有這兩個位置的候選）：

1. **0xFFFFFFFF（37 筆）：原色複製模式，沿用 `param_fd2_blit_indexed_sprite` 訂的 `enum rle_palette_op` 的 `RLE_PALETTE_OP_PASSTHROUGH`（已在 `src/include/gfx.h`）。** 36 筆是呼叫端的 `PUSH -0x1`（`6A FF`）：逐一讀過，每一筆都是六個推入中的第一個，後面五個推入之後緊接 `CALL 0x4E63D`，所以都是第 6 個參數（位址見「## 決定」的依據）。第 37 筆是被呼叫端自己的比較 0x4E679，src/ 寫成 `palette_op == (uint32)RLE_PALETTE_OP_PASSTHROUGH`（依 `param_fd2_blit_indexed_sprite` 交出的事項）。
2. **0xFF（1 筆，0x4E67E）：疊色與單色剪影的分界，保留字面。** `CMP AX,0xff`／`JA` 的意思是「低 16 bit 的 bit 8～15 是否不為 0」：剪影模式的值是一個填色 byte，疊色模式的 bit 8～15 是旋轉量。0xFF 是一個 byte 能表示的最大值，比較只是在問值是否放得進一個 byte，不是遊戲規則或可另選的參數；`gfx.h` 的 `enum rle_palette_op` 註解已寫明「low 16 bits exceed 0xFF」的規則，另訂名稱只會重述 0xFF。保留字面也不必把正值成員加進只有負值成員的 `enum rle_palette_op`，避免改變 `(uint16)palette_op > 0xFF` 比較的號性。

## 型別、長度、邊界與依據

- `RLE_PALETTE_OP_PASSTHROUGH = -1`：C 的 enum 常數以 int 表示；呼叫端全部以 `PUSH -0x1` 推入、傳給 `uint32 palette_op` 時是 0xFFFFFFFF，與現在的字面值 `0xFFFFFFFF`／`0xffffffff` 產生相同的 `6A FF`。0x4E679 是相等比較，不涉及號性；src/ 寫 `(uint32)` 轉型讓比較的兩邊同為 uint32，常數仍摺成 0xFFFFFFFF。
- `palette_op` 參數維持 `uint32`，不加 `/* enum rle_palette_op */` 註明（理由同 `param_fd2_blit_indexed_sprite`：多數值是疊色或剪影的編碼值，不是 enum 成員）。
- 0xFF：0x4E67E 是 16 bit 比較（`66 3D FF 00`）加 `JA`（無號），src/ 的 `(uint16)palette_op > 0xFF` 不動。
- 本單位沒有全域、沒有 struct，所以沒有「全域型別」一節。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 沒有內容）。已 commit 的其他設計紀錄的「交出的事項」中與本單位有關的一項：

1. `rebuild_info/records/data/param_fd2_blit_indexed_sprite.md`「交出的事項」第 1 項（0x4E676-0x4E67C；呼叫端 0x29CA8、0x29D22、0x1689D 等）：結論是成立。讀過 0x4E676-0x4E68C，0x4E679 `CMP EAX,-0x1` 相等時跳到 0x4E68C 的原色複製迴圈；本單位 36 個呼叫端的 `PUSH -0x1` 都是第 6 個參數。全部寫成 `RLE_PALETTE_OP_PASSTHROUGH`，0x4E679 的比較寫成 `palette_op == (uint32)RLE_PALETTE_OP_PASSTHROUGH`。

## 重大翻案

無

## 交出的事項

無

## 套用

src/ 修改（只換常數名，FD2.EXE 應逐 byte 不變）：

1. `src/gfx/blitspr.c` `fd2_rle_blit_sprite`：第 490 行 `if (palette_op == 0xFFFFFFFF) {` 改成 `if (palette_op == (uint32)RLE_PALETTE_OP_PASSTHROUGH) {`。第 540 行 `if ((uint16)palette_op > 0xFF) {` 不動。
2. 同一個函式的標頭註解第 443 行 `*   0xFFFFFFFF -- PASSTHROUGH: bytes copied unchanged. Direct paste.` 改成 `*   RLE_PALETTE_OP_PASSTHROUGH (0xFFFFFFFF) -- bytes copied unchanged. Direct paste.`。
3. 下列每個 `fd2_rle_blit_sprite(` 呼叫的最後一個引數（字面值 `0xFFFFFFFF` 或 `0xffffffff`）改成 `RLE_PALETTE_OP_PASSTHROUGH`，其他引數不動。行號是最後一個引數所在的行（以本紀錄寫成時的 src/ 為準）：

| 檔案 | 行號 | 函式 |
| --- | --- | --- |
| src/anim/anicine.c | 163 | fd2_display_cinematic_image_with_fade |
| src/anim/anicine.c | 253 | fd2_play_figani_char_intro_animation |
| src/anim/anicine.c | 477、512、548 | fd2_play_full_combat_cinematic |
| src/anim/anicine.c | 661、667、673 | fd2_play_char_intro_slide_in_anim |
| src/anim/aniend.c | 98、126 | fd2_title_attract_and_main_menu |
| src/anim/aniend.c | 652、702 | fd2_play_game_ending_cinematic |
| src/anim/aniend.c | 816 | fd2_play_final_chapter_30_ending |
| src/anim/anispell.c | 143、151、159 | fd2_animate_bg_scroll_right_transition |
| src/anim/anispell.c | 220、228、229、237 | fd2_animate_bg_scroll_left_transition |
| src/anim/anispell.c | 322、341 | fd2_play_class_promotion_cinematic |
| src/anim/anispell.c | 408 | fd2_cycle_sprite_anim_with_bg_frames |
| src/anim/anispell.c | 597、814、815 | fd2_play_spell_cast_sequence |
| src/field/chtrans.c | 347 | fd2_chapter_transition_menu |
| src/gfx/blitspr.c | 259 | fd2_blit_indexed_sprite_rle |
| src/gfx/rndstat.c | 821 | fd2_render_terrain_info_hud_panel |
| src/gfx/rndstat.c | 909 | fd2_render_signed_modifier_with_icon |
| src/rsrc/rsrc.c | 143、150、162 | fd2_load_chapter_background_layers |
| src/spell/spellcin.c | 1150、1153 | fd2_execute_special_attack_skill |
| src/spell/spellcin.c | 1414 | fd2_execute_summon_spell_cast |

   共 36 處，與 asm 的 36 個呼叫端（每個函式的呼叫數逐一相符）一一對應。行號若已移動，以「`fd2_rle_blit_sprite(` 呼叫中最後一個引數是字面值 `0xFFFFFFFF` 或 `0xffffffff`」定位：src/ 中每一個這樣的呼叫都要換，數量必須是 36。`src/gfx/blitspr.c` 第 1920 行 `fd2_blit_indexed_sprite` 內轉傳 `palette_op` 的呼叫不動。
4. 原型不動（`fd2_rle_blit_sprite(uint32 rle_stream, int32 dst_x, int32 dst_y, uint32 dst_buf, int32 stride, uint32 palette_op)`）。`enum rle_palette_op` 已在 `src/include/gfx.h`，不必新增宣告。tests/ 沒有引用這些字面值，不需修改。
5. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra：沒有標籤、全域、型別或函式簽章要改（`/fd2/gfx` 的 `rle_palette_op` 已由 `param_fd2_blit_indexed_sprite` 建立）。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_rle_blit_sprite#5 | 0xffffffff | 37 | RLE_PALETTE_OP_PASSTHROUGH | 0004e676-0004e68c, 00010765, 00010773, 00010797, 000107af, 00010809, 0001081b, 0001689d, 000168ac, 0001ad7d, 0001ad86, 0001aee9, 0001aef8, 0001f792, 0001f7a3, 0001f93b, 0001f94a, 0001fa37, 0001fa49, 0002798c, 00027999, 000279a3, 000279b0, 000280b6, 000280c6, 000288b1, 000288c6, 00028d36, 00028d48, 00028e1b, 00028e2d, 00028f55, 00028f6b, 0002919e, 000291b9, 00029258, 00029271, 00029285, 0002929e, 00029ca8, 00029cc9, 00029d22, 00029d35, 00029d8b, 00029db3, 00029e06, 00029e27, 00029e87, 00029e9a, 00029ea2, 00029ebb, 00029f11, 00029f35, 0002a3ed, 0002a400, 0002a4db, 0002a4ed, 0002a634, 0002a64a, 0002a9a2, 0002a9af, 0002b436, 0002b44f, 0002b457, 0002b476, 0002c1d3, 0002c1e4, 0002c36c, 0002c37d, 0002c5ad, 0002c5ba, 0002cd62, 0002cd79 | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| param:fd2_rle_blit_sprite#5 | 0xff | 1 | 0xFF | 0004e67e, 0004e682, 0004e688 | 保留字面：CMP AX,0xff／JA 只問低 16 bit 是否放得進一個 byte（bit 8～15 是否不為 0），0xFF 是 byte 的最大值，不是可另選的參數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0004e679:1 | (uint32)RLE_PALETTE_OP_PASSTHROUGH | 被呼叫端的模式比較 CMP EAX,-0x1／JZ 0x4E68C，src/ 寫成 palette_op == (uint32)RLE_PALETTE_OP_PASSTHROUGH |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010765:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00010797:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00010809:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0001689d:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0001ad7d:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0001aee9:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0001f792:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0001f93b:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0001fa37:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002798c:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:000279a3:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:000280b6:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:000288b1:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00028d36:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00028e1b:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00028f55:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002919e:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029258:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029285:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029ca8:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029d22:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029d8b:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029e06:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029e87:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029ea2:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:00029f11:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002a3ed:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002a4db:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002a634:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002a9a2:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002b436:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002b457:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002c1d3:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002c36c:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002c5ad:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0002cd62:0 | RLE_PALETTE_OP_PASSTHROUGH | 原色複製模式：36 個呼叫端的 PUSH -0x1 都是六個推入中的第一個、緊接 CALL 0x4E63D，0x4E679 與 −1 相等時走原色複製迴圈；0x4E679 本身另見個別決定 |
| I:0004e679:1 | (uint32)RLE_PALETTE_OP_PASSTHROUGH | 被呼叫端的模式比較 CMP EAX,-0x1／JZ 0x4E68C，src/ 寫成 palette_op == (uint32)RLE_PALETTE_OP_PASSTHROUGH |
| I:0004e67e:1 | 0xFF | 保留字面：CMP AX,0xff／JA 只問低 16 bit 是否放得進一個 byte（bit 8～15 是否不為 0），0xFF 是 byte 的最大值，不是可另選的參數 |
