# params_gfx_rndmenu
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 13 筆必要候選分成五類，新增四個 enum（`ui_menu.h` 三個、`save.h` 一個），另外沿用兩個已審核通過的常數。

**1. 選單面板的繪製模式：新增 `enum menu_panel_mode`（`src/include/ui_menu.h`）。** `fd2_render_chapter_intro_dialog_panels`（0x2D9FE）的第 2 個參數在 0x2DA0C 讀進 EBP，之後只用來分派四種繪製：

- 0x2DA49 `TEST EBP,EBP`／`JNZ`：0 時以游標 [0x53C57] 取第 1 個參數指向的角落位移表那一項，在角落畫游標精靈（0x2DA4D-0x2DA7E）。
- 0x2DA88 `CMP EBP,0x1`／`JZ 0x2DA96`、0x2DA8D `CMP EBP,0x3`／`JNZ 0x2DB48`：1 與 3 走同一段，畫上下兩個捲動箭頭，下箭頭以「捲動位移 + 6」與清單總數比較（0x2DAF5-0x2DB03，即 `MENU_GRID_VISIBLE_CELLS`）。其中 0x2DA96 `CMP EBP,0x3`／`JNZ` 只有 3 會先呼叫 `fd2_render_party_roster_grid`（0x2DAA6 `CALL 0x2EA90`）畫隊員名單格子。
- 0x2DB48 `CMP EBP,0x2`／`JNZ 0x2DC50`：2 畫同樣的箭頭，但下箭頭用「捲動位移 + 3」（0x2DB8F），再畫最多 3 個肖像，每個肖像在第 0x75 + i×0x1A 列（0x2DC2C-0x2DC3C）。其他值直接返回。

呼叫者傳入的值（params_input_input 的候選，本單位只讀過以確認意義）：0x2E9BC `PUSH 0x2` 在 fd2_party_roster_class_select_loop，它接著以 0x2EA1E `CALL 0x2EBE0` 畫 `fd2_render_party_roster_with_item_stat_preview`；src/ 中 chintro.c 傳 0、3 與 2（第 40、597、740 行；第 740 行即 0x2E9BC），shop.c 傳 1（第 90 行），promote.c 傳 2（第 114、265 行，即 0x30D17、0x312D5，兩處都是 `PUSH 0x2` 接 `CALL 0x2D85F`）。四個值是封閉集合，具名為：

| 成員 | 值 | asm 依據 |
| --- | --- | --- |
| `MENU_PANEL_CORNER_CURSOR` | 0 | 0x2DA49 `TEST EBP,EBP`，角落游標 0x2DA4D-0x2DA7E |
| `MENU_PANEL_SCROLL_ARROWS` | 1 | 0x2DA88，只畫捲動箭頭（格子由呼叫者自己畫） |
| `MENU_PANEL_PORTRAIT_ROW` | 2 | 0x2DB48，箭頭加最多 `MENU_PORTRAIT_ROW_VISIBLE_CELLS` 個肖像 |
| `MENU_PANEL_ROSTER_GRID` | 3 | 0x2DA8D、0x2DA96，先畫隊員名單格子再畫箭頭 |

名稱的 `PORTRAIT_ROW` 沿用已審核通過的 object2_00053f42 對同一組肖像的稱呼（`MENU_PORTRAIT_ROW_VISIBLE_CELLS`）。0 沒有本單位的候選（0x2DA49 是 `TEST`，沒有立即數），但它是同一個參數的值，src/ 的 `mode == 0` 一併改成常數名（產生的仍是 `TEST`）。`fd2_wait_input_with_chapter_dialog_blink` 同名參數與呼叫端的值屬於 params_input_input（見「## 交出的事項」）。

**2. 三列的肖像清單：沿用 `MENU_PORTRAIT_ROW_VISIBLE_CELLS`（ui_menu.h，已審核通過的 object2_00053f42 定義，值 3）。** 三個函式在迴圈前把要畫的列數截成 3：

