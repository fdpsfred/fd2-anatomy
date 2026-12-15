# params_anim_anicine
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 src/anim/anicine.c 中五個函式的參數常數，共 39 筆必要候選。逐組讀過 asm 後分成五類：

1. **`fd2_step_figani_pose_animation`（0x2B9A1）第 2 個參數 `palette_op`：0 是「倒回」命令，0xFFFFFFFF 是原色複製（12 筆）。** 0x2B9B0 `CMP dword ptr [ESP+0xc],0x0`／`JNZ 0x2B9C0`：等於 0 時不繪製，0x2B9B7 把 0x540FC（`data_fd2_graphics_figani_pose_anim_subframe_idx`）寫 0、跳到 0x2BA19 把 0x540FD（`data_fd2_graphics_figani_pose_anim_pose_idx`）寫 0，也就是把姿勢迴圈倒回開頭；不等於 0 時 0x2B9C0-0x2B9D5 把同一個值原樣當成 `fd2_blit_indexed_sprite` 的第 5 個參數（`palette_op`）推入。`fd2_blit_indexed_sprite` 的 0 本來是「以顏色 0 畫剪影」（param_fd2_blit_indexed_sprite 紀錄：低 16 位元 ≤ 0xFF 走剪影），這個函式把 0 攔下改作倒回命令，所以 0 是本函式自己的命令值，不是 `enum rle_palette_op` 的成員。本設計在 `src/include/anim.h` 新增只有一個成員的 `enum figani_pose_anim_op`：`FIGANI_POSE_ANIM_REWIND = 0`。四個呼叫端推入 0（0x27BD5、0x2AC3C、0x2B0CF、0x2C683，都是 `PUSH 0x0` 後直接 `CALL 0x2B9A1`），本函式的比較（0x2B9B0）也寫成這個常數。七個呼叫端推入 `PUSH -0x1`（0x2AC68、0x2AF67、0x2B189、0x2B3C4、0x2B49D、0x2C6B9、0x2C829），這個值原樣傳到 `fd2_rle_blit_sprite`，在 0x4E679 `CMP EAX,-0x1` 相等時走原色複製路徑，沿用 HEAD 已有的 `RLE_PALETTE_OP_PASSTHROUGH`。
2. **`fd2_execute_combat_hit_cinematic` 第 5 個參數位置上的 0x3EA8（4 筆）：命中震動版面中畫面的原點。** 0x29803、0x2986A、0x29A84、0x29AD7 都是「合成區基底 + 0x3EA8」：0x29A62-0x29A91 把 320×200 的畫面以列距 0x190 複製到這個位址，0x297F3-0x29831、0x2983F-0x2984C、0x29AC7-0x29B05、0x29B17-0x29B22 在同一個位址以列距 0x190 畫攻擊方與防守方，0x29854-0x2987A 再以列距 0x190 把同一個位址的 320×200 複製回 0xA0000。這正是 HEAD 中 `enum hit_shake_area_geometry` 的 `HIT_SHAKE_AREA_SCREEN_OFFSET`（0x28 × 0x190 + 0x28），沿用。同一段的兩個 `IMUL EDX,[ESP+0x80],0x190`（0x29813、0x29AE7：防守方縱向位移乘列距，結果在 0x2981E 加上、在 0x29AF2 減去）依 param_fd2_blit_indexed_sprite 的交出事項寫 `HIT_SHAKE_AREA_PITCH`（見「個別決定」）。
3. **`fd2_animate_spell_hit_cinematic`（0x2BA22）的 0x49C0（1 筆）：較高合成區中的繪製原點。** 0x2BA4F `ADD EBX,0x49c0` 把第 5 個參數（呼叫端 0x2B03F `PUSH ESI`，`fd2_play_spell_cast_sequence` 以 `malloc(0x2a300)` 取得、列距 0x280 共 270 列的合成區）加上 0x49C0，之後所有繪製都以 EBX 為目的、列距 0x280（0x2BA8B、0x2BAA5、0x2BABD、0x2BADD、0x2BAFF）。0x49C0 = 29 × 0x280 + 0x140，是第 29 列第 0x140 欄，也就是合成區右半邊（`composite_area_geometry` 註解中「從每列第 SCREEN_WIDTH byte 開始的右邊畫面」）的第 29 列。依 src_conventions「畫面位址」寫成 `PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, 29)`，與 base_composite_area 交出事項的拆法一致。為何放在第 29 列是推論：神雷術與天火術的抖動（0x2BB57 起）把背景複製到 EBX 減一列的位置，需要上方的餘裕；asm 只證明有減一列，沒有說明 29 這個數的來源。
4. **`fd2_title_attract_and_main_menu` 傳給 `fd2_display_cinematic_image_with_fade`（0x1F73F）的 FDOTHER.DAT 資源編號（4 筆）。** 0x1F763-0x1F77A 以第 2 個參數載入 FDOTHER.DAT（0x51A4D）的資源寫回 `data_fd2_vga_palette_data_ptr`（0x53A65），所以第 2 個參數是色盤編號；0x1F77F-0x1F7A3 以第 1 個參數載入資源並交給 `fd2_rle_blit_sprite` 全螢幕畫到 0xA0000，所以第 1 個參數是 RLE 圖像編號。呼叫端兩處：捲動列號 0x1C2 時（0x1FB94-0x1FBA2）推入色盤 0x63、圖像 0x64；列號 0xA 時（0x1FBA4-0x1FBAD）推入色盤 0x4C、圖像 0x4B；兩者在 0x1FBAF 共用同一個 `CALL`。色盤編號沿用 param_fd2_load_dat_resource（已審核）的 `FDOTHER_ATTRACT_ANI_PALETTE`（0x63）與 `FDOTHER_TITLE_SPLASH_PALETTE`（0x4C），它的交出事項也要求這樣寫。圖像編號在 `enum fdother_resource` 中還沒有成員，本設計新增兩個：捲動列號由 0x217 往下數（0x1FA85 `MOV ESI,0x217`、0x1FA8C `DEC ESI`、`TEST ESI,ESI`／`JL`；src/anim/aniend.c 的 `for (i = ATTRACT_SCROLL_START_ROW; i >= 0; i--)`），所以列號 0x1C2 的 0x64 是捲動中第一張插入的圖，列號 0xA 的 0x4B 是最後一張（其他插入點 0x14A、0xD2、0x6E、0x19 都在兩者之間，播放的是 ANI.DAT 動畫）：`FDOTHER_ATTRACT_OPENING_IMAGE = 0x64`、`FDOTHER_ATTRACT_CLOSING_IMAGE = 0x4B`。圖像內容沒有 asm 證據，名稱只依它在 attract 捲動中的位置取。
5. **法術編號（18 筆），退回 `consts_spell_id`。** `fd2_play_figani_animation_loop` 的 ESI 是第 2 個參數 `spell_id`（0x2B66A `MOV ESI,[ESP+0x38]`），14 筆比較（0x2B690、0x2B695、0x2B69A、0x2B6A9、0x2B6AE、0x2B70A、0x2B70F、0x2B714、0x2B766、0x2B76B、0x2B7E0、0x2B7E5、0x2B977、0x2B97C）都是拿它比較；`fd2_animate_spell_hit_cinematic` 的 EDI 是第 8 個參數（0x2BA37 `MOV EDI,[ESP+0x3c]`），呼叫端 0x2B02C `PUSH EBP` 推入的 EBP 是 `fd2_play_spell_cast_sequence` 的第 2 個參數 `spell_id`（0x2A6D1 `MOV EBP,[ESP+0x148]`），4 筆比較（0x2BB27、0x2BB2C、0x2BC37、0x2BC3C）也是法術編號。法術編號的列舉屬於 `consts_spell_id`，本單位不替它們命名。

