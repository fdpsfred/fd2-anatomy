# params_gfx_rndstat
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 25 筆必要候選是傳給 src/gfx/rndstat.c 七個函式的參數常數，逐筆讀過呼叫端與 callee 的反組譯後分成六類。新增三個只有一個成員的 enum（都放 `src/include/gfx.h`，Ghidra `/fd2/gfx`），沿用一個已審核通過的常數，退回 4 筆，其餘保留字面。

**1. 角色狀態畫面右上面板的列數：沿用 `STATUS_PANEL_HEIGHT`（gfx.h `enum status_panel_geometry`，param_memmove 定義、已套用）。** `fd2_paint_status_panel_layer_right`（0x18312）0x18320 `MOV EBP,0x56` 是列數；第 1 個參數 y 為負時（0x18327 `CMP [ESP+0x14],0x0`、0x1832C `JGE`）0x1832E-0x18332 `MOV EBP,[ESP+0x14]`／`ADD EBP,0x56` 把列數縮成仍在畫面內的列數，0x18392 `CMP EBX,EBP`／`JL` 是迴圈上限。0x18332 的 0x56 與 0x18320 是同一個面板高度，param_memmove 的交出事項也請本單位寫 `STATUS_PANEL_HEIGHT`。

**2. 右上面板的來源與目的位置：0x91C 寫成 `PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)`，欄 0x5C 與停住的列 7 保留字面。**
- 0x1835A `ADD EAX,0x91c` 加在第 3 個參數（來源緩衝區，0x18356）上，0x1835F 再加跳過列數 × 0x140（0x1834C-0x18353），0x1836B 加本列位移後在 0x1836E 推入當 memmove 的來源。0x91C = 7 × 0x140 + 0x5C，是 320 寬緩衝區第 7 列第 0x5C 欄（右上面板的左上角）。依 src_conventions.md「畫面位址」寫成 `PIXEL_ADDR`，與已審核的 params_anim_aniwalk 對同類來源位移（0x7585、0x8C05 等）的寫法一致。
- 0x18381 `ADD EDX,0x5c` 加在第 2 個參數（目的緩衝區，0x1837D）上，列由第 1 個參數 × 0x140 決定（0x18373-0x1837A），所以 0x5C 是目的欄。它與來源的欄相同：面板只做縱向滑動。
- 停住的位置：`fd2_open_char_status_screen` 0x17B75、0x17BF5、0x17CA0 與 `fd2_render_status_screen_slide_frame` 0x18485 推入的 7 是第 1 個參數，也就是目的列；7 與來源列相同，所以面板停在原位。左上面板同理：0x17B5F、0x17BDF、0x17C8A、0x18450 推入的 5 是 `fd2_paint_status_panel_layer_left`（0x182AD）的目的欄（0x182F4 `ADD EDX,0x8c0` = 第 7 列第 0 欄，0x182FA `ADD EDX,EBP` 加上這個參數），與來源 0x182DB 的 0x8C5（第 7 列第 5 欄）同一欄。
- 欄 0x5C、列 7、欄 5 都是畫面座標，保留字面。已審核的 params_anim_aniwalk 對同一個函式 `fd2_render_status_screen_slide_frame` 中同值同義的 0x18441（欄 5）與 0x18471（列 7）保留字面，並寫明左面板的欄 5 不是 `WIDE_PANEL_MARGIN`；本單位的 0x18450、0x18485 就在同一個函式的另一個分支（0x1842F `CMP EBX,0x6`／`JL` 之後），寫法必須一致。

