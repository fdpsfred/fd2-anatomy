# params_input_input
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 18 筆必要候選是 src/input/input.c 兩個函式的第 1 個參數：呼叫者推入的立即數，以及函式內與這個參數比較的立即數。兩個參數各自設計：

**1. `fd2_wait_for_action_target_input`（0x115B6）的第 1 個參數：隊伍篩選值 0～3 加上三種目標選取模式 4～6。** 0x115C7 從 [ESP+0x28] 把第 1 個參數載入 EDI，之後只拿來做相等比較：

- 0x115D1 `CMP EDI,0x6`／`JNZ`：6 時把第 2 個參數改當單位索引存到 [ESP+0xC]（0x115D6），候選數清 0（0x115DA `XOR EBP,EBP`）。確認鍵（0x11629-0x11631 的 0x39、0x1C）後 0x11637 `CMP EDI,0x6`／`JNZ 0x11719`：6 走 0x11640-0x1170F，先掃描全部單位（0x1164A `CMP EBX,[0x53BEB]`），除了那個單位自己（0x11664），只要有一個存活單位站在游標格（0x1166A-0x1168C）就不接受；再以那個單位的職業（`form_id` 為 0x1C 時當 1、狀態免疫時當 0x13，0x116B6-0x116D6）取移動消耗表，游標格地形的消耗是 0x14 時不接受（0x116FD-0x11709），否則回傳 1（0x1170F）。這是傳送術與傳送法杖選傳送目的格的模式：src/spell/spellsel.c 在法術 0x17（傳送術）選完被傳送者後以 6 呼叫（0x1D236），src/ui_menu/status.c 在道具使用效果為傳送時以 6 呼叫（0x1BDF0），兩處都把被傳送者的索引 `target_buf[0]` 當第 2 個參數。
- 0x11719 `CMP EDI,0x5`／`JZ 0x117A9`：5 時確認鍵直接回到等待按鍵，永遠不會回傳 1，只能以 ESC 取消（0x117B0-0x117B9 回傳 -1）。法術選單在單一目標法術的範圍內沒有目標時傳 5（0x1D39D-0x1D3A1）；道具選單把道具表的 `player_target_side` 原樣當這個參數（src/ui_menu/status.c 第 719-720 行），params_battle_btl_aitg 已核對沒有使用效果的道具在該欄存 5，所以那種道具也落在這個模式。
- 其他值先在 0x11722-0x11745 以「(y × 地圖寬 + x) × 4 + [0x53A51] + 7」讀游標格的 byte，是 0xFF 就不接受。這個 byte 是地圖格紀錄 +3（緩衝區有 4 byte 檔頭），`fd2_battle_reset_tile_transient_state` 在 0x4DC15 把每格的它設成 0xFF，範圍填充只改寫範圍內的格，所以「不是 0xFF」就是游標格在這次標出的範圍內。0x11747 `CMP EDI,0x4`／`JZ 0x1170F`：4 時只要游標格在範圍內就回傳 1，不檢查單位。移動選單以 4 呼叫（0x1897F，先做移動範圍填充與標記佔位格），單一目標法術在範圍內有目標時也以 4 呼叫（0x1D398）。
- 0～3 在 0x1174C `PUSH EDI` 原樣轉傳成 `fd2_scan_chars_within_manhattan_range` 的第 5 個參數，掃描游標周圍有沒有符合篩選的單位，沒有就不接受（0x11767-0x11709）。依編排者定案，0～3 是 params_battle_btl_aitg 的 `enum team_filter`（`TEAM_FILTER_*`，該單位以 0x147BC-0x147F3 的比較定義），本單位沿用，並在 common.h 寫出與它逐字相同的整段（「## 套用」第 1 步）。呼叫端 0x18F74 `PUSH 0x0` 是 `TEAM_FILTER_ENEMY`（武器攻擊選敵人），0x1BED9 `PUSH 0x3` 是 `TEAM_FILTER_PLAYER`（給予道具選我方）；其餘呼叫者推入的是表中的 `target_side`，不是立即數。