## 型別、長度、邊界與依據

- `FIGANI_POSE_ANIM_REWIND` 只用在 0x2B9B0 的相等比較（`JNZ`，無號與有號相同）與 `PUSH 0x0` 的引數；常數摺成 0，`6A 00` 與 `CMP dword ptr [ESP+0xc],0x0` 不變。
- `fd2_step_figani_pose_animation` 的 `palette_op` 參數維持 `uint32`，不加 `/* enum */` 註明：它除了倒回命令，還帶 `RLE_PALETTE_OP_PASSTHROUGH` 與疊色、剪影的編碼值（例如 src/anim/anispell.c 的 `shake_step_counter * 0x100 + palette_op_base`、src/spell/spellcin.c 的 `palette_color_or_neg1`），不屬於單一 enum。`enum figani_pose_anim_op` 沒有被註明的儲存位置，Ghidra 端由腳本以放得下的最小大小建立在 `/fd2/anim`。
- `RLE_PALETTE_OP_PASSTHROUGH`（−1）傳給 `uint32 palette_op` 時轉成 0xFFFFFFFF，呼叫端仍是 `PUSH -0x1`（`6A FF`）。
- `HIT_SHAKE_AREA_SCREEN_OFFSET`、`HIT_SHAKE_AREA_PITCH` 只當位址運算的加數與乘數；摺成 0x3EA8（`ADD EDX,0x3ea8`、`ADD EAX,0x3ea8`）與 0x190（`IMUL EDX,[ESP+0x80],0x190`），編碼不變。
- `PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, 29)` 的引數全是常數，摺成 0x49C0；寫成「`base_workspace_offset` + 常數位移」而不是把基底放進巨集，保持原本「變數 + 單一常數」的運算式形狀，`ADD EBX,0x49c0` 不變。
- `FDOTHER_*` 的四個值以 `PUSH imm8` 推入（0x1FB9E、0x1FBA0、0x1FBAB、0x1FBAD），`fd2_display_cinematic_image_with_fade` 以 32 位元原樣轉給 `fd2_load_dat_resource`（0x1F763、0x1F77F），不做比較。
- 本單位沒有全域、沒有 struct，所以沒有「全域型別」一節。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 沒有內容）。已寫好的其他設計紀錄的「交出的事項」中與本單位有關的三項：

