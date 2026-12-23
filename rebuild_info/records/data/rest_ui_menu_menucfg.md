# rest_ui_menu_menucfg
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 28 筆必要候選都在 src/ui_menu/menucfg.c 的五個函式（`fd2_game_options_menu_loop`、`fd2_open_settings_dialog_with_slide`、`fd2_close_settings_dialog_with_slide`、`fd2_settings_menu_input_step`、`fd2_repaint_settings_dialog_borders`）中，都是立即數；沒有 struct、陣列或全域要設計。依意義分成六類：

1. **本單位新增：`enum settings_dialog_corner_offset`（ui_menu.h）。** 十字選單對話框完全展開時，四個選項精靈相對游標格左上角像素在工作區中的 byte 位移，依 `enum menu_slot` 的順序（上、左、右、下）各一個：
   - asm：`fd2_close_settings_dialog_with_slide` 0x17715、0x1771C、0x17724、0x1772C 與 `fd2_repaint_settings_dialog_borders` 0x17A0B、0x17A12、0x17A1A、0x17A22 把 0xFFFFDC60、0x378、0x3A8、0x2AC0 寫進框架上的 int32[4]；0x1776C `MOV EAX,[ESP+ESI*4+8]`／0x17A42 `MOV EAX,[ESP+ESI*4]` 以角落索引讀出，加到「工作區 + 0x8088 + 游標畫面欄 × 0x18 + 游標畫面列 × 0x2AC0」上（0x176E4-0x17713 與 0x17770；0x179EF-0x17A04、0x17A39-0x17A4D），當 `fd2_blit_sprite_with_stride_setup`（0x4E9E4）的目的位址，列距引數 0x1C8（0x17766、0x17A47）。同一個 ESI 也索引兩個參數陣列（0x17747、0x17753；0x17A66、0x17A76），而第 2 個參數是依 `enum menu_slot` 索引的停用旗標（`fd2_settings_menu_input_step` 0x1783A 上、0x17852 下、0x1786B 左、0x17884 右），所以第 i 個位移就是方向槽 i 的精靈位置。
   - 成員值寫成 base_work_area_geometry 的 `TILE_SIZE`、`WORK_AREA_PITCH` 組成的運算式：0xFFFFDC60 = −0x23A0 = −20 × 0x1C8、0x378 = 2 × 0x1C8 − 0x18、0x3A8 = 2 × 0x1C8 + 0x18、0x2AC0 = 0x18 × 0x1C8，都是算術恆等式；「往上 20 列、往下 2 列左右各一個圖塊寬、往下一個圖塊高」是由等式得到的讀法（推論，沒有單獨的指令寫出 20、2）。
   - 上槽的成員寫成 `-(int)(20 * WORK_AREA_PITCH)`，值是 −9120（0xFFFFDC60）；指定給 `int32` 的位移陣列（兩個函式都是 `slot_offsets[MENU_SLOT_COUNT]`）時值與 asm 寫入的立即數相同。
   - 關閉動畫的起點與重畫的位置相同（兩個函式寫入同樣四個值），開啟動畫則不同：`fd2_open_settings_dialog_with_slide` 0x1746C-0x17483 四個角落都從 0x390（= 2 × 0x1C8）出發，每畫格上下各移 0x8E8（= 5 × 0x1C8，0x17587、0x17598）、左右各移 6（0x1758E、0x17593），4 畫格後上、下槽停在 0x390 ∓ 0x23A0（−0x2010、0x2730），比重畫的位置（−0x23A0、0x2AC0）各靠內 2 列；左、右槽停在 0x378、0x3A8，與重畫相同。這是原版的行為，本設計只記錄，不改。0x390 與 0x8E8 第 1 階段歸為 plain_value（不是必要候選），src/ 改寫成 `2 * WORK_AREA_PITCH`、`5 * WORK_AREA_PITCH`（base_work_area_geometry「交出的事項」說 0x8E8 由本單位表示），不另取名；每畫格的 6 與畫格數 4 保留字面。
2. **本單位新增：`enum options_menu_sprite_group`（ui_menu.h）。** 遊戲選項選單四個角落的精靈組編號：
   - asm：`fd2_game_options_menu_loop` 每一圈以「基底 + 開關狀態」重算框架上的 int32[4]（0x172C4-0x17318）：上槽 0x12 + (BGM 旗標 [0x51E61] == 0)（0x172CD `SETZ`）、左槽 0x14 + (音效旗標 [0x51E62] == 0)、右槽 0x16 + (速度旗標 [0x53AF9] != 0)（0x172F9 `SETNZ`）、下槽 0x18 + (地形資訊顯示旗標 [0x51AAB] == 0)。這個陣列是 `fd2_open_settings_dialog_with_slide` 的第 1 個參數，0x174FB-0x17519 以「第 i 項 × 3 + 停用旗標 × 2」當 `data_fd2_menu_dialog_box_sprite_sheet_ptr`（0x53A89）開頭位移表的索引，所以值是精靈組編號（每組 3 張精靈），與 object2_000514ca 對範本 0x51EAF 的結論一致。
   - 成員是開關「開」（速度為「一般」）時的組：BGM、音效、地形資訊顯示的旗標非 0 時 `SETZ` 得 0，取基底；旗標為 0 時取基底 + 1。速度旗標以 `SETNZ`，旗標為 0（一般速度）取基底 0x16，為 1（快速模式，`fd2_maybe_load_speed_mode_sfx_bank` 0x1A7BD 依它載入快速模式音效庫）取 0x17。所以成員名是 `OPTIONS_SPRITE_GROUP_BGM_ON`、`_SFX_ON`、`_SPEED_NORMAL`、`_TERRAIN_HUD_ON`，下一組（+1）是另一個狀態，寫在成員註解中。
   - 值域只有這四個基底；其他選單的組編號（0～3、4～7、0xC～0xF、0x10～0x11）在各自的範本資料中，不屬本單位，本 enum 不涵蓋。