**3. 狀態畫面 HP／MP 條的滿格段數：新增 `enum stat_bar_geometry`（`STAT_BAR_FULL_SEGMENTS = 0x66`），0x187AD 的乘數寫 `STAT_BAR_FULL_SEGMENTS - 1`。**
- `fd2_render_horizontal_bar_segments`（0x17D6F）的第 3 個參數是填滿段數 n（0x17D85 讀進 EBP）。n ≠ 0（0x17D8B `TEST EBP,EBP`、0x17D8D `JZ`）時：第 0 欄畫左端段（0x17D8F-0x17D9B），第 1～n−1 欄畫中段（0x17DA3-0x17DC6，目的是 EDI + EBX），第 n 欄畫右端段（0x17DC1 `LEA EAX,[EDI+EBX]` 在迴圈結束時 EBX = n，0x17DC8-0x17DCF 精靈 +2，0x17DF6-0x17DFE）。n = 0 時：第 1～0x65 欄畫空段（0x17DD7-0x17DF2，0x17DDB `CMP EBX,0x65`、`JG`），右端蓋畫在第 0x66 欄（0x17DF4）。所以空條佔第 0～0x66 欄，填滿段數 n = 0x66 時填滿部分的右端也落在第 0x66 欄，0x66 是滿格段數。
- `fd2_render_hp_or_mp_bar_proportional`（0x18795）：最大值為 0 不畫（0x1879F-0x187A4），目前值為 0 時 n = 0（0x187A6-0x187AB、0x187BE），否則 0x187AD `IMUL EDX,[ESP+0x10],0x65`、0x187B4 `SAR EDX,0x1f`、0x187B7 `IDIV [ESP+0x14]`、0x187BB `INC EAX`，n = 目前值 × 0x65 ÷ 最大值 + 1。目前值等於最大值時 n = 0x66，正是滿格。乘數 0x65 是「滿格段數減去保底的 1 段」，與已審核的 consts_hp_bar_geometry 對戰鬥面板 HP 條的處理（0x1E827 的 0x45 寫成 `HP_BAR_FULL_SEGMENTS - 1`）同一個結構，寫成 `STAT_BAR_FULL_SEGMENTS - 1`，不另取第二個名稱。
- 不沿用 `HP_BAR_FULL_SEGMENTS`：那是戰鬥對戰面板 HP 條（`fd2_render_combat_hp_bar_segments`，0x46）的段數，與這裡的 0x66 是不同的兩條橫條。名稱不用 `HP_`：同一條幾何也畫 MP 條（0x18022、0x18CED 傳 MP 的精靈基底）。名稱不用 `STATUS_`：`STATUS_*` 在 src/ 已用於狀態效果（`STATUS_AP_UP` 等），也已用於上方面板的 `STATUS_PANEL_*`；這條橫條也畫在戰鬥中選取目標時的小狀態面板（`fd2_render_mini_char_status_panel`），不限角色狀態畫面。

**4. 不醒目顯示任何背包格的哨兵：新增 `enum inventory_grid_highlight`（`INVENTORY_GRID_NO_HIGHLIGHT = -1`）。** `fd2_render_inventory_item_grid`（0x184C0）以迴圈變數 EBP（原始格號 0～7，0x184ED、0x186E0-0x186E4 `CMP EBP,0x8`）與第 2 個參數比較（0x18543 `CMP EBP,[ESP+0x38]`、0x18547 `JNZ`），相等時名稱改用選取色 0xC9（0x18549）。`fd2_open_status_screen_with_slide_in` 0x17E95 與 `fd2_equip_unequip_inventory_menu` 0x1C0B1 推入 −1：沒有任何格號等於 −1，所以每一格都畫成一般色。其他呼叫者傳游標格號（src/ui_menu/status.c 第 866 行的 `data_fd2_ui_menu_cursor_idx`），所以參數不是 enum 的值域，不在參數上加 `/* enum inventory_grid_highlight */`（與 `RLE_PALETTE_OP_PASSTHROUGH`、`TILE_ANIM_FRAME_NOT_FORCED` 同樣只給哨兵一個名稱）。

**5. 標題主選單不醒目顯示任何選項的哨兵：新增 `enum title_menu_highlight`（`TITLE_MENU_NO_HIGHLIGHT = -1`）。** `fd2_render_chapter_status_panel_segments`（0x1FF79）畫的是標題主選單的 1～3 個選項（呼叫者 `fd2_title_attract_and_main_menu` 以 `FDOTHER_TITLE_MENU_SPRITES` 的精靈表為第 1 個參數，src/anim/aniend.c 第 241-242 行）：第 2 個參數依序與 0、1、2 比較（0x1FF88、0x1FFB7、0x1FFE6 `CMP [ESP+0x8],n`／`JNZ`），相等的那一段畫選取圖（2、4、6），其他畫未選取圖（1、3、5）。0x1FEF8 推入 −1，沒有一段相等，三段都畫成未選取；它與 0x1FEFE 之後 0x1FF06-0x1FF08 的 `fd2_delay_ms(0x50)` 和下一次以選取索引重畫交替，是確定選項時的閃爍。哨兵屬於這個參數，參數的其他值是選項索引，同樣不加 enum 註明。函式名稱的 `chapter_status` 與這個用途不符，見「## 交出的事項」。