- `fd2_render_party_roster_with_item_stat_preview`：0x2EC07 讀第 1 個參數、0x2EC0F `CMP EAX,0x3`／0x2EC12 `JLE`、0x2EC14 寫 3；迴圈的肖像在第 iter×0x1A + 0x75 列（src/ `row_y`）。唯一呼叫者 fd2_party_roster_class_select_loop 以模式 2 等待按鍵（0x2E9BC），游標與捲動位移差到 3 時捲動位移加 1（0x2E9F7 `SUB EAX,[0x5412F]`、0x2E9FD `CMP EAX,0x3`、0x2EA00 `JL`、0x2EA02 `INC [0x5412F]`）。
- `fd2_render_promote_members_grid`：0x30A6E、0x30A75 `CMP EAX,0x3`／0x30A78 `JLE`、0x30A7A 寫 3；呼叫者 fd2_revive_member_select_loop 以模式 2 等待（0x30D17），0x30D83-0x30D8E 同樣在差到 3 時捲動。
- `fd2_render_promote_candidates_grid`：0x31040、0x31048 `CMP EAX,0x3`／0x3104B `JLE`、0x3104D 寫 3；呼叫者 fd2_promote_member_select_loop 以模式 2 等待（0x312D5）。

三個清單都是模式 2 的面板：箭頭以「捲動位移 + 3」判斷（0x2DB8F），肖像的列位置與 0x2DC2C-0x2DC3C 相同。所以這個 3 與 object2_00053f42 的「肖像列一頁 3 格」是同一個量，沿用它的名稱，不另取。三處比較都是有號（`JLE`），src/ 寫成 `> (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS`；這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。

**3. 商店道具格：沿用 `MENU_GRID_VISIBLE_CELLS`（ui_menu.h，值 6）。** `fd2_render_shop_item_grid` 0x2DC66 讀第 1 個參數（道具數）、0x2DC6E `CMP EAX,0x6`／0x2DC71 `JLE`，大於 6 才截斷；0x2DC7B-0x2DC80 接著以「捲動位移 + 6」判斷，後者已由 object2_00053f42 認領為 `MENU_GRID_VISIBLE_CELLS`，該紀錄的「交出的事項」也請本函式的持有者沿用。有號比較，寫成 `> (int)MENU_GRID_VISIBLE_CELLS`。

**4. 招募畫面：新增 `enum recruit_select_count` 與 `enum recruit_grid_geometry`（ui_menu.h）。**

- 要選的人數：`fd2_run_recruitment_or_branch_screen`（0x318AD）0x318BE `MOV EBP,0xf`；0x318D7 `CMP dword ptr [0x53C03],0x1a`、0x318DE `JLE`，章節編號大於 CH27（0x1A）時 0x318E0 `MOV EBP,0x13`。EBP 在全函式保存這個值：以第 2 個參數傳給 `fd2_render_recruitment_select_screen`（畫面上方顯示它、下方顯示它減已選人數），0x31A68 `CMP EAX,EBP`／`JNZ` 與 `fd2_count_selected_chars` 的結果比較，相等才確定。所以它是「必須選滿的人數」，不是上限之外還能少選的值。命名 `RECRUIT_SELECT_COUNT = 0x0F`（第 28 章以前）與 `RECRUIT_SELECT_COUNT_CH28 = 0x13`（第 28 章起）。兩者是同一個量在不同章節的值，放在同一個 enum。
- 格子幾何：`fd2_render_recruitment_select_screen` 0x31F30 `MOV ECX,0xa`，0x31F3E 與 0x31F59 兩次 `IDIV ECX` 分別取游標格號的商（列）與餘數（欄）；0x31F40 `IMUL EAX,EAX,0x1e` 把列號乘 30 得像素列，0x31F43 再加 0x68。命名 `RECRUIT_GRID_COLUMNS = 10`、`RECRUIT_GRID_ROW_HEIGHT = 0x1E`。同一個 enum 加 `RECRUIT_GRID_COLUMN_WIDTH = 0x1C`：它是 0x31F5B 的欄距（rest_gfx_rndmenu 的候選 I:00031f5b:2），本單位不改那一處，只提供名稱，見「## 交出的事項」。IDIV 是有號除法，src/ 寫成 `% (int)RECRUIT_GRID_COLUMNS`、`/ (int)RECRUIT_GRID_COLUMNS`；乘法同樣加 `(int)`，讓整個運算式維持 int。