3. **沿用 rest_ui_menu_chintro 的 `enum menu_select_result`（ui_menu.h，HEAD 已有）。** `fd2_settings_menu_input_step` 的三值結果：0x1781D `MOV EAX,0xffffffff`（Esc）、0x1782E `MOV EAX,0x1`（Space、Enter）、0x17849／0x17862／0x1787B／0x17894 `XOR EAX,EAX`（方向鍵或其他鍵）。五個呼叫者都以「結果為 0 時再呼叫」輪詢、以 −1 判斷取消（本單位的 0x1733E `TEST EAX,EAX`／0x17340 `JZ 0x1732c`、0x17352 `CMP EBX,-0x1`；menu.c 的 0x16FD3、0x18F16），與 `MENU_SELECT_PENDING`／`MENU_SELECT_CANCELLED`／`MENU_SELECT_CONFIRMED` 的意義相同（Esc 取消、Enter 或 Space 確認、其他鍵繼續輪詢；callee `fd2_wait_input_with_dialog_repaint` 已把 Delete 併入 Esc、把 Insert 與數字鍵盤 Enter 併入 Enter，與該 enum 成員註解的括號一致）。不另立 enum：同值同義，rest_save_save、rest_life_main 也沿用。原型註明 `int /* enum menu_select_result */`；`return 0;` 一併寫 `MENU_SELECT_PENDING`、menucfg.c 第 57 行的 `== 0` 也寫 `MENU_SELECT_PENDING`（XOR／TEST，沒有立即數）。
4. **沿用 input.h 的 `enum bios_scancode`（編排者定案，HEAD 已有）。** 0x17818、0x17824、0x17829、0x17835、0x1784D、0x17866、0x1787F 與 `fd2_wait_input_with_dialog_repaint`（0x17898，0x17810 呼叫）的回傳等值比較，寫 `SCANCODE_ESC`、`SCANCODE_SPACE`、`SCANCODE_ENTER`、`SCANCODE_UP`、`SCANCODE_DOWN`、`SCANCODE_LEFT`、`SCANCODE_RIGHT`。
5. **沿用 battle.h 的 `CHAR_IDX_NONE`（`enum char_idx_sentinel`，HEAD 已有）。** 0x17539、0x17781、0x17A8D `CMP dword ptr [ESP+0x10],-0x1` 比較的是 0x17431／0x176DB／0x179E6 `CALL 0x12c0d`（`fd2_find_char_at_cursor_pos`）存進框架的回傳值，等於 −1 時跳過 `fd2_paint_char_sprite_at_world_pos`（0x127E0）；這正是該 enum 的「沒有角色」值。存它的區域變數（`saved_char_idx`，另兩個函式是 `cursor_char_idx`）是 `int`，等值比較，不必轉型。
6. **角落數 4 寫 `(int)MENU_SLOT_COUNT`（ui_menu.h `enum menu_slot`，HEAD 已有）。** 0x17534 `CMP ESI,0x4`／0x17537 `JL`、0x1777C／0x1777F `JL`、0x17A5B `CMP ESI,0x4`／0x17A5E `JGE` 是角落迴圈的上界，迴圈索引同時索引角落位移陣列與兩個以 `enum menu_slot` 索引的參數陣列（第 1 類），所以是方向槽數。比較是有號的（`JL`／`JGE`），src/ 寫成 `(int)MENU_SLOT_COUNT`；這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。

另外，三個函式的面板錨點（0x176F7-0x17711、0x1744E-0x17468 的移位與加法，0x17A04 `IMUL EBP,[0x53abd],0x18` 接 0x17A39 `IMUL EAX,EBP,0x1c8`）不是候選（沒有立即數），依 base_work_area_geometry「交出的事項」由持有該函式紀錄的本單位以常數名寫：`fd2_open_settings_dialog_with_slide` 與 `fd2_close_settings_dialog_with_slide` 寫成 `data_fd2_battle_cursor_screen_y * (int)(TILE_SIZE * WORK_AREA_PITCH)`，`data_fd2_battle_cursor_screen_y` 是 `int32`，常數轉成 int 保持有號乘法（後者整個錨點寫成 byte 指標運算，0x176E4-0x17713 的指令順序才相同）；`fd2_repaint_settings_dialog_borders` 照原版的兩次乘法寫成 `cursor_row = data_fd2_battle_cursor_screen_y * TILE_SIZE` 與 `cursor_row * WORK_AREA_PITCH`。

## 型別、長度、邊界與依據