**6. 保留字面與退回。**
- 肖像精靈畫格編號 0、1、3（`fd2_paint_portrait_to_dialog_area` 的第 1 個參數；callee 0x1656F-0x1657C 以它索引 `[0x53A85]` 開頭的畫格位移表）保留字面。0x16D5F、0x2D953 的 0 是旗標為真時畫回畫格 0（0x16D56-0x16D61、0x2D94A-0x2D955）；0x16D8B、0x2D97F 的 3 是隨機倒數（0x16D69-0x16D7A、0x2D95D-0x2D96E，`rand() % 0x1E + 2`）歸零時畫的畫格，下一次再畫回 0（0x16D95、0x2D989 設旗標）；0x16524 的 1 是嘴形動畫相位 3 改畫的畫格（0x1651A-0x16529）。這些是精靈畫格的索引：同一個參數在其他約 40 處呼叫（對話、選單、商店等）傳的 0 與 3，第 1 階段都已判為單純數值（例如 0x2F543、0x2F55F、0x16028），已審核的 object2_000539a0 也只把嘴形動畫的節奏數具名，src/dialog/dialog.c 第 348 行的畫格 1 保留字面；只把本單位的 5 筆具名會讓同一個參數的寫法分成兩套。
- 地形資訊面板頂端的列 0x9D（0x1AD64 `IMUL EAX,EDI,0x9d`，0x1AD6A 加到第 1 個參數的緩衝區、0x1AD6C 再加 `data_fd2_ui_terrain_hud_panel_offset` 的欄）是畫面座標，只在這個函式出現，保留字面。欄已有名稱是因為它是全域 0x51A0C 的值（`enum terrain_hud_panel_x`），列沒有對應的儲存。
- HP 條、MP 條的精靈基底 0x17、0x1A（0x18007、0x18022、0x18CCE、0x18CED）是 UI 精靈表 `[0x53A81]` 的精靈索引：callee 以它（0x17D8F `PUSH [ESP+0x20]`）、+1（0x17DAA-0x17DAF）、+2（0x17DC8-0x17DCC）為 `fd2_blit_sheet_sprite_at_offset` 的精靈索引，精靈表是 0x17D93 推入的 `[0x53A81]`。同一張表的空條精靈 0x1D、0x1E（I:00017de0:0、I:00017df4:0）已由 param_fd2_blit_sheet_sprite_at_offset 退回 consts_ui_sprite_index，這 4 筆一併退回，由同一個單位為這張精靈表統一命名。

## 型別、長度、邊界與依據