**5. 存檔 slot 區：新增 `enum save_slot_layout`（`src/include/save.h`）。** `fd2_render_save_slot_grid` 0x304D2-0x304E1 以移位與加法算出 slot 編號 × 0xA28（EAX = EBX×5×8；ESI = EAX；EAX ×64 再加 ESI，得 EBX×2600），0x304E3 讀第 3 個參數（存檔緩衝區）、0x304E7 `ADD ESI,0x312b`、0x304ED `ADD ESI,EAX` 得到 slot 紀錄的位址。0x312B 是存檔緩衝區中第一個 slot 紀錄的位移，0xA28 是每個 slot 紀錄的 byte 數；base_save_file 已核對 SAVE_FILE_SIZE = 0x312B + 4 × 0xA28，並留待這兩個數有名稱。命名 `SAVE_SLOT_AREA_OFFSET = 0x312B`、`SAVE_SLOT_SIZE = 0xA28`。不設計 struct：理由同 base_save_file（檢查碼與第 4 個 slot 重疊），slot 紀錄的內部版面屬於 rest_save_save 等單位。

## 型別、長度、邊界與依據

- enum 只用於常數，沒有新的儲存位置。`fd2_render_chapter_intro_dialog_panels` 的 `mode` 參數維持 `uint32`（0x2DA0C 以 dword 讀進 EBP，只做相等比較，號性無從由 asm 區分），加註 `/* enum menu_panel_mode */`，Ghidra 由 ghidra_apply.py 依原型改成 4 byte 的 enum。
- 比較的號性：0x2EC12、0x30A78、0x3104B、0x2DC71 是有號 `JLE`，常數名前加 `(int)`；0x31F3E、0x31F59 是有號 `IDIV`，除數加 `(int)`。招募人數只做相等比較（0x31A68 `JNZ`），src/ 的 `max_chars` 是 `int`，直接指定常數名，值不變。
- 邊界：招募人數 15 與 19 都小於招募畫面清空的 30 個選取 byte（src/ 的 `memset(selection_state, 0, 0x1e)`）。slot 區 0x312B + 4 × 0xA28 = 0x59CB = SAVE_FILE_SIZE，第 4 個 slot 正好到緩衝區尾。
- 本單位沒有全域，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中提到本單位候選的只有一項：

- object2_00053f42「## 交出的事項」（給 rest_gfx_rndmenu，0x2DC6E、0x2DC73）：請沿用 `MENU_GRID_VISIBLE_CELLS`，有號比較寫成 `> (int)MENU_GRID_VISIBLE_CELLS`。I:0002dc6e:1 現在是本單位的候選；讀過 0x2DC66-0x2DC89 同意，照它的寫法認領。同一則提到的 I:0002dc73:1（`draw_count = 6`）與 `draw_count = 5` 仍是 rest_gfx_rndmenu 的候選，本單位不改。

## 重大翻案

- src/ 說招募畫面的 15 或 19 是「可選人數上限」，其實是必須選滿的人數：已選人數等於它才能確定（0x31A68 `CMP EAX,EBP`／`JNZ`）。

## 交出的事項

