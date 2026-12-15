# rest_ui_menu_shop
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/ui_menu/shop.c 中其他單位沒有列為候選的 35 筆必要紀錄，全部是 `named_const`，分在七個函式：`fd2_shop_menu_input_loop`（0x2DF6B）、`fd2_open_shop_dialog_panel`（0x2E0BD）、`fd2_pick_stat_compare_color`（0x2EF8F）、`fd2_run_buy_item_menu`（0x2F0B0）、`fd2_run_sell_item_menu`（0x2F642）、`fd2_run_equip_member_menu`（0x2F883）、`fd2_run_give_item_menu`（0x2F8EA）。七個函式都逐條讀過反組譯。沒有 struct、陣列或全域要設計，也不新增任何定義：全部沿用 HEAD 的 header 中已有的常數。

**1. 商店道具格的選取結果：沿用 ui_menu.h 的 `enum menu_select_result`（已審核通過的 rest_ui_menu_chintro 定義）。** `fd2_shop_menu_input_loop` 與 chintro 的三個選取迴圈逐步同型：0x2DF80 `XOR EDI,EDI` 把結果清 0；確認鍵（0x2E094 Enter、0x2E099 空白鍵）時 0x2E09E `MOV EDI,0x1`，取消鍵（0x2E0A5 Esc）時 0x2E0AA `MOV EDI,0xffffffff`，其他鍵 EDI 不變；0x2E0AF `TEST EDI,EDI`／0x2E0B1 `JZ 0x2df82` 結果為 0 就回到讀鍵，非 0 時 0x2E0B7 `MOV EAX,EDI` 回傳。0、1、−1 是 `MENU_SELECT_PENDING`、`MENU_SELECT_CONFIRMED`、`MENU_SELECT_CANCELLED`，不另訂名稱。src/ 寫成 `result = MENU_SELECT_PENDING;` 與迴圈條件 `while (result == MENU_SELECT_PENDING)`（`XOR`／`TEST` 沒有立即數紀錄，不認領），回傳註明 `int /* enum menu_select_result */`。
   呼叫端：三個呼叫者都只把回傳值與 −1 比較（0x2F1FD `CMP EBX,-0x1`、0x2F786 `CMP EAX,-0x1`、0x2FA68 `CMP EAX,-0x1`，都是 `JZ`），寫 `MENU_SELECT_CANCELLED`。

**2. 名單選取迴圈的結果：沿用 `enum menu_select_result`（rest_ui_menu_chintro 交給本單位的事項）。** `fd2_party_roster_single_select_loop`（0x2E6B8）與 `fd2_party_roster_class_select_loop`（0x2E8CF）的回傳在 HEAD 已註明 `int /* enum menu_select_result */`（chintro 的依據 0x2E8B1、0x2E8BD、0x2EA72、0x2EA7E、0x2EA8B）。本單位的比較：
   - 與 −1 比較 4 處：0x2F720（sell，`CMP EBX,-0x1`／`JZ 0x2f87c` 離開）、0x2F8A4（equip，`JZ 0x2f881` 離開）、0x2FA02（give 選給予者，`JZ 0x2ff9e` 離開）、0x2FAE0（give 選受贈者，`JZ 0x2f994` 回到開頭），回傳值都在 `MOV EBX,EAX` 後跨過 `fd2_close_intro_dialog_with_slide_out` 才比較：寫 `MENU_SELECT_CANCELLED`。
   - 與 1 比較 1 處：0x2F340 `MOV ESI,EAX` 存兩個迴圈之一的回傳（0x2F327 class、0x2F33B single），0x2F34D `CMP ESI,0x1`／0x2F350 `JNZ 0x2f1b0`：寫 `MENU_SELECT_CONFIRMED`。

**3. 是非提示框的取消：沿用 dialog.h 的 `DIALOG_PROMPT_CANCELLED`（rest_dialog_dialog 交出的事項）。** `fd2_dialog_yes_no_prompt_loop`（0x19953）只回傳 1 與 −1（rest_dialog_dialog 的依據 0x19DA3、0x19DC1），原型已註明 `int /* enum dialog_prompt_result */`。本單位三處都只與 −1 比較：0x2F2AE `CMP dword ptr [ESP+0x50],-0x1`／`JZ`（買：確認購買）、0x2F475 `CMP EBX,-0x1`／`JZ`（買：是否立即裝備）、0x2F836 `CMP EBX,-0x1`／`JZ`（賣：確認出售），寫 `DIALOG_PROMPT_CANCELLED`；接著的 `data_fd2_ui_menu_cursor_idx` 與 1、0 的比較（0x2F2B9、0x2F47A、0x2F83F）在 HEAD 已是 `DIALOG_CHOICE_NO`／`DIALOG_CHOICE_YES`，不是本單位的紀錄。本單位沒有與 1 比較的呼叫處。