1. `rebuild_info/records/data/param_fd2_blit_indexed_sprite.md`「交出的事項」給 `params_anim_anicine`（0x29803、0x2986A、0x29A84、0x29AD7、0x29813、0x29AE7）：結論是成立。讀過 0x297F3-0x29831、0x29854-0x2987A、0x29A62-0x29A91、0x29AC7-0x29B22，四個 0x3EA8 都是合成區基底加上命中震動版面中畫面的原點，寫 `HIT_SHAKE_AREA_SCREEN_OFFSET`；0x29813、0x29AE7 的 `IMUL ... 0x190` 是防守方縱向位移乘列距，寫 `HIT_SHAKE_AREA_PITCH`（I:00029813:2、I:00029ae7:2 不在本單位候選中，依這項交出事項由本單位認領，寫在「個別決定」）。
2. `rebuild_info/records/data/param_fd2_load_dat_resource.md`「交出的事項」給持有 `fd2_display_cinematic_image_with_fade` 參數的單位（0x1FB9E、0x1FBAB、0x1FBA0、0x1FBAD）：結論是成立。讀過 0x1F763-0x1F7A3，第 2 個參數是色盤、第 1 個是 RLE 圖像；0x63、0x4C 寫 `FDOTHER_ATTRACT_ANI_PALETTE`、`FDOTHER_TITLE_SPLASH_PALETTE`，0x64、0x4B 加進 `enum fdother_resource`（`FDOTHER_ATTRACT_OPENING_IMAGE`、`FDOTHER_ATTRACT_CLOSING_IMAGE`）。同一項提到的 0x1FB89（傳給 `fd2_load_and_fade_in_cinematic_image` 的 0x63）不是本單位的候選，本單位不處理。
3. `rebuild_info/records/data/base_composite_area.md`「交出的事項」給持有 `fd2_animate_spell_hit_cinematic` 紀錄的單位（0x2BA4F）：結論是成立。0x49C0 = 29 × 0x280 + 0x140，讀過 0x2BA4F 與之後以 EBX、列距 0x280 繪製的 0x2BA8B-0x2BB0F，寫 `PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, 29)`；列與欄的用途仍是推論（見「設計」第 3 項）。同一項的 0x4BA0（0x2AC4A，`fd2_play_spell_cast_sequence`）不是本單位的候選。

## 重大翻案

無

## 交出的事項

