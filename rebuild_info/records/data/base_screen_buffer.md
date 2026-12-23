# base_screen_buffer
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

新增一組列舉常數 `enum screen_memory` 與一個帶參數的巨集 `PIXEL_ADDR`，放在 `src/include/gfx.h`（src/gfx/ 子系統；Ghidra 型別放 `/fd2/gfx`），緊接在 `enum screen_geometry` 之後。這是基礎詞彙：之後的單位寫 VGA 畫面上的位址、與畫面同尺寸的緩衝區大小時都引用這些名稱，不另取同義的名稱。

| 名稱 | 值 | 意義 |
| --- | --- | --- |
| SCREEN_BASE | 0xA0000 | VGA mode 13h 顯示記憶體的線性位址，也就是畫面第 0 列第 0 欄那個像素的位址。程式直接讀寫這個位址，沒有經過任何全域指標 |
| SCREEN_SIZE | SCREEN_WIDTH * SCREEN_HEIGHT（0xFA00 = 64000） | 一個 320×200 畫面的 byte 數。用在配置與畫面同尺寸的緩衝區（malloc）、整個畫面的複製（memmove）與填滿（memset）、ANI 解碼器每個區塊輸出的 byte 數 |
| PIXEL_ADDR(base, pitch, x, y) | ((base) + (y) * (pitch) + (x)) | 起點是 base、列距是 pitch 的緩衝區中第 y 列第 x 欄的位址（`src_conventions.md`「畫面位址」規定的寫法）。四個引數都是常數時編譯器摺成一個立即數 |

名稱的取法：

