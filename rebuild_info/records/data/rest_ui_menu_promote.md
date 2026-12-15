# rest_ui_menu_promote
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/ui_menu/promote.c 中其他單位沒有列為候選的 50 筆必要紀錄，全部是 `named_const`，分在七個函式：`fd2_revive_member_select_loop`（0x30C22）、`fd2_run_revive_menu_main`（0x30DC3）、`fd2_promote_member_select_loop`（0x311DC）、`fd2_run_class_promotion_menu_main`（0x31385）、`fd2_execute_class_promotion_with_dialog`（0x31602）、`fd2_build_promotion_candidates_with_targets`（0x31793）、`fd2_run_recruitment_or_branch_screen`（0x318AD）。七個函式都逐條讀過反組譯，另讀了 callee `fd2_wait_input_with_recruitment_repaint`（0x32004）、`fd2_count_selected_chars`（0x320CE）、`fd2_reorder_party_by_selection`（0x320FC）。沒有 struct、陣列或全域要設計，也不新增 enum：每一筆都沿用已有的常數（`INVENTORY_SLOT_NOT_FOUND` 由同批的 rest_ui_menu_status 新增，其餘都在 HEAD 的 header 中），或保留字面。

**1. 選取迴圈的結果碼：沿用 ui_menu.h 的 `enum menu_select_result`（rest_ui_menu_chintro）。** 兩個名單選取迴圈的結構與 chintro 的三個迴圈相同：結果暫存器 ESI 先清成 0（0x30C38、0x311F2 `XOR ESI,ESI`），Enter／空白鍵設成 1（0x30DA5、0x31367 `MOV ESI,0x1`），Esc 設成 −1（0x30DB1、0x31373 `MOV ESI,0xffffffff`），0 就回到讀鍵（0x30DB6-0x30DB8、0x31378-0x3137A `TEST ESI,ESI`／`JZ`），非 0 時經 0x2D3F8 的共用尾段 `MOV EAX,ESI` 回傳（0x30DBE、0x31380 `JMP 0x2d3f8`，與 chintro class 迴圈的 0x2EA8B、rest_save_save 的 0x3072A 同一個尾段）。呼叫者以 `CMP reg,-0x1`／`JZ` 判斷取消（0x30E9F、0x31472）。所以 1、−1、0 寫 `MENU_SELECT_CONFIRMED`、`MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`（0 的初值與迴圈條件是 `XOR`／`TEST`，沒有立即數紀錄，不認領，src/ 一併改寫），兩個函式的回傳註明 `int /* enum menu_select_result */`。不沿用 `enum dialog_prompt_result`：理由同 chintro 設計第 1 項（那是 `fd2_dialog_yes_no_prompt_loop` 是非提示框的結果，沒有 0；本單位兩個函式是選單的選取迴圈，0 是迴圈條件本身）。

   招募畫面 `fd2_run_recruitment_or_branch_screen` 的 EDI 也是同一種三值結果：0x318C3 `XOR EDI,EDI`，Esc 設成 −1（0x31A38），選滿人數時設成 1（0x31A6C），0x31B36-0x31B38 `TEST EDI,EDI`／`JZ 0x31a1e` 為 0 就繼續讀鍵；離開迴圈後 0x31BCE `CMP EDI,0x1`／`JNZ` 只有確定才重載肖像與檢查必要角色。所以 0x31A38、0x31A6C、0x31BCE 寫 `MENU_SELECT_CANCELLED`、`MENU_SELECT_CONFIRMED`，src/ 的初值與迴圈條件寫 `MENU_SELECT_PENDING`。必要角色的檢查把 `fd2_require_char_id_in_active_party`（0x31DBE）的 0／1 回傳寫回 EDI（0x31CC1、0x31CD2 `MOV EDI,EAX`），0x31CD4 `CMP EDI,0x1`／`JNZ 0x31db2` 不是 1 時清成 0 回傳。這時 EDI 的意義仍是「選取是否成立」：沒有必要角色的章節保持迴圈的 1，有必要角色時以找到（1）或沒找到（0）取代；1 仍是成立，所以 0x31CD4 也寫 `MENU_SELECT_CONFIRMED`（必要角色檢查的 0 只是「不成立」，不是迴圈中的 `MENU_SELECT_PENDING`，src/ 中第 919 行等 `result_flag = found;`、`result_flag = 0;` 不改寫成 enum 常數）。函式本身的回傳只有 0 與 1（0x31DB2 `XOR EDI,EDI`、0x31DB4 `MOV EAX,EDI`），不以 enum 註明。

**2. 是非提示框的取消：沿用 dialog.h 的 `DIALOG_PROMPT_CANCELLED`（編排者轉交的 rest_dialog_dialog 事項）。** 三處都是 `fd2_dialog_yes_no_prompt_loop`（0x19953）的回傳值與 −1 比較：0x30F1F `CALL 0x19953`／0x30F24 `MOV ESI,EAX`／0x30F2B `CMP ESI,-0x1`／`JZ 0x30f84`；0x314E8／0x314ED `MOV EBX,EAX`／0x314F9 `CMP EBX,-0x1`／`JZ 0x31396`；0x31D89／0x31D8E `MOV EBX,EAX`／0x31DA4 `CMP EBX,-0x1`／`JZ 0x31db2`。callee 只回傳 1 與 −1（rest_dialog_dialog 的依據 0x19DA3、0x19DC1），與 `enum dialog_prompt_result` 同義。本單位沒有與 1 比較的呼叫處。

**3. 掃描碼：沿用 input.h 的 `enum bios_scancode`（編排者定案，rest_input_input）。** 兩個名單迴圈比較 `fd2_wait_input_with_chapter_dialog_blink`（0x2D85F）的回傳值，它是 `MOVZX EAX,byte ptr [0x53a8e]`（0x2D9EF），即 INT 16h 的 AH，已把 0xE0、0x52 改成 0x1C、0x53 改成 0x01（chintro 設計第 3 項的依據）。招募畫面比較 `fd2_wait_input_with_recruitment_repaint`（0x32004）的回傳值：0x32081 `CALL 0x36d98`（INT 16h，AH=0x10）後，0xE0、0x52 或 AL=0x20 改成 0x1C（0x32090-0x320A8），0x53 改成 0x01（0x320B6-0x320BB），0x320C2 `MOVZX EAX,byte ptr [0x53a8e]` 回傳。0x01、0x1C、0x39、0x48、0x4B、0x4D、0x50 寫 `SCANCODE_ESC`、`SCANCODE_ENTER`、`SCANCODE_SPACE`、`SCANCODE_UP`、`SCANCODE_LEFT`、`SCANCODE_RIGHT`、`SCANCODE_DOWN`。0x31A58 `MOV EBX,0x4d` 是 Enter 處理後把掃描碼改成 → 鍵、讓接下來 0x31AA2 的 → 處理也執行，同一個值寫 `SCANCODE_RIGHT`。全部是 `JZ`／`JNZ` 的等值比較或指定，不必轉型。

**4. 名單捲動：沿用 ui_menu.h 的 `MENU_PORTRAIT_ROW_VISIBLE_CELLS`（object2_00053f42 交來的寫法）。** `fd2_promote_member_select_loop` 0x31340-0x3134E `游標 − 捲動位移`、`CMP EAX,0x3`／`JL`，不跳時捲動位移加 1（0x31350）並呼叫 0x2E19B 上捲；讀鍵模式是 2（0x312D5 `PUSH 0x2`，`MENU_PANEL_PORTRAIT_ROW`），與 revive 迴圈 0x30D89（object2_00053f42 已認領成同一個名稱）同型。游標與捲動位移都是 `int32`，寫 `data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset >= MENU_PORTRAIT_ROW_VISIBLE_CELLS`，有號比較編成同一個 `CMP EAX,0x3`／`JL`。