- 沒有全域、struct 或陣列；ghidra.tsv 沒有項目，「## Ghidra 標籤」表沒有列，「## 全域型別」一節省略。
- `enum settings_dialog_corner_offset`：成員 −0x23A0、0x378、0x3A8、0x2AC0，有負值成員；只指定給 `int32 slot_offsets[MENU_SLOT_COUNT]` 的元素（0x17715 等 `MOV dword ptr [ESP+..],imm32`），值與現在的字面相同。沒有註明在任何儲存上，Ghidra 由腳本以放得下的最小大小（2 byte）在 `/fd2/ui_menu` 新建。成員值只用整數、enum 常數與 `(int)` 轉型，`tools/ghidra_align/` 算得出值。
- `enum options_menu_sprite_group`：成員 0x12、0x14、0x16、0x18，非負；`基底 + (旗標比較)` 的結果指定給 `int32`，0x172D3 等的 `ADD EAX,imm` 不變。沒有註明在儲存上（陣列 `menu_options[]` 也存放其他選單的組編號，不註明這個 enum），Ghidra 以 1 byte 在 `/fd2/ui_menu` 新建。
- `fd2_settings_menu_input_step` 的回傳：Ghidra 中 `menu_select_result` 已存在、大小 4 byte（`/fd2/ui_menu/menu_select_result`，get_type_size 查過），與現在的 `int` 回傳相同，腳本依原型的註明套用，回傳仍在 EAX。
- `int input_result`、`int scancode`、`int saved_char_idx`、`int cursor_char_idx` 與常數只做等值比較（JZ／JNZ），號性不影響指令；兩個上界比較以 `(int)` 轉型保持有號跳躍。
- `2 * WORK_AREA_PITCH`、`5 * WORK_AREA_PITCH`：無號運算的值 0x390、0x8E8 指定或加減到 `int32` 元素，`MOV`／`ADD`／`SUB dword ptr [ESP+..],imm32` 不變。
- 預期 FD2.EXE 逐 byte 不變：所有替換都是值相同的常數或同號性的運算式。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。編排者轉交與其他紀錄交給本單位的事項：

1. （編排者定案，rest_input_input「## 交出的事項」第 1 則）：照辦。讀 0x17810 `CALL 0x17898` 之後的 0x17818、0x17824、0x17829、0x17835、0x1784D、0x17866、0x1787F 的 `CMP EAX,imm`，七筆掃描碼候選寫成 `SCANCODE_ESC`、`SCANCODE_SPACE`、`SCANCODE_ENTER`、`SCANCODE_UP`、`SCANCODE_DOWN`、`SCANCODE_LEFT`、`SCANCODE_RIGHT`，只換本單位候選中的字面值。
2. （編排者轉交 rest_battle_btl_ai「## 交出的事項」，`fd2_find_char_at_cursor_pos` 與 −1 的比較）：成立。讀 0x17431 `CALL 0x12c0d`／0x17436 存 [ESP+0x10]、0x17539 `CMP dword ptr [ESP+0x10],-0x1`／0x1753E `JZ`；0x176DB／0x176E0、0x17781／0x17786；0x179E6／0x179EB、0x17A8D／0x17A92，三處都是同一個「游標格上沒有角色」值，寫成 `CHAR_IDX_NONE`（設計第 5 類）。`fd2_find_char_by_id_or_template` 不在 menucfg.c 中呼叫。
3. （rest_ui_menu_menu「## 交出的事項」給本單位的一則，menu.c 第 76、561 行，I:00016fd3:1、I:00018f16:1）：成立，本單位認領。0x16FC1 `CALL 0x176b4` 前的 EBX 是 0x16FAE 之後保存的 `fd2_settings_menu_input_step` 回傳，0x16FD3 `CMP EBX,-0x1`／0x16FD6 `JNZ`；0x18F16 `CMP EBX,-0x1`／0x18F19 `JNZ`，EBX 是 0x18EEF 之後保存的同一個回傳（0x18EF6 為 0 時重新輪詢）。寫成 `MENU_SELECT_CANCELLED`，只換比較值；同一個 `if` 內的 `return` 由 rest_ui_menu_menu 換。同檔第 72、555 行 `} while (input_result == 0);` 是同一個回傳的輪詢（TEST，沒有立即數），一併寫 `MENU_SELECT_PENDING`。依據：00016fae, 00016fb5, 00016fd3, 00016fd6, 00018eef, 00018ef6, 00018f16, 00018f19。
4. （base_work_area_geometry「## 交出的事項」，I:00017315:1 退回本單位）：成立。0x17306-0x17318 的 0x18 是精靈組編號基底，不是圖塊邊長，寫 `OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON`（設計第 2 類）。
5. （base_work_area_geometry「## 交出的事項」，設定對話框角落位移 8 筆、每畫格位移 0x8E8 與 `* 0x2AC0` 的各行）：成立。8 筆寫成 `enum settings_dialog_corner_offset` 的成員，成員值用該紀錄給的運算式（設計第 1 類）；0x8E8（0x17587、0x17598、0x177CB、0x177DC）寫 `5 * WORK_AREA_PITCH`；第 129、214、368 行的 `* 0x2AC0` 寫 `* (int)(TILE_SIZE * WORK_AREA_PITCH)`。開啟動畫的初值 0x390（0x1746C-0x17483）同屬工作區列距的倍數，寫 `2 * WORK_AREA_PITCH`。
6. （object2_000514ca「## 交出的事項」給本單位的一則，0x172D3、0x172E9、0x172FF、0x17315）：成立。讀 0x172C4-0x17318 與 0x174FB-0x17519 核對，四個值是精靈組編號基底，寫成 `enum options_menu_sprite_group` 的成員（設計第 2 類）。
7. （rest_input_input「## 交出的事項」第 2 則，`TARGET_RESULT_CANCELLED`）：menucfg.c 沒有呼叫 `fd2_wait_for_action_target_input`，與本單位無關。
8. （審核退回第 1 項，ui_menu.h 的 `#include "gfx.h"` 與 rest_ui_menu_menufld 文字不同）：同意。「## 套用」第 1 項改為指名共用單位、寫出逐字的一行，並寫成「沒有才插入、已有就確認逐字相同後跳過、不同就回報 blocked」。兩份紀錄的逐字內容已經一致（都是不帶註解的 `#include "gfx.h"`，錨點都是 HEAD 第 4 行 `#include "common.h"` 的下一行；見 rest_ui_menu_menufld.md「## 套用」第 1 項），不需要定案。這一行用途的 asm 依據：0x17715、0x1771C、0x17724、0x1772C、0x17A0B-0x17A22 的位移值由 `TILE_SIZE`、`WORK_AREA_PITCH` 組成。

