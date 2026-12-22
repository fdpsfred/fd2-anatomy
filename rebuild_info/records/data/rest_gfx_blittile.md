# rest_gfx_blittile
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/gfx/blittile.c 中其他單位沒有列為候選的 18 筆必要紀錄，全部是 `named_const`，分在五個函式：`fd2_blit_animated_tile_at_pos`（0x12AC6）、`fd2_blit_scaled_tile_map_view`（0x1F558）、`fd2_blit_scaled_chapter_pose`（0x2FB9F）、`fd2_tile_blit_24x24_with_tint_offset`（0x4DC34）、`fd2_tile_blit_24x24_dimmed_grayscale`（0x4DE56）。五個函式的完整反組譯都逐行讀過，另外讀了 `fd2_blit_animated_tile_at_pos` 的呼叫者 `fd2_redraw_terrain_tiles_under_chars`（0x129EC）與它的四個呼叫者 `fd2_composite_all_chars_overlay`（0x127A9）、`fd2_play_death_animation_and_mark_dead`（0x1DB65）、`fd2_cutscene_event_trigger`（0x1366A）、`fd2_animate_party_addition_with_appear_effect`（0x32B86 一帶）。讀完後分成五類：

1. **戰場格與圖塊屬性的遮罩：沿用既有名稱，另新增一個位元。** `fd2_blit_animated_tile_at_pos` 以 `[0x53A51] + 4 + (y × 寬 + x) × 4` 取得一格（0x12B2A-0x12B44，`battle_tile_map.tiles[]` 的一筆 `battle_tile`）：
   - 0x12B47 `MOV AX,word ptr [EDX]`、0x12B4A `AND AH,0x3` 是 `battle_tile.tile_word & 0x3FF`，取出圖塊編號，與 rest_battle_battle 已定義的 `BATTLE_TILE_ID_MASK`（0x12E6A 同一寫法）同義，沿用。
   - 0x12B52-0x12B58 以圖塊編號 × 4 讀 `[0x53A69]`（`data_fd2_tile_attribute_flags_buffer_ptr`）的 `tile_attribute.flags`。0x12B5C `TEST BL,0x8` 成立時圖塊編號加上 `data_fd2_graphics_bg_anim_flip_flag` × 2（0x12B61-0x12B69），與 object2_00053a5d 已定義的 `TILE_ATTR_ANIM_STEP_2`（0x12250 同一處理）同義，沿用。
   - 0x12B6B `TEST BL,0x80`／0x12B6E `JZ 0x12C08`：位元 7 沒設就整格不畫。這個函式只由 `fd2_redraw_terrain_tiles_under_chars` 呼叫（0x12A14、0x12A27、0x12A82、0x12A99），後者對每個在場角色重畫角色所在格（0x12A68、0x12A6B 讀 runtime_char +0、+1 為 x、y，0x12A7A-0x12A82）與上方一格（0x12A8A `LEA EAX,[EBX-0x1]`，0x12A91-0x12A99），移動中的角色再多畫行進方向的相鄰格（0x12AA1-0x12AC1）。`fd2_redraw_terrain_tiles_under_chars` 的四個呼叫者都是先畫完全部角色才呼叫它：`fd2_composite_all_chars_overlay` 0x127CF 呼叫 0x127E0（畫角色）後 0x127D9 呼叫它；`fd2_play_death_animation_and_mark_dead` 每一幀 0x1DCD4 呼叫 0x11EEE 畫底圖、0x1DCE1-0x1DD23 對每個角色 0x1DD1B 呼叫 0x127E0，迴圈結束（0x1DCE7 `JGE 0x1DC6B`）才在 0x1DC6B 呼叫它，接著 0x1DC96 呼叫 0x11EB0 送上畫面；`fd2_cutscene_event_trigger` 0x13703 呼叫 0x11EEE 畫底圖、0x1375A-0x13779 對每個角色 0x1374B 呼叫 0x127E0，迴圈結束（0x13760 `JGE 0x1377B`）才在 0x1377B 呼叫它，接著 0x137A4 呼叫 0x11EB0；`fd2_animate_party_addition_with_appear_effect` 0x32B4C-0x32B75 的角色迴圈 0x32B6D 呼叫 0x127E0，之後 0x32B86 才呼叫它。所以位元 7 標的是「要蓋在角色上面的圖塊」（例如前景的樹梢、屋頂），不是 src/ 函式標頭說的「可繪製（transparent tiles have this clear）」：位元 7 沒設的圖塊在底圖合成時照樣畫（`fd2_composite_battle_tile_map` 只測 0x08、0x10、0x04，0x12250、0x121CB、0x121E2），只是不再蓋到角色上。新增 battle.h `enum tile_attribute_layer { TILE_ATTR_OVER_CHARS = 0x80 }`。不併進 `enum tile_attribute_flag`：那個 enum 的註解限定「讓圖塊依 `data_fd2_graphics_bg_anim_flip_flag` 畫成另一個圖塊編號的位元」，0x04、0x08（與 rest_gfx_rndscene 加的 0x10）都是改圖塊編號的位元（0x12B5C-0x12B69 的 0x08 把編號加上翻轉旗標 × 2）；0x80 不改圖塊編號，0x12B6B `TEST BL,0x80`／0x12B6E `JZ 0x12C08` 只決定這一格在角色畫完後要不要重畫，是圖層的選擇，不是動畫。HEAD 的 `enum tile_attribute_pickup` 也是同樣以用途另開 enum 的先例（rest_anim_aniwalk）。另開一個 enum 插在固定錨點前，不碰 rest_gfx_rndscene 在 `tile_attribute_flag` 插入的那一行，順序無關。
   - 0x12BD6 `MOVZX EDX,byte ptr [EDX+0x3]`、0x12BDA `CMP EDX,0xff`、0x12BE0 `JNZ`：`battle_tile.range_mark` 等於 0xFF 時以原色畫（0x12BE9 呼叫 `fd2_tile_blit_24x24_passthrough`），否則以調色盤對照表畫（0x12C00 呼叫 0x4DD52）。與 rest_battle_btl_aitg 定義、已在 HEAD 的 `BATTLE_TILE_NOT_IN_RANGE` 同義，沿用。src/ 寫成 `(uint32)tile->range_mark == BATTLE_TILE_NOT_IN_RANGE`：`range_mark` 是 uint8，與原版一樣以 `MOVZX` 擴成 32 位元後與 0xFF 比較。