**4. 掃描碼：沿用 input.h 的 `enum bios_scancode`（編排者定案，rest_input_input）。** `fd2_shop_menu_input_loop` 以 0x2DF84 `CALL 0x2d85f`（`fd2_wait_input_with_chapter_dialog_blink`，已把 0xE0、0x52 換成 0x1C，0x53 換成 0x01）的回傳 EAX 比較：0x2DF8C `0x4d`、0x2DFF4 `0x4b`、0x2E039 `0x48`、0x2E066 `0x50`、0x2E094 `0x1c`、0x2E099 `0x39`、0x2E0A5 `0x1`，寫 `SCANCODE_RIGHT`、`SCANCODE_LEFT`、`SCANCODE_UP`、`SCANCODE_DOWN`、`SCANCODE_ENTER`、`SCANCODE_SPACE`、`SCANCODE_ESC`。全部是 `JZ`／`JNZ` 的等值比較。

**5. 商店道具格的幾何：沿用 ui_menu.h 的 `MENU_GRID_COLUMNS`、`MENU_GRID_VISIBLE_CELLS`（object2_00053f42 定義）。** 道具格每列 2 格、一頁 6 格，與 `fd2_render_shop_item_grid` 的畫法相同（rest_gfx_rndmenu 依 0x2DF27-0x2DF47 以 `MENU_GRID_COLUMNS` 取列與欄、0x2DC6E-0x2DC73 以 `MENU_GRID_VISIBLE_CELLS` 為一頁格數）：
   - ↑：0x2E03E `CMP [0x53c57],0x2`／0x2E045 `JL`（有號）第一列不動，0x2E05D `SUB [0x53c57],0x2` 上移一列；↓：0x2E06B `LEA EAX,[EBX-0x2]`（道具數 − 2）、0x2E06E `CMP EAX,[0x53c57]`／0x2E074 `JLE`（有號）時不動，0x2E088 `ADD [0x53c57],0x2` 下移一列。四筆都是每列格數，寫 `MENU_GRID_COLUMNS`；比較寫成 `data_fd2_ui_menu_cursor_idx >= MENU_GRID_COLUMNS`（`>=` 才編成原版的 `CMP 2`／`JL`）與 `data_fd2_ui_menu_cursor_idx < (int)(item_count - MENU_GRID_COLUMNS)`；chintro 的 `fd2_party_roster_single_select_loop` 同樣四筆（0x2E84C、0x2E86B、0x2E87E、0x2E89B）是同一組常數。捲動位移的 ±2（0x2DFC8、0x2E02B）在 HEAD 已是 `MENU_GRID_COLUMNS`。
   - 0x2DFB8-0x2DFC6：`游標 − 捲動位移`、`CMP EAX,0x6`／`JL`，不跳時 0x2DFC8 捲動位移加 2 並播放往上捲動：一頁 6 格，沿用 object2_00053f42 交來的常數，寫成 `data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset >= MENU_GRID_VISIBLE_CELLS`（`>=` 才編成原版的 `CMP 6`／`JL`）。

**6. 道具名稱的文字頁：沿用 dialog.h 的 `GAME_TEXT_ITEM_NAME_BASE`。** 0x2F20B `MOVZX EBX,byte ptr [EAX+EBP]`（游標所指的道具編號）、0x2F20F `ADD EBX,0xb5`、0x2F215 寫入 0x53AD9 `data_fd2_dialog_last_action_text_id_param`；0x2F7A1 `CALL 0x1b722`（`fd2_get_inventory_slot_item_id`，回傳道具編號）後 0x2F7A9 `LEA EDX,[EAX+0xb5]`、0x2F7AF 寫入同一個全域。兩處都是「道具編號 + 0xB5 = 道具名稱頁」，供之後對白的遞迴頁引用，與 rest_gfx_rndmenu 對 `fd2_render_shop_item_grid` 0x2DD1B 的判斷相同，寫 `GAME_TEXT_ITEM_NAME_BASE`。

**7. 背包格數：沿用 common.h 的 `INVENTORY_SLOT_COUNT`。**
   - `fd2_count_occupied_inventory_slots`（0x1B8A6）數 8 格中旗標 bit 7 為 0 的格數（0x1B8CE `CMP EAX,0x8`、0x1B8DB `TEST byte ptr [EDX],0x80`／`JNZ` 跳過、0x1B8E0 `INC EBX`、0x1B8E3 回傳 EBX），回傳 8 表示背包全滿：0x2F368（買：受贈者）與 0x2FAF7（給：受贈者）`CMP EAX,0x8`／`JNZ` 時放入，等於 8 時顯示背包已滿的對白，寫 `INVENTORY_SLOT_COUNT`（等值比較）。
   - 賣與給的道具清單迴圈：0x2F66E、0x2F900 `CMP EDX,0x8`／`JGE`（有號）離開，EDX 是格游標（0x2F745／0x2FA27 `XOR EDX,EDI` 清 0、0x2F66D／0x2F8FF `INC EDX`），每格讀 `runtime_char` +0x0A 起的 2 byte 記錄（0x2F673-0x2F680），8 是 `inventory` 的格數：寫 `(int)INVENTORY_SLOT_COUNT`。