- 給 `consts_spell_id`：`fd2_play_figani_animation_loop` 中拿 `spell_id`（ESI，0x2B66A 讀入）比較的 14 筆法術編號，本單位退回。0x2B690 的 8、0x2B695 的 0x20、0x2B69A 的 0x21 相等時把轉換表索引改成 0x13（0x2B69F）；0x2B6A9 `CMP ESI,0x3`／`JG` 與 0x2B6AE `CMP ESI,0x23`／`JNZ` 決定索引 0xF（0x2B6B3），其中 0x2B6AE 只在 ESI 有號 ≤ 3 時執行，不可能等於 0x23，條件恆假（痕跡候選）；0x2B70A 的 0x18 與 0x2B70F `JLE`／0x2B714 `JGE` 夾出的 0x1C～0x1E 決定是否播姿勢音效；0x2B766 `JL` 的 0xA 與 0x2B76B `JL` 的 0x20 決定是否畫施法背景（0～9 與 ≥ 0x20 畫）；0x2B7E0／0x2B977 `JL` 的 0xA 與 0x2B7E5／0x2B97C `JNZ` 的 0x1C 決定是否畫被包夾的角色。依據：0002b66a, 0002b690-0002b6b3, 0002b70a-0002b717, 0002b766-0002b76e, 0002b7e0-0002b7e8, 0002b977-0002b97f。
- 給 `consts_spell_id`：`fd2_animate_spell_hit_cinematic` 中拿第 8 個參數（EDI，0x2BA37 讀入；呼叫端 0x2B02C 推入 `fd2_play_spell_cast_sequence` 的 `spell_id`，0x2A6D1）比較的 7 與 3（0x2BB27、0x2BB2C、0x2BC37、0x2BC3C），相等時切換抖動、背景上移 0 或 1 列複製（0x2BB57、0x2BC67），本單位退回。src/anim/anicine.c 中這個參數是 `uint32 /* enum spell_id */ spell_id`（0x2BA37 `MOV EDI,dword ptr [ESP+0x3c]` 讀 4 byte）。依據：0002ba37, 0002b02c, 0002a6d1, 0002bb27-0002bb2f, 0002bc37-0002bc3f。

## 套用

前置單位：`param_fd2_load_dat_resource`（它在 `src/include/rsrc.h` 新增 `enum fdother_resource`，本單位要在其中加兩個成員，並沿用它的 `FDOTHER_ATTRACT_ANI_PALETTE`、`FDOTHER_TITLE_SPLASH_PALETTE`）。該單位 commit 前，套用者回報 blocked。

src/ 修改（只換常數名與加宣告，FD2.EXE 應逐 byte 不變）：

1. `src/include/anim.h`：檔中還沒有下面這一段就插在 `/* ---- globals ---- */` 這一行之前（前面留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* palette_op of fd2_step_figani_pose_animation. FIGANI_POSE_ANIM_REWIND draws
 * nothing and resets both pose-loop counters to the start of the loop; any
 * other value is an rle_palette_op passed on to fd2_blit_indexed_sprite. */
enum figani_pose_anim_op {
    FIGANI_POSE_ANIM_REWIND = 0
};

