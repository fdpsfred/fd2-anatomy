# rest_gfx_rndstat
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 17 筆必要候選是 src/gfx/rndstat.c 六個函式中沒有其他單位認領的常數（其中 4 筆是 object2_00053a81 退回的地形資訊面板游標門檻），另認領 1 筆非必要紀錄（I:00017f7f:1）。逐筆讀過反組譯後分成六類：新增兩個 enum（都放 `src/include/gfx.h`，Ghidra `/fd2/gfx`），沿用四個既有常數，退回 4 筆，其餘保留字面。

**1. 地形資訊面板避開游標的門檻：新增 `enum terrain_hud_cursor_zone`。** `fd2_render_terrain_info_hud_panel` 在 0x1AD2A `CMP [0x53ABD],0x5`／0x1AD31 `JLE`、0x1AD33 `CMP [0x53AB9],0x3`／0x1AD3A `JGE` 都不跳時寫 0xF2（`TERRAIN_HUD_PANEL_X_RIGHT`，0x1AD3C）；否則 0x1AD48 `CMP [0x53ABD],0x5`／0x1AD4F `JLE`、0x1AD51 `CMP [0x53AB9],0x9`／0x1AD58 `JLE` 都不跳時寫 1（`TERRAIN_HUD_PANEL_X_LEFT`，0x1AD5A）；兩者都不成立時保留原值。跳躍都是有號的。
- 0x53AB9／0x53ABD 是游標在戰場視窗內的格欄、格列（`data_fd2_battle_cursor_screen_x`／`_y`，ui_menu.h；視窗 13×8 格，`BATTLE_VIEW_COLS`／`BATTLE_VIEW_ROWS`）。面板畫在第 1 個參數加上 `stride × 0x9D` 再加欄位移的位置（0x1AD64 `IMUL EAX,EDI,0x9d`、0x1AD6A、0x1AD6C），四個呼叫者傳的第 1 個參數都是工作區中視窗左上角（`data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET`，pitch `WORK_AREA_PITCH`；src/gfx/rndscene.c 第 103-109 行、src/input/input.c 第 255、303 行、src/ui_menu/menucfg.c 第 144 行），所以面板頂端在視窗第 0x9D = 157 像素列，落在格列 6（144～167），面板蓋住格列 6、7。門檻 5 是面板上方最後一個不被蓋住的格列：游標在格列 6 以下（`> 5`）才可能要移面板。
- 左側面板從視窗第 1 像素欄起，門檻 3 表示游標在格欄 0～2（0～71 像素）時被蓋住，改放右側；右側面板從第 0xF2 = 242 像素欄起（格欄 10 從 240 起），門檻 9 是右側面板左邊最後一個不被蓋住的格欄，游標在格欄 10～12 時改放左側。面板的大小由 0x1AD72-0x1AD77 取的底圖 `UI_SPRITE_TERRAIN_HUD_PANEL`（FDOTHER.DAT 第 5 項的第 0x82 個精靈）決定，以真實遊戲檔解出是 69×34：左側面板佔第 1～69 像素欄，在格欄 0～2 之內；右側面板佔第 242～310 像素欄，放得進 312 像素寬的視窗；面板佔第 157～190 像素列，在格列 6、7 之內。
- 三個值意義各不相同（一個格列、兩個格欄），所以各取一個名稱：`TERRAIN_HUD_CLEAR_ROW_LAST = 5`、`TERRAIN_HUD_LEFT_PANEL_COLS = 3`、`TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST = 9`。不寫成 `BATTLE_VIEW_ROWS - 3`、`BATTLE_VIEW_COLS - 4` 這類運算式：門檻來自面板的像素位置（0x9D、0xF2）與寬度，不是由視窗格數推出的。不併進 `enum terrain_hud_panel_x`：那個 enum 是全域 0x51A0C 的值域（`/* enum terrain_hud_panel_x */`），這三個是游標座標的比較門檻，不是它的值。
- 0x1AD2A 與 0x1AD48 是同一個門檻在兩個條件中各比一次（src/ 第 808、811 行），同一個名稱。