**8. 商店面板滑入的列：沿用 dialog.h 的 `DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`。** `fd2_open_shop_dialog_panel` 0x2E172 畫格 EBX = 5，0x2E185 `IMUL EAX,EBX,0xd`、0x2E188 `ADD EAX,0x70` 推成 0x1974C `fd2_slide_panel_down_step` 的第 1 個參數（面板頂列），0x2E194-0x2E197 EBX 遞減到 0；面板先畫在合成緩衝區的第 0x70 列（0x2E142 `ADD EAX,0x8c05`）。這與 chintro 兩個名單迴圈（0x2E781-0x2E784、0x2E9A8-0x2E9AB）和 rest_dialog_dialog 的 `fd2_close_intro_dialog_with_slide_out`（0x2D339-0x2D33C）是同一個下方對話框列帶與同一個每格列數，寫 `frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW`。0xD（I:0002e185:2）是 plain_value，因 src/ 改寫而認領。畫格初值 5 保留字面（滑入是 5～0，不是 `DIALOG_SLIDE_OUT_FRAME_END`，同 chintro 的判斷）。

**9. 數字精靈組的基底索引：退回 consts_ui_sprite_index。** `fd2_pick_stat_compare_color` 的回傳 0x1F（0x2EFA3，相等）、0x2A（0x2EFAB，有號小於）、0x77（0x2EFB1，有號大於）由唯一呼叫者 `fd2_render_party_roster_with_item_stat_preview` 當第 4 個參數傳給 `fd2_render_decimal_number_to_buffer`；已審核通過的 param_fd2_render_decimal_number_to_buffer 讀過該函式（0x18862 加到 ASCII 數字、0x18879 當精靈索引），三個值是 UI 精靈表 [0x53A81] 中三組數字精靈的起始索引，已整組退回 consts_ui_sprite_index 統一命名。本單位的三筆是同一組值，同樣退回。

## 型別、長度、邊界與依據

- `enum menu_select_result`：有負值成員。`fd2_shop_menu_input_loop` 的回傳在 EAX，4 byte（0x2E0B7 `MOV EAX,EDI`），註明 `int /* enum menu_select_result */`；Ghidra 中該 enum 已存在（`/fd2/ui_menu/menu_select_result`，4 byte，−1／0／1），與註明的寬度相同，`ghidra_apply.py` 可直接套到回傳。`result`、各呼叫端的 `menu_choice`／`menu_result`／`item_select`／`select_result`／`src_select`／`tgt_select` 都是 `int`，只有指定與 `==`／`!=` 比較（0x2E09E、0x2E0AA、0x2E0AF、0x2F1FD、0x2F34D、0x2F720、0x2F786、0x2F8A4、0x2FA02、0x2FA68、0x2FAE0），沒有號性問題。
- `DIALOG_PROMPT_CANCELLED`：`!=`／`==` 等值比較（0x2F2AE、0x2F475、0x2F836）。
- `SCANCODE_*`：`int scancode` 的等值比較（`JZ`／`JNZ`），指令不變。
- `MENU_GRID_COLUMNS`、`MENU_GRID_VISIBLE_CELLS`：0x2E045 `JL`、0x2E074 `JLE`、0x2DFC6 `JL` 是有號比較：`data_fd2_ui_menu_cursor_idx` 與 `data_fd2_ui_menu_scroll_offset` 都是 `int32`，與 enum 常數比較不必轉型（`src_conventions.md`「列舉、旗標與常數」）：`data_fd2_ui_menu_cursor_idx >= MENU_GRID_COLUMNS`（0x2E03E `CMP 2`）、`data_fd2_ui_menu_cursor_idx < (int)(item_count - MENU_GRID_COLUMNS)`（`item_count` 是 `uint32`，相減仍是 `uint32`，轉 `int` 才是有號比較，0x2E06B `LEA`）、`data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset >= MENU_GRID_VISIBLE_CELLS`（0x2DFC3 `CMP 6`）。0x2E05D `SUB`、0x2E088 `ADD` 是指定，`int32 ± 常數` 存回 `int32`。
- `GAME_TEXT_ITEM_NAME_BASE`：`item_id + GAME_TEXT_ITEM_NAME_BASE` 存進 `uint32` 全域，與 `+ 0xb5` 位元相同（0x2F20F `ADD`、0x2F7A9 `LEA`）。
- `INVENTORY_SLOT_COUNT`（`enum runtime_char_const`）：`fd2_count_occupied_inventory_slots(...) == INVENTORY_SLOT_COUNT` 是等值比較（0x2F368、0x2FAF7 `JNZ`）；迴圈索引（`int`）的比較是有號 `JGE`（0x2F671、0x2F903）：`fd2_run_sell_item_menu` 寫 `slot_iter < (int)INVENTORY_SLOT_COUNT`（與 src/battle/battle.c 的 `slot_iter < (int)INVENTORY_SLOT_COUNT` 相同），`fd2_run_give_item_menu` 寫 `slot < INVENTORY_SLOT_COUNT`，enum 常數本來就是 `int`，兩者都是有號比較。
- `DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`：`frame_iter` 是 `uint32`，乘加後存進 `uint32 panel_y` 當參數，位元與 `* 0xd + 0x70` 相同（0x2E185-0x2E18B）。
- 本單位沒有 src/ 全域要決定型別（shop.c 定義的 0x53AD9、0x5412F、0x5413F 已由其他資料物件決定），「## 全域型別」一節省略。ghidra.tsv 沒有項目。
- FD2.EXE 預期逐 byte 不變：全部是字面值換成同值常數與加回傳註明，有號比較以轉型保持。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。前一次執行的意見與其他紀錄交給本單位的事項：