4～6 新增 `enum target_select_mode`，放在 `src/include/input.h`（函式定義在 src/input/input.c，Ghidra `/fd2/input`）：

| 成員 | 值 | asm 依據 |
| --- | --- | --- |
| `TARGET_SELECT_MARKED_TILE` | 4 | 0x11722-0x11745 範圍檢查後 0x11747 直接接受 |
| `TARGET_SELECT_CANCEL_ONLY` | 5 | 0x11719 確認鍵不接受，只能取消 |
| `TARGET_SELECT_TELEPORT_DEST` | 6 | 0x115D1 改用第 2 個參數當被傳送者，0x11640-0x1170F 佔位與地形檢查 |

不併進 `enum team_filter`（編排者定案）。參數的值分屬兩個 enum，但 0～3 不在本函式內解讀，只原樣轉傳；本函式自己分派的是 4～6，所以參數註明 `/* enum target_select_mode */`，enum 的註解寫明低於 `TARGET_SELECT_MARKED_TILE` 的值是 `enum team_filter`。

**2. `fd2_wait_input_with_chapter_dialog_blink`（0x2D85F）的第 1 個參數：沿用 `enum menu_panel_mode`。** 參數 [ESP+0x2C] 在 0x2D8B2 與 0x2D939 原樣推成 `fd2_render_chapter_intro_dialog_panels` 的第 2 個參數；本函式只在 0x2D8C3 `CMP dword ptr [ESP+0x2C],0x0`／`JNZ 0x2D901` 判斷是否為 0，0 時在四個角落畫游標精靈（0x2D8CA-0x2D8FF）。這就是 params_gfx_rndmenu 已審核通過、在 HEAD 的 src/include/ui_menu.h 的 `enum menu_panel_mode`（該紀錄以 0x2DA49-0x2DB4B 定義四個值，並在「## 交出的事項」交給本單位）。呼叫端：0x2D7CA `PUSH 0x0`（章節開頭選單）是 `MENU_PANEL_CORNER_CURSOR`，0x2DF82 `PUSH 0x1`（商店）是 `MENU_PANEL_SCROLL_ARROWS`，0x2E9BC、0x30D17、0x312D5 `PUSH 0x2`（三種一次顯示 3 列肖像的名單）是 `MENU_PANEL_PORTRAIT_ROW`，0x2E795 `PUSH 0x3`（隊員名單格子）是 `MENU_PANEL_ROSTER_GRID`。

## 型別、長度、邊界與依據

- `fd2_wait_for_action_target_input` 的 `mode`：4 byte（0x115C7 以 dword 載入 EDI），只有相等比較（0x115D1、0x11637、0x11719、0x11747 都接 JZ／JNZ），號性無從區分，維持 src/ 現在的 `int`，加 `/* enum target_select_mode */`；Ghidra 端由 ghidra_apply.py 建立 4 byte 的 `target_select_mode`。轉傳到 `fd2_scan_chars_within_manhattan_range` 的參數由 params_battle_btl_aitg 註明為 `int /* enum team_filter */`，同樣 4 byte。值域：0～3 是 `enum team_filter`，4～6 是本 enum；其他值（例如 5 以外不合法的表值）走 0x1174C 的篩選，篩選比較都不成立，確認永遠不接受。
- src/spell/spellsel.c 的模式先存進 `input_result`（`int`，回傳值也存在同一個變數，原版都在 EDI：0x1D398、0x1D3B4），指定 enum 常數不改變產生的 `MOV EDI,imm`（0x1D398、0x1D3A1）。
- `fd2_wait_input_with_chapter_dialog_blink` 的 `mode`：4 byte（0x2D8C3 以 dword 比較），只比較 0（JNZ），維持 `uint32`，加 `/* enum menu_panel_mode */`；Ghidra 中 `menu_panel_mode` 現在是 4 byte，與 `uint32` 相同，四個成員都已存在。
- 全部替換都是等值的 enum 常數，只用於相等比較與推入參數，不涉及有號比較，不需轉型。
- 本單位沒有全域，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 或同批的設計紀錄中交給本單位的有兩項，逐項讀 asm 核對：