**5. 面板滑入：沿用 dialog.h 的 `DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`，畫格初值 5 保留字面（同 chintro 設計第 6 項）。** 兩個名單迴圈先把面板畫在合成緩衝區的第 0x70 列（0x30CCC、0x31286 `ADD EAX,0x8c05`），再以 EBX = 5（0x30CF0、0x312AE）遞減到 0（0x30D12-0x30D15、0x312D0-0x312D3）呼叫 0x1974C `fd2_slide_panel_down_step`，第 1 個參數是 `EBX × 0xD + 0x70`（0x30D03-0x30D09、0x312C1-0x312C7）。0x70 是下方對話框列帶的頂列，0xD 是每格移動的列數，與 rest_dialog_dialog 為 `fd2_close_intro_dialog_with_slide_out`（0x2D339-0x2D33C）訂的寫法相同，寫 `frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW`。revive 迴圈的 0xD（I:00030d03:2）第 1 階段歸為 plain_value，不在候選中，因 src/ 改寫而認領（同 chintro 的 I:0002e781:2）。畫格初值 5 不是 `DIALOG_SLIDE_OUT_FRAME_END`（滑出是 1～5，滑入是 5～0），asm 中沒有可以連結的名稱，保留字面（promote 迴圈的 I:000312ae:1 在決定表寫 5；revive 迴圈的 I:00030cf0:1 是 plain_value，不認領）。

**6. 狀態畫面滑動畫格：沿用 anim.h 的 `STATUS_SLIDE_FRAME_COUNT`（rest_spell_spellsel 交來的寫法）。** 招募畫面以 0x18409 `fd2_render_status_screen_slide_frame` 播放滑入與滑出：滑入 0x319D4 `MOV EBX,0xb` 遞減到負值離開（0x319F6-0x319F9），0x319FB `CMP EBX,0xb` 在第一格播放音效；滑出 0x31B3E `XOR EBX,EBX` 遞增，0x31B5E `CMP EBX,0xb`／0x31B61 `JG` 離開。畫格索引 0～0xB 共 12 格，與 spellsel 的滑入初值（0x1D097）與滑出條件（0x1D0FD）是同一個量。滑入初值與等值比較寫 `STATUS_SLIDE_FRAME_COUNT - 1`；滑出條件寫 `i <= STATUS_SLIDE_FRAME_COUNT - 1`（原版是 `CMP EBX,0xb`／有號 `JG`，比較的常數就是最後一格本身）。0x31A00 的 5 與 0x31B67 的 7（播放第二次音效的畫格）是 plain_value，不在候選中，不改。

**7. 招募畫面的格子：沿用 ui_menu.h 的 `RECRUIT_GRID_COLUMNS`（params_gfx_rndmenu 交來的寫法）。** 0x31E80 `fd2_render_recruitment_select_screen` 以 10 除格位索引得到列與欄（params_gfx_rndmenu 的依據 0x31F30、0x31F8C）。↑：0x31ACB `CMP ESI,0x9`／0x31ACE `JLE`（有號）第一列不動，0x31AE2 `SUB ESI,0xa` 上移一列；↓：0x31AEA-0x31AF4 `人數 − 0xB`、`CMP ESI,EAX`／`JGE`（有號）時不動，0x31B08 `ADD ESI,0xa` 下移一列。10 是每列格數，9 是第一列最後一格，0xB 是「下移後的 ESI + 10 必須小於人數 − 1（格數）」換算成移動前的界限（人數 − 1 − 10）。寫法：`cursor_idx > RECRUIT_GRID_COLUMNS - 1`、`cursor_idx -= RECRUIT_GRID_COLUMNS`、`cursor_idx < data_fd2_shared_menu_party_member_count - (RECRUIT_GRID_COLUMNS + 1)`、`cursor_idx += RECRUIT_GRID_COLUMNS`；`cursor_idx` 是 `int`、人數全域是 `int32`，兩個比較都是有號，enum 常數不必轉型。0xB 寫成括號內的常數運算式，保證編譯成單一的 `SUB EAX,0xb`。

**8. 招募畫面面板的位移：寫成 `PIXEL_ADDR(0, SCREEN_PITCH, x, y)`。** 三個面板圖層畫在 320 寬的面板緩衝區（0x31909-0x3191A malloc 0xFA00，0x31948-0x31957 從背景快照複製）：0x31971 `ADD EAX,0x91c`（0x56 精靈，fd2_dialog_sprite_blit_normal）= 第 7 列第 0x5C 欄；0x31991 `ADD EAX,0x7585`（0x5A 精靈）= 第 0x5E 列第 5 欄；0x319B3 `ADD EAX,0x8c5`（精靈 0x89，fd2_blit_indexed_sprite_rle）= 第 7 列第 5 欄。這三個位置與狀態畫面的三塊面板相同（右上面板第 0x5C 欄、第 7 列：gfx.h `enum status_panel_geometry` 的註解，src/gfx/rndstat.c 已寫 `PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)`；下方面板第 0x5E 列、第 `WIDE_PANEL_MARGIN` 欄：`enum status_panel_lower_geometry` 的註解，src/anim/aniwalk.c 已寫 `PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E)`；左上面板第 5 欄、第 7 列：`enum status_panel_geometry` 的註解寫「from column 5」），之後由 `fd2_render_status_screen_slide_frame` 滑入。寫法沿用 src/ 已有的形式：`PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)`、`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E)`、`PIXEL_ADDR(0, SCREEN_PITCH, 5, 7)`。下方面板是橫跨整個畫面、每列 `WIDE_PANEL_WIDTH` byte 的寬面板，第 5 欄就是 `WIDE_PANEL_MARGIN`；左上面板寬 0x56（`STATUS_PANEL_LEFT_WIDTH`），不是寬面板，它的第 5 欄由 `fd2_paint_status_panel_layer_left`（0x182AD）的目的欄參數決定：0x182DB 來源 `ADD EAX,0x8c5`，0x182F4 目的 `ADD EDX,0x8c0` 再於 0x182FA `ADD EDX,EBP` 加上呼叫者推入的 5（0x17B5F、0x18450 `PUSH 0x5`），與寬面板的 0x136 範圍沒有 asm 上的關聯，所以不寫 `WIDE_PANEL_MARGIN`，保留字面 5（與 src/gfx/rndstat.c 第 348 行同一個 0x8C5 的字面一致）。列與欄沒有既有的具名常數，本單位不新增（第 7 列、第 0x5C 欄、左上面板的第 5 欄只出現在狀態畫面的註解中）。

**9. 轉職目標形態 0x34：沿用 common.h 的 `CHAR_YUNI_SUMMONER`（consts_char_id 交來的寫法）。** 0x31829 `CMP EBX,0x9`（形態 9 悠妮）且 0x3182E-0x3183F 持有道具 0x5A 時，0x31846 `MOV byte ptr [EDI+EBX],0x34` 把目標形態改成 0x34；主流程 0x3150F `CMP dword ptr [ESP+0x40],0x34`／`JNZ` 認出這個目標，改用道具 0x5A 當要消耗的道具（0x31516）。0x34 是悠妮轉職成召喚師的形態（consts_promotion「重大翻案」，0x615FE 第 20 筆），寫 `CHAR_YUNI_SUMMONER`。道具 0x5A（0x3182E、0x31516）不在本單位的候選中（params_ui_menu_status 退回 new:consts_item_id），不改。