**2. 沿用 `CHAR_IDX_NONE`（battle.h `enum char_idx_sentinel`）。** 0x1AE0A `CALL 0x12C0D`（`fd2_find_char_at_cursor_pos`）之後 0x1AE0F `CMP EAX,-0x1`／0x1AE12 `JZ 0x1317D` 直接返回，不畫角色精靈與 HP。`fd2_find_char_at_cursor_pos` 找不到活著的角色時回傳的就是 `CHAR_IDX_NONE`（src/battle/btl_turn.c 第 126 行），battle.h 的註解也寫明這個函式回傳它。這是編排者轉交的 rest_battle_btl_ai 交出事項，結論見「## 後續事項」1。

**3. 狀態畫面左右面板的列數：沿用 `STATUS_PANEL_HEIGHT`（gfx.h `enum status_panel_geometry`）。**
- `fd2_paint_status_panel_layer_left`（0x182AD）：EBX 是列號，0x18307 `INC EBX`、0x18308 `CMP EBX,0x56`、0x1830B `JL 0x182D6`，每列呼叫一次 memmove（0x182FF），所以 0x56 是列數，不是同值的寬度 `STATUS_PANEL_LEFT_WIDTH`（寬度是 memmove 的長度參數）。比較是有號的，src/ 的列計數是 `int`，寫成 `row < STATUS_PANEL_HEIGHT`，不必轉型。
- `fd2_paint_status_panel_layer_right`（0x18312）：0x18320 `MOV EBP,0x56` 是列數初值，0x18392 `CMP EBX,EBP`／`JL` 是迴圈上限，與 params_gfx_rndstat 已套用的 0x18332 `ADD EBP,0x56`（`STATUS_PANEL_HEIGHT`）是同一個值。
- 兩筆都依 param_memmove 與 params_gfx_rndstat 交給本單位的事項（見「## 後續事項」2、3）。

**4. HP／MP 條空條的欄：沿用 `STAT_BAR_FULL_SEGMENTS`（gfx.h `enum stat_bar_geometry`，params_gfx_rndstat 定義、已套用）。** `fd2_render_horizontal_bar_segments`（0x17D6F）第 3 個參數為 0 時（0x17D8B `TEST EBP,EBP`、0x17D8D `JZ 0x17DD2`）：0x17DD7 `INC EBX`、0x17DD8 `LEA EAX,[EDI+EBX]`、0x17DDB `CMP EBX,0x65`、0x17DDE `JG 0x17DF4`，第 1～0x65 欄畫空段（0x17DE0 精靈 0x1D），EBX 到 0x66 時 0x17DF4 在第 0x66 欄畫右端蓋（精靈 0x1E）。0x65 是最後一個空段的欄 = 滿格段數減 1，寫成 `++column <= STAT_BAR_FULL_SEGMENTS - 1`：`column` 是 `int32`，比較本來就是有號的（`JG`），常數不轉型。
- 0x17DD2 `CMP EBX,0x66`／0x17DD5 `JZ 0x17E06`：只由 0x17D8D 到達，EBX 在 0x17D89 清為 0，迴圈回跳 0x17DF2 `JMP 0x17DD7` 不經過它，所以永遠不成立。它的值就是右端蓋的欄 `STAT_BAR_FULL_SEGMENTS`。WPP386 實測的寫法中，只有空條分支裡對第 3 個參數的 `filled_count != STAT_BAR_FULL_SEGMENTS` 產生這條比較（參數此時與 EBX 同為 0，編譯器比較 EBX）；單純的 `else` 或比較迴圈變數都不產生它。src/ 照這個寫法寫（`src/gfx/rndstat.c` 的 `fd2_render_horizontal_bar_segments`）。

**5. 背包格數：沿用 `INVENTORY_SLOT_COUNT`（common.h `enum runtime_char_const`）。** `fd2_render_inventory_item_grid`（0x184C0）以 EBP 為原始格號，0x186E0 `INC EBP`、0x186E1 `CMP EBP,0x8`、0x186E4 `JGE 0x11452`（共用尾段返回），0x186EA-0x186F4 以 EBP×2 + 0xA 讀 `runtime_char.inventory[EBP]`，所以 8 是 `inventory` 陣列的長度。比較是有號的；迴圈變數 `slot` 是 `int`，寫成 `slot < INVENTORY_SLOT_COUNT`，常數不轉型。