- 沿用 base_screen_dimensions 已定的 `SCREEN_` 前綴（SCREEN_WIDTH、SCREEN_HEIGHT、SCREEN_PITCH），基底叫 SCREEN_BASE，與 SCREEN_PITCH 成對，像素位址寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`。
- SCREEN_SIZE 的值寫成 `SCREEN_WIDTH * SCREEN_HEIGHT`，表明它必然等於寬乘高（base_screen_dimensions 交來的事項）。它是「一個畫面有幾個 byte」，不只用在 VGA 畫面本身：同一個值也是每個與畫面同尺寸的離屏緩衝區（背景快照、合成緩衝區、滑動動畫工作區、背景圖緩衝區）的大小，這些緩衝區都以 malloc(0xFA00) 配置、以 0xFA00 為長度與畫面互相整塊複製，所以共用一個名稱，不為每個緩衝區各取一個同值的名稱。
- 兩個常數放在新的 `enum screen_memory`，不併進 `enum screen_geometry`：前者是記憶體位址與 byte 數，後者是像素幾何。

每一組的寫法依「這個位置在被呼叫函式中的角色」決定：

- 值 0xA0000（399 筆候選加 1 筆候選外的紀錄）：全部是 VGA 畫面的基底位址，寫 SCREEN_BASE。出現的角色有四種，意義相同：
  - 繪製函式的「目的緩衝區基底」引數（`fd2_display_dialog_scene` 第 3 個引數、`fd2_blit_rectangle` 第 1 個引數、各個精靈／清單／面板繪製函式的目的基底引數）：直接畫到畫面上。
  - 來源（`memmove` 第 2 個引數、`fd2_blit_rectangle` 第 3 個引數、`fd2_save_screen_block_to_buffer` 第 4 個引數）：把目前畫面複製到緩衝區。
  - `memmove`、`memset` 的目的：整個畫面的複製與清除。
  - 位址運算的被加數：0x161F4、0x162D9、0x16564 `MOV reg,0xA0000` 接 `ADD reg,[0x53C67]`（基底加肖像位置位移 `data_fd2_dialog_active_portrait_blit_offset`）；0x1E958 `ADD EAX,0xA0000`（列位移加基底，再加面板 x 與 7）；0x1F713 `LEA EBX,[EAX+0xA0000]`（y × 0x140 加基底）。
- 值 0xFA00（173 筆）：全部是一個畫面的 byte 數，寫 SCREEN_SIZE。角色是 `malloc` 的大小、`memmove` 與 `memset` 的長度，以及 `fd2_ani_decoder_set_target_buffer` 第 1 個引數。

裁決的幾處：

- `fd2_ani_decoder_set_target_buffer` 第 1 個引數 0xFA00（0x20485）：第 1 階段的說明寫成「解碼輸出寬度」，src/ 的參數名是 `width`，定義處的註解寫成「Row stride in bytes」。asm 顯示它是每個區塊寫出的 byte 數：0x36C80-0x36C84 把它的低 16 bit 存到 0x52760，區塊處理函式 0x36B96-0x36BAF 以 MOVZX 讀出後當 `REP STOSD`／`REP STOSB` 的總長度，從 0x52762 的目的基底（唯一呼叫者傳 0xA0000）起填滿；0x36BB2-0x36BCB 以同一個長度做 `REP MOVSD`／`REP MOVSB`。目的基底是畫面、長度是 0xFA00，所以它是整個畫面的 byte 數，寫 SCREEN_SIZE，不是寬也不是列距。
- `fd2_play_ani_file_animation_sequence` 的 malloc(0xFA00)（0x2046E）：配置的區塊（0x20478 存進 ESI、0x2047D 存進 EBP）是讀 ANI.DAT 畫格資料的緩衝區，不是畫面的複本。逐字複製的區塊（0x36BB2-0x36BCB）從畫格資料一次複製 0xFA00 byte 到畫面，所以畫格資料緩衝區以一個畫面的 byte 數配置；這一點是由複製長度推得的推論，asm 沒有別的證據說明這個大小的來歷。寫 SCREEN_SIZE。
- 0x16564（`fd2_paint_portrait_to_dialog_area`）：`MOV EBX,0xA0000`、0x16569 `ADD EBX,[0x53C67]` 之後，兩條路徑（0x16590 與 0x165A1）都推入 EBX 當繪製函式的第 1 個引數。src/ 在位移等於 0x9017 的那條路徑直接寫成字面值 `0xa9017`（`src/gfx/rndstat.c` 第 42 行），值相等但寫法與 asm 不同；這筆紀錄的寫法是 SCREEN_BASE，src/ 那一行的改寫見「交出的事項」。
- 0x1E958（`fd2_animate_combat_hit_with_hp_drain`，沒有用途資訊的 1 筆）：0x1E948-0x1E955 算 (面板 y + 6) × 0x140，0x1E958 `ADD EAX,0xA0000`、0x1E95D `ADD EAX,[ESI]`（面板 x）、0x1E95F `ADD EAX,7`，0x1E962 推入當 `fd2_render_combat_hp_bar_segments` 的第 1 個引數。0xA0000 是畫面基底，寫 SCREEN_BASE；6 與 7 是 HP 條在面板內的位置，寫 `COMBAT_PANEL_HP_BAR_Y`、`COMBAT_PANEL_HP_BAR_X`（rest_gfx_rndscene）。
- 0x1F713（`fd2_fill_screen_rect_with_byte`，`LEA` 位移，原本是 rest_gfx_blitspr 的候選）：值本身就是畫面基底，由本單位認領，寫 SCREEN_BASE。

本單位只為「值本身就是 0xA0000 或 0xFA00」的紀錄具名。含有畫面基底的合成位址（例如 0x14087 的 0xA0504、0x2F4ED 的 0xA38E9）屬於各自的單位，見「後續事項」與「交出的事項」。

## 型別、長度、邊界與依據

- 兩個常數都是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這個 enum，所以沒有 `/* enum screen_memory */` 註記，也不影響任何版面。enum 常數在這些用法中編成立即數，與原本的字面值產生相同的指令（`PUSH 0xA0000`、`PUSH 0xFA00`、`MOV reg,0xA0000`、`ADD EAX,0xA0000`、`LEA EBX,[EAX+0xA0000]`），FD2.EXE 不變。`PIXEL_ADDR` 是帶參數的巨集，本單位的套用清單不使用它，加進 header 不產生任何程式碼。
- 基底 0xA0000：0x235A8 `PUSH 0xA0000` 是 0x235AD `CALL memset` 的第 1 個引數（目的），同一個呼叫的長度是 0x235A1 `PUSH 0xFA00`；0x2D69E `PUSH 0xA0000` 是 0x2D6A4 `CALL memmove` 的第 2 個引數（來源），0x2D70E 是 0x2D713 `CALL memmove` 的第 1 個引數（目的）；0x22F12 `PUSH 0xA0000` 是 0x22F1F `CALL fd2_display_dialog_scene` 的第 3 個引數，callee 在 0x15FB1 `MOV EBP,[ESP+0x40]` 讀出當文字繪製的起點；0x29CED 是 0x29CF2 `CALL fd2_blit_rectangle` 的第 1 個引數（目的），0x27B66 是 0x27B7D 同一函式的第 3 個引數（來源）。
- 畫面的 byte 數 0xFA00 = 0x140 × 0xC8：0x2D688 `PUSH 0xFA00` 接 0x2D68D `CALL malloc`，配置的區塊在 0x2D699-0x2D6A4 以長度 0xFA00 從 0xA0000 整塊複製進來；0x29D0F `PUSH 0xFA00` 是 0x29D1A `CALL memset` 的長度。與畫面同尺寸的緩衝區和畫面之間都以這個長度整塊複製（0x2D703-0x2D713）。
- 0xFA00 放得進 16 bit 無號數：`fd2_ani_decoder_set_target_buffer` 只讀第 1 個引數的低 16 bit（0x36C80 `MOV AX,[EBP+8]`）、以 MOVZX 讀回（0x36B96、0x36BB2），0xFA00 不會被截斷或符號擴展。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 沒有內容）。別的單位交給本單位的事項：

1. base_screen_dimensions「交出的事項」：畫面的 byte 數 0xFA00 等於 SCREEN_WIDTH × SCREEN_HEIGHT（0x1B1F7、0x2FBDB），定義時以這兩個名稱組成。結論：照做，SCREEN_SIZE 的值寫成 `SCREEN_WIDTH * SCREEN_HEIGHT`；0x1B1F7（malloc 的大小）與 0x2FBDB（memset 的長度）都是本單位認領的紀錄，寫 SCREEN_SIZE。
2. base_screen_dimensions「交出的事項」：VGA 畫面上的像素位址（0x14087 的 0xA0504、0x2F4ED 的 0xA38E9）以 `PIXEL_ADDR(基底, SCREEN_PITCH, x, y)` 表示。結論：0x14087 是 `PUSH 0xA0504`（0x1408C `CALL fd2_blit_rectangle` 的第 1 個引數），0x2F4ED 是 `PUSH 0xA38E9`（0x2F4F2 `CALL fd2_blit_indexed_sprite_rle` 的第 1 個引數），兩者的值都不是 0xA0000，不是本單位的候選，分別是 param_fd2_blit_rectangle 與 param_fd2_blit_indexed_sprite_rle 的紀錄。本單位提供基底名稱 SCREEN_BASE 與巨集 `PIXEL_ADDR`，這類合成位址由持有紀錄的單位寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`，見「交出的事項」。