1. 編排者定案（掃描碼沿用 rest_input_input 的 `enum bios_scancode`，5a4690e9）：同意。input.h 第 23～41 行已有該 enum，本單位只換自己候選中的 7 筆字面值（設計第 4 項）。依據：0002df84, 0002df8c, 0002dff4, 0002e039, 0002e066, 0002e094, 0002e099, 0002e0a5。
2. 編排者轉交 rest_dialog_dialog（7d880b94）「## 交出的事項」（`fd2_dialog_yes_no_prompt_loop` 回傳值與 1、−1 的比較沿用 `DIALOG_PROMPT_*`；該紀錄列出本檔第 349、414、570 行，HEAD 是第 351、416、572 行）：同意。三處都是與 −1 的等值比較（0x2F2AE、0x2F475、0x2F836），寫 `DIALOG_PROMPT_CANCELLED`（設計第 3 項）；本檔沒有與 1 比較的呼叫處，`DIALOG_PROMPT_CONFIRMED` 不用。依據：0002f2a0, 0002f2a5, 0002f2ae, 0002f469, 0002f46e, 0002f475, 0002f82a, 0002f82f, 0002f836。
3. rest_ui_menu_chintro.md（已審核通過）「## 交出的事項」第 120 行（兩個名單迴圈的回傳已註明 `int /* enum menu_select_result */`，呼叫端與 1 的比較如 0x2F34D 可寫 `MENU_SELECT_CONFIRMED`）：成立。0x2F34D 寫 `MENU_SELECT_CONFIRMED`，另外 4 處與 −1 的比較寫 `MENU_SELECT_CANCELLED`；`fd2_shop_menu_input_loop` 是同型的選取迴圈，也沿用同一個 enum（設計第 1、2 項）。依據：0002f327, 0002f33b, 0002f340, 0002f34d, 0002f720, 0002f8a4, 0002fa02, 0002fae0, 0002df80, 0002e09e, 0002e0aa, 0002e0af。
4. object2_00053f42.md「## 交出的事項」第 187 行（I:0002dfc3:1 沿用 `MENU_GRID_VISIBLE_CELLS`，第 99 行寫成 `if ((int)delta > (int)MENU_GRID_VISIBLE_CELLS - 1)`）：成立，照該寫法（設計第 5 項）。依據：0002dfb8, 0002dfbd, 0002dfc3, 0002dfc6, 0002dfc8。
5. object2_00053a81.md 決定表第 573～575 行（I:0002e03e:1、I:0002e05d:1、I:0002e088:1 退回本單位：商店道具格每列 2 欄）：成立，寫 `MENU_GRID_COLUMNS`（設計第 5 項）。依據：0002e03e, 0002e045, 0002e05d, 0002e088。
6. item_effect.md「## 交出的事項」第 92 行（`fd2_run_buy_item_menu` 的 5 筆類型常數 I:0002f10d:1 等已由該單位認領；0x2F10D 與 0x2F130 是兩次比較）：與本單位的候選無關（那 5 筆不在本單位 records.tsv 中），不認領；指令序列對齊的問題屬於逐函式改寫，不在詞彙設計範圍。依據：0002f10d, 0002f12d, 0002f130。
7. param_fd2_render_decimal_number_to_buffer.md（已審核通過）的決定表與「## 交出的事項」第 31 行（0x1F、0x2A、0x77 是數字精靈組基底，整組退回 consts_ui_sprite_index）：本單位 `fd2_pick_stat_compare_color` 的三筆同義，同樣退回（設計第 9 項）。依據：0002efa3, 0002efab, 0002efb1, 00018862, 00018879。
8. rest_gfx_rndmenu.md「## 交出的事項」第 85 行（列距 26 與 slot 數 4 若另取名稱要統一）：本單位的候選沒有列距 0x1A 或 slot 數 4，沒有另取名稱。依據：0002dfd4-0002dfe7。