**6. 數字圖示的字距：新增 `enum decimal_number_geometry`（`DECIMAL_DIGIT_ADVANCE = 6`）。** `fd2_render_decimal_number_to_buffer` 的逐位迴圈（0x1885E-0x18886）：0x18871 `IMUL EAX,EBX,0x6`、0x18874 加上目的起點，0x18878 推入成為 `fd2_blit_indexed_sprite_rle`（0x18879）的目的位址，所以第 i 位數字畫在起點右邊 6×i 個像素：數字圖示的字距。不沿用 `MONEY_DIGIT_WIDTH`：那是 `fd2_blit_money_digit_sprite` 的滾動金錢數字條（另一組精靈與另一個繪製函式），同值不同物。src/ 的 `i * 6` 是 int32 乘法，寫成 `i * (int)DECIMAL_DIGIT_ADVANCE` 維持 int。

**7. 字元 '0'：寫成字元字面。** 0x1885E `MOVZX EAX,byte ptr [ESP+EBX]` 讀 sprintf 產生的數字字元，0x18862 加上精靈基底，0x18866 `SUB EAX,0x30` 減去字元 '0'，得基底 + 該位數字。與已審核的 param_fd2_render_decimal_number_to_buffer 對同一個函式 0x18840 的 `'0' + digit_count` 寫法一致，寫成 `'0'`。

**8. 右上面板的左上角：認領 I:00017f7f:1，寫成 `PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)`。** `fd2_render_status_screen_static_layout`（0x17EEF）0x17F7B 讀第 2 個參數（狀態畫面的面板緩衝區），0x17F7F `ADD EAX,0x91c`，0x17F84 推入成為 `fd2_dialog_sprite_blit_normal`（0x17F85）的目的位址，pitch 是 0x17F75 推入的 0x140。0x91C = 7 × 0x140 + 0x5C，第 7 列第 0x5C 欄，正是 `fd2_paint_status_panel_layer_right` 由同一個緩衝區複製的右上面板左上角（params_gfx_rndstat 對 0x1835A 已寫成同一個 `PIXEL_ADDR`）。這筆第 1 階段歸為 `plain_value`，不在任何單位的候選中；params_gfx_rndstat 的交出事項請本單位比照，本單位同意並認領，讓同一個位置在 src/ 只有一種寫法。

**9. 保留字面與退回。**
- 0x1872B `AND EDI,0x3`（`shown & 3`）：格子是 2 欄 × 4 列，序號 & 3 是欄內的列，序號 / 4 是欄（0x18703-0x1870F 的有號除以 4，第 1 階段歸為 `plain_value` 的移位數 2）。同一個版面的欄寬 0x96、列高 0x16、起點 0x2A、0x67 與除數 4 全都是字面；只把遮罩具名會讓同一組「每欄 4 列」的寫法分成兩套。保留字面 3。
- 退回 consts_ui_sprite_index（UI 精靈表 [0x53A81] 的精靈索引，由該單位為整張表統一命名，param_fd2_blit_sheet_sprite_at_offset 的交出事項已點名這幾處）：
  - D:00018288:1：`fd2_render_full_char_stat_panel` 0x18288 `LEA EAX,[ESI+0x37]`、0x1828B 推入、0x1828C 推入 [0x53A81]：第 ESI 個異常狀態圖示的精靈 0x37+ESI。
  - I:0001850c:1：`fd2_render_inventory_item_grid` 0x18505 `TEST byte ptr [ESP+0x10],0x40`、0x1850C `ADD EAX,0x3`、0x1850F 推入、0x18510 推入 [0x53A81]：已裝備時背景圖示 0x3B～0x3D 改用 0x3E～0x40。
  - I:0001aebc:1、I:0001aecc:1：`fd2_render_signed_modifier_with_icon` 0x1AEBC `MOV EBX,0x83`、值為負時 0x1AECC `MOV EBX,0x84`，0x1AEDD-0x1AEE5 以 EBX 索引 [0x53A81] 的位移表：正號、負號圖示。

## 型別、長度、邊界與依據