**10. 右側肖像對話框的文字位址：寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`（同已審核的 rest_battle_btl_turn）。** 0x31727-0x31733 以移位與減法算出 `EDI × 0x17C0`（EDI 是 0x316F6 保存的 fd2_roll_stat_gain_and_show_message 回傳的行號），0x31736 `ADD EAX,0xa951f`，0x3173B 推成 fd2_display_dialog_scene 的第 3 個參數。0xA951F = 0xA0000 + 119 × 320 + 95，與同函式 0x31666 推入、src/ 已寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)` 的「職業轉成」訊息起點相同。行距 0x17C0 不是本單位的紀錄（asm 中是移位組成），保留字面，與 rest_battle_btl_turn 的判斷一致。

**11. `fd2_find_inventory_slot_with_item` 的「找不到」−1：沿用 rest_ui_menu_status 新增的 ui_menu.h `INVENTORY_SLOT_NOT_FOUND`（`enum inventory_slot_search`）。** callee 0x31860 找到時回傳格索引（0x3189C `MOV EAX,EBX`），非空格數為 0（0x31883 `JZ`）或前 count 格都不相符（0x3188C `JGE`）時 0x318A3 `MOV EAX,0xffffffff`。本單位兩個呼叫處：0x31816 `CALL 0x31860`／0x3181B `ADD ESP,0x8`／0x3181E `CMP EAX,-0x1`／0x31821 `JZ 0x31829`（不是 −1 才落到 0x31823 把目標改成 `form_id + 0x32`）；0x31834 `CALL 0x31860`／0x31839／0x3183C `CMP EAX,-0x1`／0x3183F `JZ 0x3184a`（不是 −1 才落到 0x31846 寫 0x34）。兩處比較的都是 callee 在 0x318A3 定義的同一個值。rest_ui_menu_status 定義這個回傳值並在「## 交出的事項」把這兩筆交給本單位，本單位認領，寫 `INVENTORY_SLOT_NOT_FOUND`。callee 原型是 `int`（ui_menu.h 第 298 行），比較 `!= INVENTORY_SLOT_NOT_FOUND` 與原版的 `JZ` 等值比較同一個立即數，不必轉型；HEAD 第 468 行的 `!= 0xffffffff` 換成同一個名稱後仍是等值比較，指令不變。

## 型別、長度、邊界與依據