2. **縮放繪製的定點座標：gfx.h 新增 `enum scaled_blit_fixed_point`。** 兩個縮放繪製函式的座標都以 0x80 為一個來源像素：每個輸出像素以有號除以 0x80 取來源位置（0x1F626-0x1F632、0x1F6AB-0x1F6B9、0x2FC15-0x2FC23、0x2FC67-0x2FC73，都是 `SAR 0x1F`／`SHL 7`／`SBB`／`SAR 7` 的有號除法）。
   - 0xC00 是一格圖塊（24 像素 × 0x80）：0x1F58D／0x1F59D 載入除數後 `IDIV`（0x1F599、0x1F5A9、0x1F5B4、0x1F5C1）把起點分成圖塊序號與格內位移，0x1F5CB `ADD [..],EDI` 與 0x1F5D7 `ADD EBX,0xc00` 在餘數為負時補回一格並把序號減 1（0x1F5CF、0x1F5DD），0x1F645／0x1F67B `CMP ..,0xc00`／`JL` 判斷格內位移是否滿一格，0x1F655／0x1F689 `SUB ..,0xc00` 減回一格。寫 `SCALED_BLIT_FP_TILE = TILE_SIZE * SCALED_BLIT_FP_PIXEL`。src/ 的兩個比較寫成 `sub_x >= SCALED_BLIT_FP_TILE`、`sub_y >= SCALED_BLIT_FP_TILE`（`sub_x`、`sub_y` 是 int32，有號比較），編成原版的 `CMP ..,0xc00`／`JL`。
   - 0x6400、0xA000 是 320×200 來源位圖的高與寬（0x2FC37 `CMP [..],0x6400`／`JGE`、0x2FC5F `CMP EBX,0xa000`／`JGE`，超出就保持底色；來源列距 0x140，0x2FC28-0x2FC2D）。寫 `SCALED_BLIT_FP_SCREEN_HEIGHT = SCREEN_HEIGHT * SCALED_BLIT_FP_PIXEL`、`SCALED_BLIT_FP_SCREEN_WIDTH = SCREEN_WIDTH * SCALED_BLIT_FP_PIXEL`。
   - 新增 `SCALED_BLIT_FP_PIXEL = 0x80`，src/ 中四個除以 0x80 的地方一併以它為除數：`fd2_blit_scaled_tile_map_view` 的被除數是 int32，寫成 `/ SCALED_BLIT_FP_PIXEL`；`fd2_blit_scaled_chapter_pose` 的被除數也是 int32，寫成 `src_y / SCALED_BLIT_FP_PIXEL`、`src_x / SCALED_BLIT_FP_PIXEL`（0x2FC15-0x2FC23、0x2FC67-0x2FC73）。這幾筆的紀錄是 compiler_idiom 與移位數的 plain_value，不認領；值與有號除法不變，`fd2_blit_scaled_chapter_pose` 函式標頭要求的「保留有號除以 128 的寫法」仍然成立。
   - 與其他單位的衝突：同一個 0x80（一個來源像素）在未審核的 rest_field_chtrans 與 rest_ui_menu_chintro 中寫成 `enum chapter_pose_fixed_point` 的 `CHAPTER_POSE_FP_ONE`（gfx.h，錨點 `/* ---- globals ---- */`），兩邊同值同義（0x2FC19-0x2FC23、0x2FC67-0x2FC73 與 0x1F626-0x1F632、0x1F6AB-0x1F6B9 都是有號除以 0x80）。三份紀錄都沒審核通過，本單位不改成對方的寫法，交編排者定案（「## 交出的事項」第 1 則）。本單位維持 `SCALED_BLIT_FP_*` 的理由：同一個單位也用在 `fd2_blit_scaled_tile_map_view`（戰場地圖縮放，與章節姿勢無關），而且 0xC00 只出現在那個函式；以「章節姿勢」命名會錯誤描述那些用途。
3. **縮放繪製的半寬、半高：`BATTLE_VIEW_WIDTH / 2`、`SCREEN_HEIGHT / 2`。** 0x1F569 `IMUL EBX,[ESP+0x38],0x9c` 後 0x1F575 由中心 x 減去，得左上角的來源 x；輸出區寬是 0x1F612 `CMP ECX,0x138` 的 `BATTLE_VIEW_WIDTH`（base_work_area_geometry 認領），0x9C 是它的一半。0x2FBC3 `IMUL EAX,[ESP+0x28],0x64` 後 0x2FBCC 由中心 y 減去；輸出區高是 0x2FC07 `CMP [..],0xc8` 的 `SCREEN_HEIGHT`（base_screen_dimensions 認領），0x64 是它的一半。同一處的另一軸（0x1F57F-0x1F584 的 ×0x60、0x2FBB5-0x2FBBA 的 ×0xA0）被編譯器拆成移位與加減，紀錄是 compiler_idiom、不在候選中；src/ 兩軸寫法一致，不認領那些紀錄：`fd2_blit_scaled_tile_map_view` 寫成 `src_cx_fp - scale * (BATTLE_VIEW_WIDTH / 2)`、`src_cy_fp - scale * (BATTLE_VIEW_HEIGHT / 2)`，`fd2_blit_scaled_chapter_pose` 寫成 `src_cx - scale_fp_step * (SCREEN_WIDTH / 2)`、`src_cy - scale_fp_step * (SCREEN_HEIGHT / 2)`（原版 0x2FBC1、0x2FBCC 是 `SUB`）。
4. **8 色色帶的遮罩：沿用 `TINT_RAMP_COLOR_COUNT - 1`；暗色圖塊的色帶起點：gfx.h 新增 `enum dimmed_tile_ramp`。**
   - `fd2_tile_blit_24x24_with_tint_offset` 0x4DC4E `MOV DH,0x7`，三種上色模式以 `ADD AL,AH`／`AND AL,DH`／`ADD AL,DL` 使用（0x4DC6B-0x4DC6F、0x4DC83-0x4DC87、0x4DC9F-0x4DCA3），DH 其後不再改寫：把（來源像素 + 旋轉量）限制在色帶的 8 色內。rest_anim_anicombt 定義、已在 HEAD 的 `enum tint_ramp` 的註解就是這個式子，寫 `TINT_RAMP_COLOR_COUNT - 1`（rest_anim_anicombt 交給本單位的建議）。
   - `fd2_tile_blit_24x24_dimmed_grayscale` 0x4DE6A `MOV AH,0x7`、0x4DE6C `MOV DL,0x18`，三種上色模式以 `AND AL,AH`／`ADD AL,DL` 使用（0x4DE85-0x4DE87、0x4DE9B-0x4DE9D、0x4DEB5-0x4DEB7），LODSB 只改 AL，AH 與 DL 全程不變：每個不透明像素畫成 0x18 + (像素 & 7)，是同一種 8 色色帶、旋轉量 0、起點固定 0x18。遮罩寫 `TINT_RAMP_COLOR_COUNT - 1`；起點新增 `DIMMED_TILE_RAMP_FIRST_COLOR = 0x18`（色盤索引 0x18～0x1F）。這些色盤項目的實際顏色是否為灰階要看執行時的調色盤，沒有核對，所以名稱只用函式的用途「dimmed」，不寫「gray」。0x18 與 `TILE_SIZE` 同值純屬巧合，base_work_area_geometry 已因此退回本單位。