- 新增的三個 enum 都只有常數，沒有任何儲存或參數註明成它們，所以 `ghidra_apply.py` 以 Watcom 給 enum 的最小大小建立（三個都放得進 1 byte），不改任何參數型別。`enum status_panel_geometry` 已在 Ghidra（param_memmove 套用時建立），本單位不加成員。
- 0x187AD 的乘法：src/ 現在是 `((int32)current * 0x65) / (int32)max`，原版是有號的 `IMUL`／`SAR`／`IDIV`（0x187AD-0x187B7）。`enum stat_bar_geometry` 沒有負值成員，9.5a 把它的常數當成無號；`(int32)current * (STAT_BAR_FULL_SEGMENTS - 1)` 會變成無號乘法，接著的除法也會變成無號的 `DIV`。所以寫成 `(int32)current * (int)(STAT_BAR_FULL_SEGMENTS - 1)`，整個運算式維持 int。
- 兩個 −1 哨兵：`INVENTORY_GRID_NO_HIGHLIGHT` 的 enum 有負值成員，是 `int`；傳給 `int highlight_slot`，callee 只做相等比較（0x18543 `JNZ`），仍推入 −1（`PUSH -0x1`）。`TITLE_MENU_NO_HIGHLIGHT` 傳給 `uint32 active_idx`，轉成 0xFFFFFFFF，callee 只做相等比較（0x1FF8D、0x1FFBC、0x1FFEB `JNZ`），仍是 `PUSH -0x1`。
- `STATUS_PANEL_HEIGHT` 在 `row_count = y_offset + STATUS_PANEL_HEIGHT` 是 `uint32` 的加法（0x18332 `ADD EBP,0x56`），之後的比較已把兩邊轉成 `int32`（src/ 第 394 行），不需轉型。
- `PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)` 展開成 `((0) + (7) * (SCREEN_PITCH) + (0x5c))` = 0x91C，加了括號的單一常數，`src_y_skip * 0x140 + src_buffer + 0x91C + row * 0x140` 的加法順序不變。
- 本單位沒有全域，「## 全域型別」一節省略。
- 依據：七個函式與呼叫端的反組譯：0x18312-0x1839A、0x182AD-0x18311、0x18409-0x184BF、0x17D6F-0x17E0A、0x18795-0x187D5（0x1879A-0x187C4）、0x184C0-0x18758、0x1FF79-0x20009、0x16559-0x165AB，以及各候選前後的推入序列（0x17B3F-0x17CB8、0x17E6F-0x17E9B、0x1C08E-0x1C0B4、0x1FED7-0x1FF14、0x17FF7-0x18035、0x18CBD-0x18CF7、0x164E8-0x16558、0x16D2D-0x16DA6、0x2D918-0x2D99F、0x1AD3A-0x1AD81）。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中交給本單位的項目：

1. `rebuild_info/records/data/param_memmove.md`「交出的事項」給 rest_gfx_rndstat、params_gfx_rndstat 那一則（I:00018308:1、I:00018320:1、I:00018332:1）：狀態面板的列數 0x56 寫 `STATUS_PANEL_HEIGHT`。結論：成立，本單位的 I:00018332:1 寫 `STATUS_PANEL_HEIGHT`（0x18320、0x18332、0x18392）；另兩筆（0x18308、0x18320）是 rest_gfx_rndstat 的候選，本單位不處理。同一則提到的 `fd2_paint_status_panel_layer_left` 函式標頭「row 8 * 0x140 + 0xC0」的錯誤（0x182F4 `ADD EDX,0x8c0` = 第 7 列第 0 欄）屬於逐函式改寫，本單位不動標頭。
2. `rebuild_info/records/data/params_anim_aniwalk.md`「設計」第 4 項（0x18441、0x18471）：左面板停住的欄 5、右面板停住的列 7 保留字面，且欄 5 不是 `WIDE_PANEL_MARGIN`。結論：成立，本單位同一函式的 0x18450、0x18485 與 `fd2_open_char_status_screen` 的 0x17B5F、0x17B75、0x17BDF、0x17BF5、0x17C8A、0x17CA0 照同樣的理由保留字面（0x182F4、0x182FA、0x18381-0x18384）。
3. `rebuild_info/records/data/param_fd2_blit_sheet_sprite_at_offset.md`「交出的事項」給 consts_ui_sprite_index 那一則（I:00017de0:0、I:00017df4:0，HP／MP 條的空段 0x1D 與右端蓋 0x1E）：UI 精靈表 [0x53A81] 的索引由 consts_ui_sprite_index 統一命名。結論：同一張表、同一組橫條精靈的基底 0x17、0x1A（0x17D8F-0x17DCF、0x17D93）也一併退回 consts_ui_sprite_index。

## 重大翻案

- src/gfx/rndstat.c `fd2_render_hp_or_mp_bar_proportional` 的函式標頭說 0x65（101）是「最多能填的段數」，其實滿格的填滿段數是 0x66（102）：段數 = 目前值 × 0x65 ÷ 最大值 + 1，滿血時得 0x66，右端段畫在第 0x66 欄，與空條的右端蓋同一欄（0x187AD-0x187BB、0x17DC1-0x17DCF、0x17DDB-0x17DF4）。