- params_gfx_rndmenu.md「## 交出的事項」第 1 項（給 params_input_input，0x2D8C3 與呼叫端 0x2D7CA、0x2DF82、0x2E795、0x2E9BC、0x30D17、0x312D5）：成立。0x2D8B2、0x2D939 原樣把參數推給 `fd2_render_chapter_intro_dialog_panels`，0x2D8C3 只判斷 0；六個呼叫端都是 `PUSH imm` 接 `CALL 0x2D85F`。照它的要求沿用 `enum menu_panel_mode`，並在 src/include/input.h 與 src/input/input.c 的參數加 `/* enum menu_panel_mode */`（「## 套用」第 3、4 步）。enum 已在 HEAD 的 ui_menu.h，不必再插入。
- params_battle_btl_aitg.md「## 交出的事項」第 1 項（給 params_input_input，0x115C7、0x1174C、0x11637、0x11719、0x11747、0x18F74、0x1BED9）：成立。0x115C7 載入 EDI、0x1174C `PUSH EDI` 原樣轉傳，6、5、4 先在 0x11637、0x11719（以及 0x11747）分走。依編排者定案，I:00018f74:0 寫成 `TEAM_FILTER_ENEMY`、I:0001bed9:0 寫成 `TEAM_FILTER_PLAYER`，common.h 的 `enum team_filter` 段與該紀錄「## 套用」第 1 步逐字相同；4～6 命名為 `enum target_select_mode`（「## 設計」第 1 項）。

## 重大翻案

- src/input/input.c `fd2_wait_for_action_target_input` 標頭說模式 6 在游標格「有存活的我方」時不接受，其實是游標格上有任何一個存活單位（被傳送者自己除外）就不接受，不分隊伍：0x1164A-0x11693 掃描全部單位，只比較座標與是否死亡，沒有讀 `team`。
- 同一個標頭說模式 4 與 0～3 的條件是「游標格可通行」，其實是「游標格在這次標出的範圍內」：0x11722-0x11745 讀的是範圍填充寫的格 byte（`fd2_battle_reset_tile_transient_state` 在 0x4DC15 把它清成 0xFF），不是地形。

## 交出的事項

- 給第 36 張（逐函式改寫）：src/input/input.c `fd2_wait_for_action_target_input` 標頭第 545-549 行的 Mode 4／5／6／Other 改用 `enum target_select_mode` 的名稱與 `enum team_filter`，並改正「## 重大翻案」的兩點（模式 6 不接受的是任何存活單位，0x1164A-0x11693；範圍檢查是範圍標記，0x11722-0x11745）；`fd2_wait_input_with_chapter_dialog_blink` 標頭第 138-139 行的「mode==0」改用 `MENU_PANEL_CORNER_CURSOR`（0x2D8C3）。標頭是 plate 的正本，本設計不動它。

## 套用

不依賴其他未 commit 的單位：`enum team_filter` 段與 params_battle_btl_aitg 的同一段逐字相同，誰先套用都可以；`enum menu_panel_mode` 已在 HEAD 的 src/include/ui_menu.h。src/ 的修改只是新增 enum 並把字面值換成值相同的常數、在參數加 enum 註解，預期 FD2.EXE 逐 byte 不變（`apply.py gate` 應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked。行號以本紀錄寫成時的 HEAD 為準，已移動時以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/common.h`：下面這一段在檔中還沒有時就插在 `/* inventory_slot.flags bits. The game stores the byte whole: SLOT_EMPTY,` 那一行之前（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。params_battle_btl_aitg 在同一個錨點還有另一段 `enum range_code`，與本段各自獨立，本單位不插入那一段。

```c
/* Team filter taken by fd2_compute_aoe_targets (6th argument) and
 * fd2_scan_chars_within_manhattan_range (5th argument): which units count,
 * by runtime_char.team. Any other value (an item without a use effect stores
 * 5) matches no unit. The AI inverts an item's or spell's target_side for an
 * enemy actor: TEAM_FILTER_ENEMY becomes TEAM_FILTER_NOT_ENEMY, any other
 * value TEAM_FILTER_ENEMY. fd2_scan_chars_along_line_with_team_filter takes a
 * different, two-valued filter. */