5. **圖塊指標表的列寬：沿用 `SCALED_TILE_TABLE_COLS`。** param_malloc 交給本單位：0x1F651、0x1F6D6 `SHL EAX,0x6` 是 `fd2_blit_scaled_tile_map_view` 第 4 個參數（圖塊指標表）的列寬 0x40（每項 4 byte，0x1F65D、0x1F6DB `SHL EAX,0x2`），param_malloc 已在 gfx.h 定義 `SCALED_TILE_TABLE_COLS`。src/ 寫成 `tile_y * SCALED_TILE_TABLE_COLS`，兩筆 stride_part 紀錄（I:0001f651:1、I:0001f6d6:1）由本單位認領。

## 型別、長度、邊界與依據

- 不新增 struct、陣列或全域。新增三個 enum，都是運算式中的立即數，沒有儲存；本單位沒有全域。
- `enum tile_attribute_layer`（battle.h）：0x80，Ghidra 端 1 byte。只用在 `&` 的位元測試（0x12B6B `TEST BL,0x80`），號性不影響指令。`tile_attribute.flags` 宣告行的 `/* enum tile_attribute_flag */` 不改。
- `enum scaled_blit_fixed_point`（gfx.h）：最大值 0xA000，Ghidra 端 2 byte。成員都只用在運算式中：
  - 有號運算：0x1F599、0x1F5A9、0x1F5B4、0x1F5C1 的 `IDIV`、四處有號除以 0x80、0x1F64B、0x1F683 的 `JL` 與 0x2FC3F、0x2FC65 的 `JGE`。`fd2_blit_scaled_tile_map_view` 的被除數與比較的左邊（`src_x`、`src_y`、`sub_x`、`sub_y`）是 int32，除法與比較本來就是有號的，常數不轉型；`fd2_blit_scaled_chapter_pose` 的座標（`src_x`、`src_y`）同樣是 int32，常數也不轉型。
  - 0x1F5CB、0x1F5D7 的加回與 0x1F655、0x1F689 的減去在 src/ 是 int32 的加減，不必轉型。