- 新增的兩個 enum 都只有常數，沒有任何儲存、參數或回傳註明成它們，所以 `ghidra_apply.py` 以 Watcom 給 enum 的最小大小建立（都放得進 1 byte），不改任何既有型別。沿用的四個常數都已在 Ghidra。
- 有號的比較：原版的比較都是有號跳躍（0x1AD31 `JLE`、0x1AD3A `JGE`、0x1AD4F `JLE`、0x1AD58 `JLE`、0x1830B `JL`、0x17DDE `JG`、0x186E4 `JGE`），`enum terrain_hud_cursor_zone`、`enum decimal_number_geometry` 的常數在 src/ 寫成 `(int)常數`，`enum status_panel_geometry`（0x1830B，`int row`）、`enum stat_bar_geometry`（0x17DDE，`int32 column`）與 `enum runtime_char_const`（0x186E4，`int slot`）的常數不轉型；`(int)` 加不加都不影響指令（src_conventions.md「enum 常數在三種用法要寫成 `(int)常數`」）。`data_fd2_battle_cursor_screen_x`／`_y` 是 `int32`。
- `row_count = STATUS_PANEL_HEIGHT;` 是 `uint32` 的指定（0x18320 `MOV EBP,0x56`），不需轉型。
- `char_idx == CHAR_IDX_NONE`：`enum char_idx_sentinel` 有負值成員；`char_idx` 是 `int`，仍是 `CMP EAX,-0x1`。
- `(uint8)digits[i] + digit_set - '0'`：`digit_set` 是 `uint32`，加上它之後是無號運算，`'0'`（int 0x30）轉成無號相減，與字面 0x30 相同（0x18862 `ADD`、0x18866 `SUB EAX,0x30`）。
- `i * (int)DECIMAL_DIGIT_ADVANCE`：int32 乘法，與 `i * 6` 相同（0x18871 `IMUL EAX,EBX,0x6`）。
- `PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)` 展開成 `((0) + (7) * (SCREEN_PITCH) + (0x5c))` = 0x91C，是加了括號的單一常數，`overlay_buffer + 0x91C` 不變。
- 本單位沒有全域（兩個游標座標全域屬 object2_00053a81，型別已寫在該紀錄），「## 全域型別」一節省略。
- 依據：0x1AD08-0x1AD6C、0x1AE02-0x1AE12、0x12C0D-0x12C5F、0x182AD-0x18311、0x18312-0x1839A、0x17D6F-0x17E0A、0x184C0-0x18758（0x184ED、0x18505-0x18510、0x186DF-0x186F4、0x18703-0x18731）、0x1885E-0x18886、0x18288-0x182A3、0x1AEB1-0x1AEE9、0x17F6C-0x17F85。

## 後續事項

followups.tsv 沒有任何一則。編排者轉交與已 commit 的設計紀錄中交給本單位的項目：