```

2. `src/include/rsrc.h` `enum fdother_resource`（前置單位新增）：
   - 在 `    FDOTHER_TITLE_SPLASH_IMAGE            = 0x4A, /* title splash image */` 這一行之後插入一行：
     `    FDOTHER_ATTRACT_CLOSING_IMAGE         = 0x4B, /* last image inserted into the title attract scroll */`
   - 在 `    FDOTHER_ATTRACT_ANI_PALETTE           = 0x63, /* palette of the title attract ANI.DAT animation 3 */` 這一行之後插入一行：
     `    FDOTHER_ATTRACT_OPENING_IMAGE         = 0x64, /* first image inserted into the title attract scroll */`
   - 兩個錨點行若不存在或文字不同，停下回報 blocked。
3. `src/anim/anicine.c` `fd2_step_figani_pose_animation`：第 1262 行 `    if (palette_op != 0) {` 改成 `    if (palette_op != FIGANI_POSE_ANIM_REWIND) {`。
4. `src/anim/anicine.c` `fd2_execute_combat_hit_cinematic`：
   - 第 935、944、949、959、965、969 行的 `workspace + 0x3EA8` 改成 `workspace + HIT_SHAKE_AREA_SCREEN_OFFSET`（共 6 處；同一段的 `HIT_SHAKE_AREA_PITCH` 與其他引數不動）。
   - 第 945 行 `+ defender_y_offset * 400),` 改成 `+ defender_y_offset * HIT_SHAKE_AREA_PITCH),`；第 961 行 `- defender_y_offset * 400),` 改成 `- defender_y_offset * HIT_SHAKE_AREA_PITCH),`。
5. `src/anim/anicine.c` `fd2_animate_spell_hit_cinematic`：第 1349 行 `    workspace_ptr = base_workspace_offset + 0x49C0;` 改成 `    workspace_ptr = base_workspace_offset + PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, 29);`。函式標頭第 1297 行的 `0x49C0` 與第 1305 行的 `3 or 7` 不動；第 1359、1381 行的 `spell_type_idx == 7 || spell_type_idx == 3` 不在本單位改（已退回 consts_spell_id）。
6. `fd2_step_figani_pose_animation` 呼叫的第 2 個引數：
   - 字面值 `0` 改成 `FIGANI_POSE_ANIM_REWIND`：`src/spell/spellcin.c` 第 1192 行 `fd2_step_figani_pose_animation(target_figani_arr[i], 0,`；`src/anim/anispell.c` 第 662、684 行 `fd2_step_figani_pose_animation(figani_buf[0], 0, (uint32)work, COMPOSITE_AREA_PITCH);`；`src/anim/aniend.c` 第 847 行 `fd2_step_figani_pose_animation(sprite_sheet, 0, (uint32)workspace, SCREEN_PITCH);`。共 4 處。
   - 字面值 `0xffffffff`／`0xFFFFFFFF` 改成 `RLE_PALETTE_OP_PASSTHROUGH`：`src/anim/anispell.c` 第 672、709、778、807、817 行；`src/anim/aniend.c` 第 853、906 行。共 7 處。
   - 行號若已移動，以「`fd2_step_figani_pose_animation(` 呼叫的第 2 個引數是字面值 `0` 或 `0xffffffff`／`0xFFFFFFFF`」定位，數量必須是 4 與 7。src/spell/spellcin.c 第 1238 行以變數 `palette_color_or_neg1` 傳入的呼叫，以及同檔第 1090、1250 行的 `palette_color_or_neg1 = 0xffffffff;` 不在本單位改。
7. `src/anim/aniend.c` `fd2_title_attract_and_main_menu`：第 194 行 `img_b = 99;` 改成 `img_b = FDOTHER_ATTRACT_ANI_PALETTE;`；第 195 行 `img_a = 100;` 改成 `img_a = FDOTHER_ATTRACT_OPENING_IMAGE;`；第 199 行 `img_b = 0x4C;` 改成 `img_b = FDOTHER_TITLE_SPLASH_PALETTE;`；第 200 行 `img_a = 0x4B;` 改成 `img_a = FDOTHER_ATTRACT_CLOSING_IMAGE;`。
8. 原型不動（`fd2_step_figani_pose_animation(anim_sheet *pose_sheet, uint32 palette_op, uint32 dst_buf, int32 dst_stride)`：第 1 個參數在 0x2B9AC 載入 EBX，0x2B9E4、0x2BA12 讀它的位移表與 `frame_count`；第 4 個參數在 0x2B9C4 原樣推給 `fd2_blit_indexed_sprite` 的 `int32 dst_stride`；`fd2_display_cinematic_image_with_fade`）。tests/ 沒有引用這些字面值的 src/ 寫法，不需修改。
9. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra：`ghidra_apply.py` 依 header 在 `/fd2/anim` 建立 `figani_pose_anim_op`，並依 `rsrc.h` 更新 `/fd2/rsrc` 的 `fdother_resource`；沒有標籤、全域或函式簽章要改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_step_figani_pose_animation#1 | 0xffffffff | 7 | RLE_PALETTE_OP_PASSTHROUGH | 0002ac68, 0002af67, 0002b189, 0002b3c4, 0002b49d, 0002c6b9, 0002c829, 0002b9c0-0002b9d5 | 7 筆都是 PUSH -0x1 後呼叫 0x2B9A1；非 0 時原樣轉成 fd2_blit_indexed_sprite 的 palette_op，−1 是原色複製 |
| param:fd2_step_figani_pose_animation#1 | 0x0 | 5 | FIGANI_POSE_ANIM_REWIND | 0002b9b0-0002b9be, 0002ba19, 00027bd5, 0002ac3c, 0002b0cf, 0002c683 | 0 不繪製、兩個姿勢計數器歸零；4 筆呼叫端的 PUSH 0x0 與函式本身 0x2B9B0 的比較 |
| param:fd2_execute_combat_hit_cinematic#4 | 0x3ea8 | 4 | HIT_SHAKE_AREA_SCREEN_OFFSET | 00029803, 0002986a, 00029a84, 00029ad7, 00029a62-00029a91, 00029854-0002987a | 合成區基底加命中震動版面中畫面的原點（第 0x28 列第 0x28 欄，列距 0x190） |
| param:fd2_play_figani_animation_loop#1 | 0xa | 3 | - | 0002b66a, 0002b766, 0002b7e0, 0002b977 | → consts_spell_id：法術編號 0xA 的分界，拿 spell_id（ESI）有號比較 |
| param:fd2_animate_spell_hit_cinematic#7 | 0x3 | 2 | - | 0002ba37, 0002b02c, 0002a6d1, 0002bb2c, 0002bc3c | → consts_spell_id：法術編號 3（天火術），第 8 個參數是呼叫端的 spell_id |
| param:fd2_animate_spell_hit_cinematic#7 | 0x7 | 2 | - | 0002ba37, 0002b02c, 0002a6d1, 0002bb27, 0002bc37 | → consts_spell_id：法術編號 7（神雷術），第 8 個參數是呼叫端的 spell_id |
| param:fd2_play_figani_animation_loop#1 | 0x1c | 2 | - | 0002b66a, 0002b7e5, 0002b97c | → consts_spell_id：法術編號 0x1C（淒煌斬），拿 spell_id（ESI）相等比較 |
| param:fd2_play_figani_animation_loop#1 | 0x20 | 2 | - | 0002b66a, 0002b695, 0002b76b | → consts_spell_id：法術編號 0x20（熾天使），相等比較與召喚類的有號下界 |
| param:fd2_animate_spell_hit_cinematic#4 | 0x49c0 | 1 | PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, 29) | 0002ba4f, 0002ba8b, 0002bb0f, 0002b03f | 列距 0x280 的合成區第 29 列第 0x140 欄（右半邊）：29 × 0x280 + 0x140 = 0x49C0 |
| param:fd2_display_cinematic_image_with_fade#0 | 0x4b | 1 | FDOTHER_ATTRACT_CLOSING_IMAGE | 0001fbad, 0001fbaf, 0001f77f-0001f7a3 | FDOTHER.DAT 的 RLE 圖像，attract 捲動列號 0xA 時（最後一個插入點）全螢幕畫出 |
| param:fd2_display_cinematic_image_with_fade#0 | 0x64 | 1 | FDOTHER_ATTRACT_OPENING_IMAGE | 0001fba0, 0001fbaf, 0001f77f-0001f7a3 | FDOTHER.DAT 的 RLE 圖像，attract 捲動列號 0x1C2 時（第一個插入點）全螢幕畫出 |
| param:fd2_display_cinematic_image_with_fade#1 | 0x4c | 1 | FDOTHER_TITLE_SPLASH_PALETTE | 0001fbab, 0001fbaf, 0001f763-0001f77a | FDOTHER.DAT 的色盤，寫回 data_fd2_vga_palette_data_ptr；沿用 param_fd2_load_dat_resource |
| param:fd2_display_cinematic_image_with_fade#1 | 0x63 | 1 | FDOTHER_ATTRACT_ANI_PALETTE | 0001fb9e, 0001fbaf, 0001f763-0001f77a | FDOTHER.DAT 的色盤，寫回 data_fd2_vga_palette_data_ptr；沿用 param_fd2_load_dat_resource |
| param:fd2_play_figani_animation_loop#1 | 0x3 | 1 | - | 0002b66a, 0002b6a9 | → consts_spell_id：法術編號 3（天火術）的有號上界 |
| param:fd2_play_figani_animation_loop#1 | 0x8 | 1 | - | 0002b66a, 0002b690 | → consts_spell_id：法術編號 8（聖光彈），相等比較 |
| param:fd2_play_figani_animation_loop#1 | 0x18 | 1 | - | 0002b66a, 0002b70a | → consts_spell_id：法術編號 0x18（破龍擊），相等比較 |
| param:fd2_play_figani_animation_loop#1 | 0x1b | 1 | - | 0002b66a, 0002b70f | → consts_spell_id：法術編號範圍 0x1C～0x1E 的有號下界（≤ 0x1B 不播姿勢音效） |
| param:fd2_play_figani_animation_loop#1 | 0x1f | 1 | - | 0002b66a, 0002b714 | → consts_spell_id：法術編號範圍 0x1C～0x1E 的有號上界（≥ 0x1F 不播姿勢音效） |
| param:fd2_play_figani_animation_loop#1 | 0x21 | 1 | - | 0002b66a, 0002b69a | → consts_spell_id：法術編號 0x21（風妖精），相等比較 |
| param:fd2_play_figani_animation_loop#1 | 0x23 | 1 | - | 0002b66a, 0002b6ae | → consts_spell_id：法術編號 0x23（暗邪鬼），相等比較；只在 ESI ≤ 3 時執行，條件恆假 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00029813:2 | HIT_SHAKE_AREA_PITCH | 不在候選中；param_fd2_blit_indexed_sprite 交給本單位：防守方縱向位移乘命中震動版面的列距 0x190，0x2981E 加到繪製位址 |
| I:00029ae7:2 | HIT_SHAKE_AREA_PITCH | 不在候選中；param_fd2_blit_indexed_sprite 交給本單位：防守方縱向位移乘命中震動版面的列距 0x190，0x29AF2 從繪製位址減去 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001fb9e:0 | FDOTHER_ATTRACT_ANI_PALETTE | FDOTHER.DAT 的色盤，寫回 data_fd2_vga_palette_data_ptr；沿用 param_fd2_load_dat_resource |
| I:0001fba0:0 | FDOTHER_ATTRACT_OPENING_IMAGE | FDOTHER.DAT 的 RLE 圖像，attract 捲動列號 0x1C2 時（第一個插入點）全螢幕畫出 |
| I:0001fbab:0 | FDOTHER_TITLE_SPLASH_PALETTE | FDOTHER.DAT 的色盤，寫回 data_fd2_vga_palette_data_ptr；沿用 param_fd2_load_dat_resource |
| I:0001fbad:0 | FDOTHER_ATTRACT_CLOSING_IMAGE | FDOTHER.DAT 的 RLE 圖像，attract 捲動列號 0xA 時（最後一個插入點）全螢幕畫出 |
| I:00027bd5:0 | FIGANI_POSE_ANIM_REWIND | 0 不繪製、兩個姿勢計數器歸零；4 筆呼叫端的 PUSH 0x0 與函式本身 0x2B9B0 的比較 |
| I:00029803:1 | HIT_SHAKE_AREA_SCREEN_OFFSET | 合成區基底加命中震動版面中畫面的原點（第 0x28 列第 0x28 欄，列距 0x190） |
| I:00029813:2 | HIT_SHAKE_AREA_PITCH | 不在候選中；param_fd2_blit_indexed_sprite 交給本單位：防守方縱向位移乘命中震動版面的列距 0x190，0x2981E 加到繪製位址 |
| I:0002986a:1 | HIT_SHAKE_AREA_SCREEN_OFFSET | 合成區基底加命中震動版面中畫面的原點（第 0x28 列第 0x28 欄，列距 0x190） |
| I:00029a84:1 | HIT_SHAKE_AREA_SCREEN_OFFSET | 合成區基底加命中震動版面中畫面的原點（第 0x28 列第 0x28 欄，列距 0x190） |
| I:00029ad7:1 | HIT_SHAKE_AREA_SCREEN_OFFSET | 合成區基底加命中震動版面中畫面的原點（第 0x28 列第 0x28 欄，列距 0x190） |
| I:00029ae7:2 | HIT_SHAKE_AREA_PITCH | 不在候選中；param_fd2_blit_indexed_sprite 交給本單位：防守方縱向位移乘命中震動版面的列距 0x190，0x29AF2 從繪製位址減去 |
| I:0002ac3c:0 | FIGANI_POSE_ANIM_REWIND | 0 不繪製、兩個姿勢計數器歸零；4 筆呼叫端的 PUSH 0x0 與函式本身 0x2B9B0 的比較 |
| I:0002ac68:0 | RLE_PALETTE_OP_PASSTHROUGH | 7 筆都是 PUSH -0x1 後呼叫 0x2B9A1；非 0 時原樣轉成 fd2_blit_indexed_sprite 的 palette_op，−1 是原色複製 |
| I:0002af67:0 | RLE_PALETTE_OP_PASSTHROUGH | 7 筆都是 PUSH -0x1 後呼叫 0x2B9A1；非 0 時原樣轉成 fd2_blit_indexed_sprite 的 palette_op，−1 是原色複製 |
| I:0002b0cf:0 | FIGANI_POSE_ANIM_REWIND | 0 不繪製、兩個姿勢計數器歸零；4 筆呼叫端的 PUSH 0x0 與函式本身 0x2B9B0 的比較 |
| I:0002b189:0 | RLE_PALETTE_OP_PASSTHROUGH | 7 筆都是 PUSH -0x1 後呼叫 0x2B9A1；非 0 時原樣轉成 fd2_blit_indexed_sprite 的 palette_op，−1 是原色複製 |
| I:0002b3c4:0 | RLE_PALETTE_OP_PASSTHROUGH | 7 筆都是 PUSH -0x1 後呼叫 0x2B9A1；非 0 時原樣轉成 fd2_blit_indexed_sprite 的 palette_op，−1 是原色複製 |
| I:0002b49d:0 | RLE_PALETTE_OP_PASSTHROUGH | 7 筆都是 PUSH -0x1 後呼叫 0x2B9A1；非 0 時原樣轉成 fd2_blit_indexed_sprite 的 palette_op，−1 是原色複製 |
| I:0002b690:1 | - | → consts_spell_id：法術編號 8（聖光彈），相等比較 |
| I:0002b695:1 | - | → consts_spell_id：法術編號 0x20（熾天使），相等比較與召喚類的有號下界 |
| I:0002b69a:1 | - | → consts_spell_id：法術編號 0x21（風妖精），相等比較 |
| I:0002b6a9:1 | - | → consts_spell_id：法術編號 3（天火術）的有號上界 |
| I:0002b6ae:1 | - | → consts_spell_id：法術編號 0x23（暗邪鬼），相等比較；只在 ESI ≤ 3 時執行，條件恆假 |
| I:0002b70a:1 | - | → consts_spell_id：法術編號 0x18（破龍擊），相等比較 |
| I:0002b70f:1 | - | → consts_spell_id：法術編號範圍 0x1C～0x1E 的有號下界（≤ 0x1B 不播姿勢音效） |
| I:0002b714:1 | - | → consts_spell_id：法術編號範圍 0x1C～0x1E 的有號上界（≥ 0x1F 不播姿勢音效） |
| I:0002b766:1 | - | → consts_spell_id：法術編號 0xA 的分界，拿 spell_id（ESI）有號比較 |
| I:0002b76b:1 | - | → consts_spell_id：法術編號 0x20（熾天使），相等比較與召喚類的有號下界 |
| I:0002b7e0:1 | - | → consts_spell_id：法術編號 0xA 的分界，拿 spell_id（ESI）有號比較 |
| I:0002b7e5:1 | - | → consts_spell_id：法術編號 0x1C（淒煌斬），拿 spell_id（ESI）相等比較 |
| I:0002b977:1 | - | → consts_spell_id：法術編號 0xA 的分界，拿 spell_id（ESI）有號比較 |
| I:0002b97c:1 | - | → consts_spell_id：法術編號 0x1C（淒煌斬），拿 spell_id（ESI）相等比較 |
| I:0002b9b0:1 | FIGANI_POSE_ANIM_REWIND | 0 不繪製、兩個姿勢計數器歸零；4 筆呼叫端的 PUSH 0x0 與函式本身 0x2B9B0 的比較 |
| I:0002ba4f:1 | PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, 29) | 列距 0x280 的合成區第 29 列第 0x140 欄（右半邊）：29 × 0x280 + 0x140 = 0x49C0 |
| I:0002bb27:1 | - | → consts_spell_id：法術編號 7（神雷術），第 8 個參數是呼叫端的 spell_id |
| I:0002bb2c:1 | - | → consts_spell_id：法術編號 3（天火術），第 8 個參數是呼叫端的 spell_id |
| I:0002bc37:1 | - | → consts_spell_id：法術編號 7（神雷術），第 8 個參數是呼叫端的 spell_id |
| I:0002bc3c:1 | - | → consts_spell_id：法術編號 3（天火術），第 8 個參數是呼叫端的 spell_id |
| I:0002c683:0 | FIGANI_POSE_ANIM_REWIND | 0 不繪製、兩個姿勢計數器歸零；4 筆呼叫端的 PUSH 0x0 與函式本身 0x2B9B0 的比較 |
| I:0002c6b9:0 | RLE_PALETTE_OP_PASSTHROUGH | 7 筆都是 PUSH -0x1 後呼叫 0x2B9A1；非 0 時原樣轉成 fd2_blit_indexed_sprite 的 palette_op，−1 是原色複製 |
| I:0002c829:0 | RLE_PALETTE_OP_PASSTHROUGH | 7 筆都是 PUSH -0x1 後呼叫 0x2B9A1；非 0 時原樣轉成 fd2_blit_indexed_sprite 的 palette_op，−1 是原色複製 |