## 重大翻案

無。

## 交出的事項

- 給 rest_ui_menu_menufld：`fd2_field_menu_status_save_load_quit_dispatch` 中 `fd2_settings_menu_input_step` 的取消比較 I:00019eee:1（src/ui_menu/menufld.c 第 290 行 `if (input_result == -1) {`）與輪詢的 `} while (input_result == 0);`（第 286 行）可沿用 `MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`（本單位把 callee 的回傳註明為 `enum menu_select_result`，設計第 3 類）。本單位沒有讀那幾處的 asm，位址由該單位核對。依據：0001781d, 0001782e。
- 給 rest_ui_menu_status：`fd2_item_command_menu_dispatch` 中同一個回傳的比較 I:0001bcc5:1（src/ui_menu/status.c 第 703 行 `if (input_result == -1) {`）與第 697 行的輪詢，同上。依據：0001781d, 0001782e。
- 給編排者：`src/table/uitab.c` 的 `data_fd2_ui_game_options_menu_slots_template`（0x51EAF，object2_000514ca 已 commit）的初值 `{ 0x12, 0x14, 0x16, 0x18 }` 與本單位的 `enum options_menu_sprite_group` 四個成員同值同義（0x172C4-0x17318 每一圈以這四個基底重算同一個陣列），可改寫成成員名；資料 byte 不變。本單位不改別的單位已 commit 的資料定義，由編排者決定是否安排。依據：000172a5, 000172aa, 000172d3, 00017318。

## 套用

**前置單位**：無。用到的既有名稱 `enum menu_select_result`、`enum menu_slot`（ui_menu.h）、`SCANCODE_*`（input.h）、`CHAR_IDX_NONE`（battle.h）、`TILE_SIZE`、`WORK_AREA_PITCH`（gfx.h）都已在 HEAD 的 header 中。

src/ 修改只是新增兩個 enum、加一行 include、改一個原型的註明與把字面值換成值相同的常數，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/ui_menu.h`（與 rest_ui_menu_menufld 共用的定義，兩份紀錄的逐字內容與錨點相同）：要插入的是下面這一整行（不帶註解，與 HEAD 中 anim.h、dialog.h、spell.h 第 5 行的 `#include "gfx.h"` 同一寫法）：

   ```c
   #include "gfx.h"
   ```

   檔中還沒有任何 `#include "gfx.h"` 開頭的行時，插在 HEAD 第 4 行 `#include "common.h"`（不會被任何單位改動）的下一行；已有就確認該行逐字等於上面這一行（行尾沒有註解）後跳過；逐字不同就停下回報 blocked。理由：新 enum 的成員值用到 gfx.h 的 `TILE_SIZE`、`WORK_AREA_PITCH`（src_conventions「header 組織」：用到其他子系統 header 的定義要自己 include）；gfx.h 只 include common.h，不會形成循環。
2. `src/include/ui_menu.h`：在 HEAD 中已有的 `/* Yes/no prompt of fd2_dialog_yes_no_prompt_loop: the chosen box is left in` 這一行之前插入下面這一段（段後空一行；只有本單位定義）：