## 重大翻案

- ANI 解碼器的第一個設定值（存在 0x52760）不是「列距」也不是「寬度」，而是每個區塊要寫出的 byte 數；唯一的呼叫者傳整個畫面的 byte 數 0xFA00。src/ 的參數名 `width` 與 `src/anim/anidec.c` 的註解「Row stride in bytes」、第 1 階段紀錄的「解碼輸出寬度」都與 asm 不符（0x36C80-0x36C84、0x36B96-0x36BAF、0x36BB2-0x36BCB、0x20485）。

## 交出的事項

- rest_gfx_blitspr：D:0001f713:1（0x1F713 `LEA EBX,[EAX+0xA0000]`）原本是這個單位的候選，值本身就是畫面基底，已由本單位認領（個別決定，SCREEN_BASE），這個單位不必再處理。
- 持有合成畫面位址紀錄的單位（例如 param_fd2_blit_rectangle 的 0x14087 `PUSH 0xA0504`、param_fd2_blit_indexed_sprite_rle 的 0x2F4ED `PUSH 0xA38E9`）：這類立即數寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`，拆不出 x、y 時寫成 `SCREEN_BASE + 具名位移`；`PIXEL_ADDR` 由本單位定義在 `src/include/gfx.h`。引數不是常數時，巨集展開的運算順序（基底、列、欄）可能與原本的運算式不同，改寫後要以驗證關卡確認 FD2.EXE 不變。
- 持有 0x1E94B（`ADD EDX,6`）與 0x1E95F（`ADD EAX,7`）紀錄的單位：`fd2_animate_combat_hit_with_hp_drain` 的 HP 條位址是 SCREEN_BASE 加 (面板 y + 6) × SCREEN_PITCH 加面板 x 加 7（0x1E948-0x1E962）；本單位只把 src/ 的 `0xa0007` 拆成 `(SCREEN_BASE + 7)`，6 與 7 的命名由持有紀錄的單位決定。
- 持有 0x1657E（`CMP dword ptr [0x53C67],0x9017`）紀錄的單位與逐函式改寫：`src/gfx/rndstat.c` 第 42 行 `fd2_dialog_sprite_blit_mirrored(0xa9017, ...)` 在 asm 中推入的是 EBX，也就是 0x16564-0x16569 算出的 0xA0000 加 [0x53C67]（0x165A1）；src/ 應寫成 `data_fd2_dialog_active_portrait_blit_offset + SCREEN_BASE`。這會改變產生的程式碼，本單位的套用清單不改它。
- 持有全域 0x52760（`data_fd2_animation_ani_decoder_target_width`）與 `fd2_ani_decoder_set_target_buffer` 參數紀錄的單位（params_anim_anidec）：這個全域與第 1 個參數是每個區塊輸出的 byte 數，不是寬度或列距（見「重大翻案」）；全域名稱、參數名 `width` 與 `src/anim/anidec.c` 的註解要依此改正。
- src/ 註解中提到 0xA0000、64000 的文字（約 130 行）本單位不改；逐函式改寫到該函式時改成引用 SCREEN_BASE、SCREEN_SIZE。

## 套用

src/ 修改只把字面值換成常數名，FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準。

1. `src/include/gfx.h`：在 `enum screen_geometry { ... };` 之後、`/* VGA DAC palette: ...` 那段註解之前加入（前後各空一行）：

```c
/* VGA mode 13h video memory. SCREEN_BASE is the linear address of the visible
 * screen (pixel 0,0); the game reads and writes it directly. SCREEN_SIZE is
 * the byte count of one 320x200 screen: the size of every screen-sized
 * off-screen buffer and the length of every whole-screen copy or fill. */
enum screen_memory {
    SCREEN_BASE = 0xA0000,                      /* linear address of the VGA screen */
    SCREEN_SIZE = SCREEN_WIDTH * SCREEN_HEIGHT  /* 0xFA00 = 64000 bytes */
};

/* Linear address of the pixel at column x of row y in a buffer that starts at
 * base and whose rows are pitch bytes apart, e.g.
 * PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y). */