## 重大翻案

無。

## 交出的事項

- 給 consts_ui_sprite_index：`fd2_pick_stat_compare_color` 的三筆回傳值 I:0002efa3:1（0x1F）、I:0002efab:1（0x2A）、I:0002efb1:1（0x77）是 UI 精靈表 [0x53A81] 三組數字精靈的起始索引（與 param_fd2_render_decimal_number_to_buffer 退回的同值紀錄同義）。命名時一併處理 src/ui_menu/shop.c 第 24～31 行把它們稱為「digit-color」與 red／white／orange 顏色的註解。依據：0002ef9d-0002efb1。
- 給編排者：`enum menu_select_result`（ui_menu.h）的註解只列 chintro 的三個函式；`fd2_shop_menu_input_loop`（0x2DF80 `XOR EDI,EDI`、0x2E09E、0x2E0AA、0x2E0AF `TEST`／`JZ`、0x2E0B7 回傳）也是同型的選取迴圈，本單位只在回傳註明它，不改該段註解（rest_save_save 也交出了同一個問題，避免各單位各自改寫同一段文字）。要不要補列由編排者決定。依據：0002df80, 0002e09e, 0002e0aa, 0002e0af, 0002e0b7。

## 套用

**前置單位**：無。用到的名稱 `MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`、`MENU_SELECT_CONFIRMED`、`MENU_GRID_COLUMNS`、`MENU_GRID_VISIBLE_CELLS`（ui_menu.h）、`SCANCODE_*`（input.h）、`DIALOG_PROMPT_CANCELLED`、`GAME_TEXT_ITEM_NAME_BASE`、`DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`（dialog.h）、`INVENTORY_SLOT_COUNT`（common.h）都已在 HEAD 的 header 中。本單位不新增定義。