```c
/* Cross menu dialogs (fd2_repaint_settings_dialog_borders,
 * fd2_close_settings_dialog_with_slide): byte offset in the work area of the
 * option sprite of each slot, from the top left pixel of the cursor tile,
 * while the dialog is fully open. Indexed by enum menu_slot. The close slide
 * starts from these offsets; the open slide starts all four at
 * 2 * WORK_AREA_PITCH and ends the up and down sprites two rows short of
 * them. */
enum settings_dialog_corner_offset {
    SETTINGS_CORNER_OFFSET_UP    = -(int)(20 * WORK_AREA_PITCH),  /* -0x23A0: 20 rows above the tile */
    SETTINGS_CORNER_OFFSET_LEFT  = 2 * WORK_AREA_PITCH - TILE_SIZE, /* 0x378: 2 rows down, one tile to the left */
    SETTINGS_CORNER_OFFSET_RIGHT = 2 * WORK_AREA_PITCH + TILE_SIZE, /* 0x3A8: 2 rows down, one tile to the right */
    SETTINGS_CORNER_OFFSET_DOWN  = TILE_SIZE * WORK_AREA_PITCH      /* 0x2AC0: one tile below */
};

/* Sprite groups of the four options of the game options menu
 * (fd2_game_options_menu_loop) in the menu dialog sprite sheet
 * (data_fd2_menu_dialog_box_sprite_sheet_ptr; sprite = group * 3 + disabled
 * * 2). Each member is the group shown while the option is on (normal speed
 * for the speed option); the next group shows the other state. */
enum options_menu_sprite_group {
    OPTIONS_SPRITE_GROUP_BGM_ON          = 0x12, /* up slot: BGM on; 0x13 BGM off */
    OPTIONS_SPRITE_GROUP_SFX_ON          = 0x14, /* left slot: sound effects on; 0x15 off */
    OPTIONS_SPRITE_GROUP_SPEED_NORMAL    = 0x16, /* right slot: normal speed; 0x17 fast (data_fd2_ui_game_speed_flag set) */
    OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON  = 0x18  /* down slot: terrain info panel shown; 0x19 hidden */
};
```

3. `src/include/ui_menu.h` 原型：`int fd2_settings_menu_input_step(int32 *menu_options, int32 *menu_state);` → `int /* enum menu_select_result */ fd2_settings_menu_input_step(int32 *sprite_groups, int32 *disabled_flags);`（回傳在 EAX：0x1781D `MOV EAX,0xffffffff`、0x1782E `MOV EAX,0x1`、0x17894 `XOR EAX,EAX`）。
4. `src/ui_menu/menucfg.c` `fd2_game_options_menu_loop`：
   - 第 48 行 `        menu_options[0] = 0x12 + (data_fd2_audio_bgm_enabled_flag == 0);` 的 `0x12` → `OPTIONS_SPRITE_GROUP_BGM_ON`（0x172D3）。
   - 第 49 行 `        menu_options[1] = 0x14 + (data_fd2_audio_sfx_enabled_flag == 0);` 的 `0x14` → `OPTIONS_SPRITE_GROUP_SFX_ON`（0x172E9）。
   - 第 50 行 `        menu_options[2] = 0x16 + (data_fd2_ui_game_speed_flag != 0);` 的 `0x16` → `OPTIONS_SPRITE_GROUP_SPEED_NORMAL`（0x172FF）。
   - 第 51 行 `        menu_options[3] = 0x18 + (data_fd2_ui_terrain_hud_user_enabled == 0);` 的 `0x18` → `OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON`（0x17315）。
   - 第 57 行 `        } while (input_result == 0);` → `        } while (input_result == MENU_SELECT_PENDING);`（0x1733E-0x17340）。
   - 第 60 行 `        if (input_result == -1) {` → `        if (input_result == MENU_SELECT_CANCELLED) {`（0x17352）。
5. `src/ui_menu/menucfg.c` `fd2_open_settings_dialog_with_slide`：
   - 第 129 行 `                   data_fd2_battle_cursor_screen_y * 0x2AC0;` → `                   data_fd2_battle_cursor_screen_y * (int)(TILE_SIZE * WORK_AREA_PITCH);`（0x1744E-0x17468）。
   - 第 131～134 行 `    corner_offsets[0] = 0x390;`～`    corner_offsets[3] = 0x390;` 四行的 `0x390` 都 → `2 * WORK_AREA_PITCH`（0x1746C-0x17483）。
   - 第 149 行 `        corner_offsets[0] -= 0x8E8;` → `        corner_offsets[0] -= 5 * WORK_AREA_PITCH;`（0x17587）；第 152 行 `        corner_offsets[3] += 0x8E8;` → `        corner_offsets[3] += 5 * WORK_AREA_PITCH;`（0x17598）。第 150、151 行的 6 不動。
   - 第 156 行 `        for (corner_iter = 0; corner_iter < 4; corner_iter++) {` 的 `4` → `(int)MENU_SLOT_COUNT`（0x17534）。
   - 第 165 行 `        if (saved_char_idx != -1) {` 的 `-1` → `CHAR_IDX_NONE`（0x17539）。
6. `src/ui_menu/menucfg.c` `fd2_close_settings_dialog_with_slide`：
   - 第 214 行 `                   data_fd2_battle_cursor_screen_y * 0x2AC0;` → `                   data_fd2_battle_cursor_screen_y * (int)(TILE_SIZE * WORK_AREA_PITCH);`（0x176F7-0x17711）。
   - 第 216 行 `    corner_offsets[0] = -0x23A0;` → `    corner_offsets[0] = SETTINGS_CORNER_OFFSET_UP;`（0x17715）。
   - 第 217 行 `    corner_offsets[1] = 0x378;` → `    corner_offsets[1] = SETTINGS_CORNER_OFFSET_LEFT;`（0x1771C）。
   - 第 218 行 `    corner_offsets[2] = 0x3A8;` → `    corner_offsets[2] = SETTINGS_CORNER_OFFSET_RIGHT;`（0x17724）。
   - 第 219 行 `    corner_offsets[3] = 0x2AC0;` → `    corner_offsets[3] = SETTINGS_CORNER_OFFSET_DOWN;`（0x1772C）。
   - 第 222 行 `        corner_offsets[0] += 0x8E8;` → `        corner_offsets[0] += 5 * WORK_AREA_PITCH;`（0x177CB）；第 225 行 `        corner_offsets[3] -= 0x8E8;` → `        corner_offsets[3] -= 5 * WORK_AREA_PITCH;`（0x177DC）。第 223、224 行的 6 不動。
   - 第 229 行 `        for (corner_iter = 0; corner_iter < 4; corner_iter++) {` 的 `4` → `(int)MENU_SLOT_COUNT`（0x1777C）。
   - 第 238 行 `        if (saved_char_idx != -1) {` 的 `-1` → `CHAR_IDX_NONE`（0x17781）。