- 四個半寬、半高：`fd2_blit_scaled_tile_map_view` 的 `src_cx_fp - scale * (BATTLE_VIEW_WIDTH / 2)`（`BATTLE_VIEW_HEIGHT` 同）是 uint32 的乘與減，低 32 bit 與 0x1F569-0x1F575 的 `IMUL`／`SUB` 及 0x1F579-0x1F58B 的移位加減相同；`fd2_blit_scaled_chapter_pose` 的 `src_cx - scale_fp_step * (SCREEN_WIDTH / 2)`（`SCREEN_HEIGHT` 同）也是同樣的乘與減，低 32 bit 與 0x2FBAF-0x2FBC1 的移位加減、0x2FBC3-0x2FBCC 的 `IMUL`／`SUB` 相同。
- `enum dimmed_tile_ramp`（gfx.h）：0x18，Ghidra 端 1 byte。`TINT_RAMP_COLOR_COUNT - 1` 與 `DIMMED_TILE_RAMP_FIRST_COLOR` 都用在 `&`、`+` 後整個轉 `uint8`，號性不影響結果。
- `BATTLE_TILE_NOT_IN_RANGE`：`range_mark` 是 uint8，轉成 uint32 後做相等比較（0x12BDA `CMP EDX,0xff`／0x12BE0 `JNZ`），號性不影響指令。
- `BATTLE_TILE_ID_MASK`、`TILE_ATTR_ANIM_STEP_2`、`TILE_ATTR_OVER_CHARS`、`SCALED_TILE_TABLE_COLS` 只用在 `&` 或乘法，號性不影響指令。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. `rebuild_info/records/data/rest_anim_anicombt.md`「交出的事項」給 rest_gfx_blittile 那一則（I:0004dc4e:1，0x4DC4E）：成立，寫 `TINT_RAMP_COLOR_COUNT - 1`；`enum tint_ramp` 已在 HEAD 的 gfx.h，不用插入（設計第 4 項；0x4DC4E、0x4DC6D、0x4DC85、0x4DCA1）。
2. `rebuild_info/records/data/base_work_area_geometry.md` 把 I:0004de6c:1（0x4DE6C 的 0x18）退回本單位：成立，是色盤索引不是圖塊尺寸，寫 `DIMMED_TILE_RAMP_FIRST_COLOR`（設計第 4 項；0x4DE6C、0x4DE87、0x4DE9D、0x4DEB7）。
3. `rebuild_info/records/data/rest_battle_btl_aitg.md`「交出的事項」給 rest_gfx_blittile 的共用定義那一則（I:00012bda:1，0x12BDA）：成立，寫 `BATTLE_TILE_NOT_IN_RANGE`；`enum battle_tile_range_mark` 已在 HEAD 的 battle.h，不用插入（設計第 1 項；0x12BD6、0x12BDA、0x12BE0）。
4. `rebuild_info/records/data/param_malloc.md`「交出的事項」給 rest_gfx_blittile 那一則（`fd2_blit_scaled_tile_map_view` 0x1F651、0x1F6D6 的列寬 0x40）：成立，src/ 第 206、221 行寫 `SCALED_TILE_TABLE_COLS`，認領 I:0001f651:1、I:0001f6d6:1（設計第 5 項；0x1F651、0x1F65D、0x1F6D6、0x1F6DB）。同一則提到的 `fd2_open_tactical_overview_zoom`（0x2011F）與 `fd2_cast_earthquake_spell_with_screen_shake`（0x21649）不在本單位的函式中，不處理。
5. `rebuild_info/records/data/object2_00053a5d.md`「交出的事項」第 118 行（建議 0x08、0x80 等位元加進 `enum tile_attribute_flag`）：0x08 成立，沿用 `TILE_ATTR_ANIM_STEP_2`（0x12B5C-0x12B69 把圖塊編號加上翻轉旗標 × 2，與 0x12250 同一處理）。0x80 不採納加進 `tile_attribute_flag`，改新增 `enum tile_attribute_layer` 的 `TILE_ATTR_OVER_CHARS`：`tile_attribute_flag` 的成員都是改圖塊編號的動畫位元，0x80 不改編號，0x12B6B `TEST BL,0x80`／0x12B6E `JZ 0x12C08` 只決定在角色畫完之後要不要重畫這一格（四個呼叫位址 0x127D9、0x1DC6B、0x1377B、0x32B86 都在角色迴圈之後），用途是圖層而不是動畫（設計第 1 項；0x12B5C-0x12B6E、0x129EC-0x12AC1）。
6. `rebuild_info/records/data/params_gfx_blittile.md` 記下的 0x4DE6C：該單位說明那不是它的候選、不處理，已由本單位第 2 則處理。
7. `rebuild_info/records/data/rest_field_chtrans.md`「交出的事項」第 116 行（未審核；`fd2_blit_scaled_chapter_pose` 的 0x6400、0xA000 寫成 `SCREEN_HEIGHT * CHAPTER_POSE_FP_ONE`、`SCREEN_WIDTH * CHAPTER_POSE_FP_ONE`，0x2FBB3-0x2FBC3 的 0xA0、0x64 寫成畫面寬高的一半）：語意成立。0x2FC37 `CMP [..],0x6400`／`JGE`、0x2FC5F `CMP EBX,0xa000`／`JGE` 是 320×200 來源位圖的高與寬乘上一個來源像素（0x80，0x2FC19-0x2FC23、0x2FC67-0x2FC73 有號除以 0x80），本單位的 `SCALED_BLIT_FP_SCREEN_HEIGHT = SCREEN_HEIGHT * SCALED_BLIT_FP_PIXEL`、`SCALED_BLIT_FP_SCREEN_WIDTH = SCREEN_WIDTH * SCALED_BLIT_FP_PIXEL` 是同一個式子；0xA0、0x64 本單位已寫成 `SCREEN_WIDTH / 2`、`SCREEN_HEIGHT / 2`（0x2FBB3-0x2FBCC），與該單位一致。名稱不同（`CHAPTER_POSE_FP_ONE` 對 `SCALED_BLIT_FP_PIXEL`），兩份都沒審核通過，不改成對方的寫法，交編排者定案（「## 交出的事項」第 1 則）。rest_ui_menu_chintro.md 第 82、105、116 行照抄了 `CHAPTER_POSE_FP_ONE` 並已把同一個衝突交編排者，一併由那一則處理。
8. `rebuild_info/records/data/param_memset.md`「交出的事項」第 55 行（src/gfx/blittile.c 第 917 行附近 RLE 填色命令的 0x49 是否與 `MENU_LIST_SCROLL_BG_COLOR` 同義）：同義，但不是本單位的候選。這個命令在 `fd2_tile_blit_24x24_with_dialog_bg_fill`（0x4DF4C）：0x4DF93 `SHL CL,1`／0x4DF95 `JC 0x4DFA6` 分出命令 0xC0～0xFF，0x4DFAD `MOV AL,0x49`、0x4DFAF `REP STOSB` 把整段寫成 0x49。五個呼叫者都把頭像格畫到城鎮清單捲動區內（0x2DC3C `ADD EAX,0xa000e` 為畫面第 14 欄、0x2DC2C-0x2DC2F 的列是 0x75（117）+ 0x1A × 序號，第一格的起點落在捲動區第 10～293 欄、第 115～194 列之內（anim.h `enum menu_list_scroll_geometry`；後面各格的列範圍沒有逐一核對）；0x2EBAF、0x2ECBE、0x30BFA、0x311AC 同樣以 `+ 0xE` 欄、列距 0x140 定位），透明處填的正是捲動函式清除同一區域所用的底色，所以同義。紀錄 I:0004dfad:1 屬於 params_gfx_blittile，該單位已決定寫 `MENU_LIST_SCROLL_BG_COLOR`（params_gfx_blittile.md 第 87 行），src/ 第 921 行的現名不用改。函式名與函式標頭的「dialog-bg」說法不屬資料設計，本單位不動。
9. `rebuild_info/records/data/rest_gfx_rndscene.md`「交出的事項」第 82 行（0x80 等位元沿用 `enum tile_attribute_flag`，避開它插入 `TILE_ATTR_ANIM_AMBIENT` 的那一行）：不採納沿用，理由同第 5 則（0x80 不是動畫位元，0x12B6B、0x12B6E；四個呼叫位址 0x127D9、0x1DC6B、0x1377B、0x32B86）。本單位不改 `enum tile_attribute_flag` 的任何一行，新 enum 插在 battle.h 的 `/* Battle tile map: FDFIELD.DAT resource chapter * 3, pointed to by` 之前，與該單位的插入互不重疊；`tile_attribute.flags` 欄位註解只換 0x80 那一句（「## 套用」第 2 項），0x10 那一句留給該單位。

## 重大翻案

- 圖塊屬性的位元 0x80 不是「可繪製」旗標，而是「要蓋在角色上面」的前景圖塊：只有在畫完全部角色之後重畫角色所在格與上方一格的那一趟才看這個位元，沒設的圖塊在底圖照樣畫出來。重畫的函式 `fd2_redraw_terrain_tiles_under_chars` 有四個呼叫位址，每一處都在角色迴圈畫完之後（0x127D9 在 0x127CF 之後、0x1DC6B 在 0x1DD1B 的迴圈之後、0x1377B 在 0x1374B 的迴圈之後、0x32B86 在 0x32B6D 的迴圈之後），依據另見 0x12A68-0x12A99、0x12B6B、0x12250。被推翻的說法在 `src/gfx/blittile.c` `fd2_blit_animated_tile_at_pos` 的函式標頭（「0x80 renderable: transparent tiles have this clear -> skip blit」）與 Ghidra 的 plate（`ghidra_snapshot/comments.txt` 的「0x80 renderable」）。
- 同一個函式標頭說每格的 +4～+5 是圖塊編號、+6 是動畫相位計數、+7 是游標疊圖旗標，其實位移是從 tile map 起點算的：+4 是 `battle_tile_map.tiles[]` 的起點，所以讀的是 `battle_tile.tile_word`（+0）與 `battle_tile.range_mark`（+3）；+3 是移動或目標範圍的剩餘步數，0xFF 表示不在範圍內，不是游標疊圖（0x12B44、0x12B47、0x12BD6-0x12BE0）。程式沒有讀 +2（`battle_tile.flags`）。

## 交出的事項