1. （編排者轉交）rest_battle_btl_ai「## 交出的事項」：與 `fd2_find_char_at_cursor_pos`、`fd2_find_char_by_id_or_template` 回傳值 −1 的比較沿用 `CHAR_IDX_NONE`。結論：成立。本單位只有一處與 `fd2_find_char_at_cursor_pos` 的回傳比較：0x1AE0A 呼叫 0x12C0D、0x1AE0F `CMP EAX,-0x1`、0x1AE12 `JZ` 返回，寫 `CHAR_IDX_NONE`（I:0001ae0f:1）。本單位的函式沒有呼叫 `fd2_find_char_by_id_or_template`，沒有對應的紀錄。
2. param_memmove「## 交出的事項」給 rest_gfx_rndstat、params_gfx_rndstat 那一則（I:00018308:1、I:00018320:1、I:00018332:1）：狀態面板的列數 0x56 寫 `STATUS_PANEL_HEIGHT`。結論：成立，I:00018308:1（0x18307-0x1830B）與 I:00018320:1（0x18320、0x18392）寫 `STATUS_PANEL_HEIGHT`；I:00018332:1 已由 params_gfx_rndstat 套用。同一則提到的 `fd2_paint_status_panel_layer_left` 函式標頭「row 8 * 0x140 + 0xC0」的錯誤（0x182F4 `ADD EDX,0x8c0` 是第 7 列第 0 欄）是逐函式改寫的標頭修正，param_memmove 已寫明在改寫時更正，本單位不動標頭。
3. params_gfx_rndstat「## 交出的事項」給 rest_gfx_rndstat 那一則：（a）0x17DDB 的 0x65 寫 `(int)(STAT_BAR_FULL_SEGMENTS - 1)`：成立（0x17DD7-0x17DF4）。（b）0x17DD2 的 0x66 由本單位決定怎麼記：紀錄寫 `STAT_BAR_FULL_SEGMENTS`，src/ 沒有對應的比較，不修改（理由見「## 設計」4；0x17D89、0x17D8D、0x17DD2、0x17DF2）。（c）0x18320、0x18308 寫 `STATUS_PANEL_HEIGHT`：同 2。（d）`fd2_render_status_screen_static_layout` 的 `overlay_buffer + 0x91c` 比照寫成 `PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)`：成立，認領 I:00017f7f:1（0x17F7B-0x17F85）。
4. object2_00053a81「## 決定」退回本單位的 I:0001ad2a:1、I:0001ad33:1、I:0001ad48:1、I:0001ad51:1（地形資訊面板避開游標的門檻）：結論：屬於本單位，新增 `enum terrain_hud_cursor_zone`（0x1AD2A-0x1AD5A、0x1AD64）。
5. param_fd2_blit_sheet_sprite_at_offset「## 交出的事項」提到的 0x18288（狀態圖示 0x37 起）、0x1850C（已裝備加 3）：該紀錄把它們列為 consts_ui_sprite_index 要命名的 UI 精靈表索引。結論：同意，本單位退回這兩筆與同一張表的正負號圖示 0x83、0x84（0x1AEDD-0x1AEE5）給 consts_ui_sprite_index。

## 重大翻案

無。

## 交出的事項

- 給 consts_ui_sprite_index：本單位退回 4 筆 UI 精靈表 [0x53A81] 的索引：D:00018288:1 異常狀態圖示的起始精靈 0x37（`fd2_render_full_char_stat_panel` 0x18288-0x1828C，第 ESI 個狀態畫 0x37+ESI，ESI 0～2，0x18276 `CMP ESI,0x3`）；I:0001850c:1 已裝備背景圖示相對未裝備的差 3（0x18505-0x18510，0x3B～0x3D → 0x3E～0x40）；I:0001aebc:1、I:0001aecc:1 數值修正量的正號圖示 0x83、負號圖示 0x84（`fd2_render_signed_modifier_with_icon` 0x1AEBC、0x1AECC、0x1AEDD-0x1AEE5）。
- 給第 36 張（逐函式改寫）：src/gfx/rndstat.c `fd2_render_terrain_info_hud_panel` 的函式標頭第 761-762 行以字面 5、3、9 描述面板擺放條件，改寫時可改用 `TERRAIN_HUD_CLEAR_ROW_LAST`、`TERRAIN_HUD_LEFT_PANEL_COLS`、`TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST`（0x1AD2A-0x1AD5A）；本單位不動標頭，因為標頭要與 Ghidra plate 一起改。

## 套用

不依賴其他未 commit 的單位。`STATUS_PANEL_HEIGHT`、`STAT_BAR_FULL_SEGMENTS`、`PIXEL_ADDR`、`SCREEN_PITCH`（gfx.h）、`INVENTORY_SLOT_COUNT`（common.h）、`CHAR_IDX_NONE`（battle.h）都已在 HEAD。FD2.EXE 應逐 byte 不變（`apply.py gate` 應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號是 HEAD 的行號；已移動時以引號中的原文定位。

1. **src/include/gfx.h**：下面兩段若檔中還沒有，就插在 HEAD 已有的一行 `/* HP and MP bars drawn by fd2_render_horizontal_bar_segments (character`（`enum stat_bar_geometry` 的註解第一行）之前，每段後面空一行；已有就確認逐字相同後跳過，不同就停下回報 blocked。兩個 enum 視為兩段，各自比對：