- 給 params_input_input：`fd2_wait_input_with_chapter_dialog_blink` 的參數與呼叫端傳入的 0～3（I:0002d7ca:0、I:0002df82:0、I:0002e795:0、I:0002e9bc:0、I:00030d17:0、I:000312d5:0、I:0002d8c3:1）與本單位的 `enum menu_panel_mode` 是同一組值：該函式只把參數原樣傳給 `fd2_render_chapter_intro_dialog_panels`，並在 0x2D8C3 判斷是否為 0（角落游標）。請以逐字相同的整段 enum（見「## 套用」1）沿用，並在 src/include/input.h 與 src/input/input.c 的參數加 `/* enum menu_panel_mode */`。若要不同的名稱或分工，交編排者定案。
- 給 rest_gfx_rndmenu：同函式中與本單位候選同一個量、但不是本單位候選的立即數：I:0002ec14:1（0x2EC14）、I:00030a7a:1（0x30A7A）、I:0003104d:1（0x3104D）、I:0002dbe3:1（0x2DBE3）的 `draw_count = 3`／`icon_count = 3` 是 `MENU_PORTRAIT_ROW_VISIBLE_CELLS`；I:0002dc73:1（0x2DC73）的 `draw_count = 6` 是 `MENU_GRID_VISIBLE_CELLS`；I:00031f5b:2（0x31F5B `IMUL ...,0x1c`）是 `RECRUIT_GRID_COLUMN_WIDTH`；I:00031f8c:1（0x31F8C `MOV EBX,0xa`）與同一迴圈 0x31F9A 的 `IMUL ...,0x1e` 是 `RECRUIT_GRID_COLUMNS`／`RECRUIT_GRID_ROW_HEIGHT`（src/gfx/rndmenu.c 第 1009-1010 行）。要沿用 `enum recruit_grid_geometry` 時寫逐字相同的整段（見「## 套用」1）。M:00030495:R 等 slot 紀錄 +0xA00 的存取可沿用 `SAVE_SLOT_AREA_OFFSET`／`SAVE_SLOT_SIZE` 的說明。
- 給 rest_ui_menu_promote：招募畫面游標移動的 10（I:00031ae2:1、I:00031b08:1，0x31AE2、0x31B08）、9（I:00031acb:1，0x31ACB，每列格數減 1）與 0xB（I:00031aef:1，0x31AEF，每列格數加 1）是 `RECRUIT_GRID_COLUMNS` 的同一個量，可寫成 `RECRUIT_GRID_COLUMNS`、`(int)RECRUIT_GRID_COLUMNS - 1`、`(int)RECRUIT_GRID_COLUMNS + 1`（號性由該單位讀 asm 決定）；沿用時寫逐字相同的 enum 段落。src/ui_menu/promote.c fd2_run_recruitment_or_branch_screen 標頭第 666、689 行的 0x13／0x0F 說法可改用常數名（第 36 張也可處理）。
- 給 rest_save_save、rest_life_main：存檔 slot 區起點 0x312B（D:000302a5:1、D:000300c0:1、D:00026042:1）與每筆 0xA28 byte（src/save/save.c 第 315、412 行、src/life/main.c 第 254 行附近）是本單位 `enum save_slot_layout` 的 `SAVE_SLOT_AREA_OFFSET`、`SAVE_SLOT_SIZE`（0x304D2-0x304ED）；沿用時寫逐字相同的 enum 段落（見「## 套用」1）。src/include/save.h 的 `SAVE_FILE_SIZE = 0x59CB` 可以改寫成 `SAVE_SLOT_AREA_OFFSET + 4 * SAVE_SLOT_SIZE`（base_save_file 的交出事項），4 是 slot 數（fd2_render_save_slot_grid 的迴圈上限，rest_gfx_rndmenu 的候選），由持有它的單位決定。
- 給第 36 張（逐函式改寫）：src/gfx/rndmenu.c `fd2_render_recruitment_select_screen` 標頭第 934 行「max_chars — recruit cap (0x0F or 0x13)」與 src/ui_menu/promote.c `fd2_run_recruitment_or_branch_screen` 標頭第 666、689 行改寫成「必須選滿的人數」（`RECRUIT_SELECT_COUNT`／`RECRUIT_SELECT_COUNT_CH28`）；`fd2_render_chapter_intro_dialog_panels` 標頭第 53-72 行的 mode 0/1/3/2 改用 `enum menu_panel_mode` 的名稱。標頭是 plate 的正本，本設計不動它。依據 0x31A68、0x2DA49-0x2DB4B。