7. `src/ui_menu/menucfg.c` `fd2_settings_menu_input_step`：
   - 第 306 行 `    if (scancode == 0x01) {` → `    if (scancode == SCANCODE_ESC) {`（0x17818）。
   - 第 307 行 `        return -1;` → `        return MENU_SELECT_CANCELLED;`（0x1781D）。
   - 第 309 行 `    if (scancode == 0x39 || scancode == 0x1c) {` → `    if (scancode == SCANCODE_SPACE || scancode == SCANCODE_ENTER) {`（0x17824、0x17829）。
   - 第 310 行 `        return 1;` → `        return MENU_SELECT_CONFIRMED;`（0x1782E）。
   - 第 313 行 `    if (scancode == 0x48) {` → `    if (scancode == SCANCODE_UP) {`（0x17835）。
   - 第 317 行 `    } else if (scancode == 0x50) {` → `    } else if (scancode == SCANCODE_DOWN) {`（0x1784D）。
   - 第 321 行 `    } else if (scancode == 0x4b) {` → `    } else if (scancode == SCANCODE_LEFT) {`（0x17866）。
   - 第 325 行 `    } else if (scancode == 0x4d) {` → `    } else if (scancode == SCANCODE_RIGHT) {`（0x1787F）。
   - 第 330 行 `    return 0;`（本函式的最後一個敘述）→ `    return MENU_SELECT_PENDING;`（0x17894）。
   - 定義與 header 的原型同樣註明：`int /* enum menu_select_result */ fd2_settings_menu_input_step(int32 *sprite_groups, int32 *disabled_flags)`（0x1781D、0x1782E、0x17894）。
8. `src/ui_menu/menucfg.c` `fd2_repaint_settings_dialog_borders`：
   - 第 368 行 `                   data_fd2_battle_cursor_screen_y * 0x2AC0;` → `                   data_fd2_battle_cursor_screen_y * (int)(TILE_SIZE * WORK_AREA_PITCH);`（0x17A04、0x17A39）。
   - 第 370～373 行的 `-0x23A0`、`0x378`、`0x3A8`、`0x2AC0` → `SETTINGS_CORNER_OFFSET_UP`、`SETTINGS_CORNER_OFFSET_LEFT`、`SETTINGS_CORNER_OFFSET_RIGHT`、`SETTINGS_CORNER_OFFSET_DOWN`（0x17A0B、0x17A12、0x17A1A、0x17A22）。
   - 第 375 行 `    for (corner_iter = 0; corner_iter < 4; corner_iter++) {` 的 `4` → `(int)MENU_SLOT_COUNT`（0x17A5B）。
   - 第 387 行 `    if (saved_char_idx != -1) {` 的 `-1` → `CHAR_IDX_NONE`（0x17A8D）。
9. `src/ui_menu/menu.c`（I:00016fd3:1、I:00018f16:1 與兩處輪詢；同一個 `if` 內的 `return` 屬 rest_ui_menu_menu，不動）：
   - `fd2_field_command_menu_loop`：緊接在 `        input_result = fd2_settings_menu_input_step(menu_options, menu_state);` 之後的第 72 行 `    } while (input_result == 0);` → `    } while (input_result == MENU_SELECT_PENDING);`（0x16FB5）；第 76 行 `    if (input_result == -1) {`（前兩行是 `    fd2_composite_battle_frame(0);` 與空行）→ `    if (input_result == MENU_SELECT_CANCELLED) {`（0x16FD3）。
   - `fd2_player_inline_action_menu_dispatch`：緊接在 `            fd2_settings_menu_input_step(menu_template, pSlot_disable_arr);` 之後的第 555 行 `    } while (input_result == 0);` → `    } while (input_result == MENU_SELECT_PENDING);`（0x18EF6）；緊接在 `    saved_cursor_x = data_fd2_battle_cursor_world_x;` 之後的第 561 行 `    if (input_result == -1) {` → `    if (input_result == MENU_SELECT_CANCELLED) {`（0x18F16）。
   - 同檔第 593、608 行（8 格縮排）的 `input_result == -1` 是其他 callee 的結果，不動。
10. 註解中的 `0x8E8`、`0x2AC0`、`-1`、掃描碼等文字（例如 menucfg.c 第 17、102、186、284 行）不動；tests/ 與其他 .c 沒有要改的地方（沒有改名）。

### 手動