```c
/* fd2_render_terrain_info_hud_panel keeps the terrain-info panel off the
 * battle cursor. The panel is drawn from pixel row 0x9D of the battle view
 * and covers tile rows 6-7; at TERRAIN_HUD_PANEL_X_LEFT it covers tile
 * columns 0-2, at TERRAIN_HUD_PANEL_X_RIGHT (pixel column 0xF2) columns
 * 10-12. Compared with data_fd2_battle_cursor_screen_y and _x. */
enum terrain_hud_cursor_zone {
    TERRAIN_HUD_CLEAR_ROW_LAST             = 5, /* last tile row above the panel */
    TERRAIN_HUD_LEFT_PANEL_COLS            = 3, /* tile columns covered by the panel at the left */
    TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST = 9  /* last tile column left of the panel at the right */
};
```

```c
/* fd2_render_decimal_number_to_buffer draws digit i of a number
 * i * DECIMAL_DIGIT_ADVANCE pixels right of the start. */
enum decimal_number_geometry {
    DECIMAL_DIGIT_ADVANCE = 6  /* pixels from one digit to the next */
};
```

2. **src/gfx/rndstat.c**（`fd2_render_horizontal_bar_segments`）第 86 行 `            if ((int32)empty_iter > 0x65) {` 改成 `            if ((int32)empty_iter > (int)(STAT_BAR_FULL_SEGMENTS - 1)) {`。第 53-54 行的註解不改。
3. **src/gfx/rndstat.c**（`fd2_render_status_screen_static_layout`）第 152 行 `        overlay_buffer + 0x91c,` 改成 `        overlay_buffer + PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7),`。第 157 行的 0x7585 不改。
4. **src/gfx/rndstat.c**（`fd2_paint_status_panel_layer_left`）第 346 行 `    for (row = 0; (int32)row < 0x56; row = row + 1) {` 改成 `    for (row = 0; (int32)row < (int)STATUS_PANEL_HEIGHT; row = row + 1) {`。
5. **src/gfx/rndstat.c**（`fd2_paint_status_panel_layer_right`）第 387 行 `    row_count = 0x56;` 改成 `    row_count = STATUS_PANEL_HEIGHT;`。
6. **src/gfx/rndstat.c**（`fd2_render_inventory_item_grid`）第 466 行 `    for (slot_iter = 0; (int32)slot_iter < 8; slot_iter = slot_iter + 1) {` 改成 `    for (slot_iter = 0; (int32)slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter = slot_iter + 1) {`。第 474 行的 `& 3` 與第 489 行的 `+ 3` 不改。
7. **src/gfx/rndstat.c**（`fd2_render_decimal_number_to_buffer`）：
   - 第 672 行 `        fd2_blit_indexed_sprite_rle(dst + (uint32)(i * 6), stride,` 改成 `        fd2_blit_indexed_sprite_rle(dst + (uint32)(i * (int)DECIMAL_DIGIT_ADVANCE), stride,`。
   - 第 675 行 `                                          (uint32)(uint8)digit_buf[i] - 0x30);` 改成 `                                          (uint32)(uint8)digit_buf[i] - '0');`。
8. **src/gfx/rndstat.c**（`fd2_render_terrain_info_hud_panel`）：
   - 第 808 行 `    if (data_fd2_battle_cursor_screen_y > 5` 改成 `    if (data_fd2_battle_cursor_screen_y > (int)TERRAIN_HUD_CLEAR_ROW_LAST`。
   - 第 809 行 `        && data_fd2_battle_cursor_screen_x < 3) {` 改成 `        && data_fd2_battle_cursor_screen_x < (int)TERRAIN_HUD_LEFT_PANEL_COLS) {`。
   - 第 811 行 `    } else if (data_fd2_battle_cursor_screen_y > 5` 改成 `    } else if (data_fd2_battle_cursor_screen_y > (int)TERRAIN_HUD_CLEAR_ROW_LAST`。
   - 第 812 行 `               && data_fd2_battle_cursor_screen_x > 9) {` 改成 `               && data_fd2_battle_cursor_screen_x > (int)TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST) {`。
   - 第 844 行 `    if (char_idx == -1) {` 改成 `    if (char_idx == CHAR_IDX_NONE) {`。
   - 第 761-762 行的函式標頭不改。