- 給編排者（共用定義的衝突，gfx.h）：「一個來源像素 = 0x80」有兩份未審核的定義：本單位的 `enum scaled_blit_fixed_point`（`SCALED_BLIT_FP_PIXEL = 0x80`、`SCALED_BLIT_FP_TILE = 0xC00`、`SCALED_BLIT_FP_SCREEN_WIDTH = 0xA000`、`SCALED_BLIT_FP_SCREEN_HEIGHT = 0x6400`，錨點 `/* Tile pointer table passed to fd2_blit_scaled_tile_map_view as`），與 rest_field_chtrans 的 `enum chapter_pose_fixed_point`（`CHAPTER_POSE_FP_ONE = 0x80`，錨點 `/* ---- globals ---- */`，rest_ui_menu_chintro 照抄）。兩者同值同義：0x2FC19-0x2FC23、0x2FC67-0x2FC73（`fd2_blit_scaled_chapter_pose`）與 0x1F626-0x1F632、0x1F6AB-0x1F6B9（`fd2_blit_scaled_tile_map_view`）都是有號除以 0x80；0x2FC37 的 0x6400、0x2FC5F 的 0xA000 是畫面高寬乘這個單位；0xC00（0x1F58D、0x1F59D、0x1F5D7、0x1F645、0x1F655、0x1F67B、0x1F689）是一格圖塊乘這個單位。請在兩者之間定案，包括 0xC00、0xA000、0x6400 的寫法。本單位建議甲案，因為 0x80 與 0xC00 也用在與章節姿勢無關的戰場地圖縮放。定案後本單位要跟著做的修改：
  - 甲案（定為 `SCALED_BLIT_FP_*`）：本單位的「## 套用」第 4、6、7 項與「## 決定」都不用改。rest_field_chtrans、rest_ui_menu_chintro 把 `CHAPTER_POSE_FP_ONE` 改成 `SCALED_BLIT_FP_PIXEL`，並改照抄本單位第 4 項的整段（錨點也改成本單位的），由那兩個單位重看。
  - 乙案（定為 `CHAPTER_POSE_FP_ONE`）：本單位要重看，套用改成：第 4 項不插入 `enum scaled_blit_fixed_point`，改為照抄 rest_field_chtrans 的 `enum chapter_pose_fixed_point` 整段、插在它的錨點 `/* ---- globals ---- */` 之前（已有就核對逐字相同）；第 6 項的 `(int)SCALED_BLIT_FP_PIXEL` 改成 `(int)CHAPTER_POSE_FP_ONE`，`(int)SCALED_BLIT_FP_TILE` 改成 `(int)(TILE_SIZE * CHAPTER_POSE_FP_ONE)`，不轉型的 `SCALED_BLIT_FP_TILE` 改成 `TILE_SIZE * CHAPTER_POSE_FP_ONE`，`(int)SCALED_BLIT_FP_TILE - 1` 改成 `(int)(TILE_SIZE * CHAPTER_POSE_FP_ONE) - 1`；第 7 項的 `(int)SCALED_BLIT_FP_PIXEL` 改成 `(int)CHAPTER_POSE_FP_ONE`，`(int)SCALED_BLIT_FP_SCREEN_HEIGHT` 改成 `(int)(SCREEN_HEIGHT * CHAPTER_POSE_FP_ONE)`，`(int)SCALED_BLIT_FP_SCREEN_WIDTH` 改成 `(int)(SCREEN_WIDTH * CHAPTER_POSE_FP_ONE)`；「## 決定」中 0xc00 兩列、0x6400、0xa000 三列與「## 個別決定」I:0001f645:1、I:0001f67b:1 的 src/ 寫法照同樣的對應改寫，重新 expand；「## 型別、長度、邊界與依據」中 `enum scaled_blit_fixed_point` 那一項刪掉，改寫乘積運算式的 `(int)` 轉型理由（同一組有號 `IDIV`、`JL`、`JGE` 位址）。
  依據：0001f58d, 0001f626-0001f632, 0001f6ab-0001f6b9, 0002fc19-0002fc23, 0002fc37, 0002fc5f, 0002fc67-0002fc73
- 給第 36 張（逐函式改寫），`src/gfx/blittile.c` `fd2_blit_animated_tile_at_pos` 的函式標頭與 Ghidra plate：「Per-cell tile metadata」一段改成 `battle_tile.tile_word & BATTLE_TILE_ID_MASK` 與 `battle_tile.range_mark`（`BATTLE_TILE_NOT_IN_RANGE` 時原色畫，否則以調色盤對照表畫），刪掉 +6「animation phase counter」；「0x80 renderable」改成 `TILE_ATTR_OVER_CHARS`（蓋在角色上面的圖塊，只在角色畫完後由 `fd2_redraw_terrain_tiles_under_chars` 重畫）。依據 0x12B44、0x12B47、0x12B6B、0x12BD6-0x12BE0、0x127CF-0x127D9。Ghidra 中同樣說法的 plate 還有 `ghidra_snapshot/comments.txt` 第 1289 行一帶、第 1411 行（「0x80 renderable」）與第 36498 行，一併改。本單位不動函式標頭，因為標頭要與 Ghidra plate 一起改。
- 給第 36 張（逐函式改寫），`fd2_blit_animated_tile_at_pos` 第 118 行與 `src/gfx/rndscene.c` `fd2_composite_battle_tile_map` 第 1567 行：src/ 以 `*(int8 *)… == -1` 讀 `range_mark`，原版是 `MOVZX` 後 `CMP 0xff`（0x12BD6-0x12BDA）。改成 `*(uint8 *)… == BATTLE_TILE_NOT_IN_RANGE` 比較貼近原版，但可能改變重建版的指令，要建置比對後決定；本單位只換常數，維持 int8 讀法。rndscene.c 那一行不是本單位的候選，常數由持有它的單位決定。
- 給第 36 張（逐函式改寫），`fd2_blit_scaled_tile_map_view`、`fd2_blit_scaled_chapter_pose` 的函式標頭：0xC00、0x80、0xA000、0x6400、0x9C、0x60、0xA0、0x64 可改用 `SCALED_BLIT_FP_*`、`BATTLE_VIEW_WIDTH / 2` 等名稱描述；`fd2_tile_blit_24x24_dimmed_grayscale` 的函式標頭「fixed 8-step grayscale band at 0x18..0x1F」的「grayscale」沒有核對調色盤，可改成 `DIMMED_TILE_RAMP_FIRST_COLOR` 起的 `TINT_RAMP_COLOR_COUNT` 色色帶。依據 0x1F58D、0x2FC37、0x2FC5F、0x4DE6A、0x4DE6C。

## 套用