## 套用

不依賴其他未 commit 的單位。`MENU_GRID_VISIBLE_CELLS`、`MENU_PORTRAIT_ROW_VISIBLE_CELLS` 已在 HEAD 的 src/include/ui_menu.h。FD2.EXE 應不變（只把字面值換成同值的常數，有號的比較與除法加 `(int)`）。

1. **src/include/ui_menu.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* ---- globals ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。三個 enum 視為三段，各自比對：

```c
/* Layout argument of fd2_wait_input_with_chapter_dialog_blink and
 * fd2_render_chapter_intro_dialog_panels: what the panel renderer draws
 * on every animation tick while the menu waits for a key. */
enum menu_panel_mode {
    MENU_PANEL_CORNER_CURSOR = 0, /* cursor sprite at the corner of the selected option */
    MENU_PANEL_SCROLL_ARROWS = 1, /* scroll arrows of a grid of MENU_GRID_VISIBLE_CELLS cells */
    MENU_PANEL_PORTRAIT_ROW  = 2, /* scroll arrows plus up to MENU_PORTRAIT_ROW_VISIBLE_CELLS member portraits */
    MENU_PANEL_ROSTER_GRID   = 3  /* party roster grid plus its scroll arrows */
};
```

```c
/* Members to pick on the recruitment screen
 * (fd2_run_recruitment_or_branch_screen): the selection is accepted only
 * when exactly this many are picked. */
enum recruit_select_count {
    RECRUIT_SELECT_COUNT      = 0x0F, /* 15: up to CH27 */
    RECRUIT_SELECT_COUNT_CH28 = 0x13  /* 19: from CH28 on */
};
```

```c
/* Grid of the recruitment screen: a cell index is split by
 * RECRUIT_GRID_COLUMNS into a row (quotient) and a column (remainder). */
enum recruit_grid_geometry {
    RECRUIT_GRID_COLUMNS      = 10,   /* cells per row */
    RECRUIT_GRID_COLUMN_WIDTH = 0x1C, /* 28 pixels from one cell to the next in a row */
    RECRUIT_GRID_ROW_HEIGHT   = 0x1E  /* 30 pixels from one row to the next */
};
```

2. **src/include/save.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* ---- src/save/save.c ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Save slots in the save buffer: the record of slot n starts at
 * SAVE_SLOT_AREA_OFFSET + n * SAVE_SLOT_SIZE; its chapter byte
 * (SAVE_SLOT_EMPTY when unused) is at record +0xA00. */