#define PIXEL_ADDR(base, pitch, x, y) ((base) + (y) * (pitch) + (x))
```

2. 字面值換成常數名（規則式，不需判斷）：在 `src/` 全部 `.c` 檔的程式碼中（不含註解與字串），
   - 每個正好是 `0xA0000` 或 `0xa0000` 的 token 換成 `SCREEN_BASE`。較長的 token（`0xa0007`、`0xa0504`、`0xA0000uL` 這類）不算；`(void *)0xA0000` 變成 `(void *)SCREEN_BASE`，`data_fd2_dialog_active_portrait_blit_offset + 0xa0000` 變成 `data_fd2_dialog_active_portrait_blit_offset + SCREEN_BASE`，`y * 0x140 + 0xA0000 + x` 變成 `y * 0x140 + SCREEN_BASE + x`，其餘文字不動。
   - 每個正好是 `64000`、`0xFA00` 或 `0xfa00` 的 token 換成 `SCREEN_SIZE`。

   本紀錄寫成時符合的 token 共 426 個（SCREEN_BASE）與 173 個（SCREEN_SIZE），分布在 31 個檔；每一個都由判斷者依所在的呼叫與引數位置核對過，全部是下列位置之一，沒有其他意義的 0xA0000 或 64000：`fd2_display_dialog_scene` 第 3 個引數（241）、`fd2_blit_rectangle` 第 1 個（42）與第 3 個（1）引數、`memmove` 第 1 個（35）與第 2 個（17）引數、`memset` 第 1 個引數（27）、`fd2_cleanup_dialog_sprite_buffer` 第 2 個（9）、`fd2_blit_indexed_sprite_rle` 第 1 個（7）、`fd2_alloc_and_blit_indexed_sprite_chunk` 第 2 個（5）、`fd2_assemble_dialog_frame_layered` 第 1 個（5）、`fd2_blit_indexed_sprite` 第 3 個（5）、`fd2_save_screen_block_to_buffer` 第 4 個（5）、`fd2_rle_blit_sprite` 第 4 個（4）、`fd2_blit_indexed_sprite_with_alloc` 第 2 個（2）、`fd2_render_combatant_hp_bar_proportional` 第 1 個（2）、`fd2_render_party_roster_grid` 第 2 個（2）、`fd2_render_promote_candidates_grid` 第 2 個（2）、`fd2_render_promote_members_grid` 第 2 個（2）、`fd2_render_save_slot_grid` 第 2 個（2）、`fd2_ani_decoder_set_target_buffer` 第 2 個（1）、`fd2_draw_spell_selection_list` 第 3 個（1）、`fd2_render_inventory_item_grid` 第 3 個（1）、`fd2_render_party_roster_with_item_stat_preview` 第 5 個（1）、`fd2_render_shop_item_grid` 第 4 個（1）、`fd2_dialog_sprite_blit_normal` 第 1 個引數中的 `data_fd2_dialog_active_portrait_blit_offset + 0xa0000`（3）、`fd2_dialog_sprite_blit_mirrored` 第 1 個引數中的同一個運算式（2）、`src/gfx/blitspr.c` 第 290 行的 `row_ptr = y * 0x140 + 0xA0000 + x;`（1）；`malloc` 第 1 個引數（51）、`memmove` 第 3 個引數（81）、`memset` 第 3 個引數（40）、`fd2_ani_decoder_set_target_buffer` 第 1 個引數（1）。src/ 的 token 數與 asm 的筆數不必相等（共用尾段會讓多個 src/ 呼叫共用一條 PUSH）。每個檔的 token 數：

| 檔案 | SCREEN_BASE | SCREEN_SIZE |
| --- | --- | --- |
| `src/anim/anicine.c` | 15 | 7 |
| `src/anim/anicombt.c` | 9 | 8 |
| `src/anim/aniend.c` | 37 | 26 |
| `src/anim/anispell.c` | 18 | 10 |
| `src/anim/aniui.c` | 3 | 6 |
| `src/anim/aniwalk.c` | 2 | 4 |
| `src/battle/btl_ai.c` | 2 | 0 |
| `src/battle/btl_turn.c` | 3 | 0 |
| `src/dialog/dialog.c` | 22 | 2 |
| `src/field/chend1.c` | 38 | 1 |
| `src/field/chend2.c` | 59 | 6 |
| `src/field/chevt1.c` | 44 | 0 |
| `src/field/chevt2.c` | 22 | 0 |
| `src/field/chinit.c` | 78 | 0 |
| `src/field/chpost.c` | 6 | 0 |
| `src/field/chtrans.c` | 4 | 5 |
| `src/gfx/blitspr.c` | 1 | 0 |
| `src/gfx/blittile.c` | 0 | 2 |
| `src/gfx/rndmenu.c` | 2 | 4 |
| `src/gfx/rndstat.c` | 1 | 0 |
| `src/input/input.c` | 1 | 1 |
| `src/life/main.c` | 3 | 1 |
| `src/rsrc/rsrc.c` | 2 | 7 |
| `src/save/save.c` | 3 | 5 |
| `src/spell/spellcin.c` | 8 | 9 |
| `src/spell/spellsel.c` | 3 | 6 |
| `src/ui_menu/chintro.c` | 13 | 13 |
| `src/ui_menu/menufld.c` | 2 | 2 |
| `src/ui_menu/promote.c` | 9 | 18 |
| `src/ui_menu/shop.c` | 2 | 5 |
| `src/ui_menu/status.c` | 14 | 25 |

3. `src/anim/anicombt.c` `fd2_animate_combat_hit_with_hp_drain`：第 927 行 `*(int32 *)panel_xy_ptr + 0xa0007,` 的 `0xa0007` → `(SCREEN_BASE + 7)`（保留括號，讓編譯器先摺成同一個常數 0xA0007，運算順序不變）。

`src/include/`、`src/` 的組語檔與 `tests/` 沒有要改的地方（`tests/play/capture.c` 的 `FB_ADDR` 是測試工具自己的定義，不動）。Ghidra 的 `screen_memory` enum 由 `ghidra_apply.py` 依 header 建立在 `/fd2/gfx`。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_display_dialog_scene#2 | 0xa0000 | 221 | SCREEN_BASE | 00022f12, 00022f1f, 00015fb1 | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| param:memmove#2 | 0xfa00 | 81 | SCREEN_SIZE | 0002d699, 0002d6a4, 0002d703, 0002d713 | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| param:malloc#0 | 0xfa00 | 51 | SCREEN_SIZE | 0002d688, 0002d68d, 0002046e, 00036bb2-00036bcb | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| param:memset#2 | 0xfa00 | 40 | SCREEN_SIZE | 000235a1, 000235ad, 00029d0f, 00029d1a | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| param:fd2_blit_rectangle#0 | 0xa0000 | 39 | SCREEN_BASE | 00029ced, 00029cf2 | 第 1 個引數：目的地是畫面 |
| param:memmove#0 | 0xa0000 | 35 | SCREEN_BASE | 0002d70e, 0002d713 | 目的：把緩衝區整塊複製到畫面 |
| param:memset#0 | 0xa0000 | 27 | SCREEN_BASE | 000235a8, 000235ad | 目的：填滿或清除整個畫面 |
| param:memmove#1 | 0xa0000 | 17 | SCREEN_BASE | 0002d69e, 0002d6a4 | 來源：把目前畫面複製到緩衝區 |
| param:fd2_cleanup_dialog_sprite_buffer#1 | 0xa0000 | 9 | SCREEN_BASE | 0001ea9a, 0001eaa0, 00016c3e, 00016c45 | 第 2 個引數：把備份的像素還原到畫面 |
| param:fd2_blit_indexed_sprite_rle#0 | 0xa0000 | 7 | SCREEN_BASE | 0002e3b4, 0002e3b9 | 第 1 個引數：目的緩衝區基底 |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#1 | 0xa0000 | 5 | SCREEN_BASE | 0001ea76, 0001ea81 | 第 2 個引數：目的緩衝區基底 |
| param:fd2_assemble_dialog_frame_layered#0 | 0xa0000 | 5 | SCREEN_BASE | 00016729, 0001672e | 第 1 個引數：目的緩衝區基底 |
| param:fd2_blit_indexed_sprite#2 | 0xa0000 | 5 | SCREEN_BASE | 0002be01, 0002be09 | 第 3 個引數：目的緩衝區基底 |
| param:fd2_save_screen_block_to_buffer#3 | 0xa0000 | 5 | SCREEN_BASE | 00016700, 00016712 | 第 4 個引數：來源基底（從畫面備份） |
| param:fd2_rle_blit_sprite#3 | 0xa0000 | 4 | SCREEN_BASE | 0001f799, 0001f7a3 | 第 4 個引數：目的緩衝區基底 |
| m:g:data_fd2_dialog_active_portrait_blit_offset | 0xa0000 | 3 | SCREEN_BASE | 000161f4, 000161f9, 000162d9, 000162de, 00016564, 00016569, 00016590, 000165a1 | 基底加肖像位置位移，得到肖像在畫面上的位址 |
| param:fd2_blit_indexed_sprite_with_alloc#1 | 0xa0000 | 2 | SCREEN_BASE | 00016c1f, 00016c25 | 第 2 個引數：目的緩衝區基底 |
| param:fd2_render_combatant_hp_bar_proportional#0 | 0xa0000 | 2 | SCREEN_BASE | 00015564, 00015569 | 第 1 個引數：目的緩衝區基底 |
| param:fd2_render_party_roster_grid#1 | 0xa0000 | 2 | SCREEN_BASE | 0002e7ea, 0002e7f5 | 第 2 個引數：目的畫面基底 |
| param:fd2_render_save_slot_grid#1 | 0xa0000 | 2 | SCREEN_BASE | 000306be, 000306cf | 第 2 個引數：目的畫面基底 |
| param:fd2_ani_decoder_set_target_buffer#0 | 0xfa00 | 1 | SCREEN_SIZE | 00020485, 0002048a, 00036c80, 00036c84, 00036b96-00036baf | 第 1 個引數：每個區塊寫出的 byte 數，是整個畫面，不是寬度（見「重大翻案」） |
| param:fd2_ani_decoder_set_target_buffer#1 | 0xa0000 | 1 | SCREEN_BASE | 00020480, 0002048a, 00036c8a, 00036c8d | 第 2 個引數：解碼輸出的目的基底 |
| param:fd2_blit_rectangle#2 | 0xa0000 | 1 | SCREEN_BASE | 00027b66, 00027b7d | 第 3 個引數：來源是畫面 |
| param:fd2_draw_spell_selection_list#2 | 0xa0000 | 1 | SCREEN_BASE | 0001d52d, 0001d53c | 第 3 個引數：繪製目的基底 |
| param:fd2_render_inventory_item_grid#2 | 0xa0000 | 1 | SCREEN_BASE | 0001b9ed, 0001b9fc | 第 3 個引數：繪製目的基底 |
| param:fd2_render_party_roster_with_item_stat_preview#4 | 0xa0000 | 1 | SCREEN_BASE | 0002ea0d, 0002ea1e | 第 5 個引數：目的畫面基底 |
| param:fd2_render_promote_candidates_grid#1 | 0xa0000 | 1 | SCREEN_BASE | 0003131a, 00031320 | 第 2 個引數：目的畫面基底 |
| param:fd2_render_promote_members_grid#1 | 0xa0000 | 1 | SCREEN_BASE | 00030d58, 00030d5e | 第 2 個引數：目的畫面基底 |
| param:fd2_render_shop_item_grid#3 | 0xa0000 | 1 | SCREEN_BASE | 0002dfda, 0002dfe7 | 第 4 個引數：繪製目的基底 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001e958:1 | SCREEN_BASE | 沒有用途資訊：0x1E958 `ADD EAX,0xA0000` 把畫面基底加到列位移上，之後加面板 x（0x1E95D）與 7（0x1E95F），0x1E962 推入當 fd2_render_combat_hp_bar_segments 的第 1 個引數 |
| D:0001f713:1 | SCREEN_BASE | 不在候選中（rest_gfx_blitspr 的候選）：0x1F713 `LEA EBX,[EAX+0xA0000]` 把畫面基底加到 y × 0x140 上，0x1F719 再加 x，0x1F723 推入當 memset 的目的 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000104aa:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:000104cb:0 | SCREEN_BASE | 第 2 個引數：目的緩衝區基底 |
| I:00010876:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00015564:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:0001558f:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:000161f4:1 | SCREEN_BASE | 基底加肖像位置位移，得到肖像在畫面上的位址 |
| I:000162d9:1 | SCREEN_BASE | 基底加肖像位置位移，得到肖像在畫面上的位址 |
| I:00016564:1 | SCREEN_BASE | 基底加肖像位置位移，得到肖像在畫面上的位址 |
| I:0001665c:0 | SCREEN_BASE | 第 2 個引數：目的緩衝區基底 |
| I:00016683:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:00016700:0 | SCREEN_BASE | 第 4 個引數：來源基底（從畫面備份） |
| I:00016729:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:00016746:0 | SCREEN_BASE | 第 4 個引數：來源基底（從畫面備份） |
| I:0001676f:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:0001678c:0 | SCREEN_BASE | 第 4 個引數：來源基底（從畫面備份） |
| I:000167b5:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:000167d2:0 | SCREEN_BASE | 第 4 個引數：來源基底（從畫面備份） |
| I:000167fb:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:00016818:0 | SCREEN_BASE | 第 4 個引數：來源基底（從畫面備份） |
| I:00016841:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:00016b64:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:00016b8e:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:00016c1f:0 | SCREEN_BASE | 第 2 個引數：目的緩衝區基底 |
| I:00016c3e:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:00017b3a:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00017b9c:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00017ba7:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00017bba:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00017bff:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00017c0a:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00017c65:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00017cc7:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00017cd2:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00017d30:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00017d3b:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00017e16:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00017e28:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00017e3a:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00017e4c:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00017e51:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:00017e64:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001841d:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000184aa:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000184b0:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001957a:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001958c:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001959e:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:000195b0:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000195b5:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:000195c8:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000196fe:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00019709:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00019762:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000197cd:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000197d6:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001999c:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000199a1:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0001a629:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:0001a64a:0 | SCREEN_BASE | 第 2 個引數：目的緩衝區基底 |
| I:0001ac3d:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0001b1f7:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001b208:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001b217:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001b294:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001b2d0:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001b2db:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001b395:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001b3d1:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001b3dc:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001b3ee:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001b3f4:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001b98f:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001b99a:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001b9ed:0 | SCREEN_BASE | 第 3 個引數：繪製目的基底 |
| I:0001c084:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001c089:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0001c0bc:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001c0c7:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001c0fe:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001c109:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001d004:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001d016:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001d028:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001d03a:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001d03f:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0001d052:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001d102:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001d10d:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001d52d:0 | SCREEN_BASE | 第 3 個引數：繪製目的基底 |
| I:0001e958:1 | SCREEN_BASE | 沒有用途資訊：0x1E958 `ADD EAX,0xA0000` 把畫面基底加到列位移上，之後加面板 x（0x1E95D）與 7（0x1E95F），0x1E962 推入當 fd2_render_combat_hp_bar_segments 的第 1 個引數 |
| I:0001ea76:0 | SCREEN_BASE | 第 2 個引數：目的緩衝區基底 |
| I:0001ea9a:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:0001eb79:0 | SCREEN_BASE | 第 2 個引數：目的緩衝區基底 |
| I:0001eba9:0 | SCREEN_BASE | 第 2 個引數：目的緩衝區基底 |
| I:0001ebd2:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:0001ebf2:0 | SCREEN_BASE | 第 2 個引數：把備份的像素還原到畫面 |
| I:0001f1df:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001f1ee:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f1f3:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0001f239:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f24d:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f2cf:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f2d5:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001f31d:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0001f32c:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f3b1:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f3b7:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0001f5f4:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| D:0001f713:1 | SCREEN_BASE | 不在候選中（rest_gfx_blitspr 的候選）：0x1F713 `LEA EBX,[EAX+0xA0000]` 把畫面基底加到 y × 0x140 上，0x1F719 再加 x，0x1F723 推入當 memset 的目的 |
| I:0001f74f:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f756:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0001f799:0 | SCREEN_BASE | 第 4 個引數：目的緩衝區基底 |
| I:0001f80a:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0001f82f:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f836:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0001f8ea:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f8f0:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0001f942:0 | SCREEN_BASE | 第 4 個引數：目的緩衝區基底 |
| I:0001f98a:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f990:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0001f9bf:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001f9c5:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0001fab6:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0001fb05:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0001fce9:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001fcf0:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0001fd45:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:0001ff36:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0001ff3d:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:000201aa:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000201b5:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002036b:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00020376:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002046e:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00020480:0 | SCREEN_BASE | 第 2 個引數：解碼輸出的目的基底 |
| I:00020485:0 | SCREEN_SIZE | 第 1 個引數：每個區塊寫出的 byte 數，是整個畫面，不是寬度（見「重大翻案」） |
| I:000207c0:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00020808:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000208af:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000209b5:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00020bd5:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00020c4f:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000215aa:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00022e95:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00022e9c:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:00022eb0:0 | SCREEN_BASE | 第 3 個引數：目的緩衝區基底 |
| I:00022ed6:0 | SCREEN_BASE | 第 3 個引數：目的緩衝區基底 |
| I:00022f12:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00022f85:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00022fbb:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002300c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023054:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000230c2:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002314b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023198:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000231d8:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023266:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000232dc:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023372:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000233a5:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023518:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023553:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000235a1:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000235a8:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002371a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023755:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000237ac:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023845:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023876:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000238bb:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002395c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023997:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000239e7:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023acf:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023b0a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023b33:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023bb1:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023c1e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023c79:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023caa:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023d53:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023d8e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023dc9:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023e04:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023e5a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023f95:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00023fd0:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024031:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002406c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000240a7:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000240d8:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024175:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002423e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024279:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000242b4:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000242e0:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000242fb:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024350:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00024361:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00024366:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:000243a1:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000243cc:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000243d7:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00024447:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00024472:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002447d:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002452c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002455d:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002459a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000245e3:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000245ed:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:000245ff:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00024606:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:000247dd:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002480d:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024856:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002489b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000248d0:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024914:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002494a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002499c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000249e8:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024af8:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024c3f:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024ca0:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024cff:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00024d06:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:00024e0e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024e55:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024f2b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024f71:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024fac:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00024ff2:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002502d:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002515b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000251a9:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000251e4:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002522b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002525e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025303:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002530d:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002531f:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00025326:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002535a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025395:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000253d0:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025439:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025480:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000254a9:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000254ee:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002554f:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000255b8:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025621:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000256ca:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025703:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002570a:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:000257ce:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025809:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025914:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0002595b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00025f81:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00025f88:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002793e:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00027968:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00027b66:0 | SCREEN_BASE | 第 3 個引數：來源是畫面 |
| I:00027e26:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:00027f9b:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00027fa2:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:00028088:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:000280a6:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000281ed:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002825c:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:000282db:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00028311:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002838e:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000283d1:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:000284f7:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000284fe:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:000287df:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00028803:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00028945:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:00028a18:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00028a1f:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:00028b23:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00028b41:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00028fb4:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:000290ac:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000290b3:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:000291ec:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:000292c8:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:000295a8:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:00029684:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:00029875:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:00029ced:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:00029d0f:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00029dd7:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:00029e4b:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:00029e74:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00029f59:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002a3b4:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002a3c4:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002a3c9:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0002a438:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002a525:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002a557:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002a560:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002a67f:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002a949:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002a96e:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002ab89:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002acad:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002afb5:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002b1d5:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002b2f9:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002b3e7:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002b4c0:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002b5b3:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002b5ba:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002b82e:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002bb0a:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002bc17:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002bd53:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002bd66:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002bda3:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002bda9:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002bde7:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002bded:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002be01:0 | SCREEN_BASE | 第 3 個引數：目的緩衝區基底 |
| I:0002bee7:0 | SCREEN_BASE | 第 3 個引數：目的緩衝區基底 |
| I:0002bf06:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002bf0f:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002bf85:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002c026:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002c073:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002c0e2:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002c153:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002c17b:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002c182:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002c194:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002c19b:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002c1da:0 | SCREEN_BASE | 第 4 個引數：目的緩衝區基底 |
| I:0002c20c:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002c213:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002c2dd:0 | SCREEN_BASE | 第 3 個引數：目的緩衝區基底 |
| I:0002c2fe:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002c305:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002c373:0 | SCREEN_BASE | 第 4 個引數：目的緩衝區基底 |
| I:0002c4ec:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002c560:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002c573:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002c6dc:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002c758:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002c783:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002c939:0 | SCREEN_BASE | 第 1 個引數：目的地是畫面 |
| I:0002cc04:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002cc0b:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002d19a:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002d1a9:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d1ae:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0002d230:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d23b:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002d278:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d27f:0 | SCREEN_BASE | 目的：填滿或清除整個畫面 |
| I:0002d34e:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d359:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002d688:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002d699:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d69e:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0002d6dc:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d703:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d70e:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002d722:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d793:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002d79c:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002da9b:0 | SCREEN_BASE | 第 2 個引數：目的畫面基底 |
| I:0002dfda:0 | SCREEN_BASE | 第 4 個引數：繪製目的基底 |
| I:0002e0c8:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e0da:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e0ec:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e0fe:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002e103:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0002e116:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002e3b4:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:0002e5bd:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:0002e650:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002e65b:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0002e6c6:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e6d8:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e6ea:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e6fc:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002e701:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0002e714:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002e7ea:0 | SCREEN_BASE | 第 2 個引數：目的畫面基底 |
| I:0002e8e7:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e8f9:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e90b:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0002e91d:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002e922:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:0002e935:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002ea0d:0 | SCREEN_BASE | 第 5 個引數：目的畫面基底 |
| I:0002fbdb:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002fcce:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:0002febb:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:0002ff4e:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0002ff59:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00030568:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0003057a:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0003058c:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0003059e:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000305a3:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:000305b6:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000306be:0 | SCREEN_BASE | 第 2 個引數：目的畫面基底 |
| I:000306fa:0 | SCREEN_BASE | 第 2 個引數：目的畫面基底 |
| I:00030778:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:00030931:0 | SCREEN_BASE | 第 1 個引數：目的緩衝區基底 |
| I:000309c4:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:000309cf:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00030c3a:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00030c4c:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00030c5e:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00030c70:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00030c75:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:00030c88:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00030d58:0 | SCREEN_BASE | 第 2 個引數：目的畫面基底 |
| I:000311f4:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00031206:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00031218:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0003122a:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0003122f:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:00031242:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0003131a:0 | SCREEN_BASE | 第 2 個引數：目的畫面基底 |
| I:000318e5:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:000318f7:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00031909:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0003191e:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:00031930:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00031935:0 | SCREEN_BASE | 來源：把目前畫面複製到緩衝區 |
| I:00031948:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00031b1e:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00031b29:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00031b80:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00031b8b:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00031e92:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00032054:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0003205f:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:00032375:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000323be:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032440:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003247b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000324b6:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000324f1:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032579:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000325b4:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000325ef:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032636:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032671:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000326b6:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000326f1:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003272c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032767:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000327a2:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032861:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000328df:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032945:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032d59:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032dae:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032e17:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032e80:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032ec6:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032f2e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032f69:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032fa6:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00032fe9:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003303d:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003306a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000330df:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033126:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003318a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000331ff:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033250:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000332ca:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033305:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033388:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000333d9:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003345f:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003350b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033540:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003357d:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000335fb:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033642:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033754:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033791:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000337c2:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000337f3:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000338a5:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000338e5:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000339b7:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033a8a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033ae5:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033b28:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033b5e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033b85:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033be4:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033c3e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033c91:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033d70:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033dfb:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033e30:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033e73:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033ee8:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00033f14:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003402d:0 | SCREEN_SIZE | 配置與畫面同尺寸的緩衝區；0x2046E 是 ANI 畫格資料緩衝區，大小等於一個畫面是推論（見「設計」） |
| I:0003403c:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:0003413a:0 | SCREEN_SIZE | 長度：整個畫面或與畫面同尺寸的緩衝區 |
| I:00034140:0 | SCREEN_BASE | 目的：把緩衝區整塊複製到畫面 |
| I:0003423b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034299:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034306:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003436e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000343d6:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003440c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034484:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034528:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003458b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000345cb:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034622:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000346bc:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000346f2:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034748:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034797:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000347cd:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034803:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003486e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000348c2:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034918:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003497c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034a58:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034b02:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034b33:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034c08:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034c3a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034ce8:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034dc1:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034e1c:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034e71:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034ead:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034f1e:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034f68:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00034fb0:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003501b:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035053:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035085:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000350f2:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000351b0:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035255:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000352d6:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003533d:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003541a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000354c3:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:0003580a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035913:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035974:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000359e4:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035a19:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035a64:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035a99:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035b2f:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035b92:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035d1a:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035db7:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035e35:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:00035fba:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
| I:000360a4:0 | SCREEN_BASE | 第 3 個引數：文字繪製的起始位址，直接畫到畫面 |
