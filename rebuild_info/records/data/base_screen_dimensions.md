# base_screen_dimensions
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

新增一組列舉常數 `enum screen_geometry`，放在 `src/include/gfx.h`（src/gfx/ 子系統；Ghidra 型別放 `/fd2/gfx`），是 VGA mode 13h 畫面（320×200、每個像素 1 byte）的幾何，也是全部「與畫面同尺寸」緩衝區共用的幾何。這是基礎詞彙：之後的單位寫畫面位址、緩衝區大小、合成工作區的幾何時都引用這三個名稱，不另取同義的名稱。

| 常數 | 值 | 意義 |
| --- | --- | --- |
| SCREEN_WIDTH | 0x140 | 畫面的寬：每列的像素數，也是每列的 byte 數。用在「幾個像素、幾個 byte」的地方：一次複製一整列的長度、欄計數的上限、與面板右緣比較的邊界、兩個畫面並排的合成工作區中第二個畫面的起點欄 |
| SCREEN_HEIGHT | 0xC8 | 畫面的高：列數。用在複製的列數、列計數的上限、與面板底緣比較的邊界 |
| SCREEN_PITCH | SCREEN_WIDTH（0x140） | 列距：畫面與每個 320 寬緩衝區中，相鄰兩列起點相隔的 byte 數。用在繪製函式的列距參數與「列指標前進一列」的加法 |

列距與寬的值相同（mode 13h 每個像素 1 byte、列與列之間沒有填充），但在程式中是兩種角色，所以各取一個名稱，SCREEN_PITCH 的值寫成 SCREEN_WIDTH 以表明兩者必然相等：

- 繪製函式把「列距」與「寬」當成兩個獨立的參數。`fd2_blit_rectangle` 的第 2、4 個引數是目的地與來源的列距，第 5 個引數是每列複製的 byte 數；同一個呼叫中列距可以是 0x280、0x1C8、0x190 而寬仍是 0x140（0x27B57-0x27B7D：目的列距 0x280、來源列距 0x140、寬 0x140、高 0xC8；0x29854-0x2987A：來源列距 0x190）。所以傳給列距參數的 0x140 寫成 SCREEN_PITCH，傳給寬度參數的寫成 SCREEN_WIDTH，讀的人不必數引數位置就知道是哪一種。
- `src_conventions.md`「畫面位址」要求每個畫面緩衝區有 pitch 常數。程式中 320 寬的緩衝區很多（VGA 畫面 0xA0000、64000 byte 的背景緩衝區與畫面複本、面板緩衝區、被當成 320 寬使用的工作區），它們的列距都是畫面的列距，共用 SCREEN_PITCH，不為每個緩衝區各取一個同值的名稱。

每一組的寫法依「這個位置在被呼叫函式或運算式中的角色」決定，不依緩衝區是哪一個：

- 列距參數（`fd2_display_dialog_scene` 第 4 個引數、`fd2_blit_rectangle` 第 2 與第 4 個引數、各個精靈／數字／HP 條繪製函式的列距引數）：SCREEN_PITCH。第 1 階段的說明把這些寫成「VGA 畫面列距」「面板緩衝區的列距」「合成工作區的列距」「320×200 緩衝區列距」等，差別只在目的緩衝區是哪一個，值的角色都是列距，全部同義。
- 「列指標加 0x140」（`ADD reg,0x140`，每處理完一列前進到下一列）：SCREEN_PITCH。
- `fd2_blit_rectangle` 第 5 個引數、`memmove` 的長度（一次複製一整列）、欄計數上限、右緣裁切的比較與減法：SCREEN_WIDTH。
- 合成工作區右半邊的起點（工作區基底加 0x140）：SCREEN_WIDTH。合成工作區的列距是 0x280，裡面並排兩個 320 寬的畫面，基底加 0x140 是第 0 列第 320 欄，也就是跳過一個畫面寬；它不是往下一列，所以不是列距。
- `fd2_blit_rectangle` 第 6 個引數、列計數上限、底緣裁切的比較與減法（含 `LEA reg,[reg−0xC8]`）：SCREEN_HEIGHT。

裁決的幾處：

- `fd2_slide_panel_step_right_main` 那一組（3 筆）中有兩種角色：0x1AFD2 `CMP EAX,0x140`（面板右緣與畫面寬比較）與 0x1AFD9 `MOV EBP,0x140`（接著 0x1AFDE 減去目的欄，得到裁切後每列複製的 byte 數）是寬；0x1B008 `ADD EBX,0x140`（目的位移每列前進一列）是列距。組的決定寫 SCREEN_WIDTH，0x1B008 另列在個別決定寫 SCREEN_PITCH。
- 間接呼叫的那一組（`param:?ind#3`，3 筆，都在 `fd2_play_spell_cast_sequence`）：經 0x523B9 的處理函式表呼叫法術演出階段處理函式，第 4 個引數在階段 0、3、6 傳 0x140（0x2AC11、0x2B0A5、0x2B152），在其他階段傳 0x280（0x2AC7A、0x2ACFF、0x2ADA5 等）。第 3 個引數是繪製目的：階段 0、3、6 傳工作區基底（0x2AC16、0x2B0AA、0x2B157 `PUSH ESI`），其他階段傳工作區基底加 0x4BA0（0x2AC4A 把 0x4BA0 存進 [ESP+0x128]，0x2AC5E `MOV EBX,[ESP+0x12C]`、0x2AC65 `ADD EBX,ESI`、0x2AC7F `PUSH EBX`；`src/anim/anispell.c` 第 667、675 行）。第 4 個引數是這個目的的列距，寫 SCREEN_PITCH。
- `fd2_scroll_buffer_block_with_wrap` 的 0x4E824 `MOV AX,0x140` 接 0x4E828 `MUL BX`：n 列乘列距，得到來源列起點每次回繞要前進的 byte 數，寫 SCREEN_PITCH。
- 0x23AB6 `CMP EAX,0x140` 不是畫面幾何：0x23AB2 以 MOVZX 讀第 0 個角色的 `runtime_char` +0x42（hp_max）後與 320 比較，0x23ABB JGE 走招募的分支。這是第 16 章結尾招募蜜蒂的條件，退回給 consts_ch16_rule。

值等於 0xC8 但不是畫面高的立即數（`fd2_delay_ms` 的 200 毫秒、0x2C0D6 與 0x2C4F9 的畫格數）在第 1 階段已歸為 plain_value，不是本單位的候選，不具名。

本單位只為「值本身就是 0x140 或 0xC8」的紀錄具名。含有列距的合成值（例如 0xA0504 = 0xA0000 + 4 × 0x140 + 4）與 src/ 中的 `列號 * 0x140` 乘法屬於各自的單位，見「交出的事項」。

## 型別、長度、邊界與依據