enum save_slot_layout {
    SAVE_SLOT_AREA_OFFSET = 0x312B, /* offset of the first slot record in the save buffer */
    SAVE_SLOT_SIZE        = 0xA28   /* 2600 bytes: one slot record */
};
```

3. **src/include/gfx.h** 第 461 行：`void fd2_render_chapter_intro_dialog_panels(uint32 corner_offs_ptr, uint32 mode);` 改成 `void fd2_render_chapter_intro_dialog_panels(uint32 corner_offs_ptr, uint32 /* enum menu_panel_mode */ mode);`。

4. **src/gfx/rndmenu.c**（行號是 HEAD 的）：
   - 第 78 行 `void fd2_render_chapter_intro_dialog_panels(uint32 corner_offs_ptr, uint32 mode)` 改成 `void fd2_render_chapter_intro_dialog_panels(uint32 corner_offs_ptr, uint32 /* enum menu_panel_mode */ mode)`。
   - 第 97 行 `    if (mode == 0) {` 改成 `    if (mode == MENU_PANEL_CORNER_CURSOR) {`。
   - 第 106 行 `    } else if (mode == 1 || mode == 3) {` 改成 `    } else if (mode == MENU_PANEL_SCROLL_ARROWS || mode == MENU_PANEL_ROSTER_GRID) {`。
   - 第 107 行 `        if (mode == 3) {` 改成 `        if (mode == MENU_PANEL_ROSTER_GRID) {`。
   - 第 129 行 `    } else if (mode == 2) {` 改成 `    } else if (mode == MENU_PANEL_PORTRAIT_ROW) {`。
   - 第 274 行（fd2_render_shop_item_grid）`    if (((int32)item_count > 6)` 改成 `    if (((int32)item_count > (int)MENU_GRID_VISIBLE_CELLS)`；下一行的 `draw_count = 6` 不改。
   - 第 517 行（fd2_render_party_roster_with_item_stat_preview）、第 763 行（fd2_render_promote_members_grid）、第 877 行（fd2_render_promote_candidates_grid）三處 `    if ((int32)candidate_count > 3) {` 都改成 `    if ((int32)candidate_count > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS) {`；各自下一行的 `draw_count = 3;` 不改。
   - 第 665 行（fd2_render_save_slot_grid）`        slot_base = sav_decrypted_buf + 0x312b + slot_iter * 0xa28;` 改成 `        slot_base = sav_decrypted_buf + SAVE_SLOT_AREA_OFFSET + slot_iter * SAVE_SLOT_SIZE;`。
   - 第 1003-1004 行（fd2_render_recruitment_select_screen）
     `    cursor_off = ((int)cursor_idx % 10) * 0x1c + 0x17` 改成 `    cursor_off = ((int)cursor_idx % (int)RECRUIT_GRID_COLUMNS) * 0x1c + 0x17`；
     `               + (((int)cursor_idx / 10) * 0x1e + 0x68) * 0x140;` 改成 `               + (((int)cursor_idx / (int)RECRUIT_GRID_COLUMNS) * (int)RECRUIT_GRID_ROW_HEIGHT + 0x68) * 0x140;`。第 1009-1010 行不改。
   - 函式標頭註解都不改。

5. **src/ui_menu/promote.c**（fd2_run_recruitment_or_branch_screen）：第 756 行 `    max_chars = 0xf;` 改成 `    max_chars = RECRUIT_SELECT_COUNT;`；第 761 行 `        max_chars = 0x13;` 改成 `        max_chars = RECRUIT_SELECT_COUNT_CH28;`。標頭註解不改。

6. tests/：`grep -rn` 本設計新增的名稱與改動的字面值，tests/ 中沒有引用，不必改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_render_chapter_intro_dialog_panels#1 | 0x3 | 2 | MENU_PANEL_ROSTER_GRID | 0002da8d, 0002da90, 0002da96, 0002da99, 0002daa6 | 繪製模式 3：先畫隊員名單格子再畫捲動箭頭 |
| param:fd2_render_chapter_intro_dialog_panels#1 | 0x1 | 1 | MENU_PANEL_SCROLL_ARROWS | 0002da88, 0002da8b, 0002daae-0002db03 | 繪製模式 1：只畫捲動箭頭 |
| param:fd2_render_chapter_intro_dialog_panels#1 | 0x2 | 1 | MENU_PANEL_PORTRAIT_ROW | 0002db48, 0002db4b, 0002db8f, 0002dbd8-0002dc4e | 繪製模式 2：捲動箭頭加最多 3 個肖像 |
| param:fd2_render_party_roster_with_item_stat_preview#0 | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 0002ec0f, 0002ec12, 0002ec14, 0002e9bc, 0002e9fd | 模式 2 肖像清單一頁 3 列；有號比較寫成 (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS |
| param:fd2_render_promote_candidates_grid#0 | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 00031048, 0003104b, 0003104d, 000312d5 | 模式 2 肖像清單一頁 3 列；有號比較寫成 (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS |
| param:fd2_render_promote_members_grid#0 | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 00030a75, 00030a78, 00030a7a, 00030d17, 00030d89 | 模式 2 肖像清單一頁 3 列；有號比較寫成 (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS |
| param:fd2_render_recruitment_select_screen#1 | 0xf | 1 | RECRUIT_SELECT_COUNT | 000318be, 00031a68, 00031a6a | 招募畫面必須選滿的人數 15（第 28 章以前） |
| param:fd2_render_recruitment_select_screen#1 | 0x13 | 1 | RECRUIT_SELECT_COUNT_CH28 | 000318d7, 000318de, 000318e0, 00031a68 | 招募畫面必須選滿的人數 19（第 28 章起） |
| param:fd2_render_recruitment_select_screen#3 | 0xa | 1 | RECRUIT_GRID_COLUMNS | 00031f30, 00031f3e, 00031f59 | 招募格子每列 10 格；有號 IDIV 寫成 (int)RECRUIT_GRID_COLUMNS |
| param:fd2_render_recruitment_select_screen#3 | 0x1e | 1 | RECRUIT_GRID_ROW_HEIGHT | 00031f40, 00031f43 | 招募格子列高 30 像素 |
| param:fd2_render_save_slot_grid#2 | 0x312b | 1 | SAVE_SLOT_AREA_OFFSET | 000304d2-000304ed | 存檔緩衝區中第一個 slot 紀錄的位移 |
| param:fd2_render_shop_item_grid#0 | 0x6 | 1 | MENU_GRID_VISIBLE_CELLS | 0002dc6e, 0002dc71, 0002dc73, 0002dc80 | 道具格一頁 6 格；有號比較寫成 (int)MENU_GRID_VISIBLE_CELLS |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002da88:1 | MENU_PANEL_SCROLL_ARROWS | 繪製模式 1：只畫捲動箭頭 |
| I:0002da8d:1 | MENU_PANEL_ROSTER_GRID | 繪製模式 3：先畫隊員名單格子再畫捲動箭頭 |
| I:0002da96:1 | MENU_PANEL_ROSTER_GRID | 繪製模式 3：先畫隊員名單格子再畫捲動箭頭 |
| I:0002db48:1 | MENU_PANEL_PORTRAIT_ROW | 繪製模式 2：捲動箭頭加最多 3 個肖像 |
| I:0002dc6e:1 | MENU_GRID_VISIBLE_CELLS | 道具格一頁 6 格；有號比較寫成 (int)MENU_GRID_VISIBLE_CELLS |
| I:0002ec0f:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 模式 2 肖像清單一頁 3 列；有號比較寫成 (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS |
| I:000304e7:1 | SAVE_SLOT_AREA_OFFSET | 存檔緩衝區中第一個 slot 紀錄的位移 |
| I:00030a75:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 模式 2 肖像清單一頁 3 列；有號比較寫成 (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS |
| I:00031048:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 模式 2 肖像清單一頁 3 列；有號比較寫成 (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS |
| I:000318be:1 | RECRUIT_SELECT_COUNT | 招募畫面必須選滿的人數 15（第 28 章以前） |
| I:000318e0:1 | RECRUIT_SELECT_COUNT_CH28 | 招募畫面必須選滿的人數 19（第 28 章起） |
| I:00031f30:1 | RECRUIT_GRID_COLUMNS | 招募格子每列 10 格；有號 IDIV 寫成 (int)RECRUIT_GRID_COLUMNS |
| I:00031f40:2 | RECRUIT_GRID_ROW_HEIGHT | 招募格子列高 30 像素 |