enum team_filter {
    TEAM_FILTER_ENEMY     = 0, /* team == TEAM_ENEMY */
    TEAM_FILTER_NOT_ENEMY = 1, /* team != TEAM_ENEMY: NPC allies and the player's units */
    TEAM_FILTER_NPC       = 2, /* team == TEAM_NPC */
    TEAM_FILTER_PLAYER    = 3  /* team == TEAM_PLAYER */
};
```

2. `src/include/input.h`：下面這一段在檔中還沒有時就插在 HEAD 已有的一行 `/* ---- globals ---- */` 之前（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Mode argument of fd2_wait_for_action_target_input: when the confirm key
 * accepts the cursor tile. A value below TARGET_SELECT_MARKED_TILE is an
 * enum team_filter value: the tile must lie in the marked range and
 * fd2_scan_chars_within_manhattan_range, given that filter, must find a unit
 * around it. */
enum target_select_mode {
    TARGET_SELECT_MARKED_TILE   = 4, /* any tile inside the marked range */
    TARGET_SELECT_CANCEL_ONLY   = 5, /* never accepted: the player can only cancel */
    TARGET_SELECT_TELEPORT_DEST = 6  /* teleport destination of the unit in the 2nd argument: no other living unit on it, terrain the unit can enter */
};
```

3. `src/include/input.h` 的原型：
   - 第 50 行 `int fd2_wait_for_action_target_input(int mode, uint32 n_options, uint8 *pTarget_array);` 改成 `int fd2_wait_for_action_target_input(int /* enum target_select_mode */ mode, uint32 n_options, uint8 *pTarget_array);`。
   - 第 53 行 `int fd2_wait_input_with_chapter_dialog_blink(uint32 mode);` 改成 `int fd2_wait_input_with_chapter_dialog_blink(uint32 /* enum menu_panel_mode */ mode);`。
4. `src/input/input.c`（函式標頭註解都不改）：
   - 第 142 行 `int fd2_wait_input_with_chapter_dialog_blink(uint32 mode)` 改成 `int fd2_wait_input_with_chapter_dialog_blink(uint32 /* enum menu_panel_mode */ mode)`。
   - 第 167 行 `    if (mode == 0) {` 改成 `    if (mode == MENU_PANEL_CORNER_CURSOR) {`（0x2D8C3）。
   - 第 551 行 `int fd2_wait_for_action_target_input(int mode, uint32 n_options,` 改成 `int fd2_wait_for_action_target_input(int /* enum target_select_mode */ mode, uint32 n_options,`（下一行不動）。
   - 第 567 行 `    if (mode == 6) {` 改成 `    if (mode == TARGET_SELECT_TELEPORT_DEST) {`（0x115D1）。
   - 第 593 行 `            if (mode == 6) {` 改成 `            if (mode == TARGET_SELECT_TELEPORT_DEST) {`（0x11637）。
   - 第 634 行 `            if (mode != 5` 改成 `            if (mode != TARGET_SELECT_CANCEL_ONLY`（0x11719）。
   - 第 640 行 `                if (mode != 4) {` 改成 `                if (mode != TARGET_SELECT_MARKED_TILE) {`（0x11747）。
5. `src/spell/spellsel.c`（`fd2_spell_selection_menu_main`）：
   - 第 418 行 `                6, (uint32)target_buf[0], (uint8 *)0);` 的 `6` 改成 `TARGET_SELECT_TELEPORT_DEST`，即 `                TARGET_SELECT_TELEPORT_DEST, (uint32)target_buf[0], (uint8 *)0);`（0x1D236）。
   - 第 436 行 `        wait_mode = 4;` 改成 `        wait_mode = TARGET_SELECT_MARKED_TILE;`（0x1D398）。
   - 第 438 行 `            wait_mode = 5;` 改成 `            wait_mode = TARGET_SELECT_CANCEL_ONLY;`（0x1D3A1）。