- 無（兩個新 enum 由腳本依 header 在 `/fd2/ui_menu` 以最小大小新建；`fd2_settings_menu_input_step` 的回傳依原型註明套用既有的 4 byte `menu_select_result`；沒有全域、標籤、參數名或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_settings_menu_input_step | 0xffffffff | 2 | MENU_SELECT_CANCELLED | 0001781d, 00017823, 00017334-00017340, 00017352, 00017355 | 輸入步驟的取消結果（Esc）：0x1781D 回傳、0x17352 比較（沿用 enum menu_select_result） |
| expr:INT_EQUAL | 0x12 | 1 | OPTIONS_SPRITE_GROUP_BGM_ON | 000172c4-000172d6, 000174fb-00017519 | 上槽 BGM 開的精靈組（旗標為 0 時 +1 為關） |
| expr:INT_EQUAL | 0x14 | 1 | OPTIONS_SPRITE_GROUP_SFX_ON | 000172da-000172ec, 000174fb-00017519 | 左槽音效開的精靈組 |
| expr:INT_EQUAL | 0x18 | 1 | OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON | 00017306-00017318, 000174fb-00017519 | 下槽地形資訊顯示的精靈組 |
| expr:INT_NOTEQUAL | 0x16 | 1 | OPTIONS_SPRITE_GROUP_SPEED_NORMAL | 000172f0-00017302, 000174fb-00017519 | 右槽一般速度的精靈組（SETNZ，旗標為 1 時 +1 為快速） |
| local:fd2_close_settings_dialog_with_slide:UNNAMED | 0x378 | 1 | SETTINGS_CORNER_OFFSET_LEFT | 0001771c, 0001776c, 00017770 | 左槽精靈相對游標格的位移 |
| local:fd2_close_settings_dialog_with_slide:UNNAMED | 0x3a8 | 1 | SETTINGS_CORNER_OFFSET_RIGHT | 00017724, 0001776c, 00017770 | 右槽精靈相對游標格的位移 |
| local:fd2_close_settings_dialog_with_slide:UNNAMED | 0x2ac0 | 1 | SETTINGS_CORNER_OFFSET_DOWN | 0001772c, 0001776c, 00017770 | 下槽精靈相對游標格的位移 |
| local:fd2_close_settings_dialog_with_slide:UNNAMED | 0xffffdc60 | 1 | SETTINGS_CORNER_OFFSET_UP | 00017715, 0001776c, 00017770 | 上槽精靈相對游標格的位移 |
| local:fd2_close_settings_dialog_with_slide:UNNAMED\|ret:fd2_find_char_at_cursor_pos | 0xffffffff | 1 | CHAR_IDX_NONE | 000176db, 000176e0, 00017781, 00017786 | 游標格上沒有角色 |
| local:fd2_close_settings_dialog_with_slide:iVar3 | 0x4 | 1 | (int)MENU_SLOT_COUNT | 0001777b-0001777f, 00017747, 00017753 | 角落迴圈上界，有號 JL |
| local:fd2_open_settings_dialog_with_slide:UNNAMED\|ret:fd2_find_char_at_cursor_pos | 0xffffffff | 1 | CHAR_IDX_NONE | 00017431, 00017436, 00017539, 0001753e | 游標格上沒有角色 |
| local:fd2_open_settings_dialog_with_slide:corner_iter | 0x4 | 1 | (int)MENU_SLOT_COUNT | 00017533-00017537, 000174ff, 0001750b | 角落迴圈上界，有號 JL |
| local:fd2_repaint_settings_dialog_borders:UNNAMED | 0x378 | 1 | SETTINGS_CORNER_OFFSET_LEFT | 00017a12, 00017a42, 00017a45 | 左槽精靈相對游標格的位移 |
| local:fd2_repaint_settings_dialog_borders:UNNAMED | 0x3a8 | 1 | SETTINGS_CORNER_OFFSET_RIGHT | 00017a1a, 00017a42, 00017a45 | 右槽精靈相對游標格的位移 |
| local:fd2_repaint_settings_dialog_borders:UNNAMED | 0x2ac0 | 1 | SETTINGS_CORNER_OFFSET_DOWN | 00017a22, 00017a42, 00017a45 | 下槽精靈相對游標格的位移 |
| local:fd2_repaint_settings_dialog_borders:UNNAMED | 0xffffdc60 | 1 | SETTINGS_CORNER_OFFSET_UP | 00017a0b, 00017a42, 00017a45 | 上槽精靈相對游標格的位移 |
| local:fd2_repaint_settings_dialog_borders:corner_iter | 0x4 | 1 | (int)MENU_SLOT_COUNT | 00017a5a-00017a5e, 00017a66, 00017a76 | 角落迴圈上界，有號 JGE |
| ret:fd2_find_char_at_cursor_pos | 0xffffffff | 1 | CHAR_IDX_NONE | 000179e6, 000179eb, 00017a8d, 00017a92 | 游標格上沒有角色 |
| ret:fd2_settings_menu_input_step | 0x1 | 1 | MENU_SELECT_CONFIRMED | 0001782e, 00017834 | 輸入步驟的確認結果（Space、Enter） |
| ret:fd2_wait_input_with_dialog_repaint | 0x1 | 1 | SCANCODE_ESC | 00017810, 00017818, 0001781b | Esc 掃描碼（callee 已把 Delete 併入） |
| ret:fd2_wait_input_with_dialog_repaint | 0x1c | 1 | SCANCODE_ENTER | 00017829, 0001782c | Enter 掃描碼（callee 已把 0xE0、Insert 併入） |
| ret:fd2_wait_input_with_dialog_repaint | 0x39 | 1 | SCANCODE_SPACE | 00017824, 00017827 | 空白鍵掃描碼 |
| ret:fd2_wait_input_with_dialog_repaint | 0x48 | 1 | SCANCODE_UP | 00017835, 00017838 | ↑ 掃描碼 |
| ret:fd2_wait_input_with_dialog_repaint | 0x4b | 1 | SCANCODE_LEFT | 00017866, 00017869 | ← 掃描碼 |
| ret:fd2_wait_input_with_dialog_repaint | 0x4d | 1 | SCANCODE_RIGHT | 0001787f, 00017882 | → 掃描碼 |
| ret:fd2_wait_input_with_dialog_repaint | 0x50 | 1 | SCANCODE_DOWN | 0001784d, 00017850 | ↓ 掃描碼 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00016fd3:1 | MENU_SELECT_CANCELLED | rest_ui_menu_menu 退回本單位：fd2_field_command_menu_loop 中 fd2_settings_menu_input_step 回傳的取消比較（0x16FAE、0x16FB5、0x16FD3） |
| I:00018f16:1 | MENU_SELECT_CANCELLED | rest_ui_menu_menu 退回本單位：fd2_player_inline_action_menu_dispatch 中同一個回傳的取消比較（0x18EEF、0x18EF6、0x18F16） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00016fd3:1 | MENU_SELECT_CANCELLED | rest_ui_menu_menu 退回本單位：fd2_field_command_menu_loop 中 fd2_settings_menu_input_step 回傳的取消比較（0x16FAE、0x16FB5、0x16FD3） |
| I:000172d3:1 | OPTIONS_SPRITE_GROUP_BGM_ON | 上槽 BGM 開的精靈組（旗標為 0 時 +1 為關） |
| I:000172e9:1 | OPTIONS_SPRITE_GROUP_SFX_ON | 左槽音效開的精靈組 |
| I:000172ff:1 | OPTIONS_SPRITE_GROUP_SPEED_NORMAL | 右槽一般速度的精靈組（SETNZ，旗標為 1 時 +1 為快速） |
| I:00017315:1 | OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON | 下槽地形資訊顯示的精靈組 |
| I:00017352:1 | MENU_SELECT_CANCELLED | 輸入步驟的取消結果（Esc）：0x1781D 回傳、0x17352 比較（沿用 enum menu_select_result） |
| I:00017534:1 | (int)MENU_SLOT_COUNT | 角落迴圈上界，有號 JL |
| I:00017539:1 | CHAR_IDX_NONE | 游標格上沒有角色 |
| I:00017715:1 | SETTINGS_CORNER_OFFSET_UP | 上槽精靈相對游標格的位移 |
| I:0001771c:1 | SETTINGS_CORNER_OFFSET_LEFT | 左槽精靈相對游標格的位移 |
| I:00017724:1 | SETTINGS_CORNER_OFFSET_RIGHT | 右槽精靈相對游標格的位移 |
| I:0001772c:1 | SETTINGS_CORNER_OFFSET_DOWN | 下槽精靈相對游標格的位移 |
| I:0001777c:1 | (int)MENU_SLOT_COUNT | 角落迴圈上界，有號 JL |
| I:00017781:1 | CHAR_IDX_NONE | 游標格上沒有角色 |
| I:00017818:1 | SCANCODE_ESC | Esc 掃描碼（callee 已把 Delete 併入） |
| I:0001781d:1 | MENU_SELECT_CANCELLED | 輸入步驟的取消結果（Esc）：0x1781D 回傳、0x17352 比較（沿用 enum menu_select_result） |
| I:00017824:1 | SCANCODE_SPACE | 空白鍵掃描碼 |
| I:00017829:1 | SCANCODE_ENTER | Enter 掃描碼（callee 已把 0xE0、Insert 併入） |
| I:0001782e:1 | MENU_SELECT_CONFIRMED | 輸入步驟的確認結果（Space、Enter） |
| I:00017835:1 | SCANCODE_UP | ↑ 掃描碼 |
| I:0001784d:1 | SCANCODE_DOWN | ↓ 掃描碼 |
| I:00017866:1 | SCANCODE_LEFT | ← 掃描碼 |
| I:0001787f:1 | SCANCODE_RIGHT | → 掃描碼 |
| I:00017a0b:1 | SETTINGS_CORNER_OFFSET_UP | 上槽精靈相對游標格的位移 |
| I:00017a12:1 | SETTINGS_CORNER_OFFSET_LEFT | 左槽精靈相對游標格的位移 |
| I:00017a1a:1 | SETTINGS_CORNER_OFFSET_RIGHT | 右槽精靈相對游標格的位移 |
| I:00017a22:1 | SETTINGS_CORNER_OFFSET_DOWN | 下槽精靈相對游標格的位移 |
| I:00017a5b:1 | (int)MENU_SLOT_COUNT | 角落迴圈上界，有號 JGE |
| I:00017a8d:1 | CHAR_IDX_NONE | 游標格上沒有角色 |
| I:00018f16:1 | MENU_SELECT_CANCELLED | rest_ui_menu_menu 退回本單位：fd2_player_inline_action_menu_dispatch 中同一個回傳的取消比較（0x18EEF、0x18EF6、0x18F16） |