- 三個常數都是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這個 enum，所以沒有 `/* enum screen_geometry */` 註記，也不影響任何版面。Watcom 9.5a 把 enum 常數當 int 立即數，與原本的字面值產生相同的指令（`PUSH 0x140`、`ADD reg,0x140`、`CMP reg,0xC8`、`LEA reg,[reg−0xC8]`），FD2.EXE 不變。
- 寬 0x140：`fd2_blit_scaled_chapter_pose` 的欄計數從 0 起，0x2FC53 `CMP ECX,0x140`、0x2FC59 JGE 結束一列（有號比較）；`fd2_slide_panel_step_right_main` 0x1AFD2 `CMP EAX,0x140`、0x1AFD7 JLE（有號）。
- 高 0xC8：0x2FC07 `CMP dword ptr [ESP+4],0xC8`、0x2FC0F JGE；0x19A01 與 0x19CD6 `CMP ESI,0xC8` 接 JL；0x1977C、0x183B4 `CMP EAX,0xC8` 接 JL；0x1B0FA、0x1B196 `CMP EBX,0xC8` 接 JLE；全部是有號比較。0x1B102、0x1B19E 以 `LEA EBP,[EAX+0xFFFFFF38]` 算「目的列減 200」。
- 列距 0x140：0x1F72C `ADD EBX,0x140`（`fd2_fill_screen_rect_with_byte`，目的是 0x1F713 的 0xA0000 加 y × 0x140 加 x）、0x2FBFD `ADD EDI,0x140`、0x1F691 `ADD dword ptr [ESP+0x14],0x140`、0x22418 `ADD ESI,0x140`（同一迴圈 0x2241E 以 0x1C8 前進工作區的列）。
- 寬 × 高 = 0x140 × 0xC8 = 0xFA00，就是程式配置與整塊複製畫面時用的 byte 數（例如 0x1B1F7 `PUSH 0xFA00` 後 malloc、0x2FBDB `PUSH 0xFA00` 後 memset）；這個值屬於 base_screen_buffer。
- 合成工作區：列距 0x280 = 2 × 0x140，0x27B6B `PUSH 0x280` 與 0x27B77 `ADD EAX,0x140` 在同一個呼叫中，目的是工作區基底加一個畫面寬、列距是兩個畫面寬。

## 後續事項

本單位沒有分派的後續事項。

## 重大翻案

無

## 交出的事項

- consts_ch16_rule：I:00023ab6:1（0x23AB6 `CMP EAX,0x140`）是招募蜜蒂的 HP 上限門檻，已在本紀錄退回，由 consts_ch16_rule 命名。
- rest_anim_aniwalk、rest_anim_anicine、rest_anim_anispell：下列 9 筆 `LEA` 位移原本是這三個單位的候選，值本身就是畫面的寬或高，已由本單位認領（個別決定），這三個單位不必再處理：D:0001b102:1、D:0001b19e:1（0x1B102、0x1B19E，SCREEN_HEIGHT）；D:000292bc:1、D:00029309:1（0x292BC、0x29309）；D:00029d92:1、D:00029e59:1、D:0002ab5f:1、D:0002abb7:1、D:0002b29f:1（0x29D92、0x29E59、0x2AB5F、0x2ABB7、0x2B29F，SCREEN_WIDTH）。
- base_screen_buffer：畫面的 byte 數 0xFA00 等於 SCREEN_WIDTH × SCREEN_HEIGHT（0x1B1F7、0x2FBDB），定義時以這兩個名稱組成；VGA 畫面上的像素位址（例如 0x14087 的 0xA0504 = 0xA0000 + 4 × 0x140 + 4、0x2F4ED 的 0xA38E9）以 `PIXEL_ADDR(基底, SCREEN_PITCH, x, y)` 表示時，列距用 SCREEN_PITCH。
- base_composite_area：合成工作區的列距 0x280 等於 2 × SCREEN_WIDTH、總 byte 數 0x1F400 等於 0x280 × SCREEN_HEIGHT（0x27B41、0x27B6B）；工作區右半邊的起點（基底加 SCREEN_WIDTH）已由本單位寫成 SCREEN_WIDTH。
- base_work_area_geometry：`fd2_scroll_buffer_block_with_wrap` 0x4E849 與 `fd2_blit_buffer_with_per_row_offset` 0x4EBCD 的 8 是 SCREEN_PITCH 減視窗寬 0x138；0x1F5EA、0x4E816、0x4E81C、0x216EC 的 0x504 是 320 寬緩衝區中第 4 列第 4 欄（4 × SCREEN_PITCH + 4）。
- 其他含列距的合成值由持有該紀錄的單位以 SCREEN_PITCH、SCREEN_WIDTH、SCREEN_HEIGHT 表示：0x22400 的 0x780（6 × 0x140）、0x16EA2 與 0x16EF8 的 0x5A00（0x48 × 0x140）、0x2C449 的 0x36B00（0x140 × 700 列）、0x2FC5F 的 0xA000（0x140 × 0x80）、0x2FC37 的 0x6400（0xC8 × 0x80）、0x2FBC3 的 0x64（0xC8 的一半）、0x1AF5F／0x1AF68／0x1AFE8 的 0x2E40（37 × 0x140）、0x1AFE2 的 0x2E8B、0x1B112 的 0xC20B、0x1B1AE 的 0xD781、0x183DA 的 0x7585、0x19A67 與 0x19872 的 0x8C05、0x2A2B0 的 0xC080、0x2A2B7 的 0x5AB、0x1835A 的 0x91C。
- src/ 中以 `列號 * 0x140` 寫成的乘法（編譯成移位與加法，第 1 階段歸為 stride_part，例如 0x1F709-0x1F710、0x199CD-0x199D4、0x2FC28-0x2FC2D）不是本單位的候選，本單位的套用清單不改它們；逐函式改寫或持有這些紀錄的單位把它們寫成 `* SCREEN_PITCH` 或 `PIXEL_ADDR`。

## 套用

src/ 修改只把字面值換成常數名，FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準。

1. `src/include/gfx.h`：在 `#include "common.h"` 之後、`#pragma pack(1)` 之前加入：

```c
/* VGA mode 13h screen geometry: 320x200, one byte per pixel. Shared by the
 * screen itself and by every screen-sized (320-wide) off-screen buffer.
 * SCREEN_WIDTH and SCREEN_HEIGHT count pixels (bytes per row, rows);
 * SCREEN_PITCH is the distance in bytes between the starts of two
 * consecutive rows, passed as the row-stride argument of the blitters and
 * added to a row pointer to step one row down. */
enum screen_geometry {
    SCREEN_WIDTH  = 0x140,          /* 320 pixels, bytes per row */
    SCREEN_HEIGHT = 0xC8,           /* 200 rows */
    SCREEN_PITCH  = SCREEN_WIDTH    /* row stride of the screen and of 320-wide buffers */
};
```

2. 呼叫引數（規則式，不需判斷）：在 `src/` 全部 `.c` 檔中，下表每個函式的每一個呼叫（不含函式定義與原型），若「引數」欄那一個引數的文字正好是「字面值」欄的字面值（`0x140`；`0xC8` 與 `0xc8` 視為同一個），就換成「改成」欄的名稱；那個引數不是這個字面值的呼叫不動，其他引數不動。引數編號從 1 起算。