**前置單位**：無。用到的既有名稱 `BATTLE_TILE_ID_MASK`、`TILE_ATTR_ANIM_STEP_2`、`BATTLE_TILE_NOT_IN_RANGE`（battle.h）、`TILE_SIZE`、`SCREEN_WIDTH`、`SCREEN_HEIGHT`、`BATTLE_VIEW_WIDTH`、`BATTLE_VIEW_HEIGHT`、`TINT_RAMP_COLOR_COUNT`、`SCALED_TILE_TABLE_COLS`（gfx.h）都已在 HEAD 的 header 中。新增的三個 enum 名稱沒有其他單位使用（以 `grep -rn "tile_attribute_layer\|TILE_ATTR_OVER_CHARS\|scaled_blit_fixed_point\|SCALED_BLIT_FP_\|dimmed_tile_ramp\|DIMMED_TILE_RAMP" src tests rebuild_info/records` 確認），但仍以「還沒有就插入、已有就核對逐字相同」套用。

src/ 修改只換常數寫法與新增 enum，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號是 HEAD 的行號，以引號中的原文定位。

1. `src/include/battle.h`：檔中還沒有 `enum tile_attribute_layer` 時，在 `/* Battle tile map: FDFIELD.DAT resource chapter * 3, pointed to by` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Bit of tile_attribute.flags for tiles that cover the characters (tree
 * tops, roofs): after all characters are drawn,
 * fd2_redraw_terrain_tiles_under_chars repaints the tile of every character
 * and the tile above it, and fd2_blit_animated_tile_at_pos draws only the
 * tiles with this bit set. The base tile map draws every tile. */
enum tile_attribute_layer {
    TILE_ATTR_OVER_CHARS = 0x80
};

```

2. `src/include/battle.h` `tile_attribute` 的 `flags` 欄位註解：只換 0x80 那一句（同一段註解的 0x10、0x60 兩句由其他單位改寫，不動它們）。以 HEAD 的文字為準，把第 53 行中的 `bit 0x80 marks tiles redrawn by fd2_blit_animated_tile_at_pos;` 換成 `bit 0x80 is enum tile_attribute_layer;`（同一行其餘文字不動）。檔中找不到這段原文時：已是換後的文字就跳過，其他文字就停下回報 blocked。Ghidra 的 `tile_attribute` 沒有這句欄位註解，只改 header。
3. `src/include/gfx.h`：檔中還沒有 `enum dimmed_tile_ramp` 時，在 `/* Combat panel HP bar. fd2_render_combat_hp_bar_segments draws the bar as` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Dimmed 24x24 tiles (fd2_tile_blit_24x24_dimmed_grayscale) colour every
 * opaque pixel from the ramp of TINT_RAMP_COLOR_COUNT palette entries that
 * starts at DIMMED_TILE_RAMP_FIRST_COLOR:
 * DIMMED_TILE_RAMP_FIRST_COLOR + (pixel & (TINT_RAMP_COLOR_COUNT - 1)). */
enum dimmed_tile_ramp {
    DIMMED_TILE_RAMP_FIRST_COLOR = 0x18  /* palette entries 0x18..0x1F */
};

```

4. `src/include/gfx.h`：檔中還沒有 `enum scaled_blit_fixed_point` 時，在 `/* Tile pointer table passed to fd2_blit_scaled_tile_map_view as` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Fixed-point source coordinates of the scaled blitters
 * (fd2_blit_scaled_tile_map_view, fd2_blit_scaled_chapter_pose):
 * SCALED_BLIT_FP_PIXEL units are one source pixel, so a scale step of
 * SCALED_BLIT_FP_PIXEL draws at 1:1. */
enum scaled_blit_fixed_point {
    SCALED_BLIT_FP_PIXEL         = 0x80,                                 /* one source pixel */
    SCALED_BLIT_FP_TILE          = TILE_SIZE * SCALED_BLIT_FP_PIXEL,     /* 0xC00: one battle tile */
    SCALED_BLIT_FP_SCREEN_WIDTH  = SCREEN_WIDTH * SCALED_BLIT_FP_PIXEL,  /* 0xA000: width of a 320x200 source bitmap */
    SCALED_BLIT_FP_SCREEN_HEIGHT = SCREEN_HEIGHT * SCALED_BLIT_FP_PIXEL  /* 0x6400: height of a 320x200 source bitmap */
};