6. `src/ui_menu/status.c`（`fd2_item_command_menu_dispatch`）：
   - 第 745 行 `                        6, (uint32)target_buf[0], (uint8 *)0);` 的 `6` 改成 `TARGET_SELECT_TELEPORT_DEST`（0x1BDF0）。
   - 第 787 行 `        give_target_result = fd2_wait_for_action_target_input(3,` 改成 `        give_target_result = fd2_wait_for_action_target_input(TEAM_FILTER_PLAYER,`（0x1BED9）。第 789 行 `fd2_compute_aoe_targets` 的引數 `3` 由 params_battle_btl_aitg 處理，本單位不動。
7. `src/ui_menu/menu.c`：
   - 第 383 行（`fd2_player_action_menu_loop`）`    target_result = fd2_wait_for_action_target_input(4, 0, (uint8 *)0);` 改成 `    target_result = fd2_wait_for_action_target_input(TARGET_SELECT_MARKED_TILE, 0, (uint8 *)0);`（0x1897F）。
   - 第 570 行（`fd2_player_inline_action_menu_dispatch`）`        sel = fd2_wait_for_action_target_input(0, n_targets,` 改成 `        sel = fd2_wait_for_action_target_input(TEAM_FILTER_ENEMY, n_targets,`（0x18F74）。第 529、569 行由 params_battle_btl_aitg 處理，本單位不動。
8. `fd2_wait_input_with_chapter_dialog_blink` 的呼叫端，只換括號內的數字：
   - `src/ui_menu/chintro.c` 第 40 行 `fd2_wait_input_with_chapter_dialog_blink(0);` 改成 `fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_CORNER_CURSOR);`（0x2D7CA）。
   - `src/ui_menu/chintro.c` 第 597 行 `fd2_wait_input_with_chapter_dialog_blink(3);` 改成 `fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_ROSTER_GRID);`（0x2E795）。
   - `src/ui_menu/chintro.c` 第 740 行 `fd2_wait_input_with_chapter_dialog_blink(2);` 改成 `fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_PORTRAIT_ROW);`（0x2E9BC）。
   - `src/ui_menu/promote.c` 第 114 行與第 265 行 `fd2_wait_input_with_chapter_dialog_blink(2);` 都改成 `fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_PORTRAIT_ROW);`（0x30D17、0x312D5）。
   - `src/ui_menu/shop.c` 第 90 行 `fd2_wait_input_with_chapter_dialog_blink(1);` 改成 `fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_SCROLL_ARROWS);`（0x2DF82）。