| 函式 | 引數 | 字面值 | 改成 | 呼叫數 |
| --- | --- | --- | --- | --- |
| fd2_display_dialog_scene | 4 | 0x140 | SCREEN_PITCH | 336 |
| fd2_blit_rectangle | 2 | 0x140 | SCREEN_PITCH | 96 |
| fd2_blit_rectangle | 4 | 0x140 | SCREEN_PITCH | 48 |
| fd2_blit_rectangle | 5 | 0x140 | SCREEN_WIDTH | 71 |
| fd2_blit_rectangle | 6 | 0xC8 | SCREEN_HEIGHT | 71 |
| fd2_dialog_sprite_blit_normal | 3 | 0x140 | SCREEN_PITCH | 35 |
| fd2_dialog_sprite_blit_mirrored | 3 | 0x140 | SCREEN_PITCH | 6 |
| fd2_render_decimal_number_to_buffer | 2 | 0x140 | SCREEN_PITCH | 36 |
| fd2_blit_indexed_sprite | 4 | 0x140 | SCREEN_PITCH | 25 |
| fd2_rle_blit_sprite | 5 | 0x140 | SCREEN_PITCH | 20 |
| fd2_rle_blit_with_palette_remap | 5 | 0x140 | SCREEN_PITCH | 4 |
| fd2_blit_sheet_sprite_at_offset | 2 | 0x140 | SCREEN_PITCH | 18 |
| fd2_blit_indexed_sprite_rle | 2 | 0x140 | SCREEN_PITCH | 17 |
| fd2_alloc_and_blit_indexed_sprite_chunk | 3 | 0x140 | SCREEN_PITCH | 9 |
| fd2_blit_indexed_sprite_with_alloc | 3 | 0x140 | SCREEN_PITCH | 2 |
| fd2_cleanup_dialog_sprite_buffer | 3 | 0x140 | SCREEN_PITCH | 9 |
| fd2_assemble_dialog_frame_layered | 2 | 0x140 | SCREEN_PITCH | 8 |
| fd2_save_screen_block_to_buffer | 6 | 0x140 | SCREEN_PITCH | 5 |
| fd2_step_figani_pose_animation | 4 | 0x140 | SCREEN_PITCH | 6 |
| fd2_blit_24x24_tile_to_battle_grid_position | 4 | 0x140 | SCREEN_PITCH | 5 |
| fd2_tile_blit_24x24_with_dialog_bg_fill | 3 | 0x140 | SCREEN_PITCH | 5 |
| fd2_tile_blit_24x24_passthrough | 3 | 0x140 | SCREEN_PITCH | 2 |
| fd2_tile_blit_24x24_dimmed_grayscale | 3 | 0x140 | SCREEN_PITCH | 1 |
| fd2_blit_sprite_with_stride_setup | 3 | 0x140 | SCREEN_PITCH | 3 |
| fd2_render_number_red_when_full | 2 | 0x140 | SCREEN_PITCH | 4 |
| fd2_render_hp_or_mp_bar_proportional | 2 | 0x140 | SCREEN_PITCH | 2 |
| fd2_render_combatant_hp_bar_proportional | 2 | 0x140 | SCREEN_PITCH | 2 |
| fd2_render_combat_hp_bar_segments | 2 | 0x140 | SCREEN_PITCH | 1 |
| fd2_render_mini_char_status_panel | 2 | 0x140 | SCREEN_PITCH | 1 |
| fd2_render_party_status_overview_content | 2 | 0x140 | SCREEN_PITCH | 1 |
| fd2_blit_money_digit_sprite | 2 | 0x140 | SCREEN_PITCH | 2 |
| fd2_paint_char_sprite_at_world_with_mode | 2 | 0x140 | SCREEN_PITCH | 2 |
| memmove | 3 | 0x140 | SCREEN_WIDTH | 2 |

   「呼叫數」是本紀錄寫成時 src/ 中符合的呼叫數，合計 855 處，分布在 35 個檔：src/anim/anicine.c 87、anicombt.c 25、aniend.c 93、anispell.c 85、aniui.c 9、aniwalk.c 4；src/battle/battle.c 1、btl_ai.c 2、btl_aitg.c 2、btl_turn.c 17；src/dialog/dialog.c 30；src/field/chend1.c 37、chend2.c 53、chevt1.c 44、chevt2.c 28、chinit.c 78、chpost.c 6、chtrans.c 3；src/gfx/rndmenu.c 64、rndscene.c 3、rndstat.c 39；src/input/input.c 6；src/life/main.c 5；src/rsrc/rsrc.c 2；src/save/save.c 3；src/spell/spellcin.c 46、spellsel.c 3；src/ui_menu/chintro.c 24、menu.c 5、menucfg.c 2、menufld.c 15、promote.c 17、shop.c 12、status.c 4；src/util/misc.c 1。src/ 的呼叫數與 asm 的筆數不必相等（共用尾段會讓多個 src/ 呼叫共用一條 PUSH，或一個呼叫有兩條 PUSH）。`memmove` 的兩處是 `src/dialog/dialog.c` 第 956、1057 行（`fd2_text_dialog_typewriter_loop`）。