src/ 修改只是把字面值換成值相同的常數與加回傳註明，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/ui_menu.h` 原型（HEAD 第 274 行）：`int  fd2_shop_menu_input_loop(uint32 item_count, uint8 *item_id_array, uint32 sell_mode_flag);` → `int /* enum menu_select_result */ fd2_shop_menu_input_loop(uint32 item_count, uint8 *item_id_array, uint32 sell_mode_flag);`
2. `src/ui_menu/shop.c` fd2_shop_menu_input_loop：
   - 第 82 行 `int fd2_shop_menu_input_loop(uint32 item_count, uint8 *item_id_array, uint32 sell_mode_flag)` → `int /* enum menu_select_result */ fd2_shop_menu_input_loop(uint32 item_count, uint8 *item_id_array, uint32 sell_mode_flag)`。
   - 第 88 行 `    result = 0;` → `    result = MENU_SELECT_PENDING;`（0x2DF80）。
   - 第 91 行 `scancode == 0x4d` → `scancode == SCANCODE_RIGHT`（0x2DF8C）。
   - 第 99 行 `                if (5 < (int)delta) {` → `                if ((int)delta > (int)MENU_GRID_VISIBLE_CELLS - 1) {`（0x2DFC3）。
   - 第 109 行 `scancode == 0x4b` → `scancode == SCANCODE_LEFT`（0x2DFF4）。
   - 第 124 行 `scancode == 0x48` → `scancode == SCANCODE_UP`（0x2E039）。
   - 第 125 行 `            if (1 < (int)data_fd2_ui_menu_cursor_idx) {` → `            if ((int)data_fd2_ui_menu_cursor_idx > (int)MENU_GRID_COLUMNS - 1) {`（0x2E03E）。
   - 第 128 行 `                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - 2;` → `                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - MENU_GRID_COLUMNS;`（0x2E05D）。
   - 第 132 行 `scancode == 0x50` → `scancode == SCANCODE_DOWN`（0x2E066）。
   - 第 133 行 `(int)(item_count - 2)` → `(int)(item_count - MENU_GRID_COLUMNS)`（0x2E06B）。
   - 第 136 行 `                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + 2;` → `                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + MENU_GRID_COLUMNS;`（0x2E088）。
   - 第 140 行 `(scancode == 0x1c) || (scancode == 0x39)` → `(scancode == SCANCODE_ENTER) || (scancode == SCANCODE_SPACE)`（0x2E094、0x2E099）。
   - 第 141 行 `            result = 1;` → `            result = MENU_SELECT_CONFIRMED;`（0x2E09E）。
   - 第 143 行 `scancode == 1` → `scancode == SCANCODE_ESC`（0x2E0A5）。
   - 第 144 行 `            result = -1;` → `            result = MENU_SELECT_CANCELLED;`（0x2E0AA）。
   - 第 146 行 `        if (result != 0) {` → `        if (result != MENU_SELECT_PENDING) {`（0x2E0AF）。
3. `src/ui_menu/shop.c` fd2_open_shop_dialog_panel：第 207 行 `        panel_y = frame_iter * 0xd + 0x70;` → `        panel_y = frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW;`（0x2E185、0x2E188）。
4. `src/ui_menu/shop.c` fd2_run_buy_item_menu：
   - 第 299 行 `        if (menu_choice == -1) {` → `        if (menu_choice == MENU_SELECT_CANCELLED) {`（0x2F1FD）。
   - 第 305 行 `        data_fd2_dialog_last_action_text_id_param = item_id + 0xb5;` → `        data_fd2_dialog_last_action_text_id_param = item_id + GAME_TEXT_ITEM_NAME_BASE;`（0x2F20F）。
   - 第 351 行 `confirm_choice == -1` → `confirm_choice == DIALOG_PROMPT_CANCELLED`（0x2F2AE）。
   - 第 380 行 `        if (select_result != 1) {` → `        if (select_result != MENU_SELECT_CONFIRMED) {`（0x2F34D）。
   - 第 385 行 `        if (fd2_count_occupied_inventory_slots(recipient) == 8) {` → `        if (fd2_count_occupied_inventory_slots(recipient) == INVENTORY_SLOT_COUNT) {`（0x2F368）。
   - 第 416 行 `auto_equip_choice != -1` → `auto_equip_choice != DIALOG_PROMPT_CANCELLED`（0x2F475）。
5. `src/ui_menu/shop.c` fd2_run_sell_item_menu：
   - 第 510 行 `        if (select_result == -1) {` → `        if (select_result == MENU_SELECT_CANCELLED) {`（0x2F720）。
   - 第 516 行 `        for (slot_iter = 0; slot_iter < 8; slot_iter++) {` → `        for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {`（0x2F66E）。
   - 第 548 行 `        if (menu_result == -1) {` → `        if (menu_result == MENU_SELECT_CANCELLED) {`（0x2F786）。
   - 第 557 行 `        data_fd2_dialog_last_action_text_id_param = item_id + 0xb5;` → `        data_fd2_dialog_last_action_text_id_param = item_id + GAME_TEXT_ITEM_NAME_BASE;`（0x2F7A9）。
   - 第 572 行 `confirm_choice == -1` → `confirm_choice == DIALOG_PROMPT_CANCELLED`（0x2F836）。
6. `src/ui_menu/shop.c` fd2_run_equip_member_menu：第 634 行 `        if (select_result == -1) {` → `        if (select_result == MENU_SELECT_CANCELLED) {`（0x2F8A4）。
7. `src/ui_menu/shop.c` fd2_run_give_item_menu：
   - 第 733 行 `        if (src_select == -1) {` → `        if (src_select == MENU_SELECT_CANCELLED) {`（0x2FA02）。
   - 第 738 行 `        for (slot_iter = 0; slot_iter < 8; slot_iter++) {` → `        for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {`（0x2F900）。
   - 第 770 行 `        if (item_select == -1) {` → `        if (item_select == MENU_SELECT_CANCELLED) {`（0x2FA68）。
   - 第 787 行 `        if (tgt_select == -1) {` → `        if (tgt_select == MENU_SELECT_CANCELLED) {`（0x2FAE0）。
   - 第 791 行 `        if (fd2_count_occupied_inventory_slots(data_fd2_ui_menu_cursor_idx) == 8) {` → `        if (fd2_count_occupied_inventory_slots(data_fd2_ui_menu_cursor_idx) == INVENTORY_SLOT_COUNT) {`（0x2FAF7）。
8. tests/ 與其他 .c 沒有要改的地方（沒有改名；常數只用在上列各行）。

### 手動

- 無（`fd2_shop_menu_input_loop` 的回傳型別由 `ghidra_apply.py` 依原型的註明套成既有的 4 byte `menu_select_result`，仍在 EAX；沒有新 enum、全域、標籤、參數名或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_party_roster_single_select_loop | 0xffffffff | 4 | MENU_SELECT_CANCELLED | 0002f714-0002f720, 0002f898-0002f8a4, 0002f9f6-0002fa02, 0002fad4-0002fae0, 0002e8bd | 名單選取以取消鍵結束（沿用 enum menu_select_result） |
| m:g:data_fd2_ui_menu_cursor_idx | 0x2 | 3 | MENU_GRID_COLUMNS | 0002e03e, 0002e045, 0002e05d, 0002e088 | 商店道具格每列格數；0x2E03E 寫成 data_fd2_ui_menu_cursor_idx >= MENU_GRID_COLUMNS |
| ret:fd2_shop_menu_input_loop | 0xffffffff | 3 | MENU_SELECT_CANCELLED | 0002f1da-0002f1fd, 0002f77e-0002f786, 0002fa60-0002fa68, 0002e0aa, 0002e0b7 | 道具格選取以取消鍵結束 |
| ret:fd2_dialog_yes_no_prompt_loop | 0xffffffff | 3 | DIALOG_PROMPT_CANCELLED | 0002f2a0-0002f2ae, 0002f469-0002f475, 0002f82a-0002f836 | 是非提示框以取消鍵結束 |
| ret:fd2_count_occupied_inventory_slots | 0x8 | 2 | INVENTORY_SLOT_COUNT | 0002f360-0002f368, 0002faef-0002faf7, 0001b8ce, 0001b8db, 0001b8e0 | 非空格數等於背包格數：背包已滿 |
| expr:INT_SUB | 0x6 | 1 | MENU_GRID_VISIBLE_CELLS | 0002dfb8-0002dfc8 | 商店道具格一頁格數；寫成 cursor - scroll_offset >= MENU_GRID_VISIBLE_CELLS |
| local:fd2_open_shop_dialog_panel:frame_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 0002e142, 0002e185-0002e18c | 面板滑入的終點列，下方對話框列帶的頂列 |
| local:fd2_run_give_item_menu:iVar2 | 0x8 | 1 | INVENTORY_SLOT_COUNT | 0002f8ff-0002f903, 0002fa27 | 背包格數，寫成 (int)INVENTORY_SLOT_COUNT |
| local:fd2_run_sell_item_menu:iVar2 | 0x8 | 1 | INVENTORY_SLOT_COUNT | 0002f66d-0002f671, 0002f745 | 背包格數，寫成 (int)INVENTORY_SLOT_COUNT |
| local:fd2_shop_menu_input_loop:result | 0x1 | 1 | MENU_SELECT_CONFIRMED | 0002e094-0002e09e, 0002e0af, 0002e0b7 | 確認鍵結束選取 |
| local:fd2_shop_menu_input_loop:result | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 0002e0a5-0002e0aa, 0002e0af, 0002e0b7 | 取消鍵結束選取 |
| m:b:m:g:data_fd2_ui_menu_saved_cursor_idx+? | 0xb5 | 1 | GAME_TEXT_ITEM_NAME_BASE | 0002f20b, 0002f20f, 0002f215 | 道具編號加基底得道具名稱頁 |
| ret:fd2_party_roster_class_select_loop\|ret:fd2_party_roster_single_select_loop | 0x1 | 1 | MENU_SELECT_CONFIRMED | 0002f327, 0002f33b, 0002f340, 0002f34d, 0002f350, 0002e8b1, 0002ea72 | 名單選取以確認鍵結束 |
| ret:fd2_pick_stat_compare_color | 0x1f | 1 | - | 0002ef9d-0002efa3, 00018862, 00018879 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中數字精靈組（0x1F～0x29）的基底索引，與 param_fd2_render_decimal_number_to_buffer 退回的同值紀錄同義 |
| ret:fd2_pick_stat_compare_color | 0x2a | 1 | - | 0002efa9, 0002efab, 00018862, 00018879 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引，與 param_fd2_render_decimal_number_to_buffer 退回的同值紀錄同義 |
| ret:fd2_pick_stat_compare_color | 0x77 | 1 | - | 0002efa9, 0002efb1, 00018862, 00018879 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中第三組數字精靈（0x77～0x81）的基底索引，與 param_fd2_render_decimal_number_to_buffer 退回的同值紀錄同義 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x1 | 1 | SCANCODE_ESC | 0002e0a5 | |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x1c | 1 | SCANCODE_ENTER | 0002e094 | |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x39 | 1 | SCANCODE_SPACE | 0002e099 | |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x48 | 1 | SCANCODE_UP | 0002e039 | |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x4b | 1 | SCANCODE_LEFT | 0002dff4 | |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x4d | 1 | SCANCODE_RIGHT | 0002df8c | |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x50 | 1 | SCANCODE_DOWN | 0002e066 | |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:0002e06b:1 | MENU_GRID_COLUMNS | 道具數減每列格數（0x2E06B LEA EAX,[EBX-0x2]，0x2E074 有號 JLE）；寫成 (int)(item_count - MENU_GRID_COLUMNS) |
| D:0002f7a9:1 | GAME_TEXT_ITEM_NAME_BASE | 0x2F7A9 LEA EDX,[EAX+0xb5]：fd2_get_inventory_slot_item_id 回傳的道具編號加基底得道具名稱頁 |
| I:0002e185:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 不在候選中（plain_value）：面板滑入每格移動的列數 0xD，因 src/ 改寫成具名常數而認領 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002df8c:1 | SCANCODE_RIGHT |  |
| I:0002dfc3:1 | MENU_GRID_VISIBLE_CELLS | 商店道具格一頁格數；寫成 cursor - scroll_offset >= MENU_GRID_VISIBLE_CELLS（0x2DFC3 CMP EAX,0x6／JL） |
| I:0002dff4:1 | SCANCODE_LEFT |  |
| I:0002e039:1 | SCANCODE_UP |  |
| I:0002e03e:1 | MENU_GRID_COLUMNS | 商店道具格每列格數；寫成 data_fd2_ui_menu_cursor_idx >= MENU_GRID_COLUMNS（0x2E03E CMP [0x53C57],0x2／JL） |
| I:0002e05d:1 | MENU_GRID_COLUMNS | 商店道具格每列格數：游標上移一列 |
| I:0002e066:1 | SCANCODE_DOWN |  |
| D:0002e06b:1 | MENU_GRID_COLUMNS | 道具數減每列格數（0x2E06B LEA EAX,[EBX-0x2]，0x2E074 有號 JLE）；寫成 (int)(item_count - MENU_GRID_COLUMNS) |
| I:0002e088:1 | MENU_GRID_COLUMNS | 商店道具格每列格數：游標下移一列 |
| I:0002e094:1 | SCANCODE_ENTER |  |
| I:0002e099:1 | SCANCODE_SPACE |  |
| I:0002e09e:1 | MENU_SELECT_CONFIRMED | 確認鍵結束選取 |
| I:0002e0a5:1 | SCANCODE_ESC |  |
| I:0002e0aa:1 | MENU_SELECT_CANCELLED | 取消鍵結束選取 |
| I:0002e185:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 不在候選中（plain_value）：面板滑入每格移動的列數 0xD，因 src/ 改寫成具名常數而認領 |
| I:0002e188:1 | DIALOG_FRAME_BOTTOM_ROW | 面板滑入的終點列，下方對話框列帶的頂列 |
| I:0002efa3:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中數字精靈組（0x1F～0x29）的基底索引，與 param_fd2_render_decimal_number_to_buffer 退回的同值紀錄同義 |
| I:0002efab:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引，與 param_fd2_render_decimal_number_to_buffer 退回的同值紀錄同義 |
| I:0002efb1:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中第三組數字精靈（0x77～0x81）的基底索引，與 param_fd2_render_decimal_number_to_buffer 退回的同值紀錄同義 |
| I:0002f1fd:1 | MENU_SELECT_CANCELLED | 道具格選取以取消鍵結束 |
| I:0002f20f:1 | GAME_TEXT_ITEM_NAME_BASE | 道具編號加基底得道具名稱頁 |
| I:0002f2ae:1 | DIALOG_PROMPT_CANCELLED | 是非提示框以取消鍵結束 |
| I:0002f34d:1 | MENU_SELECT_CONFIRMED | 名單選取以確認鍵結束 |
| I:0002f368:1 | INVENTORY_SLOT_COUNT | 非空格數等於背包格數：背包已滿 |
| I:0002f475:1 | DIALOG_PROMPT_CANCELLED | 是非提示框以取消鍵結束 |
| I:0002f66e:1 | INVENTORY_SLOT_COUNT | 背包格數，寫成 (int)INVENTORY_SLOT_COUNT |
| I:0002f720:1 | MENU_SELECT_CANCELLED | 名單選取以取消鍵結束（沿用 enum menu_select_result） |
| I:0002f786:1 | MENU_SELECT_CANCELLED | 道具格選取以取消鍵結束 |
| D:0002f7a9:1 | GAME_TEXT_ITEM_NAME_BASE | 0x2F7A9 LEA EDX,[EAX+0xb5]：fd2_get_inventory_slot_item_id 回傳的道具編號加基底得道具名稱頁 |
| I:0002f836:1 | DIALOG_PROMPT_CANCELLED | 是非提示框以取消鍵結束 |
| I:0002f8a4:1 | MENU_SELECT_CANCELLED | 名單選取以取消鍵結束（沿用 enum menu_select_result） |
| I:0002f900:1 | INVENTORY_SLOT_COUNT | 背包格數，寫成 (int)INVENTORY_SLOT_COUNT |
| I:0002fa02:1 | MENU_SELECT_CANCELLED | 名單選取以取消鍵結束（沿用 enum menu_select_result） |
| I:0002fa68:1 | MENU_SELECT_CANCELLED | 道具格選取以取消鍵結束 |
| I:0002fae0:1 | MENU_SELECT_CANCELLED | 名單選取以取消鍵結束（沿用 enum menu_select_result） |
| I:0002faf7:1 | INVENTORY_SLOT_COUNT | 非空格數等於背包格數：背包已滿 |