9. 不改的：第 303 行的 `i + 0x37`、第 901、903 行的 0x83、0x84（退回 consts_ui_sprite_index）；各函式標頭註解。
10. tests/：套用前以 `grep -rn "terrain_hud_cursor_zone\|TERRAIN_HUD_CLEAR_ROW_LAST\|TERRAIN_HUD_LEFT_PANEL_COLS\|TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST\|decimal_number_geometry\|DECIMAL_DIGIT_ADVANCE" src tests` 確認沒有撞名（應無結果）；本設計沒有改名，tests/ 不需修改。
11. src/gfx/rndstat.c 只 include `fd2.h`，由它帶入 gfx.h、common.h、battle.h，不需改 include。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改（新增的兩個 enum 沒有註明在任何參數或儲存上，不改任何既有 enum 的大小或參數型別）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:g:data_fd2_battle_cursor_screen_y | 0x5 | 2 | TERRAIN_HUD_CLEAR_ROW_LAST | 0001ad2a, 0001ad31, 0001ad48, 0001ad4f, 0001ad64 | 地形資訊面板上方最後一個不被蓋住的格列；面板頂端在視窗第 0x9D 像素列（格列 6） |
| expr:INT_ADD | 0x30 | 1 | '0' | 0001885e, 00018862, 00018866 | 數字字元減去字元 '0'，與同函式 0x18840 的 '0' + digit_count 一致 |
| local:fd2_paint_status_panel_layer_left:row | 0x56 | 1 | STATUS_PANEL_HEIGHT | 000182ff, 00018307, 00018308, 0001830b | 左上面板的列數（每列一次 memmove），與 int 的列計數做有號比較 |
| local:fd2_paint_status_panel_layer_right:row | 0x56 | 1 | STATUS_PANEL_HEIGHT | 00018320, 00018332, 00018392 | 右上面板的列數初值 |
| local:fd2_render_decimal_number_to_buffer:iVar1 | 0x6 | 1 | DECIMAL_DIGIT_ADVANCE | 00018871, 00018874, 00018878, 00018879 | 數字圖示的字距 6 像素，寫成 (int)DECIMAL_DIGIT_ADVANCE |
| local:fd2_render_horizontal_bar_segments:empty_iter | 0x65 | 1 | STAT_BAR_FULL_SEGMENTS - 1 | 00017dd7, 00017ddb, 00017dde, 00017df4 | 空條最後一個空段的欄，有號比較寫成 (int)(STAT_BAR_FULL_SEGMENTS - 1) |
| local:fd2_render_inventory_item_grid:active_slot_count | 0x3 | 1 | 3 | 00018703-0001870f, 00018729, 0001872b, 0001872e | 每欄 4 列的格內列號遮罩，與同一版面的除數 4、欄寬、列高一致保留字面 |
| local:fd2_render_inventory_item_grid:icon_or_addr | 0x3 | 1 | - | 00018505, 0001850c, 0001850f, 00018510 | → consts_ui_sprite_index：已裝備背景圖示 0x3B～0x3D 改用 0x3E～0x40 的精靈索引差，UI 精靈表 [0x53A81] 的版面 |
| local:fd2_render_inventory_item_grid:slot_iter | 0x8 | 1 | INVENTORY_SLOT_COUNT | 000186e0, 000186e1, 000186e4, 000186ea-000186f4 | runtime_char.inventory 的格數，有號比較寫成 (int)INVENTORY_SLOT_COUNT |
| local:fd2_render_signed_modifier_with_icon:sign_sprite_idx | 0x83 | 1 | - | 0001aebc, 0001aedd, 0001aee3, 0001aee5 | → consts_ui_sprite_index：正號圖示是 UI 精靈表 [0x53A81] 的精靈索引 |
| local:fd2_render_signed_modifier_with_icon:sign_sprite_idx | 0x84 | 1 | - | 0001aecc, 0001aedd, 0001aee3, 0001aee5 | → consts_ui_sprite_index：負號圖示是 UI 精靈表 [0x53A81] 的精靈索引 |
| m:g:data_fd2_battle_cursor_screen_x | 0x3 | 1 | TERRAIN_HUD_LEFT_PANEL_COLS | 0001ad33, 0001ad3a, 0001ad3c | 左側地形資訊面板蓋住的格欄數（0～2），游標在其中時面板移到右側 |
| m:g:data_fd2_battle_cursor_screen_x | 0x9 | 1 | TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST | 0001ad51, 0001ad58, 0001ad5a | 右側地形資訊面板（第 0xF2 像素欄起）左邊最後一個不被蓋住的格欄 |
| ret:fd2_find_char_at_cursor_pos | 0xffffffff | 1 | CHAR_IDX_NONE | 0001ae0a, 0001ae0f, 0001ae12 | fd2_find_char_at_cursor_pos 找不到角色時的回傳值 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:00018288:1 | - | → consts_ui_sprite_index：異常狀態圖示的起始精靈 0x37 是 UI 精靈表 [0x53A81] 的索引 |
| I:00017dd2:1 | STAT_BAR_FULL_SEGMENTS | 空條右端蓋的欄；永遠不成立的進入檢查，由第 86 行的迴圈產生，src/ 沒有對應的字面 |
| I:00017f7f:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7) | 面板緩衝區中右上面板的左上角：第 7 列第 0x5C 欄，與 0x1835A 同一寫法 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00017dd2:1 | STAT_BAR_FULL_SEGMENTS | 空條右端蓋的欄；永遠不成立的進入檢查，由第 86 行的迴圈產生，src/ 沒有對應的字面 |
| I:00017ddb:1 | STAT_BAR_FULL_SEGMENTS - 1 | 空條最後一個空段的欄，有號比較寫成 (int)(STAT_BAR_FULL_SEGMENTS - 1) |
| I:00017f7f:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7) | 面板緩衝區中右上面板的左上角：第 7 列第 0x5C 欄，與 0x1835A 同一寫法 |
| D:00018288:1 | - | → consts_ui_sprite_index：異常狀態圖示的起始精靈 0x37 是 UI 精靈表 [0x53A81] 的索引 |
| I:00018308:1 | STATUS_PANEL_HEIGHT | 左上面板的列數（每列一次 memmove），與 int 的列計數做有號比較 |
| I:00018320:1 | STATUS_PANEL_HEIGHT | 右上面板的列數初值 |
| I:0001850c:1 | - | → consts_ui_sprite_index：已裝備背景圖示 0x3B～0x3D 改用 0x3E～0x40 的精靈索引差，UI 精靈表 [0x53A81] 的版面 |
| I:000186e1:1 | INVENTORY_SLOT_COUNT | runtime_char.inventory 的格數，有號比較寫成 (int)INVENTORY_SLOT_COUNT |
| I:0001872b:1 | 3 | 每欄 4 列的格內列號遮罩，與同一版面的除數 4、欄寬、列高一致保留字面 |
| I:00018866:1 | '0' | 數字字元減去字元 '0'，與同函式 0x18840 的 '0' + digit_count 一致 |
| I:00018871:2 | DECIMAL_DIGIT_ADVANCE | 數字圖示的字距 6 像素，寫成 (int)DECIMAL_DIGIT_ADVANCE |
| I:0001ad2a:1 | TERRAIN_HUD_CLEAR_ROW_LAST | 地形資訊面板上方最後一個不被蓋住的格列；面板頂端在視窗第 0x9D 像素列（格列 6） |
| I:0001ad33:1 | TERRAIN_HUD_LEFT_PANEL_COLS | 左側地形資訊面板蓋住的格欄數（0～2），游標在其中時面板移到右側 |
| I:0001ad48:1 | TERRAIN_HUD_CLEAR_ROW_LAST | 地形資訊面板上方最後一個不被蓋住的格列；面板頂端在視窗第 0x9D 像素列（格列 6） |
| I:0001ad51:1 | TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST | 右側地形資訊面板（第 0xF2 像素欄起）左邊最後一個不被蓋住的格欄 |
| I:0001ae0f:1 | CHAR_IDX_NONE | fd2_find_char_at_cursor_pos 找不到角色時的回傳值 |
| I:0001aebc:1 | - | → consts_ui_sprite_index：正號圖示是 UI 精靈表 [0x53A81] 的精靈索引 |
| I:0001aecc:1 | - | → consts_ui_sprite_index：負號圖示是 UI 精靈表 [0x53A81] 的精靈索引 |