3. 呼叫引數以外的使用處，逐行修改（每行只換指明的那一個字面值）：
   - `src/anim/aniwalk.c` `fd2_slide_panel_step_left_main`：第 415 行 `src_ptr += 0x140;` 與第 416 行 `dst_off += 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/anim/aniwalk.c` `fd2_slide_panel_step_right_main`：第 454 行 `if (x_shift + 0xF5 > 0x140) {` 的 `0x140` → `SCREEN_WIDTH`；第 455 行 `row_bytes = 0x140 - dst_x;` 的 `0x140` → `SCREEN_WIDTH`；第 465 行 `src_ptr += 0x140;` 與第 466 行 `dst_off += 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/anim/aniwalk.c` `fd2_slide_panel_step_top_small`：第 514 行 `src_ptr += 0x140;` 與第 515 行 `dst_off += 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/anim/aniwalk.c` `fd2_slide_panel_step_bottom_main`：第 551 行 `if (dst_y + 0x10 > 200) {` 的 `200` → `SCREEN_HEIGHT`；第 552 行 `row_count = dst_y - 200;` 的 `200` → `SCREEN_HEIGHT`；第 562 行 `src_ptr += 0x140;` 與第 563 行 `dst_off += 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/anim/aniwalk.c` `fd2_slide_panel_step_bottom_small`：第 599 行 `if (dst_y + 0xF > 200) {` 的 `200` → `SCREEN_HEIGHT`；第 600 行 `row_count = dst_y - 200;` 的 `200` → `SCREEN_HEIGHT`；第 610 行 `src_ptr += 0x140;` 與第 611 行 `dst_off += 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/anim/aniwalk.c` `fd2_slide_panel_up_partial_step`：第 629 行 `if ((int)(y_offset + 0x66) >= 200) {` 與第 630 行 `row_count = 200 - (int)y_offset;` 的 `200` → `SCREEN_HEIGHT`。
   - `src/anim/aniwalk.c` `fd2_slide_panel_down_step`：第 670 行 `if ((int)(y_offset + 0x56) >= 200) {` 與第 671 行 `row_count = 200 - (int)y_offset;` 的 `200` → `SCREEN_HEIGHT`。
   - `src/dialog/dialog.c` `fd2_text_dialog_typewriter_loop`：第 951 行 `for (row = 0; row < 200; row++) {` 與第 1052 行 `for (i = 0; i < 200; i++) {` 的 `200` → `SCREEN_HEIGHT`。
   - `src/gfx/blitspr.c` `fd2_fill_screen_rect_with_byte`：第 293 行 `row_ptr = row_ptr + 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/gfx/blitspr.c` `fd2_scroll_buffer_block_with_wrap`：第 698 行 `row_wrap_advance = (uint16)(0x140 * (uint16)wrap_param);` 的 `0x140` → `SCREEN_PITCH`。
   - `src/gfx/blitspr.c` `fd2_blit_buffer_with_per_row_offset`：第 1445 行 `src_row_base += 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/gfx/blittile.c` `fd2_blit_scaled_tile_map_view`：第 232 行 `out_row_ptr = out_row_ptr + 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/gfx/blittile.c` `fd2_blit_scaled_chapter_pose`：第 296 行 `for (out_row = 0; (int)out_row < 200; out_row = out_row + 1) {` 的 `200` → `SCREEN_HEIGHT`；第 300 行 `for (out_col = 0; (int)out_col < 0x140; out_col = out_col + 1) {` 的 `0x140` → `SCREEN_WIDTH`；第 309 行 `out_row_ptr = out_row_ptr + 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/spell/spellcin.c` `fd2_animate_warp_teleport_char`：第 705 行 `fb_dst_row = fb_dst_row + 0x140;` 的 `0x140` → `SCREEN_PITCH`。
   - `src/spell/spellcin.c` `fd2_execute_special_attack_skill`：第 1185 行 `fd2_blit_rectangle(pAnimWorkBuf2 + 0x140, 0x280, 0xa0000, 0x140,` 中 `pAnimWorkBuf2 + 0x140` 的 `0x140` → `SCREEN_WIDTH`（同一行第 4 個引數的 `0x140` 依第 2 項換成 `SCREEN_PITCH`）；第 1235 行 `wrkbuf = pAnimWorkBuf2 + 0x140;` 的 `0x140` → `SCREEN_WIDTH`。
   - `src/anim/anicine.c` `fd2_play_char_intro_zoom_anim`：第 676 行 `base = workspace + 0x140;` 的 `0x140` → `SCREEN_WIDTH`；第 683 行 `fd2_blit_rectangle(0xA0000, 0x140, workspace + 0x140, 0x280, 0x140,` 中 `workspace + 0x140` 的 `0x140` → `SCREEN_WIDTH`（同一行第 2、5 個引數依第 2 項分別換成 `SCREEN_PITCH`、`SCREEN_WIDTH`）。
   - `src/anim/anicine.c` `fd2_execute_combat_hit_cinematic`：第 878 行 `dst = workspace + 0x140;` 的 `0x140` → `SCREEN_WIDTH`；第 1028 行 `fd2_blit_rectangle(workspace + 0x140, 0x280, framebuffer, 0x140,` 中 `workspace + 0x140` 的 `0x140` → `SCREEN_WIDTH`（第 4 個引數依第 2 項換成 `SCREEN_PITCH`）；第 1031 行 `(int)(workspace + 0x140), 0x280, -1);` 的 `0x140` → `SCREEN_WIDTH`。
   - `src/anim/anispell.c` `fd2_animate_bg_zoom_transition_in`：第 159 行 `workspace + 0x140, 0x280, 0xffffffff);` 的 `0x140` → `SCREEN_WIDTH`。
   - `src/anim/anispell.c` `fd2_animate_bg_zoom_transition_out`：第 214 行 `uint32 lower_band = workspace + 0x140;` 的 `0x140` → `SCREEN_WIDTH`。
   - `src/anim/anispell.c` `fd2_play_spell_cast_sequence`：第 645 行 `fd2_blit_rectangle((uint32)work + 0x140, 0x280, (uint32)backbuf,`、第 649 行 `(int)((uint32)work + 0x140) + i * -10, 0x280, -1);`、第 651 行 `fd2_blit_indexed_sprite(figani_buf[0], 0, (int)((uint32)work + 0x140), 0x280, -1);`、第 652 行 `fd2_blit_rectangle(0xa0000, 0x140, (uint32)work + 0x140, 0x280, 0x140, 0xc8);`、第 789 行 `uint32 slide_buf = (uint32)work + 0x140;` 中 `(uint32)work + 0x140` 的 `0x140` → `SCREEN_WIDTH`（第 652 行其餘引數依第 2 項）。
   - `src/anim/anispell.c` `fd2_play_spell_cast_sequence` 經 `data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](...)` 的三個呼叫：第 661 行 `caster_idx, team_caster_sprite, (uint32)work, 0x140, 0);`、第 683 行 `caster_idx, team_caster_sprite, (uint32)work, 0x140, 3);`、第 768 行 `caster_idx, team_caster_sprite, (uint32)work, 0x140, 6);` 的 `0x140` → `SCREEN_PITCH`。
   - `src/gfx/rndscene.c` `fd2_composite_battle_tile_map`：第 1474 行 `src_stride = 0x140;` 的 `0x140` → `SCREEN_PITCH`。這是 0x11FAE `PUSH 0x140`（接 0x11FB3 推入動畫背景緩衝區 [0x53B03]，經共用尾段 0x120FB–0x120FE 呼叫 `fd2_blit_rectangle`，是第 4 個引數＝來源列距）；src/ 先存進區域變數 `src_stride`，第 1511 行才傳給 `fd2_blit_rectangle`，所以第 2 項的呼叫引數規則抓不到，在這裡逐行列出。同一函式第 1485、1487、1502 行的 `0x1ce`、`0x198`、`0x138` 是其他背景緩衝區的列距，不屬於本單位，不改。
   - 這一項共 48 處（aniwalk.c 20、dialog.c 2、blitspr.c 3、blittile.c 4、spellcin.c 3、anicine.c 5、anispell.c 10、rndscene.c 1）。