## 交出的事項

- 給 rest_gfx_rndstat：`fd2_render_horizontal_bar_segments` 的 0x17DDB `CMP EBX,0x65`（空條最後一個空段的欄）是 `STAT_BAR_FULL_SEGMENTS - 1`，0x17DD2 `CMP EBX,0x66`（右端蓋的欄）是 `STAT_BAR_FULL_SEGMENTS`；src/gfx/rndstat.c 第 86 行是有號比較 `(int32)empty_iter > 0x65`（0x17DDE `JG`），沿用時要寫成 `(int)(STAT_BAR_FULL_SEGMENTS - 1)`。0x17DD2 那一處在 src/ 沒有對應的比較（EBX 此時恆為 0，比較永遠不成立），由該單位決定怎麼記。要沿用時寫逐字相同的 enum 段落（見「## 套用」1）。`fd2_paint_status_panel_layer_right` 0x18320 與 `fd2_paint_status_panel_layer_left` 0x18308 的 0x56 依 param_memmove 寫 `STATUS_PANEL_HEIGHT`（本單位已同意）；`fd2_render_status_screen_static_layout` 的 `overlay_buffer + 0x91c`（src/gfx/rndstat.c 第 152 行）是同一個右上面板的左上角，可比照本單位寫成 `PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)`。
- 給 consts_ui_sprite_index：HP 條、MP 條的精靈基底 0x17、0x1A（I:00018007:0、I:00018022:0、I:00018cce:0、I:00018ced:0）是 UI 精靈表 [0x53A81] 的索引，基底、+1、+2 依序是左端段、中段、右端段（0x17D8F-0x17D9B、0x17DAA-0x17DB8、0x17DC8-0x17DCF）；與已退回的空段 0x1D、右端蓋 0x1E 是同一組。
- 給第 36 張（逐函式改寫）：（1）src/gfx/rndstat.c `fd2_render_hp_or_mp_bar_proportional` 標頭第 582-583 行「0x65 (= 101) is the maximum fillable segment count (reached when current == max)」改成滿格段數 0x66（`STAT_BAR_FULL_SEGMENTS`），0x65 是乘數（依據 0x187AD-0x187BB、0x17DC1-0x17DCF）。（2）`fd2_render_chapter_status_panel_segments` 的名稱與標頭（第 1009-1033 行「chapter-overview status tabs」「clear-status panel sprites」「end-of-game menu」）不符它的用途：它畫的是標題主選單的 1～3 個選項，精靈表是 `FDOTHER_TITLE_MENU_SPRITES`，選項數由存檔決定（src/anim/aniend.c 第 241-273 行；0x1FF79-0x20009），函式改名與標頭改寫由該票處理。本單位不動標頭，因為標頭要與 Ghidra plate 一起改。

## 套用

不依賴其他未 commit 的單位。`STATUS_PANEL_HEIGHT`、`PIXEL_ADDR`、`SCREEN_PITCH` 已在 HEAD 的 src/include/gfx.h。FD2.EXE 應逐 byte 不變（`apply.py gate` 應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號是 HEAD 的行號；已移動時以引號中的原文定位。

1. **src/include/gfx.h**：下面三段若檔中還沒有，就插在 HEAD 已有的一行 `/* data_fd2_graphics_forced_tile_anim_frame while no frame is forced: the`（第 252 行，`enum tile_anim_frame` 的註解）之前，每段後面空一行；已有就確認逐字相同後跳過，不同就停下回報 blocked。三個 enum 視為三段，各自比對：

```c
/* HP and MP bars drawn by fd2_render_horizontal_bar_segments (character
 * status screen, mini status panel): one-pixel-wide segments, one per
 * column. With n filled segments (n > 0) the fill covers columns 0..n; an
 * empty bar has its right cap in column STAT_BAR_FULL_SEGMENTS. The callers
 * scale the current value against the maximum so that a full value gives
 * n = STAT_BAR_FULL_SEGMENTS. */
enum stat_bar_geometry {
    STAT_BAR_FULL_SEGMENTS = 0x66  /* 102: filled segment count of a full bar, index of the bar's last column */
};
```