9. tests/：tests/ 的 .c 沒有呼叫這兩個函式，也沒有引用本設計的名稱，不必改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_wait_for_action_target_input#0 | 0x6 | 4 | TARGET_SELECT_TELEPORT_DEST | 000115d1, 000115d4, 000115d6, 00011637, 0001163a, 00011640-0001170f, 0001bdf0, 0001d236 | 目標選取模式 6：選傳送目的格，第 2 個參數是被傳送者 |
| param:fd2_wait_for_action_target_input#0 | 0x4 | 3 | TARGET_SELECT_MARKED_TILE | 00011722-00011745, 00011747, 0001174a, 0004dc15, 0001897f, 0001d398 | 目標選取模式 4：游標格在標出的範圍內就接受 |
| param:fd2_wait_input_with_chapter_dialog_blink#0 | 0x2 | 3 | MENU_PANEL_PORTRAIT_ROW | 0002d8b2, 0002d939, 0002e9bc, 00030d17, 000312d5 | 繪製模式 2：捲動箭頭加最多 3 個肖像，原樣傳給面板繪製 |
| param:fd2_wait_for_action_target_input#0 | 0x5 | 2 | TARGET_SELECT_CANCEL_ONLY | 00011719, 0001171c, 0001d39d-0001d3a1 | 目標選取模式 5：確認鍵永不接受，只能取消 |
| param:fd2_wait_input_with_chapter_dialog_blink#0 | 0x0 | 2 | MENU_PANEL_CORNER_CURSOR | 0002d7ca, 0002d8c3, 0002d8c8, 0002d8ca-0002d8ff | 繪製模式 0：在四個角落畫游標精靈 |
| param:fd2_wait_for_action_target_input#0 | 0x0 | 1 | TEAM_FILTER_ENEMY | 00018f74, 0001174c, 0001175f | 隊伍篩選值 0（敵人），原樣轉傳給 fd2_scan_chars_within_manhattan_range |
| param:fd2_wait_for_action_target_input#0 | 0x3 | 1 | TEAM_FILTER_PLAYER | 0001bed9, 0001174c, 0001175f | 隊伍篩選值 3（我方），原樣轉傳給 fd2_scan_chars_within_manhattan_range |
| param:fd2_wait_input_with_chapter_dialog_blink#0 | 0x1 | 1 | MENU_PANEL_SCROLL_ARROWS | 0002df82, 0002d8b2 | 繪製模式 1：只畫捲動箭頭 |
| param:fd2_wait_input_with_chapter_dialog_blink#0 | 0x3 | 1 | MENU_PANEL_ROSTER_GRID | 0002e795, 0002d8b2 | 繪製模式 3：隊員名單格子加捲動箭頭 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000115d1:1 | TARGET_SELECT_TELEPORT_DEST | 目標選取模式 6：選傳送目的格，第 2 個參數是被傳送者 |
| I:00011637:1 | TARGET_SELECT_TELEPORT_DEST | 目標選取模式 6：選傳送目的格，第 2 個參數是被傳送者 |
| I:00011719:1 | TARGET_SELECT_CANCEL_ONLY | 目標選取模式 5：確認鍵永不接受，只能取消 |
| I:00011747:1 | TARGET_SELECT_MARKED_TILE | 目標選取模式 4：游標格在標出的範圍內就接受 |
| I:0001897f:0 | TARGET_SELECT_MARKED_TILE | 目標選取模式 4：游標格在標出的範圍內就接受 |
| I:00018f74:0 | TEAM_FILTER_ENEMY | 隊伍篩選值 0（敵人），原樣轉傳給 fd2_scan_chars_within_manhattan_range |
| I:0001bdf0:0 | TARGET_SELECT_TELEPORT_DEST | 目標選取模式 6：選傳送目的格，第 2 個參數是被傳送者 |
| I:0001bed9:0 | TEAM_FILTER_PLAYER | 隊伍篩選值 3（我方），原樣轉傳給 fd2_scan_chars_within_manhattan_range |
| I:0001d236:0 | TARGET_SELECT_TELEPORT_DEST | 目標選取模式 6：選傳送目的格，第 2 個參數是被傳送者 |
| I:0001d398:1 | TARGET_SELECT_MARKED_TILE | 目標選取模式 4：游標格在標出的範圍內就接受 |
| I:0001d3a1:1 | TARGET_SELECT_CANCEL_ONLY | 目標選取模式 5：確認鍵永不接受，只能取消 |
| I:0002d7ca:0 | MENU_PANEL_CORNER_CURSOR | 繪製模式 0：在四個角落畫游標精靈 |
| I:0002d8c3:1 | MENU_PANEL_CORNER_CURSOR | 繪製模式 0：在四個角落畫游標精靈 |
| I:0002df82:0 | MENU_PANEL_SCROLL_ARROWS | 繪製模式 1：只畫捲動箭頭 |
| I:0002e795:0 | MENU_PANEL_ROSTER_GRID | 繪製模式 3：隊員名單格子加捲動箭頭 |
| I:0002e9bc:0 | MENU_PANEL_PORTRAIT_ROW | 繪製模式 2：捲動箭頭加最多 3 個肖像，原樣傳給面板繪製 |
| I:00030d17:0 | MENU_PANEL_PORTRAIT_ROW | 繪製模式 2：捲動箭頭加最多 3 個肖像，原樣傳給面板繪製 |
| I:000312d5:0 | MENU_PANEL_PORTRAIT_ROW | 繪製模式 2：捲動箭頭加最多 3 個肖像，原樣傳給面板繪製 |