```

5. `src/gfx/blittile.c` `fd2_blit_animated_tile_at_pos`：
   - 第 101 行 `        tile_id = *(uint16 *)(tile_meta_addr + 4) & 0x3FF;` → `        tile_id = *(uint16 *)(tile_meta_addr + 4) & BATTLE_TILE_ID_MASK;`
   - 第 106 行 `        if ((tile_attr_flags & 0x08) != 0) {` → `        if ((tile_attr_flags & TILE_ATTR_ANIM_STEP_2) != 0) {`
   - 第 110 行 `        if ((tile_attr_flags & 0x80) != 0) {` → `        if ((tile_attr_flags & TILE_ATTR_OVER_CHARS) != 0) {`
   - 第 118 行 `            if (*(int8 *)(tile_meta_addr + 7) == -1) {` → `            if (*(int8 *)(tile_meta_addr + 7) == (int8)BATTLE_TILE_NOT_IN_RANGE) {`
6. `src/gfx/blittile.c` `fd2_blit_scaled_tile_map_view`：
   - 第 184 行 `    src_x_fp = src_cx_fp + scale * -0x9C;` → `    src_x_fp = src_cx_fp + scale * -(int)(BATTLE_VIEW_WIDTH / 2);`
   - 第 185 行 `    src_y_start = (int)src_cy_fp + (int)scale * -0x60;` → `    src_y_start = (int)src_cy_fp + (int)scale * -(int)(BATTLE_VIEW_HEIGHT / 2);`
   - 第 186 行 `    tile_x = (int)src_x_fp / 0xC00;` → `    tile_x = (int)src_x_fp / (int)SCALED_BLIT_FP_TILE;`
   - 第 187 行 `    sub_tile_x = (int)src_x_fp % 0xC00;` → `    sub_tile_x = (int)src_x_fp % (int)SCALED_BLIT_FP_TILE;`
   - 第 188 行 `    tile_y = src_y_start / 0xC00;` → `    tile_y = src_y_start / (int)SCALED_BLIT_FP_TILE;`
   - 第 189 行 `    src_y_fp = src_y_start % 0xC00;` → `    src_y_fp = src_y_start % (int)SCALED_BLIT_FP_TILE;`
   - 第 191 行 `        src_y_fp = src_y_fp + 0xC00;` → `        src_y_fp = src_y_fp + SCALED_BLIT_FP_TILE;`
   - 第 195 行 `        sub_tile_x = sub_tile_x + 0xC00;` → `        sub_tile_x = sub_tile_x + SCALED_BLIT_FP_TILE;`
   - 第 203 行 `        subtile_y_byte = ((int)src_y_fp / 0x80) * TILE_SIZE;` → `        subtile_y_byte = ((int)src_y_fp / (int)SCALED_BLIT_FP_PIXEL) * TILE_SIZE;`
   - 第 206 行 `                *(int *)((tile_y * 0x40 + tile_x) * 4 + tile_data_table) +` → `                *(int *)((tile_y * SCALED_TILE_TABLE_COLS + tile_x) * 4 + tile_data_table) +`
   - 第 214 行 `                        *(uint8 *)(((int)src_x_step / 0x80) + tile_data_base);` → `                        *(uint8 *)(((int)src_x_step / (int)SCALED_BLIT_FP_PIXEL) + tile_data_base);`
   - 第 217 行 `                if ((int)src_x_step > 0xBFF) {` → `                if ((int)src_x_step > (int)SCALED_BLIT_FP_TILE - 1) {`
   - 第 219 行 `                    src_x_step = src_x_step - 0xC00;` → `                    src_x_step = src_x_step - SCALED_BLIT_FP_TILE;`
   - 第 221 行 `                        *(int *)((tile_y * 0x40 + tile_x_step) * 4 +` → `                        *(int *)((tile_y * SCALED_TILE_TABLE_COLS + tile_x_step) * 4 +`
   - 第 228 行 `        if ((int)src_y_fp > 0xBFF) {` → `        if ((int)src_y_fp > (int)SCALED_BLIT_FP_TILE - 1) {`
   - 第 230 行 `            src_y_fp = src_y_fp - 0xC00;` → `            src_y_fp = src_y_fp - SCALED_BLIT_FP_TILE;`
7. `src/gfx/blittile.c` `fd2_blit_scaled_chapter_pose`：
   - 第 291 行 `    src_x_fp_start = src_cx + scale_fp_step * -0xA0;` → `    src_x_fp_start = src_cx + scale_fp_step * -(int)(SCREEN_WIDTH / 2);`
   - 第 292 行 `    src_y_fp = src_cy + scale_fp_step * -0x64;` → `    src_y_fp = src_cy + scale_fp_step * -(int)(SCREEN_HEIGHT / 2);`
   - 第 297 行 `        if ((int)src_y_fp >= 0 && (int)src_y_fp < 0x6400) {` → `        if ((int)src_y_fp >= 0 && (int)src_y_fp < (int)SCALED_BLIT_FP_SCREEN_HEIGHT) {`
   - 第 299 行 `            src_row_base = src_bitmap + ((int)src_y_fp / 128) * 0x140;` → `            src_row_base = src_bitmap + ((int)src_y_fp / (int)SCALED_BLIT_FP_PIXEL) * 0x140;`
   - 第 301 行 `                if ((int)src_x_fp >= 0 && (int)src_x_fp < 0xA000) {` → `                if ((int)src_x_fp >= 0 && (int)src_x_fp < (int)SCALED_BLIT_FP_SCREEN_WIDTH) {`
   - 第 303 行 `                        *(uint8 *)(src_row_base + ((int)src_x_fp / 128));` → `                        *(uint8 *)(src_row_base + ((int)src_x_fp / (int)SCALED_BLIT_FP_PIXEL));`
8. `src/gfx/blittile.c` `fd2_tile_blit_24x24_with_tint_offset`：第 531、541 行（兩行原文都是 `                    pixel = (uint8)((((uint8)(*(uint8 *)src + off)) & 7) + base);`）與第 556 行 `                            (uint8)((((uint8)(*(uint8 *)src + off)) & 7) + base);`：三處的 `& 7) + base)` 都換成 `& (TINT_RAMP_COLOR_COUNT - 1)) + base)`，同一行其餘文字不動。
9. `src/gfx/blittile.c` `fd2_tile_blit_24x24_dimmed_grayscale`：第 1112、1122 行（兩行原文都是 `                    pixel = (uint8)((*(uint8 *)rle_stream & 7) + 0x18);`）與第 1137 行 `                            (uint8)((*(uint8 *)rle_stream & 7) + 0x18);`：三處的 `& 7) + 0x18)` 都換成 `& (TINT_RAMP_COLOR_COUNT - 1)) + DIMMED_TILE_RAMP_FIRST_COLOR)`，同一行其餘文字不動。
10. 不改的地方：函式標頭與其他註解中的字面值（見「交出的事項」給第 36 張）；第 299 行的來源列距 `0x140`（stride_part，不在候選中）；同檔其他函式的 RLE 命令遮罩 `0x80`、`0x40`、`0x3F`。tests/ 沒有用到這些字面值或名稱（`tests/OUT/` 是建置產物），不需要改。blittile.c 只 include `fd2.h`，由它帶入 battle.h 與 gfx.h，不需改 include。

### 手動

- 無。新增的三個 enum 由 `ghidra_apply.py` 依 header 建立（`tile_attribute_layer` 在 `/fd2/battle`，`dimmed_tile_ramp`、`scaled_blit_fixed_point` 在 `/fd2/gfx`，以放得下的最小大小建立）；成員值只用整數與 enum 常數，沒有函式型巨集。本單位沒有以 `/* enum X */` 註明任何欄位、參數、回傳或全域。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_ADD | 0xc00 | 6 | SCALED_BLIT_FP_TILE | 0001f58d-0001f5c1, 0001f5cb, 0001f645, 0001f655, 0001f67b, 0001f689 | 一格圖塊的定點長度；除數與比較的另一邊是 int32，src/ 不轉型 |
| expr:INT_ADD | 0x7 | 1 | TINT_RAMP_COLOR_COUNT - 1 | 0004dc4e, 0004dc6d, 0004dc85, 0004dca1 | 8 色色帶內的色號遮罩 |
| expr:INT_ADD | 0x6400 | 1 | SCALED_BLIT_FP_SCREEN_HEIGHT | 0002fc37, 0002fc3f | 320×200 來源位圖高度的定點長度，與 int32 的 src_y 比較，src/ 不轉型 |
| expr:INT_ADD | 0xa000 | 1 | SCALED_BLIT_FP_SCREEN_WIDTH | 0002fc5f, 0002fc65 | 320×200 來源位圖寬度的定點長度，與 int32 的 src_x 比較，src/ 不轉型 |
| expr:INT_SREM | 0xc00 | 1 | SCALED_BLIT_FP_TILE | 0001f5d3-0001f5dd | 格內 x 位移為負時補回一格 |
| m:b:param:fd2_tile_blit_24x24_dimmed_grayscale#0\|ptr:b:param:fd2_tile_blit_24x24_dimmed_grayscale#0\|ptr:b:?+0x0[]+0x1 | 0x7 | 1 | TINT_RAMP_COLOR_COUNT - 1 | 0004de6a, 0004de85, 0004de9b, 0004deb5 | 8 色色帶內的色號遮罩（旋轉量 0） |
| m:b:param:fd2_tile_blit_24x24_dimmed_grayscale#0\|ptr:b:param:fd2_tile_blit_24x24_dimmed_grayscale#0\|ptr:b:?+0x0[]+0x1 | 0x18 | 1 | DIMMED_TILE_RAMP_FIRST_COLOR | 0004de6c, 0004de87, 0004de9d, 0004deb7 | 暗色圖塊色帶的第一個色盤索引 |
| m:f:battle_tile.range_mark | 0xff | 1 | BATTLE_TILE_NOT_IN_RANGE | 00012bd6-00012be0 | range_mark 不在範圍內；src/ 寫成 (uint32)tile->range_mark == BATTLE_TILE_NOT_IN_RANGE |
| m:f:battle_tile.tile_word | 0x3 | 1 | BATTLE_TILE_ID_MASK | 00012b47-00012b4d | 圖塊編號遮罩 0x3FF（編譯器只對高 byte AND 0x3） |
| m:f:tile_attribute.flags | 0x8 | 1 | TILE_ATTR_ANIM_STEP_2 | 00012b5c-00012b69 | 圖塊編號加上翻轉旗標 × 2 |
| m:f:tile_attribute.flags | 0x80 | 1 | TILE_ATTR_OVER_CHARS | 00012b6b, 00012b6e, 000129ec-00012ac1, 000127cf-000127d9, 0001dd1b, 0001dc6b, 0001374b, 0001377b, 00032b6d, 00032b86 | 蓋在角色上面、角色畫完後重畫的圖塊 |
| stack:fd2_blit_scaled_chapter_pose | 0x64 | 1 | SCREEN_HEIGHT / 2 | 0002fbc3, 0002fbcc, 0002fc07 | 輸出區高的一半；src/ 寫成 scale_fp_step * (SCREEN_HEIGHT / 2) |
| stack:fd2_blit_scaled_tile_map_view | 0x9c | 1 | BATTLE_VIEW_WIDTH / 2 | 0001f569, 0001f575, 0001f612 | 輸出區寬的一半；src/ 寫成 src_cx_fp - scale * (BATTLE_VIEW_WIDTH / 2) |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001f645:1 | SCALED_BLIT_FP_TILE | src/ 寫成 sub_x >= SCALED_BLIT_FP_TILE（int32 有號比較）；asm 0x1F645 `CMP EBX,0xc00`／`JL` |
| I:0001f67b:1 | SCALED_BLIT_FP_TILE | src/ 寫成 sub_y >= SCALED_BLIT_FP_TILE（int32 有號比較）；asm 0x1F67B `CMP [..],0xc00`／`JL` |
| I:0001f651:1 | SCALED_TILE_TABLE_COLS | 圖塊指標表的列寬 0x40（SHL 6），param_malloc 交給本單位 |
| I:0001f6d6:1 | SCALED_TILE_TABLE_COLS | 圖塊指標表的列寬 0x40（SHL 6），param_malloc 交給本單位 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00012b4a:1 | BATTLE_TILE_ID_MASK | 圖塊編號遮罩 0x3FF（編譯器只對高 byte AND 0x3） |
| I:00012b5c:1 | TILE_ATTR_ANIM_STEP_2 | 圖塊編號加上翻轉旗標 × 2 |
| I:00012b6b:1 | TILE_ATTR_OVER_CHARS | 蓋在角色上面、角色畫完後重畫的圖塊 |
| I:00012bda:1 | BATTLE_TILE_NOT_IN_RANGE | range_mark 不在範圍內；src/ 寫成 (uint32)tile->range_mark == BATTLE_TILE_NOT_IN_RANGE |
| I:0001f569:2 | BATTLE_VIEW_WIDTH / 2 | 輸出區寬的一半；src/ 寫成 src_cx_fp - scale * (BATTLE_VIEW_WIDTH / 2) |
| I:0001f58d:1 | SCALED_BLIT_FP_TILE | 一格圖塊的定點長度；除數與比較的另一邊是 int32，src/ 不轉型 |
| I:0001f59d:1 | SCALED_BLIT_FP_TILE | 一格圖塊的定點長度；除數與比較的另一邊是 int32，src/ 不轉型 |
| I:0001f5d7:1 | SCALED_BLIT_FP_TILE | 格內 x 位移為負時補回一格 |
| I:0001f645:1 | SCALED_BLIT_FP_TILE | src/ 寫成 sub_x >= SCALED_BLIT_FP_TILE（int32 有號比較）；asm 0x1F645 `CMP EBX,0xc00`／`JL` |
| I:0001f651:1 | SCALED_TILE_TABLE_COLS | 圖塊指標表的列寬 0x40（SHL 6），param_malloc 交給本單位 |
| I:0001f655:1 | SCALED_BLIT_FP_TILE | 一格圖塊的定點長度；除數與比較的另一邊是 int32，src/ 不轉型 |
| I:0001f67b:1 | SCALED_BLIT_FP_TILE | src/ 寫成 sub_y >= SCALED_BLIT_FP_TILE（int32 有號比較）；asm 0x1F67B `CMP [..],0xc00`／`JL` |
| I:0001f689:1 | SCALED_BLIT_FP_TILE | 一格圖塊的定點長度；除數與比較的另一邊是 int32，src/ 不轉型 |
| I:0001f6d6:1 | SCALED_TILE_TABLE_COLS | 圖塊指標表的列寬 0x40（SHL 6），param_malloc 交給本單位 |
| I:0002fbc3:2 | SCREEN_HEIGHT / 2 | 輸出區高的一半；src/ 寫成 scale_fp_step * (SCREEN_HEIGHT / 2) |
| I:0002fc37:1 | SCALED_BLIT_FP_SCREEN_HEIGHT | 320×200 來源位圖高度的定點長度，與 int32 的 src_y 比較，src/ 不轉型 |
| I:0002fc5f:1 | SCALED_BLIT_FP_SCREEN_WIDTH | 320×200 來源位圖寬度的定點長度，與 int32 的 src_x 比較，src/ 不轉型 |
| I:0004dc4e:1 | TINT_RAMP_COLOR_COUNT - 1 | 8 色色帶內的色號遮罩 |
| I:0004de6a:1 | TINT_RAMP_COLOR_COUNT - 1 | 8 色色帶內的色號遮罩（旋轉量 0） |
| I:0004de6c:1 | DIMMED_TILE_RAMP_FIRST_COLOR | 暗色圖塊色帶的第一個色盤索引 |