4. 不改的地方：`src/field/chend1.c` 第 915 行 `data_fd2_battle_runtime_char_array_ptr->hp_max >= 0x140`（招募條件，屬於 consts_ch16_rule）；`fd2_delay_ms(200)` 與其他不在上面清單中的 `200`、`0xC8`；`列號 * 0x140` 形式的乘法（例如 `src/gfx/blitspr.c` 第 290 行 `row_ptr = y * 0x140 + 0xA0000 + x;`、`src/anim/aniwalk.c` 第 508、509、557、605、634、635、675、676 行、`src/dialog/dialog.c` 第 954、976、1056、1064 行、`src/gfx/blittile.c` 第 299 行）；註解中的 0x140。
5. tests/ 沒有因本設計改名的識別字，不需修改。
6. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `screen_geometry`（`/fd2/gfx`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_display_dialog_scene#3 | 0x140 | 324 | SCREEN_PITCH | 00023aca, 000181c2 | 第 4 個引數：輸出區的列距 |
| param:fd2_blit_rectangle#1 | 0x140 | 92 | SCREEN_PITCH | 00027e21, 000295a3 | 第 2 個引數：目的地列距 |
| param:fd2_blit_rectangle#4 | 0x140 | 71 | SCREEN_WIDTH | 00027b5c, 0002954c | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| param:fd2_blit_rectangle#5 | 0xc8 | 71 | SCREEN_HEIGHT | 00027b57, 00029547 | 第 6 個引數：複製的列數，複製一整個畫面高 |
| param:fd2_blit_rectangle#3 | 0x140 | 49 | SCREEN_PITCH | 00027b61, 00029551 | 第 4 個引數：來源列距 |
| param:fd2_dialog_sprite_blit_normal#2 | 0x140 | 38 | SCREEN_PITCH | 00019bc6, 0002dad2 | 第 3 個引數：目的列距 |
| param:fd2_render_decimal_number_to_buffer#1 | 0x140 | 32 | SCREEN_PITCH | 000180a7, 00031eb1 | 第 2 個引數：目的列距 |
| param:fd2_blit_indexed_sprite#3 | 0x140 | 25 | SCREEN_PITCH | 0002b3a7, 0002b480 | 第 4 個引數：目的列距 |
| param:fd2_rle_blit_sprite#4 | 0x140 | 20 | SCREEN_PITCH | 0002798e, 00029d24 | 第 5 個引數：目的列距 |
| param:fd2_blit_sheet_sprite_at_offset#1 | 0x140 | 18 | SCREEN_PITCH | 0001825d, 00018292 | 第 2 個引數：目的列距 |
| param:fd2_blit_indexed_sprite_rle#1 | 0x140 | 17 | SCREEN_PITCH | 0002f4e8, 0002f527 | 第 2 個引數：目的列距 |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#2 | 0x140 | 9 | SCREEN_PITCH | 0001ea71 | 第 3 個引數：目的列距 |
| param:fd2_cleanup_dialog_sprite_buffer#2 | 0x140 | 9 | SCREEN_PITCH | 0001ea95, 0001667e | 第 3 個引數：目的列距 |
| param:fd2_assemble_dialog_frame_layered#1 | 0x140 | 8 | SCREEN_PITCH | 00016724 | 第 2 個引數：目的列距 |
| param:fd2_step_figani_pose_animation#3 | 0x140 | 6 | SCREEN_PITCH | 00027bc9, 0002b3be | 第 4 個引數：目的列距 |
| param:fd2_blit_24x24_tile_to_battle_grid_position#3 | 0x140 | 5 | SCREEN_PITCH | 0003406b, 00034094 | 第 4 個引數：目的列距 |
| param:fd2_dialog_sprite_blit_mirrored#2 | 0x140 | 5 | SCREEN_PITCH | 00019bad, 00019c13 | 第 3 個引數：目的列距 |
| param:fd2_save_screen_block_to_buffer#5 | 0x140 | 5 | SCREEN_PITCH | 000166e9, 00016740 | 第 6 個引數：來源（畫面）列距 |
| param:fd2_tile_blit_24x24_with_dialog_bg_fill#2 | 0x140 | 5 | SCREEN_PITCH | 0002dc27 | 第 3 個引數：目的列距 |
| expr:INT_ADD | 0x140 | 4 | SCREEN_PITCH | 0001af82, 0001b097, 00022418, 0001f72c | 每處理完一列，列指標前進一個列距 |
| param:fd2_blit_sprite_with_stride_setup#2 | 0x140 | 4 | SCREEN_PITCH | 0002da64 | 第 3 個引數：目的列距 |
| param:fd2_render_number_red_when_full#1 | 0x140 | 4 | SCREEN_PITCH | 0001803f | 第 2 個引數：目的列距 |
| param:fd2_rle_blit_with_palette_remap#4 | 0x140 | 4 | SCREEN_PITCH | 0002b35a, 0002b380 | 第 5 個引數：目的列距 |
| param:?ind#3 | 0x140 | 3 | SCREEN_PITCH | 0002ac11, 0002b0a5, 0002b152 | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距；同一張表的其他呼叫（0x2AC7A 等）在這個位置傳 0x280 |
| param:fd2_slide_panel_step_right_main#1 | 0x140 | 3 | SCREEN_WIDTH | 0001afd2, 0001afd9 | 面板右緣與畫面寬比較、畫面寬減目的欄；同組的 0x1B008 是列距，另列在個別決定 |
| m:g:data_fd2_large_game_state_buffer_ptr | 0x140 | 2 | SCREEN_PITCH | 0002fbfd, 0001f691 | 輸出列指標每列前進一個列距 |
| param:fd2_blit_indexed_sprite_with_alloc#2 | 0x140 | 2 | SCREEN_PITCH | 00016657 | 第 3 個引數：目的列距 |
| param:fd2_blit_money_digit_sprite#1 | 0x140 | 2 | SCREEN_PITCH | 0002d4ce | 第 2 個引數：目的列距 |
| param:fd2_execute_combat_hit_cinematic#4 | 0x140 | 2 | SCREEN_WIDTH | 00029569, 00029c30 | 列距 0x280 的合成工作區中右半邊（第二個畫面）的起點欄：一個畫面寬 |
| param:fd2_render_combatant_hp_bar_proportional#1 | 0x140 | 2 | SCREEN_PITCH | 0001555f, 0001558a | 第 2 個引數：目的列距 |
| param:fd2_render_hp_or_mp_bar_proportional#1 | 0x140 | 2 | SCREEN_PITCH | 00018009, 00018024 | 第 2 個引數：目的列距 |
| param:fd2_slide_panel_down_step#0 | 0xc8 | 2 | SCREEN_HEIGHT | 0001977c, 00019783 | 面板底緣與畫面高比較、畫面高減列位移 |
| param:fd2_slide_panel_up_partial_step#0 | 0xc8 | 2 | SCREEN_HEIGHT | 000183b4, 000183bb | 面板底緣與畫面高比較、畫面高減列位移 |
| param:fd2_tile_blit_24x24_passthrough#2 | 0x140 | 2 | SCREEN_PITCH | 00031f63, 00031fd2 | 第 3 個引數：目的列距 |
| param:memmove#2 | 0x140 | 2 | SCREEN_WIDTH | 000199c8, 00019ca0 | 複製長度：一整列的 byte 數（整個畫面寬） |
| local:fd2_blit_scaled_chapter_pose:out_col | 0x140 | 1 | SCREEN_WIDTH | 0002fc53 | 輸出欄計數的上限 |
| local:fd2_blit_scaled_chapter_pose:out_row | 0xc8 | 1 | SCREEN_HEIGHT | 0002fc07 | 輸出列計數的上限 |
| local:fd2_execute_special_attack_skill:pAnimWorkBuf2\|ret:malloc | 0x140 | 1 | SCREEN_WIDTH | 00027b77 | 列距 0x280 的合成工作區中右半邊的起點欄：一個畫面寬 |
| local:fd2_text_dialog_typewriter_loop:iVar4 | 0xc8 | 1 | SCREEN_HEIGHT | 00019cd6 | 列索引的上限 |
| local:fd2_text_dialog_typewriter_loop:scanline_or_pace | 0xc8 | 1 | SCREEN_HEIGHT | 00019a01 | 列索引的上限 |
| m:f:runtime_char.hp_max | 0x140 | 1 | - | 00023ab2, 00023ab6 | → consts_ch16_rule 第 16 章結尾招募蜜蒂的 HP 上限門檻（第 0 個角色的 hp_max 大於等於 320），是遊戲規則數值，與畫面無關 |
| param:fd2_blit_buffer_with_per_row_offset#0 | 0x140 | 1 | SCREEN_PITCH | 0004ebbc | 來源列基底每列前進一個列距 |
| param:fd2_paint_char_sprite_at_world_with_mode#1 | 0x140 | 1 | SCREEN_PITCH | 0001ea4f | 第 2 個引數：目的列距 |
| param:fd2_render_combat_hp_bar_segments#1 | 0x140 | 1 | SCREEN_PITCH | 0001e943 | 第 2 個引數：目的列距 |
| param:fd2_render_mini_char_status_panel#1 | 0x140 | 1 | SCREEN_PITCH | 0002a2d5 | 第 2 個引數：目的列距 |
| param:fd2_render_party_status_overview_content#1 | 0x140 | 1 | SCREEN_PITCH | 0001b282 | 第 2 個引數：目的列距（同函式 0x1B339 的呼叫在這個位置傳 0x1C8） |
| param:fd2_scroll_buffer_block_with_wrap#0 | 0x140 | 1 | SCREEN_PITCH | 0004e824 | MUL 的被乘數：n 列乘列距 |
| param:fd2_slide_panel_step_bottom_main#0 | 0x140 | 1 | SCREEN_PITCH | 0001b135 | 來源指標每列前進一個列距 |
| param:fd2_slide_panel_step_bottom_main#1 | 0xc8 | 1 | SCREEN_HEIGHT | 0001b0fa | 面板底緣與畫面高比較 |
| param:fd2_slide_panel_step_bottom_main#1 | 0x140 | 1 | SCREEN_PITCH | 0001b13b | 目的位移每列前進一個列距 |
| param:fd2_slide_panel_step_bottom_small#0 | 0x140 | 1 | SCREEN_PITCH | 0001b1d1 | 來源指標每列前進一個列距 |
| param:fd2_slide_panel_step_bottom_small#1 | 0xc8 | 1 | SCREEN_HEIGHT | 0001b196 | 面板底緣與畫面高比較 |
| param:fd2_slide_panel_step_bottom_small#1 | 0x140 | 1 | SCREEN_PITCH | 0001b1d7 | 目的位移每列前進一個列距 |
| param:fd2_slide_panel_step_left_main#1 | 0x140 | 1 | SCREEN_PITCH | 0001af88 | 目的位移每列前進一個列距 |
| param:fd2_slide_panel_step_right_main#0 | 0x140 | 1 | SCREEN_PITCH | 0001b002 | 來源指標每列前進一個列距 |
| param:fd2_slide_panel_step_top_small#1 | 0x140 | 1 | SCREEN_PITCH | 0001b09d | 目的位移每列前進一個列距 |
| param:fd2_tile_blit_24x24_dimmed_grayscale#2 | 0x140 | 1 | SCREEN_PITCH | 00031fef | 第 3 個引數：目的列距 |
| ret:malloc | 0x140 | 1 | SCREEN_WIDTH | 00027db0 | 列距 0x280 的合成工作區中右半邊的起點欄：一個畫面寬 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001b008:1 | SCREEN_PITCH | ADD EBX,0x140：目的位移每列前進一個列距；同組另兩筆是畫面寬 |
| D:0001b102:1 | SCREEN_HEIGHT | LEA EBP,[EAX−0xC8]：目的列減畫面高，與 0x1B0FA 的比較是同一個常數；候選原在 rest_anim_aniwalk |
| D:0001b19e:1 | SCREEN_HEIGHT | LEA EBP,[EAX−0xC8]：目的列減畫面高，與 0x1B196 的比較是同一個常數；候選原在 rest_anim_aniwalk |
| D:000292bc:1 | SCREEN_WIDTH | LEA EBX,[EDI+0x140]：合成工作區右半邊的起點欄，與 0x29569 同義；候選原在 rest_anim_anicine |
| D:00029309:1 | SCREEN_WIDTH | LEA EBX,[EDI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anicine |
| D:00029d92:1 | SCREEN_WIDTH | LEA EDX,[EDI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| D:00029e59:1 | SCREEN_WIDTH | LEA EDI,[EBP+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| D:0002ab5f:1 | SCREEN_WIDTH | LEA EBX,[ESI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| D:0002abb7:1 | SCREEN_WIDTH | LEA EBX,[ESI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| D:0002b29f:1 | SCREEN_WIDTH | LEA EBX,[ESI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000100d4:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000104a5:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:000104c6:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:000104ef:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001059d:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00011d2c:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00011fae:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00012f48:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00013111:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001325a:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000133b2:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001379a:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00014082:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000140d8:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001555f:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001558a:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000161ee:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:000162d3:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001658a:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001659b:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00016657:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001667e:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:000166e9:0 | SCREEN_PITCH | 第 6 個引數：來源（畫面）列距 |
| I:00016724:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00016740:0 | SCREEN_PITCH | 第 6 個引數：來源（畫面）列距 |
| I:0001676a:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00016786:0 | SCREEN_PITCH | 第 6 個引數：來源（畫面）列距 |
| I:000167b0:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000167cc:0 | SCREEN_PITCH | 第 6 個引數：來源（畫面）列距 |
| I:000167f6:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00016812:0 | SCREEN_PITCH | 第 6 個引數：來源（畫面）列距 |
| I:0001683c:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00016b5f:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00016b89:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00016c1a:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00016c39:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00016cd8:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00016d3b:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00016dba:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00017020:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00017075:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001717c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000171e7:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001723c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00017566:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000177ae:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001796b:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00017c1f:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00017f42:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00017f53:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00017f75:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00017f96:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00018009:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018024:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001803f:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018057:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018072:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001808a:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000180a7:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000180c4:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000180e1:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001810e:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001813b:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018158:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018185:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000181a1:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000181c2:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000181ef:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00018220:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001825d:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018292:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000183b4:1 | SCREEN_HEIGHT | 面板底緣與畫面高比較、畫面高減列位移 |
| I:000183bb:1 | SCREEN_HEIGHT | 面板底緣與畫面高比較、畫面高減列位移 |
| I:00018516:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018557:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000185d0:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000185e7:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001860a:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018635:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018666:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001869b:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000186b7:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00018c4e:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00019139:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00019157:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000191fc:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001921a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000192af:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001938d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000193e4:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001941d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00019449:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00019466:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00019490:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000194ad:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001953a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000195e9:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00019688:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001977c:1 | SCREEN_HEIGHT | 面板底緣與畫面高比較、畫面高減列位移 |
| I:00019783:1 | SCREEN_HEIGHT | 面板底緣與畫面高比較、畫面高減列位移 |
| I:000198e9:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000199c8:0 | SCREEN_WIDTH | 複製長度：一整列的 byte 數（整個畫面寬） |
| I:00019a01:1 | SCREEN_HEIGHT | 列索引的上限 |
| I:00019adc:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00019bad:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00019bc6:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00019c13:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00019c2c:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00019ca0:0 | SCREEN_WIDTH | 複製長度：一整列的 byte 數（整個畫面寬） |
| I:00019cd6:1 | SCREEN_HEIGHT | 列索引的上限 |
| I:00019d4a:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00019f31:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001a146:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001a164:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001a1c1:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001a216:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001a272:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001a2c7:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001a3bc:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001a49e:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001a624:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001a645:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001a66e:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001a71c:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001a90b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001a9dc:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001aa93:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001ab43:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001ab84:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001abc2:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001ac38:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001acad:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001af82:1 | SCREEN_PITCH | 每處理完一列，列指標前進一個列距 |
| I:0001af88:1 | SCREEN_PITCH | 目的位移每列前進一個列距 |
| I:0001afd2:1 | SCREEN_WIDTH | 面板右緣與畫面寬比較、畫面寬減目的欄；同組的 0x1B008 是列距，另列在個別決定 |
| I:0001afd9:1 | SCREEN_WIDTH | 面板右緣與畫面寬比較、畫面寬減目的欄；同組的 0x1B008 是列距，另列在個別決定 |
| I:0001b002:1 | SCREEN_PITCH | 來源指標每列前進一個列距 |
| I:0001b008:1 | SCREEN_PITCH | ADD EBX,0x140：目的位移每列前進一個列距；同組另兩筆是畫面寬 |
| I:0001b097:1 | SCREEN_PITCH | 每處理完一列，列指標前進一個列距 |
| I:0001b09d:1 | SCREEN_PITCH | 目的位移每列前進一個列距 |
| I:0001b0fa:1 | SCREEN_HEIGHT | 面板底緣與畫面高比較 |
| D:0001b102:1 | SCREEN_HEIGHT | LEA EBP,[EAX−0xC8]：目的列減畫面高，與 0x1B0FA 的比較是同一個常數；候選原在 rest_anim_aniwalk |
| I:0001b135:1 | SCREEN_PITCH | 來源指標每列前進一個列距 |
| I:0001b13b:1 | SCREEN_PITCH | 目的位移每列前進一個列距 |
| I:0001b196:1 | SCREEN_HEIGHT | 面板底緣與畫面高比較 |
| D:0001b19e:1 | SCREEN_HEIGHT | LEA EBP,[EAX−0xC8]：目的列減畫面高，與 0x1B196 的比較是同一個常數；候選原在 rest_anim_aniwalk |
| I:0001b1d1:1 | SCREEN_PITCH | 來源指標每列前進一個列距 |
| I:0001b1d7:1 | SCREEN_PITCH | 目的位移每列前進一個列距 |
| I:0001b26e:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001b282:0 | SCREEN_PITCH | 第 2 個引數：目的列距（同函式 0x1B339 的呼叫在這個位置傳 0x1C8） |
| I:0001b36b:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001c435:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001c46b:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001c4a6:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001c631:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001cb2b:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001cb5d:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001cd7f:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001ced2:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001cf21:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001cf5a:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001cf90:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001dc8c:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001ddf6:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001de63:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001dfc8:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001e342:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001e3af:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001e431:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001e57f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0001e943:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001ea4f:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001ea71:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001ea95:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001eb74:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001eba4:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001ebcd:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001ebed:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001f27c:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001f2a2:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001f35e:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001f384:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0001f4b3:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001f691:1 | SCREEN_PITCH | 輸出列指標每列前進一個列距 |
| I:0001f72c:1 | SCREEN_PITCH | 每處理完一列，列指標前進一個列距 |
| I:0001f794:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0001f7e3:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0001f7e8:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0001f7ed:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0001f805:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001f93d:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0001fa39:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0001fa95:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0001fa9a:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0001fa9f:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0001fab1:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001faf0:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0001faf5:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0001fafa:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0001fb00:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0001fd40:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001ff99:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001ffc8:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0001fff7:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000207bb:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00020803:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000208aa:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000209b0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00020bd0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00020c4a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000216e2:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002176f:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002197c:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00021d31:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00021f6e:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00022002:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00022418:1 | SCREEN_PITCH | 每處理完一列，列指標前進一個列距 |
| I:0002251c:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00022618:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000226c3:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00022eab:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00022ed1:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00022f0d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00022f80:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00022fb6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023007:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002304f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000230bd:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023146:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023193:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000231d3:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023261:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000232d7:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002336d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000233a0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023513:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002354e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023715:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023750:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000237a7:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023840:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023871:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000238b6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023957:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023992:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000239e2:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023ab6:1 | - | → consts_ch16_rule 第 16 章結尾招募蜜蒂的 HP 上限門檻（第 0 個角色的 hp_max 大於等於 320），是遊戲規則數值，與畫面無關 |
| I:00023aca:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023b05:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023b2e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023bac:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023c19:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023c74:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023ca5:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023d4e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023d89:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023dc4:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023dff:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023e55:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023f90:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00023fcb:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002402c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024067:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000240a2:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000240d3:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024170:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024239:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024274:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000242af:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000242db:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000242f6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024389:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:000243b7:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002445d:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00024527:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024558:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024595:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000246e9:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000247d8:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024808:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024851:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024896:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000248cb:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002490f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024945:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024997:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000249e3:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024af3:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024bba:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00024c3a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024c9b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024e09:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024e50:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024f26:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024f6c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024fa7:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00024fed:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025028:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025156:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000251a4:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000251df:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025226:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025259:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025355:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025390:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000253cb:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025434:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002547b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000254a4:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000254e9:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002554a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000255b3:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002561c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000256c5:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000257c9:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025804:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002590f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00025956:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002798e:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:000279a5:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:00027b57:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00027b5c:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00027b61:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00027b77:1 | SCREEN_WIDTH | 列距 0x280 的合成工作區中右半邊的起點欄：一個畫面寬 |
| I:00027bc9:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00027d8e:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00027d93:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00027d98:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00027db0:1 | SCREEN_WIDTH | 列距 0x280 的合成工作區中右半邊的起點欄：一個畫面寬 |
| I:00027e11:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00027e16:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00027e21:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000280b8:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002819f:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:000281a4:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:000281a9:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:000281d8:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:000281dd:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:000281e8:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00028211:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00028216:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002821b:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00028247:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002824c:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00028257:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00028288:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:000282ec:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:000282fc:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00028301:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00028306:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002830c:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002839f:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:000283bc:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:000283c1:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:000283c6:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:000283cc:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000288b3:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:000288fd:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00028902:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00028907:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00028910:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00028920:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00028930:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00028935:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002893a:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00028940:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00028d38:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:00028e1d:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:00028f37:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00028f3c:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00028f41:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00028f9f:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00028fa4:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00028faf:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000291d7:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:000291dc:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:000291e7:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00029211:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029216:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002921b:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002925a:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:00029287:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:000292ad:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:000292b2:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| D:000292bc:1 | SCREEN_WIDTH | LEA EBX,[EDI+0x140]：合成工作區右半邊的起點欄，與 0x29569 同義；候選原在 rest_anim_anicine |
| I:000292c3:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:000292f1:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:000292f6:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:000292fb:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| D:00029309:1 | SCREEN_WIDTH | LEA EBX,[EDI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anicine |
| I:00029547:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002954c:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029551:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00029569:1 | SCREEN_WIDTH | 列距 0x280 的合成工作區中右半邊（第二個畫面）的起點欄：一個畫面寬 |
| I:00029590:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029595:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:000295a3:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00029627:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002962c:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029631:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00029669:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002966e:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002967f:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00029854:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029859:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029870:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00029a62:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029a67:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029a6c:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00029b95:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029b9a:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029b9f:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00029c0e:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029c13:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029c18:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00029c30:1 | SCREEN_WIDTH | 列距 0x280 的合成工作區中右半邊（第二個畫面）的起點欄：一個畫面寬 |
| I:00029cd1:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029cd6:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029ce8:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00029d24:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:00029d4d:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029d52:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029d57:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| D:00029d92:1 | SCREEN_WIDTH | LEA EDX,[EDI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| I:00029dbb:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029dc0:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029dd2:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00029e2f:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029e34:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029e46:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| D:00029e59:1 | SCREEN_WIDTH | LEA EDI,[EBP+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| I:00029e89:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:00029ea4:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:00029ed3:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029ed8:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029edd:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:00029f3d:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:00029f42:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:00029f54:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002a2d5:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002a423:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002a428:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002a433:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002a510:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002a515:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002a520:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002a667:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002a66c:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002a67a:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002a9a4:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| D:0002ab5f:1 | SCREEN_WIDTH | LEA EBX,[ESI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| I:0002ab74:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002ab79:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002ab84:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002ab9c:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002aba1:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002aba6:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| D:0002abb7:1 | SCREEN_WIDTH | LEA EBX,[ESI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| I:0002ac11:0 | SCREEN_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距；同一張表的其他呼叫（0x2AC7A 等）在這個位置傳 0x280 |
| I:0002ac98:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002ac9d:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002aca8:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002acce:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002acd3:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002acd8:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002ad61:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002ad66:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002ad6b:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002af97:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002af9c:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002afb0:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002aff1:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002aff6:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002affb:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002b0a5:0 | SCREEN_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距；同一張表的其他呼叫（0x2AC7A 等）在這個位置傳 0x280 |
| I:0002b152:0 | SCREEN_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距；同一張表的其他呼叫（0x2AC7A 等）在這個位置傳 0x280 |
| I:0002b1c0:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b1c5:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b1d0:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002b1f6:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b1fb:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b200:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002b284:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b289:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b28e:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| D:0002b29f:1 | SCREEN_WIDTH | LEA EBX,[ESI+0x140]：合成工作區右半邊的起點欄；候選原在 rest_anim_anispell |
| I:0002b2e4:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b2e9:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b2f4:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002b319:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b31e:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b323:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002b32f:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002b35a:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002b380:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002b3a7:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002b3be:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002b3d2:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b3d7:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b3dc:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002b3e2:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002b412:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b417:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b41c:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002b428:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002b438:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002b459:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002b480:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002b497:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002b4ab:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b4b0:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b4b5:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002b4bb:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002b78c:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002b7a8:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002b7ec:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002b803:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002b819:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b81e:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b823:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002b829:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002b92e:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002b933:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002b938:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002b941:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002b961:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002b987:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002baf5:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002bafa:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002bb05:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002bb31:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002bb36:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002bb3b:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002bb5c:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002bb61:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002bb66:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002bc02:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002bc07:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002bc12:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002bc41:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002bc46:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002bc4b:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002bc6c:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002bc71:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002bc76:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002bd8d:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002bdfc:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002bee2:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002bf6a:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002bf6f:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002bf80:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002bf9c:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002bfa1:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002bfa6:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c03a:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c04d:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c05e:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c063:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c068:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c06e:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002c0f6:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c11d:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c13e:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c143:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c148:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c14e:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002c1d5:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002c2d8:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c36e:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002c3c9:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002c474:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002c4c7:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c4cc:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c4d1:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c4e7:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002c5af:0 | SCREEN_PITCH | 第 5 個引數：目的列距 |
| I:0002c67d:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c692:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c697:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c69c:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c6a5:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002c6b3:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c6c7:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c6cc:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c6d1:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c6d7:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002c70d:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c712:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c717:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c720:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002c730:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c743:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c748:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c74d:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c753:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002c7be:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002c80d:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002c823:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:0002c844:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002c86d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002c89a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002c8c3:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002c906:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002c924:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c929:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c92e:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c934:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002c970:0 | SCREEN_HEIGHT | 第 6 個引數：複製的列數，複製一整個畫面高 |
| I:0002c975:0 | SCREEN_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個畫面寬 |
| I:0002c97a:0 | SCREEN_PITCH | 第 4 個引數：來源列距 |
| I:0002c983:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002cc40:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002d07c:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:0002d0e8:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002d4ce:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002d5f7:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002d75f:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002d784:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002d8d7:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002da64:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002dad2:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002dae2:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002db20:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002db40:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002db67:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002db77:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002dbb5:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002dbc5:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002dc27:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002dcb0:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002dcf1:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002dd72:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002dd89:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002ddac:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002ddd7:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002de08:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002de45:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002de63:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002de91:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002dedd:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002e137:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002e3af:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002e3f2:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002e40f:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002e421:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002e444:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002e47e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002e57f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002e5b8:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002e741:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002e962:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002eaf0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002eb91:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002eca2:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002ece7:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002ed38:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002ed68:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002ed84:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002eda3:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002edd3:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002ee06:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002ee22:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002ee5c:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002ee8c:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002eeab:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002eec7:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002eee9:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002ef17:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002ef33:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002ef4f:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0002ef6e:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002f175:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002f273:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002f2e0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002f3b2:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002f432:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002f4e8:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002f527:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002f581:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002f619:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002f6cf:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002f7fd:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002f95f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002f9b6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002fa9e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002fb3f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002fbfd:1 | SCREEN_PITCH | 輸出列指標每列前進一個列距 |
| I:0002fc07:1 | SCREEN_HEIGHT | 輸出列計數的上限 |
| I:0002fc53:1 | SCREEN_WIDTH | 輸出欄計數的上限 |
| I:0002fcc9:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:0002fd0a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002fdd0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002fe1e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002fe79:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0002feb6:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000301a7:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000302e5:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000303eb:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030466:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000304ac:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003050c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030532:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000305d7:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00030773:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000307b1:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:000307ce:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:000307e0:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00030803:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00030828:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000308ef:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003092c:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00030a91:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030ace:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030afb:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030b27:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00030b68:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00030bde:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00030cc1:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00030e00:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030e56:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030f02:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030f53:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00030fb1:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00030fd4:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00031065:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000310a6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000310d6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00031118:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00031190:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:0003127b:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:000313c9:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003141f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000314c6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00031661:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00031722:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00031967:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00031987:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:000319aa:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00031d53:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00031e2d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00031eb1:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00031ee6:0 | SCREEN_PITCH | 第 2 個引數：目的列距 |
| I:00031f63:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00031fd2:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00031fef:0 | SCREEN_PITCH | 第 3 個引數：目的列距 |
| I:00032370:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000323b9:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003243b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032476:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000324b1:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000324ec:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032574:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000325af:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000325ea:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032631:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003266c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000326b1:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000326ec:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032727:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032762:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003279d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003285c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000328da:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032940:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032adc:0 | SCREEN_PITCH | 第 2 個引數：目的地列距 |
| I:00032d54:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032da9:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032e12:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032e7b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032ec1:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032f29:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032f64:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032fa1:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00032fe4:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033038:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033065:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000330da:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033121:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033185:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000331fa:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003324b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000332c5:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033300:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033383:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000333d4:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003345a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033506:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003353b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033578:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000335f6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003363d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003374f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003378c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000337bd:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000337ee:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000338a0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000338e0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000339b2:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033a85:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033ae0:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033b23:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033b59:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033b80:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033bdf:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033c39:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033c8c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033d6b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033df6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033e2b:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033e6e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033ee3:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00033f0f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003406b:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00034094:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:000340bf:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:000340f3:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00034124:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00034236:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034294:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034301:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034369:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000343d1:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034407:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003447f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034523:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034586:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000345c6:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003461d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000346b7:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000346ed:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034743:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034792:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000347c8:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000347fe:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034869:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000348bd:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034913:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034977:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034a53:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034afd:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034b2e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034c03:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034c35:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034ce3:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034dbc:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034e17:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034e6c:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034ea8:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034f19:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034f63:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00034fab:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035016:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003504e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035080:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000350ed:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000351ab:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035250:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000352d1:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035338:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035415:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000354be:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003555d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000355d2:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035717:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035767:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000357a9:0 | SCREEN_PITCH | 第 4 個引數：目的列距 |
| I:00035805:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003590e:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003596f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:000359df:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035a14:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035a5f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035a94:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035b2a:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035b8d:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035cd5:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035d15:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035db2:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035e30:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:00035fb5:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0003609f:0 | SCREEN_PITCH | 第 4 個引數：輸出區的列距 |
| I:0004e824:1 | SCREEN_PITCH | MUL 的被乘數：n 列乘列距 |
| I:0004ebbc:1 | SCREEN_PITCH | 來源列基底每列前進一個列距 |