```c
/* highlight_slot of fd2_render_inventory_item_grid: the raw slot index
 * (0-7) whose item name is drawn in the selected text colour, or this value
 * to draw every name in the normal colour. */
enum inventory_grid_highlight {
    INVENTORY_GRID_NO_HIGHLIGHT = -1
};
```

```c
/* active_idx of fd2_render_chapter_status_panel_segments: the title main menu
 * option drawn selected, or this value to draw every option unselected (the
 * blink when an option is chosen). */
enum title_menu_highlight {
    TITLE_MENU_NO_HIGHLIGHT = -1
};
```

2. **src/gfx/rndstat.c**（`fd2_paint_status_panel_layer_right`）：
   - 第 390 行 `        row_count = y_offset + 0x56;` 改成 `        row_count = y_offset + STATUS_PANEL_HEIGHT;`。第 387 行的 `row_count = 0x56;` 不改。
   - 第 396 行 `                (void *)(src_y_skip * 0x140 + src_buffer + 0x91c + row * 0x140),` 改成 `                (void *)(src_y_skip * 0x140 + src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7) + row * 0x140),`。同一行與第 395 行的其他數字（0x140、第 395 行的 0x5c）不改。
3. **src/gfx/rndstat.c**（`fd2_render_hp_or_mp_bar_proportional`）第 606 行 `        segments = (uint32)(((int32)current * 0x65) / (int32)max) + 1;` 改成 `        segments = (uint32)(((int32)current * (int)(STAT_BAR_FULL_SEGMENTS - 1)) / (int32)max) + 1;`。
4. **src/ui_menu/status.c**：第 216 行（`fd2_open_status_screen_with_slide_in`）`    fd2_render_inventory_item_grid(char_idx, -1,` 改成 `    fd2_render_inventory_item_grid(char_idx, INVENTORY_GRID_NO_HIGHLIGHT,`；第 1000 行（`fd2_equip_unequip_inventory_menu`）`            fd2_render_inventory_item_grid(char_idx, -1,` 改成 `            fd2_render_inventory_item_grid(char_idx, INVENTORY_GRID_NO_HIGHLIGHT,`。第 866 行不改。
5. **src/anim/aniend.c** 第 316 行 `        fd2_render_chapter_status_panel_segments((uint32)ptr_00, 0xFFFFFFFF, menu_options);` 改成 `        fd2_render_chapter_status_panel_segments((uint32)ptr_00, TITLE_MENU_NO_HIGHLIGHT, menu_options);`。第 278-280 行的註解不改。
6. 不改的：src/ui_menu/status.c 第 282、285、297、300、318、321 行與 src/anim/aniwalk.c 第 719、729 行的 5 與 7；src/gfx/rndstat.c 第 233、235、729、731 行的 0x17、0x1a；第 816 行的 0x9d；各處 `fd2_paint_portrait_to_dialog_area(0)`、`(1)`、`(3)` 與 `paint_idx = 1`。函式標頭註解都不改。
7. tests/：套用前以 `grep -rn "stat_bar_geometry\|STAT_BAR_\|inventory_grid_highlight\|INVENTORY_GRID_NO_HIGHLIGHT\|title_menu_highlight\|TITLE_MENU_NO_HIGHLIGHT" src tests` 確認沒有撞名（應無結果，除非另一個單位已插入逐字相同的段落）；本設計沒有改名，tests/ 不需修改。
8. 修改的 .c 都只 include `fd2.h`，由它帶入 gfx.h，不需改 include。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改（新增的三個 enum 沒有註明在任何參數或儲存上，不改任何既有 enum 的大小或參數型別）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_paint_status_panel_layer_left#0 | 0x5 | 4 | 5 | 00017b5f, 00017bdf, 00017c8a, 00018450, 00018441, 000182f4, 000182fa, 000182db | 左上面板停住的目的欄（畫面座標），與 params_anim_aniwalk 的 0x18441 一致保留字面 |
| param:fd2_paint_status_panel_layer_right#0 | 0x7 | 4 | 7 | 00017b75, 00017bf5, 00017ca0, 00018485, 00018471, 00018373-0001837a, 00018381 | 右上面板停住的目的列（畫面座標），與 params_anim_aniwalk 的 0x18471 一致保留字面 |
| param:fd2_paint_portrait_to_dialog_area#0 | 0x0 | 2 | 0 | 00016d56-00016d61, 0002d94a-0002d955, 0001656f-0001657c | 肖像精靈畫格索引 0，與同一參數其他呼叫處一致保留字面 |
| param:fd2_paint_portrait_to_dialog_area#0 | 0x3 | 2 | 3 | 00016d69-00016d8d, 0002d95d-0002d981, 0001656f-0001657c | 肖像精靈畫格索引 3（隨機倒數歸零時畫的畫格），與同一參數其他呼叫處一致保留字面 |
| param:fd2_render_hp_or_mp_bar_proportional#2 | 0x17 | 2 | - | 00018007, 00018cce, 00017d8f, 00017d93, 00017daa-00017daf, 00017dc8-00017dcc | → consts_ui_sprite_index：HP 條精靈基底是 UI 精靈表 [0x53A81] 的索引，與已退回該單位的空段 0x1D、右端蓋 0x1E 同一組 |
| param:fd2_render_hp_or_mp_bar_proportional#2 | 0x1a | 2 | - | 00018022, 00018ced, 00017d8f, 00017d93, 00017daa-00017daf, 00017dc8-00017dcc | → consts_ui_sprite_index：MP 條精靈基底是 UI 精靈表 [0x53A81] 的索引，與已退回該單位的空段 0x1D、右端蓋 0x1E 同一組 |
| param:fd2_render_inventory_item_grid#1 | 0xffffffff | 2 | INVENTORY_GRID_NO_HIGHLIGHT | 00017e95, 0001c0b1, 00018543, 00018547, 00018549 | 不醒目顯示任何背包格的哨兵：沒有格號等於 −1 |
| param:fd2_paint_portrait_to_dialog_area#0 | 0x1 | 1 | 1 | 0001651a-00016529, 0001656f-0001657c | 嘴形動畫相位 3 改畫的肖像畫格 1，與 dialog.c 的 paint_idx = 1 一致保留字面 |
| param:fd2_paint_status_panel_layer_right#0 | 0x56 | 1 | STATUS_PANEL_HEIGHT | 00018320, 0001832e-00018332, 00018392 | 右上面板的列數，負的列位移加上它得到仍在畫面內的列數 |
| param:fd2_paint_status_panel_layer_right#1 | 0x5c | 1 | 0x5c | 0001837d, 00018381, 00018384, 0001835a | 右上面板的目的欄（畫面座標），保留字面 |
| param:fd2_paint_status_panel_layer_right#2 | 0x91c | 1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7) | 00018356, 0001835a, 0001835f, 0001836b, 0001836e | 來源緩衝區中右上面板的左上角：第 7 列第 0x5C 欄 |
| param:fd2_render_chapter_status_panel_segments#1 | 0xffffffff | 1 | TITLE_MENU_NO_HIGHLIGHT | 0001fef8, 0001fefe, 0001ff88, 0001ffb7, 0001ffe6 | 標題主選單全部選項畫成未選取的哨兵（確定選項時的閃爍） |
| param:fd2_render_hp_or_mp_bar_proportional#3 | 0x65 | 1 | STAT_BAR_FULL_SEGMENTS - 1 | 000187ad, 000187b4, 000187b7, 000187bb, 00017dc1, 00017ddb, 00017df4 | 目前值 × 0x65 ÷ 最大值 + 1 的乘數：滿格段數 0x66 減去保底的 1 段；有號乘除寫成 (int)(STAT_BAR_FULL_SEGMENTS - 1) |
| param:fd2_render_terrain_info_hud_panel#1 | 0x9d | 1 | 0x9d | 0001ad64, 0001ad6a, 0001ad6c | 地形資訊面板頂端的列（畫面座標），保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00016524:1 | 1 | 嘴形動畫相位 3 改畫的肖像畫格 1，與 dialog.c 的 paint_idx = 1 一致保留字面 |
| I:00016d5f:0 | 0 | 肖像精靈畫格索引 0，與同一參數其他呼叫處一致保留字面 |
| I:00016d8b:0 | 3 | 肖像精靈畫格索引 3（隨機倒數歸零時畫的畫格），與同一參數其他呼叫處一致保留字面 |
| I:00017b5f:0 | 5 | 左上面板停住的目的欄（畫面座標），與 params_anim_aniwalk 的 0x18441 一致保留字面 |
| I:00017b75:0 | 7 | 右上面板停住的目的列（畫面座標），與 params_anim_aniwalk 的 0x18471 一致保留字面 |
| I:00017bdf:0 | 5 | 左上面板停住的目的欄（畫面座標），與 params_anim_aniwalk 的 0x18441 一致保留字面 |
| I:00017bf5:0 | 7 | 右上面板停住的目的列（畫面座標），與 params_anim_aniwalk 的 0x18471 一致保留字面 |
| I:00017c8a:0 | 5 | 左上面板停住的目的欄（畫面座標），與 params_anim_aniwalk 的 0x18441 一致保留字面 |
| I:00017ca0:0 | 7 | 右上面板停住的目的列（畫面座標），與 params_anim_aniwalk 的 0x18471 一致保留字面 |
| I:00017e95:0 | INVENTORY_GRID_NO_HIGHLIGHT | 不醒目顯示任何背包格的哨兵：沒有格號等於 −1 |
| I:00018007:0 | - | → consts_ui_sprite_index：HP 條精靈基底是 UI 精靈表 [0x53A81] 的索引，與已退回該單位的空段 0x1D、右端蓋 0x1E 同一組 |
| I:00018022:0 | - | → consts_ui_sprite_index：MP 條精靈基底是 UI 精靈表 [0x53A81] 的索引，與已退回該單位的空段 0x1D、右端蓋 0x1E 同一組 |
| I:00018332:1 | STATUS_PANEL_HEIGHT | 右上面板的列數，負的列位移加上它得到仍在畫面內的列數 |
| I:0001835a:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7) | 來源緩衝區中右上面板的左上角：第 7 列第 0x5C 欄 |
| I:00018381:1 | 0x5c | 右上面板的目的欄（畫面座標），保留字面 |
| I:00018450:0 | 5 | 左上面板停住的目的欄（畫面座標），與 params_anim_aniwalk 的 0x18441 一致保留字面 |
| I:00018485:0 | 7 | 右上面板停住的目的列（畫面座標），與 params_anim_aniwalk 的 0x18471 一致保留字面 |
| I:000187ad:2 | STAT_BAR_FULL_SEGMENTS - 1 | 目前值 × 0x65 ÷ 最大值 + 1 的乘數：滿格段數 0x66 減去保底的 1 段；有號乘除寫成 (int)(STAT_BAR_FULL_SEGMENTS - 1) |
| I:00018cce:0 | - | → consts_ui_sprite_index：HP 條精靈基底是 UI 精靈表 [0x53A81] 的索引，與已退回該單位的空段 0x1D、右端蓋 0x1E 同一組 |
| I:00018ced:0 | - | → consts_ui_sprite_index：MP 條精靈基底是 UI 精靈表 [0x53A81] 的索引，與已退回該單位的空段 0x1D、右端蓋 0x1E 同一組 |
| I:0001ad64:2 | 0x9d | 地形資訊面板頂端的列（畫面座標），保留字面 |
| I:0001c0b1:0 | INVENTORY_GRID_NO_HIGHLIGHT | 不醒目顯示任何背包格的哨兵：沒有格號等於 −1 |
| I:0001fef8:0 | TITLE_MENU_NO_HIGHLIGHT | 標題主選單全部選項畫成未選取的哨兵（確定選項時的閃爍） |
| I:0002d953:0 | 0 | 肖像精靈畫格索引 0，與同一參數其他呼叫處一致保留字面 |
| I:0002d97f:0 | 3 | 肖像精靈畫格索引 3（隨機倒數歸零時畫的畫格），與同一參數其他呼叫處一致保留字面 |