- 沒有新增任何 enum、struct 或全域。`INVENTORY_SLOT_NOT_FOUND`（ui_menu.h `enum inventory_slot_search`，值 −1）由 rest_ui_menu_status 新增，本單位依賴它先套用（「## 套用」的前置單位）；與 `int` 回傳值做等值比較（0x3181E、0x3183C `CMP EAX,-0x1`／`JZ`），號性不涉及。其餘沿用的常數都在 HEAD 的 header 中：`MENU_SELECT_*`、`MENU_PORTRAIT_ROW_VISIBLE_CELLS`、`RECRUIT_GRID_COLUMNS`（ui_menu.h）；`DIALOG_PROMPT_CANCELLED`、`DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`（dialog.h）；`SCANCODE_*`（input.h）；`STATUS_SLIDE_FRAME_COUNT`（anim.h）；`CHAR_YUNI_SUMMONER`（common.h）；`PIXEL_ADDR`、`SCREEN_BASE`、`SCREEN_PITCH`、`WIDE_PANEL_MARGIN`（gfx.h）。
- `enum menu_select_result` 有負值成員；Ghidra 中已有 `/fd2/ui_menu/menu_select_result`，大小 4，與兩個函式在 EAX 的 4 byte 回傳（0x2D3F8 `MOV EAX,ESI`）相同，`ghidra_apply.py` 依原型的 `int /* enum menu_select_result */` 套用回傳型別，不需手動。`result`、`sel`、`result_flag` 是 `int`，與它的指定與等值比較（0x30E9F、0x31472、0x31BCE、0x31CD4 都是 `JZ`／`JNZ`）沒有號性問題。
- `DIALOG_PROMPT_CANCELLED`：與 `int typewriter_ret` 的等值比較（`JZ`）。
- `SCANCODE_*`：只用在等值比較與指定，指令不變。
- `MENU_PORTRAIT_ROW_VISIBLE_CELLS`、`RECRUIT_GRID_COLUMNS`、`STATUS_SLIDE_FRAME_COUNT`：0x3134E `JL`、0x31ACE `JLE`、0x31AF4 `JGE`、0x31B61 `JG` 都是有號比較，另一個運算元都是有號數，src/ 的常數不轉型（`src_conventions.md`：與有號數比大小的 enum 常數加不加 `(int)` 指令都相同）；`cursor_idx -= RECRUIT_GRID_COLUMNS`、`+=` 是指定，`int ± 常數` 存回 int，位元同 0x31AE2 `SUB`、0x31B08 `ADD`；`i = STATUS_SLIDE_FRAME_COUNT - 1` 與 `i == STATUS_SLIDE_FRAME_COUNT - 1` 是指定與等值比較，位元與 0x319D4、0x319FB 相同。
- `frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW`：`frame_iter` 是 `int`，乘加 enum 常數後整體轉 `(uint32)` 當參數，低 32 位元與 `* 0xd + 0x70` 相同（0x30D03-0x30D09、0x312C1-0x312C7）。
- `CHAR_YUNI_SUMMONER`：0x31846 是 byte 寫入（`out_target_forms[count]` 是 `uint8`），0x3150F 是 32 位元區域變數的等值比較，值 0x34 放得下，號性不涉及。
- `PIXEL_ADDR(...)` 都是常數運算式：`PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)` = 0x91C、`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E)` = 0x7585、`PIXEL_ADDR(0, SCREEN_PITCH, 5, 7)` = 0x8C5、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)` = 0xA951F，加到 `uint32` 上，位元不變。
- 本單位沒有 src/ 全域要決定型別（promote.c 定義的 0x53C5B、0x53C5F、0x53C63、0x54143 已由 object2_00053a81 決定），「## 全域型別」一節省略。ghidra.tsv 沒有項目，followups.tsv 沒有線索。
- FD2.EXE 預期逐 byte 不變：全部是字面值換成同值常數、加回傳註明與一段註解，比較的號性以轉型保持。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。前一次執行的意見與其他紀錄交給本單位的事項：

1. 編排者定案（掃描碼沿用 rest_input_input 的 `enum bios_scancode`，5a4690e9）：同意。input.h 已有該 enum，本單位只換自己候選中的 17 筆字面值（設計第 3 項）。依據：0002d9ef, 00032090-000320a8, 000320b6-000320bb, 000320c2, 00030d21, 000312df, 00031a33, 00031a58。
2. 編排者轉交 rest_dialog_dialog（7d880b94）「## 交出的事項」（`fd2_dialog_yes_no_prompt_loop` 回傳值與 1、−1 的比較沿用 `DIALOG_PROMPT_*`；該紀錄列出本檔第 599、965、1031 行，是三個呼叫行，比較在 HEAD 第 602、969、1034 行）：同意，三處 −1 比較寫 `DIALOG_PROMPT_CANCELLED`（設計第 2 項）；本檔沒有與 1 比較的呼叫處。同一紀錄的另一則（0x31367、0x30DA5 的選單結果碼若同義可沿用 `enum dialog_prompt_result`）：不沿用，改用 `enum menu_select_result`（設計第 1 項；0 是迴圈條件）。依據：00030f1f, 00030f24, 00030f2b, 000314e8, 000314ed, 000314f9, 00031d89, 00031d8e, 00031da4, 00030db6, 00031378。
3. object2_00053a81.md「## 交出的事項」（選取結果碼 1 與 −1、0 用同一組 enum，0x31367、0x30DA5 共用 0x2D3F8 的尾段）與 rest_ui_menu_chintro.md「## 交出的事項」（照抄 `enum menu_select_result`）：成立。該 enum 已在 HEAD 的 ui_menu.h（chintro 已 commit），本單位直接沿用，不必照抄插入（設計第 1 項）。依據：000311f2, 00031367, 00031373, 00031378, 00031380, 00030c38, 00030da5, 00030db1, 00030db6, 00030dbe, 0002d3f8。
4. rest_save_save.md「## 交出的事項」第 1 則（`fd2_save_slot_selector_ui` 的結果碼改用 `enum menu_select_result`，並請編排者一併定案 0x31367、0x30DA5）：本單位的兩筆讀過 asm，與 0x30566／0x30711／0x3071D／0x3072A 的存檔選單迴圈同型，用 `enum menu_select_result`，與該紀錄的提議一致。enum 註解只列 chintro 的三個函式，本單位不改它（避免與其他單位的修改重疊），交給編排者（交出的事項）。依據：00031367, 00031380, 00030da5, 00030dbe, 0002d3f8。
5. object2_00053f42.md「## 交出的事項」（I:0003134b:1 寫 `MENU_PORTRAIT_ROW_VISIBLE_CELLS`，promote.c 第 283 行 `> 2` 改成 `> (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS - 1`）：成立，照做（設計第 4 項）。依據：00031340, 00031345, 0003134b, 0003134e, 00031350, 000312d5。
6. params_gfx_rndmenu.md「## 交出的事項」（I:00031ae2:1、I:00031b08:1、I:00031acb:1、I:00031aef:1 寫 `RECRUIT_GRID_COLUMNS` 的運算式；標頭第 666、689 行的 0x13／0x0F 可改用常數名）：前半成立，照做，號性依 asm 加 `(int)`（設計第 7 項）。標頭的改寫該紀錄也交給第 36 張，本單位不改函式標頭（標頭是 plate 的正本），留給第 36 張。依據：00031acb, 00031ace, 00031ae2, 00031aea-00031af4, 00031b08。
7. rest_spell_spellsel.md「## 交出的事項」（promote.c 第 794、853 行附近的狀態畫面滑動迴圈用 `STATUS_SLIDE_FRAME_COUNT`）：成立，照做，滑出條件加 `(int)`（設計第 6 項）；實際位置是第 789、790、853 行。依據：000319d4, 000319f6-000319f9, 000319fb, 00031b3e, 00031b5e, 00031b61。
8. consts_char_id.md「## 交出的事項」rest_ui_menu_promote 一則（I:00031846:1 與 0x3150F 寫 `CHAR_YUNI_SUMMONER` 或退回）：成立，本單位認領並寫 `CHAR_YUNI_SUMMONER`（設計第 9 項）。同紀錄「其他單位候選中的角色編號」一則（0x31C93、0x31D05、0x31CB6、0x31D28、0x31CC7、0x31D32）已由 params_util_misc 認領（該紀錄後續事項第 2 項），src/ 已是 `CHAR_JONAH`、`CHAR_YUNI`、`CHAR_AZIMEGI`；`fd2_check_party_has_char_id(0x12)` 在 promote.c 已是 `CHAR_MITTI`（0x31C49）。都不是本單位的紀錄，不處理。依據：00031829, 0003182e-0003183f, 00031846, 0003150f, 00031514, 00031c49。
9. consts_promotion.md「## 交出的事項」rest_ui_menu_promote 一則（I:0003151a:1 已由 consts_promotion 認領成 `PROMOTED_FORM_KEY_ITEM_BASE`、本單位決定寫 `-`）：這一筆不在本單位的候選中（已被認領），本單位不寫它；0x34 照第 8 項處理，0x5A 不是本單位的候選。依據：0003150f, 00031516, 0003151a, 0003151f。
10. param_fd2_display_dialog_scene_2.md、param_fd2_display_dialog_scene_7.md「## 交出的事項」（第 393 行的 `row * 0x17C0 + 0xA951F` 可寫成 `PIXEL_ADDR(...)` 或 `row * (DIALOG_LINE_HEIGHT * SCREEN_PITCH)`）：起點 0xA951F 成立，寫 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`（設計第 10 項，HEAD 是第 394 行）；行距 0x17C0 不是本單位的紀錄，保留字面，與已審核的 rest_battle_btl_turn（第 882、980 行）同一寫法。依據：00031727-00031736, 0003173b, 00031666。
11. rest_field_chend2.md「## 交出的事項」（I:0003181e:1、I:0003183c:1 的 −1 與 0x318A3 是同一個值）：成立，同一個 callee 回傳值。定義它的 rest_ui_menu_status 已新增 `INVENTORY_SLOT_NOT_FOUND` 並把這兩筆交回本單位（見第 17 項），所以由本單位認領（設計第 11 項）。依據：00031816, 0003181e, 00031821, 00031834, 0003183c, 0003183f, 000318a3。
12. rest_field_chtrans.md「## 交出的事項」與 rest_ui_menu_chintro.md「## 交出的事項」（`RECRUIT_PARTY_THRESHOLD`／`_CH28` 比 `RECRUIT_SELECT_COUNT`／`_CH28` 多 1，要讀 0x320CE 確定多的一位）：成立。選取狀態陣列的第 i 格對應名冊第 i + 1 人：`fd2_count_selected_chars` 只掃 0～人數 − 2（0x320E4-0x320EB），`fd2_reorder_party_by_selection` 從名冊第 1 筆開始寫（0x3210E `MOV ESI,0x1`），把選中的第 i 格複製自 (i + 1) × 0x50（0x3214D-0x32170），未選的接在後面（0x32192-0x321B7）。名冊第 0 人不在格子上、永遠留在最前面；所以門檻 = 必選人數 + 1，多的一位就是名冊第 0 人。rest_field_chtrans 已審核通過，它的 `enum recruit_party_threshold` 已寫成 `RECRUIT_SELECT_COUNT + 1` 的運算式，註解也已寫明多的一位是名冊第 0 人，這一點不必再交出。本單位只在 `enum recruit_select_count` 的註解補上「格子列出名冊第 1 到人數 − 1 人」（「## 套用」第 1 項），不重複第 0 人的說法。依據：000320e4-000320eb, 0003210e, 0003214d-00032170, 00032192-000321b7, 00031a68。
13. character_growth.md「## 交出的事項」（fd2_execute_class_promotion_with_dialog 標頭第 313-315、326-330 行與 Ghidra plate 的 `portrait_id`、`growth+N` 說法）：成立，查表用的是 +0x07 `form_id`（0x31625-0x3162A），五個成長範圍是 `&growth->ap` 等（0x31694、0x316A7、0x316BD、0x316D3、0x316E9 的 `EDI`、`EDI+2`、`EDI+4`、`EDI+6`、`EDI+8`）。函式標頭是 plate 的正本，改寫標頭與 plate 屬於逐函式改寫，本單位不改，交給第 36 張（交出的事項）。依據：00031625, 0003162a, 00031694, 000316a7, 000316bd, 000316d3, 000316e9。
14. param_memset.md「## 交出的事項」（0x1E 保留字面，以及 promote.c 函式標頭「only the first 30 entries are cleared/used」的更正）：0x1E 不是本單位的紀錄；標頭的更正同第 13 項交給第 36 張。依據：000318c7, 00031a54。
15. object2_00053a81.md「## 交出的事項」給第 36 張與編排者的一則（promote.c 892、938 行的 `(uint32)` 轉型拿掉才是原版的有號指令）：不是本單位的紀錄，第 2 階段要求 FD2.EXE 不變，本單位不改這兩行。依據：00031c70, 00031c77。
16. rest_gfx_rndmenu.md「## 交出的事項」（列距 26 與 slot 數 4 若另取名稱要統一）：本單位的候選沒有列距 0x1A 或 slot 數 4，沒有另取名稱。依據：00031b0b。
17. rest_ui_menu_status.md「## 交出的事項」給 rest_ui_menu_promote 的一則（`fd2_find_inventory_slot_with_item` 的找不到值 −1 寫 ui_menu.h `INVENTORY_SLOT_NOT_FOUND`，I:0003181e:1、I:0003183c:1 與 promote.c 第 466～472 行）：成立。讀過兩個呼叫處與 callee：0x31816 `CALL 0x31860` 後 0x3181E `CMP EAX,-0x1`／0x31821 `JZ 0x31829`，0x31834 `CALL 0x31860` 後 0x3183C `CMP EAX,-0x1`／0x3183F `JZ 0x3184a`，比較的都是 callee 0x318A3 `MOV EAX,0xffffffff` 的回傳值（0x31883、0x3188C 兩條找不到的路徑），與 rest_ui_menu_status 的 `enum inventory_slot_search` 同義。本單位認領這兩筆（決定表 ret:fd2_find_inventory_slot_with_item 列），第 468 行 `!= 0xffffffff` 與第 472 行 `!= -1` 改寫成 `!= INVENTORY_SLOT_NOT_FOUND`（第 472 行同一行的 `0x5a` 由 consts_item_id 改，本單位不動）；名稱在 rest_ui_menu_status 套用後才存在，列為「## 套用」的前置單位。依據：00031816, 0003181e, 00031821, 00031834, 0003183c, 0003183f, 00031883, 0003188c, 000318a3。

## 重大翻案

無。

## 交出的事項

- 給編排者（`enum menu_select_result` 的註解）：該 enum 在 HEAD 的註解只列 chintro 的三個選取迴圈；本單位的 `fd2_revive_member_select_loop`、`fd2_promote_member_select_loop` 與招募畫面的結果值，以及 rest_save_save 的 `fd2_save_slot_selector_ui`，都用同一組值。本單位不改這段註解（多個單位都可能想補，避免重疊），請編排者定案由誰補上函式清單。依據：00031367, 00031373, 00030da5, 00030db1, 00031a38, 00031a6c, 0002d3f8。
- 給第 36 張（逐函式改寫）：promote.c 的函式標頭（plate 的正本）中，(1) fd2_execute_class_promotion_with_dialog 第 313-315 行的 `portrait_id` 改成 `form_id`、第 326-330 行的 `growth+0`～`growth+8` 改成 `&growth->ap` 等（character_growth 交來，0x31625、0x31694-0x316E9），Ghidra plate 同改；(2) fd2_run_recruitment_or_branch_screen 第 667-668 行「only the first 30 entries are cleared/used」改成「清前 30 格，使用到人數 − 1 格」（param_memset 交來，0x318C7、0x31A54）、第 666、689 行的 0x13／0x0F 改用 `RECRUIT_SELECT_COUNT`／`_CH28`（params_gfx_rndmenu 交來）；(3) 兩個名單迴圈標頭的「Returns: 1 = committed, -1 = cancelled」可改用 `MENU_SELECT_*` 名稱。依據：00031625, 00031694, 000316e9, 000318c7, 00031a54, 00031a68, 00031367, 00030da5。

## 套用

**前置單位**：rest_ui_menu_status（第 6 項用到它在 ui_menu.h 新增的 `INVENTORY_SLOT_NOT_FOUND`；rest_ui_menu_status commit 前回報 blocked）。其他用到的名稱（`MENU_SELECT_*`、`MENU_PORTRAIT_ROW_VISIBLE_CELLS`、`RECRUIT_GRID_COLUMNS`、`DIALOG_PROMPT_CANCELLED`、`DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`、`SCANCODE_*`、`STATUS_SLIDE_FRAME_COUNT`、`CHAR_YUNI_SUMMONER`、`PIXEL_ADDR`、`SCREEN_BASE`、`SCREEN_PITCH`、`WIDE_PANEL_MARGIN`）都已在 HEAD 的 header 中。本單位不新增共用定義。

src/ 修改只是把字面值換成值相同的常數、改兩個原型的註明與補一段註解，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/ui_menu.h` 第 75～77 行（`enum recruit_select_count` 前的註解）：
   - 第 77 行 ` * when exactly this many are picked. */` → 換成下面兩行：
     ```c
      * when exactly this many are picked. The grid lists roster entries 1 ..
      * data_fd2_shared_menu_party_member_count - 1. */
     ```
     （依據 0x320E4-0x320EB 只掃 0～人數 − 2 格、0x3210E 從名冊第 1 筆寫起、0x3214D-0x32170 第 i 格複製自名冊第 i + 1 人。名冊第 0 人留在最前面的說法已由 rest_field_chtrans 寫在 `enum recruit_party_threshold` 的註解，這裡不重複。）
2. `src/include/ui_menu.h` 原型（HEAD 第 269、270 行）：
   - `int fd2_revive_member_select_loop(uint32 candidate_count, uint8 *candidate_idx_list);` → `int /* enum menu_select_result */ fd2_revive_member_select_loop(uint32 candidate_count, uint8 *candidate_idx_list);`
   - `int fd2_promote_member_select_loop(int char_count, void *char_list_ptr, void *target_class_list_ptr);` → `int /* enum menu_select_result */ fd2_promote_member_select_loop(int char_count, void *char_list_ptr, void *target_class_list_ptr);`
3. `src/ui_menu/promote.c` fd2_revive_member_select_loop：
   - 第 75 行 `int fd2_revive_member_select_loop(uint32 candidate_count, uint8 *candidate_idx_list)` → `int /* enum menu_select_result */ fd2_revive_member_select_loop(uint32 candidate_count, uint8 *candidate_idx_list)`。
   - 第 81 行 `    result = 0;` → `    result = MENU_SELECT_PENDING;`（0x30C38）。
   - 第 108 行 `        fd2_slide_panel_down_step((uint32)(frame_iter * 0xd + 0x70),` → `        fd2_slide_panel_down_step((uint32)(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW),`（0x30D03、0x30D06）。
   - 第 115 行 `scancode == 0x48` → `scancode == SCANCODE_UP`（0x30D21）。
   - 第 127 行 `scancode == 0x50` → `scancode == SCANCODE_DOWN`（0x30D68）。
   - 第 139 行 `scancode == 0x1c || scancode == 0x39` → `scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE`（0x30D9B、0x30DA0）。
   - 第 140 行 `            result = 1;` → `            result = MENU_SELECT_CONFIRMED;`（0x30DA5）。
   - 第 142 行 `scancode == 1` → `scancode == SCANCODE_ESC`（0x30DAC）。
   - 第 143 行 `            result = -1;` → `            result = MENU_SELECT_CANCELLED;`（0x30DB1）。
   - 第 145 行 `    } while (result == 0);` → `    } while (result == MENU_SELECT_PENDING);`（0x30DB6）。
4. `src/ui_menu/promote.c` fd2_promote_member_select_loop：
   - 第 224 行 `int fd2_promote_member_select_loop(int char_count, void *char_list_ptr,` → `int /* enum menu_select_result */ fd2_promote_member_select_loop(int char_count, void *char_list_ptr,`（第 225 行不動）。
   - 第 231 行 `    result = 0;` → `    result = MENU_SELECT_PENDING;`（0x311F2）。
   - 第 259 行 `        fd2_slide_panel_down_step((uint32)(frame_iter * 0xd + 0x70),` → `        fd2_slide_panel_down_step((uint32)(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW),`（0x312C1、0x312C4）。第 258 行的 `frame_iter = 5` 不動。
   - 第 266 行 `scancode == 0x48` → `scancode == SCANCODE_UP`（0x312DF）。
   - 第 279 行 `scancode == 0x50` → `scancode == SCANCODE_DOWN`（0x3132A）。
   - 第 283 行 `                          data_fd2_ui_menu_scroll_offset) > 2) {` → `                          data_fd2_ui_menu_scroll_offset) > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS - 1) {`（0x3134B）。
   - 第 292 行 `scancode == 0x1c || scancode == 0x39` → `scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE`（0x3135D、0x31362）。
   - 第 293 行 `            result = 1;` → `            result = MENU_SELECT_CONFIRMED;`（0x31367）。
   - 第 295 行 `scancode == 1` → `scancode == SCANCODE_ESC`（0x3136E）。
   - 第 296 行 `            result = -1;` → `            result = MENU_SELECT_CANCELLED;`（0x31373）。
   - 第 298 行 `    } while (result == 0);` → `    } while (result == MENU_SELECT_PENDING);`（0x31378）。
5. `src/ui_menu/promote.c` fd2_execute_class_promotion_with_dialog：
   - 第 394 行 `(uint32)(row * 0x17c0 + 0xa951f)` → `(uint32)(row * 0x17c0 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119))`（0x31736）。
6. `src/ui_menu/promote.c` fd2_build_promotion_candidates_with_targets：
   - 第 468 行 `                            [portrait_id]) != 0xffffffff) {` → `                            [portrait_id]) != INVENTORY_SLOT_NOT_FOUND) {`（0x3181E）。
   - 第 472 行只換 `!= -1` 的 `-1`：`!= -1)` → `!= INVENTORY_SLOT_NOT_FOUND)`（0x3183C）；同一行的 `0x5a` 由 consts_item_id 改，本單位不動（若已被改寫，只替換 `-1`）。
   - 第 473 行 `                    out_targets[count] = 0x34;` → `                    out_targets[count] = CHAR_YUNI_SUMMONER;`（0x31846）。
7. `src/ui_menu/promote.c` fd2_run_class_promotion_menu_main：
   - 第 583 行 `            if (sel == -1) {` → `            if (sel == MENU_SELECT_CANCELLED) {`（0x31472）。
   - 第 602 行 `typewriter_ret == -1` → `typewriter_ret == DIALOG_PROMPT_CANCELLED`（0x314F9）。
   - 第 606 行 `        if (class_id == 0x34) {` → `        if (class_id == CHAR_YUNI_SUMMONER) {`（0x3150F）。
8. `src/ui_menu/promote.c` fd2_run_recruitment_or_branch_screen：
   - 第 757 行 `    result_flag = 0;` → `    result_flag = MENU_SELECT_PENDING;`（0x318C3）。
   - 第 774 行 `        (uint32)panel_buf + 0x91c,` → `        (uint32)panel_buf + PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7),`（0x31971）。
   - 第 779 行 `        (uint32)panel_buf + 0x7585,` → `        (uint32)panel_buf + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E),`（0x31991）。
   - 第 783 行 `(uint32)panel_buf + 0x8c5` → `(uint32)panel_buf + PIXEL_ADDR(0, SCREEN_PITCH, 5, 7)`（0x319B3）。
   - 第 789 行 `    for (iter = 0xb; iter >= 0; iter--) {` → `    for (iter = STATUS_SLIDE_FRAME_COUNT - 1; iter >= 0; iter--) {`（0x319D4）。
   - 第 790 行 `iter == 0xb` → `iter == STATUS_SLIDE_FRAME_COUNT - 1`（0x319FB；同行的 `iter == 5` 不動）。
   - 第 804 行 `        if (scancode == 1) {` → `        if (scancode == SCANCODE_ESC) {`（0x31A33）。
   - 第 805 行 `            result_flag = -1;` → `            result_flag = MENU_SELECT_CANCELLED;`（0x31A38）。
   - 第 807 行 `        if (scancode == 0x1c) {` → `        if (scancode == SCANCODE_ENTER) {`（0x31A3D）。
   - 第 811 行 `            scancode = 0x4d;` → `            scancode = SCANCODE_RIGHT;`（0x31A58）。
   - 第 814 行 `                result_flag = 1;` → `                result_flag = MENU_SELECT_CONFIRMED;`（0x31A6C）。
   - 第 818 行 `        if (scancode == 0x4b) {` → `        if (scancode == SCANCODE_LEFT) {`（0x31A7C）。
   - 第 826 行 `        if (scancode == 0x4d) {` → `        if (scancode == SCANCODE_RIGHT) {`（0x31AA2）。
   - 第 836 行 `        if (scancode == 0x48 && cursor_idx > 9) {` → `        if (scancode == SCANCODE_UP && cursor_idx > (int)RECRUIT_GRID_COLUMNS - 1) {`（0x31AC6、0x31ACB）。
   - 第 839 行 `            cursor_idx -= 10;` → `            cursor_idx -= RECRUIT_GRID_COLUMNS;`（0x31AE2）。
   - 第 841 行 `        if (scancode == 0x50 &&` → `        if (scancode == SCANCODE_DOWN &&`（0x31AE5）。
   - 第 842 行 `            cursor_idx < (int)data_fd2_shared_menu_party_member_count - 0xb) {` → `            cursor_idx < (int)data_fd2_shared_menu_party_member_count - ((int)RECRUIT_GRID_COLUMNS + 1)) {`（0x31AEF）。
   - 第 845 行 `            cursor_idx += 10;` → `            cursor_idx += RECRUIT_GRID_COLUMNS;`（0x31B08）。
   - 第 851 行 `    } while (result_flag == 0);` → `    } while (result_flag == MENU_SELECT_PENDING);`（0x31B36）。
   - 第 853 行 `    for (iter = 0; iter < 0xc; iter++) {` → `    for (iter = 0; iter < (int)STATUS_SLIDE_FRAME_COUNT; iter++) {`（0x31B5E）。
   - 第 870 行 `    if (result_flag == 1) {` → `    if (result_flag == MENU_SELECT_CONFIRMED) {`（0x31BCE）。
   - 第 932 行 `    if (result_flag != 1) {` → `    if (result_flag != MENU_SELECT_CONFIRMED) {`（0x31CD4）。
   - 第 969 行 `    if (typewriter_ret == -1) {` → `    if (typewriter_ret == DIALOG_PROMPT_CANCELLED) {`（0x31DA4）。
9. `src/ui_menu/promote.c` fd2_run_revive_menu_main：
   - 第 1013 行 `        if (sel == -1) {` → `        if (sel == MENU_SELECT_CANCELLED) {`（0x30E9F）。
   - 第 1034 行 `typewriter_ret != -1` → `typewriter_ret != DIALOG_PROMPT_CANCELLED`（0x30F2B）。
10. tests/ 與其他 .c 沒有要改的地方（沒有改名；常數只用在上列各行）。

### 手動

- 無（沒有新增型別；兩個函式的回傳型別由腳本依原型的 `int /* enum menu_select_result */` 套用 Ghidra 中已有、大小 4 的 `/fd2/ui_menu/menu_select_result`；沒有全域、標籤、參數名或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_dialog_yes_no_prompt_loop | 0xffffffff | 3 | DIALOG_PROMPT_CANCELLED | 00030f1f, 00030f24, 00030f2b, 000314e8, 000314ed, 000314f9, 00031d89, 00031d8e, 00031da4 | 是非提示框以取消鍵結束 |
| expr:INT_XOR\|local:fd2_run_recruitment_or_branch_screen:cursor_idx\|m:g:data_fd2_shared_menu_party_member_count | 0xa | 2 | RECRUIT_GRID_COLUMNS | 00031ae2, 00031b08 | 招募格子每列格數：上移、下移一列 |
| local:fd2_run_recruitment_or_branch_screen:iter | 0xb | 2 | STATUS_SLIDE_FRAME_COUNT - 1 | 000319d4, 000319ee, 000319f6-000319f9, 000319fb | 狀態畫面滑入的第一格（最後畫格索引） |
| local:fd2_run_recruitment_or_branch_screen:result_flag | 0x1 | 2 | MENU_SELECT_CONFIRMED | 00031a6c, 00031b36, 00031bce | 招募選取確定 |
| ret:fd2_find_inventory_slot_with_item | 0xffffffff | 2 | INVENTORY_SLOT_NOT_FOUND | 00031816, 0003181e, 00031821, 00031834, 0003183c, 0003183f, 000318a3 | 背包中找不到該道具（callee 0x318A3 的回傳值）；名稱由 rest_ui_menu_status 新增 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x1 | 2 | SCANCODE_ESC | 0002d9ef, 00030dac, 0003136e | Esc 掃描碼（Delete 已由 callee 改成它） |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x1c | 2 | SCANCODE_ENTER | 0002d9ef, 00030d9b, 0003135d | Enter 掃描碼 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x39 | 2 | SCANCODE_SPACE | 0002d9ef, 00030da0, 00031362 | 空白鍵掃描碼 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x48 | 2 | SCANCODE_UP | 0002d9ef, 00030d21, 000312df | ↑ 掃描碼 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x50 | 2 | SCANCODE_DOWN | 0002d9ef, 00030d68, 0003132a | ↓ 掃描碼 |
| ret:fd2_wait_input_with_recruitment_repaint | 0x4d | 2 | SCANCODE_RIGHT | 000320c2, 00031a58, 00031aa2 | → 掃描碼；0x31A58 是 Enter 後改成 → 鍵的指定 |
| expr:INT_SUB | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 00031340-0003134e, 00031350, 000312d5 | 肖像列一頁 3 格；src/ 寫 > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS - 1 |
| expr:INT_XOR\|local:fd2_run_recruitment_or_branch_screen:cursor_idx\|m:g:data_fd2_shared_menu_party_member_count | 0x9 | 1 | RECRUIT_GRID_COLUMNS - 1 | 00031acb, 00031ace, 00031ae2 | 招募格子第一列最後一格；有號 JLE，src/ 寫 cursor_idx > RECRUIT_GRID_COLUMNS - 1 |
| local:fd2_promote_member_select_loop:frame_iter | 0x5 | 1 | 5 | 000312ae, 000312d0-000312d3 | 滑入畫格初值，保留字面（不是 DIALOG_SLIDE_OUT_FRAME_END） |
| local:fd2_promote_member_select_loop:frame_iter | 0xd | 1 | DIALOG_SLIDE_ROWS_PER_FRAME | 000312c1, 000312c4, 000312c8 | 滑入面板每格移動 13 列 |
| local:fd2_promote_member_select_loop:frame_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 000312c4, 000312c8, 00031286 | 滑入面板最後停留的頂列 |
| local:fd2_promote_member_select_loop:result | 0x1 | 1 | MENU_SELECT_CONFIRMED | 00031367, 00031378, 00031380, 0002d3f8 | 選取迴圈的確認結果 |
| local:fd2_promote_member_select_loop:result | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 00031373, 00031378, 00031380, 0002d3f8 | 選取迴圈的取消結果 |
| local:fd2_revive_member_select_loop:frame_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 00030d03-00030d0a, 00030ccc | 滑入面板最後停留的頂列 |
| local:fd2_revive_member_select_loop:result | 0x1 | 1 | MENU_SELECT_CONFIRMED | 00030da5, 00030db6, 00030dbe, 0002d3f8 | 選取迴圈的確認結果 |
| local:fd2_revive_member_select_loop:result | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 00030db1, 00030db6, 00030dbe, 0002d3f8 | 選取迴圈的取消結果 |
| local:fd2_run_recruitment_or_branch_screen:result_flag | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 00031a38, 00031b36, 00031bce | 招募選取以 Esc 取消 |
| local:fd2_run_recruitment_or_branch_screen:result_flag\|ret:fd2_require_char_id_in_active_party | 0x1 | 1 | MENU_SELECT_CONFIRMED | 00031cc1, 00031cd2, 00031cd4, 00031cd7, 00031db2 | 選取仍成立（迴圈的確定，或必要角色檢查找到的 1） |
| local:fd2_run_recruitment_or_branch_screen:uVar3 | 0xb | 1 | STATUS_SLIDE_FRAME_COUNT - 1 | 00031b3e, 00031b5d, 00031b5e, 00031b61 | 滑出迴圈 0～0xB：原版 CMP 0xB／JG 是與最後畫格索引比較，src/ 寫 i <= STATUS_SLIDE_FRAME_COUNT - 1 |
| m:b:param:fd2_build_promotion_candidates_with_targets#1+0x0[] | 0x34 | 1 | CHAR_YUNI_SUMMONER | 00031829, 0003183c, 00031846 | 悠妮持精靈契印時的目標形態 |
| m:g:data_fd2_shared_menu_party_member_count | 0xb | 1 | RECRUIT_GRID_COLUMNS + 1 | 00031aea-00031af4, 00031b08 | 下移界限：人數 − 1 − 每列格數；src/ 寫 - (RECRUIT_GRID_COLUMNS + 1) |
| m:stack[] | 0x34 | 1 | CHAR_YUNI_SUMMONER | 0003150f, 00031514, 00031516 | 目標形態是悠妮的召喚師時消耗精靈契印 |
| ret:fd2_promote_member_select_loop | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 00031463, 00031468, 00031472, 00031475 | 名單選取取消 |
| ret:fd2_revive_member_select_loop | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 00030e90, 00030e95, 00030e9f, 00030ea2 | 名單選取取消 |
| ret:fd2_roll_stat_gain_and_show_message | 0xa951f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 00031727-00031736, 0003173b, 00031666 | 右側肖像對話框文字區第 0 行的畫面位址（第 95 欄、第 119 列） |
| ret:fd2_wait_input_with_recruitment_repaint | 0x1 | 1 | SCANCODE_ESC | 000320b6-000320c2, 00031a33 | Esc 掃描碼（Delete 已由 callee 改成它） |
| ret:fd2_wait_input_with_recruitment_repaint | 0x1c | 1 | SCANCODE_ENTER | 00032090-000320a8, 00031a3d | Enter 掃描碼 |
| ret:fd2_wait_input_with_recruitment_repaint | 0x48 | 1 | SCANCODE_UP | 000320c2, 00031ac6 | ↑ 掃描碼 |
| ret:fd2_wait_input_with_recruitment_repaint | 0x4b | 1 | SCANCODE_LEFT | 000320c2, 00031a7c | ← 掃描碼 |
| ret:fd2_wait_input_with_recruitment_repaint | 0x50 | 1 | SCANCODE_DOWN | 000320c2, 00031ae5 | ↓ 掃描碼 |
| ret:malloc | 0x8c5 | 1 | PIXEL_ADDR(0, SCREEN_PITCH, 5, 7) | 0003199f-000319b9, 000182db, 000182f4, 000182fa, 00017b5f, 00018450 | 面板緩衝區第 7 列第 5 欄（狀態畫面左上面板的位置；不是寬面板，第 5 欄不寫 WIDE_PANEL_MARGIN） |
| ret:malloc | 0x91c | 1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7) | 0003195f-00031977 | 面板緩衝區第 7 列第 0x5C 欄（狀態畫面右上面板的位置） |
| ret:malloc | 0x7585 | 1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E) | 0003197f-00031997 | 面板緩衝區第 0x5E 列第 5 欄（狀態畫面下方面板的位置） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00030d03:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 不在候選中（plain_value），因 src/ 改寫而認領：滑入面板每格移動 13 列，同 0x2D339 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00030d03:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 不在候選中（plain_value），因 src/ 改寫而認領：滑入面板每格移動 13 列，同 0x2D339 |
| I:00030d06:1 | DIALOG_FRAME_BOTTOM_ROW | 滑入面板最後停留的頂列 |
| I:00030d21:1 | SCANCODE_UP | ↑ 掃描碼 |
| I:00030d68:1 | SCANCODE_DOWN | ↓ 掃描碼 |
| I:00030d9b:1 | SCANCODE_ENTER | Enter 掃描碼 |
| I:00030da0:1 | SCANCODE_SPACE | 空白鍵掃描碼 |
| I:00030da5:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:00030dac:1 | SCANCODE_ESC | Esc 掃描碼（Delete 已由 callee 改成它） |
| I:00030db1:1 | MENU_SELECT_CANCELLED | 選取迴圈的取消結果 |
| I:00030e9f:1 | MENU_SELECT_CANCELLED | 名單選取取消 |
| I:00030f2b:1 | DIALOG_PROMPT_CANCELLED | 是非提示框以取消鍵結束 |
| I:000312ae:1 | 5 | 滑入畫格初值，保留字面（不是 DIALOG_SLIDE_OUT_FRAME_END） |
| I:000312c1:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 滑入面板每格移動 13 列 |
| I:000312c4:1 | DIALOG_FRAME_BOTTOM_ROW | 滑入面板最後停留的頂列 |
| I:000312df:1 | SCANCODE_UP | ↑ 掃描碼 |
| I:0003132a:1 | SCANCODE_DOWN | ↓ 掃描碼 |
| I:0003134b:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 肖像列一頁 3 格；src/ 寫 >= MENU_PORTRAIT_ROW_VISIBLE_CELLS（原版 CMP EAX,3／JL） |
| I:0003135d:1 | SCANCODE_ENTER | Enter 掃描碼 |
| I:00031362:1 | SCANCODE_SPACE | 空白鍵掃描碼 |
| I:00031367:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:0003136e:1 | SCANCODE_ESC | Esc 掃描碼（Delete 已由 callee 改成它） |
| I:00031373:1 | MENU_SELECT_CANCELLED | 選取迴圈的取消結果 |
| I:00031472:1 | MENU_SELECT_CANCELLED | 名單選取取消 |
| I:000314f9:1 | DIALOG_PROMPT_CANCELLED | 是非提示框以取消鍵結束 |
| I:0003150f:1 | CHAR_YUNI_SUMMONER | 目標形態是悠妮的召喚師時消耗精靈契印 |
| I:00031736:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 右側肖像對話框文字區第 0 行的畫面位址（第 95 欄、第 119 列） |
| I:0003181e:1 | INVENTORY_SLOT_NOT_FOUND | 背包中找不到該道具（callee 0x318A3 的回傳值）；名稱由 rest_ui_menu_status 新增 |
| I:0003183c:1 | INVENTORY_SLOT_NOT_FOUND | 背包中找不到該道具（callee 0x318A3 的回傳值）；名稱由 rest_ui_menu_status 新增 |
| I:00031846:1 | CHAR_YUNI_SUMMONER | 悠妮持精靈契印時的目標形態 |
| I:00031971:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7) | 面板緩衝區第 7 列第 0x5C 欄（狀態畫面右上面板的位置） |
| I:00031991:1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E) | 面板緩衝區第 0x5E 列第 5 欄（狀態畫面下方面板的位置） |
| I:000319b3:1 | PIXEL_ADDR(0, SCREEN_PITCH, 5, 7) | 面板緩衝區第 7 列第 5 欄（狀態畫面左上面板的位置；不是寬面板，第 5 欄不寫 WIDE_PANEL_MARGIN） |
| I:000319d4:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 狀態畫面滑入的第一格（最後畫格索引） |
| I:000319fb:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 狀態畫面滑入的第一格（最後畫格索引） |
| I:00031a33:1 | SCANCODE_ESC | Esc 掃描碼（Delete 已由 callee 改成它） |
| I:00031a38:1 | MENU_SELECT_CANCELLED | 招募選取以 Esc 取消 |
| I:00031a3d:1 | SCANCODE_ENTER | Enter 掃描碼 |
| I:00031a58:1 | SCANCODE_RIGHT | → 掃描碼；0x31A58 是 Enter 後改成 → 鍵的指定 |
| I:00031a6c:1 | MENU_SELECT_CONFIRMED | 招募選取確定 |
| I:00031a7c:1 | SCANCODE_LEFT | ← 掃描碼 |
| I:00031aa2:1 | SCANCODE_RIGHT | → 掃描碼；0x31A58 是 Enter 後改成 → 鍵的指定 |
| I:00031ac6:1 | SCANCODE_UP | ↑ 掃描碼 |
| I:00031acb:1 | RECRUIT_GRID_COLUMNS - 1 | 招募格子第一列最後一格；有號 JLE，src/ 寫 cursor_idx > RECRUIT_GRID_COLUMNS - 1 |
| I:00031ae2:1 | RECRUIT_GRID_COLUMNS | 招募格子每列格數：上移、下移一列 |
| I:00031ae5:1 | SCANCODE_DOWN | ↓ 掃描碼 |
| I:00031aef:1 | RECRUIT_GRID_COLUMNS + 1 | 下移界限：人數 − 1 − 每列格數；src/ 寫 - (RECRUIT_GRID_COLUMNS + 1) |
| I:00031b08:1 | RECRUIT_GRID_COLUMNS | 招募格子每列格數：上移、下移一列 |
| I:00031b5e:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 滑出迴圈 0～0xB：原版 CMP 0xB／JG 是與最後畫格索引比較，src/ 寫 i <= STATUS_SLIDE_FRAME_COUNT - 1 |
| I:00031bce:1 | MENU_SELECT_CONFIRMED | 招募選取確定 |
| I:00031cd4:1 | MENU_SELECT_CONFIRMED | 選取仍成立（迴圈的確定，或必要角色檢查找到的 1） |
| I:00031da4:1 | DIALOG_PROMPT_CANCELLED | 是非提示框以取消鍵結束 |
