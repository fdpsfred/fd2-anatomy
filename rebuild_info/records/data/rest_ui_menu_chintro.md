# rest_ui_menu_chintro
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/ui_menu/chintro.c 中其他單位沒有列為候選的 63 筆必要紀錄，全部是 `named_const`，分在六個函式：`fd2_chapter_intro_menu_input_loop`（0x2D7BD）、`fd2_run_chapter_intro_menu_main`（0x2E341）、`fd2_run_chapter_intro_menu_typeB`（0x2FC85）、`fd2_run_chapter_intro_menu_typeC`（0x3072F）、`fd2_party_roster_single_select_loop`（0x2E6B8）、`fd2_party_roster_class_select_loop`（0x2E8CF）。六個函式都逐條讀過反組譯。沒有 struct、陣列或全域要設計；本單位新增四個 enum 與沿用既有常數如下。

**1. 選取迴圈的結果碼（新增 `enum menu_select_result`，ui_menu.h）。** 三個選取迴圈的結構相同：結果暫存器先清成 0（0x2D7C8 `XOR EBX,EBX`、0x2E6C4 `XOR ESI,ESI`、0x2E8E5 `XOR ESI,ESI`），確認鍵（Enter 0x1C、空白鍵 0x39）設成 1（0x2D842、0x2E8B1、0x2EA72），取消鍵（Esc 0x01）設成 −1（0x2D84E、0x2E8BD、0x2EA7E），其他鍵維持 0；結果為 0 就回到讀鍵（0x2D853-0x2D855、0x2E8C2-0x2E8C4、0x2EA83-0x2EA85），非 0 時以 EAX 回傳（0x2D85B、0x2E8CA、class 迴圈經 0x2EA8B 跳到 0x2D3F8 的共用尾段 `MOV EAX,ESI`）。呼叫者只拿回傳值和 1 比較（例如 0x2E4CE-0x2E4D4 `MOVZX EAX,AL`／`CMP EAX,0x1`）。0、1、−1 是同一組三值結果，不是布林；新增：

```c
/* Result of the menu selection loops (fd2_chapter_intro_menu_input_loop,
 * fd2_party_roster_single_select_loop, fd2_party_roster_class_select_loop):
 * the loop runs while the result is MENU_SELECT_PENDING and returns the
 * confirm or cancel key that ended it. */
enum menu_select_result {
    MENU_SELECT_CANCELLED = -1, /* Esc (or Delete) */
    MENU_SELECT_PENDING   = 0,  /* no confirm or cancel key yet: keep looping */
    MENU_SELECT_CONFIRMED = 1   /* Enter or Space (or keypad Enter, Insert) */
};
```

   不沿用 rest_dialog_dialog 的 `enum dialog_prompt_result`：那個 enum 是 `fd2_dialog_yes_no_prompt_loop` 是非提示框的結果（dialog.h 的註解如此寫，提示框結束時游標留在 `DIALOG_CHOICE_*`），只有 −1 與 1，沒有迴圈中的 0；本單位的三個函式是選單與名單的選取迴圈，0 是迴圈條件本身（0x2D853、0x2E8C2、0x2EA83 的 `TEST`），屬於 ui_menu 子系統。src/ 中三個函式的 `result = 0;` 與 `while (result == 0)` 一併寫成 `MENU_SELECT_PENDING`（`XOR`／`TEST` 沒有立即數紀錄，不認領）。三個函式的回傳註明 `int /* enum menu_select_result */`。

**2. 城鎮設施畫面的選項（新增 `enum facility_option_count`、`enum shop_option`、`enum tavern_option`、`enum church_option`，ui_menu.h）。** `fd2_chapter_intro_menu_input_loop` 以 ←／→ 把 `data_fd2_ui_menu_cursor_idx` 在 0～3 之間繞回（0x2D7EB-0x2D7FA 減 1、小於 0 設成 3；0x2D81D-0x2D82C 加 1、有號大於 3 設成 0）；選項畫在對話框的四個角落，讀鍵函式以 0x2D8ED `CMP ESI,0x4` 畫四個角落精靈、0x2D8F6 選中的那一個換精靈。所以 3 是選項數 4 減 1，寫 `FACILITY_OPTION_COUNT - 1`（0x2D823 是有號 JLE；`data_fd2_ui_menu_cursor_idx` 是 `int32`，與有號數比大小的 enum 常數不必轉型，`data_fd2_ui_menu_cursor_idx > FACILITY_OPTION_COUNT - 1` 編出的就是原版的 `CMP dword ptr [0x53c57],0x3`／`JLE`）。object2_00053a81 的 `MENU_SLOT_*` 是 fd2_settings_menu_input_step 的十字選單，四個方向鍵各對應一格，不是左右繞回，不適用。

   三個畫面的分派：
   - `fd2_run_chapter_intro_menu_main`（武器店、道具店、？？？，`fd2_chapter_transition_with_intro` 在 `data_fd2_ui_town_menu_cursor` 不是酒店與教會時呼叫）：0x2E50D 游標 0 呼叫 0x2F0B0 `fd2_run_buy_item_menu`；0x2E524 `CMP EAX,[0x53c57]`（EAX 仍是確認結果 1）游標 1 呼叫 0x2F642 `fd2_run_sell_item_menu`；0x2E533 游標 2 呼叫 0x2F883 `fd2_run_equip_member_menu`；其他呼叫 0x2F8EA `fd2_run_give_item_menu`。
   - `fd2_run_chapter_intro_menu_typeB`（酒店：肖像取 0x52659，即 `data_fd2_chapter_intro_menu_speaker_portrait_id_table[TOWN_MENU_TAVERN]`，0x2FCED）：0x2FD77 游標 0 呼叫 0x2FFA5 `fd2_run_status_screen_member_menu`；0x2FD8A 游標 1 呼叫 0x30012 `fd2_save_current_state_to_slot`；0x2FDA0 游標 2 呼叫 0x301F4 `fd2_load_state_from_selected_slot`；其他（3）顯示 0x19F 的出發提示（0x2FDDA），回答「是」時 0x2FE4D 回傳 1 開始戰鬥。
   - `fd2_run_chapter_intro_menu_typeC`（教會：肖像取 0x5265D，即索引 `TOWN_MENU_CHURCH` = 4，0x30797）：0x30895 游標 0 狀態畫面；0x308A5 游標 1 呼叫 0x2F8EA `fd2_run_give_item_menu`；0x308B4 游標 2 呼叫 0x30DC3 `fd2_run_revive_menu_main`；0x308C4 游標 3 呼叫 0x31385 `fd2_run_class_promotion_menu_main`，其他值不呼叫。

   三組的值各有不同意義，分成三個 enum；選項數是讀鍵迴圈共用的，獨立一個 enum：

```c
/* Town facility screens (fd2_run_chapter_intro_menu_main,
 * fd2_run_chapter_intro_menu_typeB, fd2_run_chapter_intro_menu_typeC): one
 * option at each corner of the dialog box; fd2_chapter_intro_menu_input_loop
 * moves data_fd2_ui_menu_cursor_idx through them with left/right, wrapping
 * around. */
enum facility_option_count {
    FACILITY_OPTION_COUNT = 4
};

/* Options of the shop screen (fd2_run_chapter_intro_menu_main: weapon shop,
 * item shop and mystery shop). */
enum shop_option {
    SHOP_OPTION_BUY   = 0, /* fd2_run_buy_item_menu */
    SHOP_OPTION_SELL  = 1, /* fd2_run_sell_item_menu */
    SHOP_OPTION_EQUIP = 2, /* fd2_run_equip_member_menu */
    SHOP_OPTION_GIVE  = 3  /* fd2_run_give_item_menu */
};

/* Options of the tavern screen (fd2_run_chapter_intro_menu_typeB). */
enum tavern_option {
    TAVERN_OPTION_STATUS = 0, /* fd2_run_status_screen_member_menu */
    TAVERN_OPTION_SAVE   = 1, /* fd2_save_current_state_to_slot */
    TAVERN_OPTION_LOAD   = 2, /* fd2_load_state_from_selected_slot */
    TAVERN_OPTION_DEPART = 3  /* asks whether to leave; yes starts the battle */
};

/* Options of the church screen (fd2_run_chapter_intro_menu_typeC). */
enum church_option {
    CHURCH_OPTION_STATUS  = 0, /* fd2_run_status_screen_member_menu */
    CHURCH_OPTION_GIVE    = 1, /* fd2_run_give_item_menu */
    CHURCH_OPTION_REVIVE  = 2, /* fd2_run_revive_menu_main */
    CHURCH_OPTION_PROMOTE = 3  /* fd2_run_class_promotion_menu_main */
};
```

   `SHOP_OPTION_GIVE`、`TAVERN_OPTION_DEPART` 在 asm 中是「其他」分支，沒有比較指令，src/ 也不用它們；列出是為了讓四個角落的選項完整。三處以 EAX（= 1）比較的游標 1（0x2E524、0x2FD8A、0x308A5）沒有立即數紀錄，src/ 的 `== 1` 一併寫成 `SHOP_OPTION_SELL`、`TAVERN_OPTION_SAVE`、`CHURCH_OPTION_GIVE`。

**3. 掃描碼：沿用 input.h 的 `enum bios_scancode`（編排者定案，rest_input_input）。** 六個函式都以 `fd2_wait_input_with_chapter_dialog_blink`（0x2D85F）的回傳值比較；它回傳 `MOVZX EAX,byte ptr [0x53a8e]`（0x2D9EF），即 INT 16h 的 AH，並已把 0xE0、0x52 改成 0x1C（0x2D9C9-0x2D9D5）、0x53 改成 0x01（0x2D9E3-0x2D9E8）。0x01、0x1C、0x39、0x48、0x4B、0x4D、0x50 寫 `SCANCODE_ESC`、`SCANCODE_ENTER`、`SCANCODE_SPACE`、`SCANCODE_UP`、`SCANCODE_LEFT`、`SCANCODE_RIGHT`、`SCANCODE_DOWN`。全部是 `JZ`／`JNZ` 的等值比較，不必轉型。

**4. 是非提示框的取消：沿用 dialog.h 的 `DIALOG_PROMPT_CANCELLED`。** 0x2FDF7 `CALL 0x19953`（`fd2_dialog_yes_no_prompt_loop`）、0x2FDFC `MOV EBX,EAX`、0x2FE03 `CMP EBX,-0x1`／0x2FE06 `JZ`：取消就不出發。callee 只回傳 1 與 −1（rest_dialog_dialog 的依據 0x19DA3、0x19DC1），與 `enum dialog_prompt_result` 同義。

**5. 名單格子的幾何：沿用 ui_menu.h 的 `MENU_GRID_COLUMNS`、`MENU_GRID_VISIBLE_CELLS`、`MENU_PORTRAIT_ROW_VISIBLE_CELLS`（object2_00053f42）。**
   - `fd2_party_roster_single_select_loop` 的格子每列 2 格：↑ 在 0x2E84C `CMP [0x53c57],0x2`／`JL` 第一列不動，0x2E86B 游標減 2；↓ 在 0x2E879-0x2E887 `人數 − 2 ≤ 游標`（有號 JLE）時不動，0x2E89B 加 2。四筆都寫 `MENU_GRID_COLUMNS`；比較寫成 `data_fd2_ui_menu_cursor_idx > MENU_GRID_COLUMNS - 1` 與 `data_fd2_ui_menu_cursor_idx < data_fd2_shared_menu_party_member_count - MENU_GRID_COLUMNS`（兩個全域都是 `int32`，有號比較不必轉型）。
   - 0x2E7D3-0x2E7DC `游標 − 捲動位移`、`CMP EAX,0x6`／`JL`，不跳時捲動位移加 2：一頁 6 格，寫 `data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset > MENU_GRID_VISIBLE_CELLS - 1`（兩個全域都是 `int32`，差是 `int`，有號比較不必轉型）。
   - `fd2_party_roster_class_select_loop` 0x2E9F7-0x2EA00 `CMP EAX,0x3`／`JL`，不跳時捲動位移加 1：一頁 3 列，讀鍵模式是 2（0x2E9BC，`MENU_PANEL_PORTRAIT_ROW`），寫 `游標 − 捲動位移 >= MENU_PORTRAIT_ROW_VISIBLE_CELLS`：兩個全域都是 `int32`，比較本來就是有號，常數照原版是 3（0x2E9FD `CMP EAX,0x3`），寫成 `> 常數 - 1` 時比較的是 2。

**6. 面板滑入的列：沿用 dialog.h 的 `DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`。** 兩個名單迴圈開框時 0x2E76E／0x2E995 畫格 EBX = 5，0x2E781／0x2E9A8 `IMUL EAX,EBX,0xd`、0x2E784／0x2E9AB `ADD EAX,0x70` 推成 0x1974C `fd2_slide_panel_down_step` 的第 1 個參數（面板頂列），EBX 遞減到 0（0x2E790-0x2E793、0x2E9B7-0x2E9BA）；面板先畫在合成緩衝區的第 0x70 列（0x2E74C `ADD EAX,0x8c05`）。0x70 是下方對話框列帶的頂列，0xD 是每格移動的列數，與 rest_dialog_dialog 為 `fd2_close_intro_dialog_with_slide_out`（0x2D339-0x2D33C 的 `IMUL 0xd`／`ADD 0x70`）訂的寫法相同，寫 `frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW`。0xD 兩筆（I:0002e781:2、I:0002e9a8:2）是 plain_value，因 src/ 改寫而認領。畫格初值 5 不是 `DIALOG_SLIDE_OUT_FRAME_END`（滑出是 1～5，滑入是 5～0），保留字面。

**7. 姿勢縮放的定點座標：沿用已審核通過的 rest_gfx_blittile 的 `enum scaled_blit_fixed_point`（gfx.h）。** 三個函式的退場動畫逐條相同（0x2E5EB-0x2E648、0x2FEE9-0x2FF46、0x3095F-0x309BC）：步長 `0x80 − 9 × i`（0x2E5F2 `MOV EAX,0x80`、`SUB EAX,ECX`，i = 10～0），第 2 個參數 `((y 表值 − 0x64) × i / 10) << 7 + 0x3200`（0x2E60B 讀 0x52647、0x2E612 SUB、0x2E615 IMUL、0x2E61D IDIV、0x2E61F SHL 7、0x2E622 ADD），第 1 個參數 `((x 表值 − 0x96) × i / 10) << 7 + 0x5000`（0x2E628 讀 0x52635、0x2E62F-0x2E642）。這和 rest_field_chtrans 讀過的 `fd2_chapter_transition_with_intro`（0x2D1CB-0x2D222）是同一個公式，callee `fd2_blit_scaled_chapter_pose` 以 0x80 為一個來源像素（0x2FC15-0x2FC26 `SAR 0x1f`／`SHL 7`／`SBB`／`SAR 7` 的有號除以 0x80；0x2FC37 `CMP ..,0x6400`、0x2FC5F `CMP EBX,0xa000` 是 320×200 來源位圖的定點高與寬）、以 0xA0／0x64 乘步長從中心退回左上角（0x2FBB3-0x2FBCC）。這個 0x80 就是已審核通過的 rest_gfx_blittile 以 `enum scaled_blit_fixed_point` 的 `SCALED_BLIT_FP_PIXEL = 0x80` 定義的同一個量（該紀錄設計第 2 項的依據 0x2FC19-0x2FC23、0x2FC37、0x2FC5F）；本單位的步長 0x80（0x2E5F2、0x2FEF0、0x30966 `MOV EAX,0x80`）、SHL 7（0x2E61F、0x2E63F、0x2FF1D、0x2FF3D、0x30993、0x309B3）、+0x3200（0x2E622、0x2FF20、0x30996）與 +0x5000（0x2E642、0x2FF40、0x309B6）都是傳給同一個 callee 的同一種定點座標，同一個值別人已定義過，沿用 `SCALED_BLIT_FP_PIXEL`，不另訂 `CHAPTER_POSE_FP_ONE`（否則 gfx.h 會有兩個同值同義的 enum）。寫法：0x80 寫 `SCALED_BLIT_FP_PIXEL`，0x3200 寫 `(SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL`，0x5000 寫 `(SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL`（來源中心，是 `SCALED_BLIT_FP_SCREEN_HEIGHT`／`WIDTH` 的一半，但以畫面中心列、欄乘一個像素描述較直接），`<< 7` 寫成的 `* 0x80` 寫 `* SCALED_BLIT_FP_PIXEL`，y 的基準 0x64 寫 `SCREEN_HEIGHT / 2`（i = 10 時來源中心正好是表值），x 的基準 0x96 保留字面（150 比畫面中心欄少 10，asm 沒有說明這 10 像素是什麼，同 rest_field_chtrans 的判斷）。`fd2_run_chapter_intro_menu_main` 的 0x64（I:0002e612:1）是 plain_value，因 src/ 改寫而認領；它的 0x96（I:0002e62f:1）保留字面，不認領。`enum scaled_blit_fixed_point` 整段逐字照抄 rest_gfx_blittile「## 套用」第 4 項、用同一個錨點（本檔「## 套用」第 2 項），不依賴該單位先套用；未審核的 rest_field_chtrans 仍寫 `CHAPTER_POSE_FP_ONE`，通知它跟著改用（交出的事項）。

## 型別、長度、邊界與依據

- `enum menu_select_result`：新 enum，有負值成員。三個函式的回傳註明 `int /* enum menu_select_result */`（回傳在 EAX，4 byte：0x2D85B `MOV EAX,EBX`、0x2E8CA `MOV EAX,ESI`、0x2D3F8 `MOV EAX,ESI`），`ghidra_apply.py` 依註明的寬度以 4 byte 建立，storage 不變。呼叫端 `(sel & 0xff) == MENU_SELECT_CONFIRMED` 是 `MOVZX AL` 後的等值比較（0x2E4CE-0x2E4D4），不必轉型。`result` 是 `int`，指定與等值比較沒有號性問題。
- `enum facility_option_count`、`enum shop_option`、`enum tavern_option`、`enum church_option`：新 enum，值 0～4，沒有負值成員；沒有欄位、全域、參數或回傳以它們註明（`data_fd2_ui_menu_cursor_idx` 是多個選單共用的 `int32`，註解已說明它的值依選單而定），Ghidra 新建時取放得下的最小大小（1 byte）。游標比較 0x2E50D、0x2E533、0x2FD77、0x2FDA0、0x30895、0x308B4、0x308C4 都是 `JZ`／`JNZ`，不必轉型；0x2D823 是有號 `JLE`，寫 `data_fd2_ui_menu_cursor_idx > FACILITY_OPTION_COUNT - 1`（全域是 `int32`，不必轉型）；0x2D7FA 是指定 `= FACILITY_OPTION_COUNT - 1`，值 3。
- `SCANCODE_*`：等值比較（`JZ`／`JNZ`），號性不影響指令。
- `DIALOG_PROMPT_CANCELLED`：`typewriter_ret != DIALOG_PROMPT_CANCELLED` 是等值比較（0x2FE03 `CMP EBX,-0x1`／`JZ`）。
- `MENU_GRID_COLUMNS` 等：0x2E84C `JL`、0x2E887 `JLE`、0x2E7DC `JL` 是有號比較，運算元都是 `int32` 全域或它們的差，與有號數比大小的常數不必轉型（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）：`data_fd2_ui_menu_cursor_idx > MENU_GRID_COLUMNS - 1`、`data_fd2_ui_menu_cursor_idx < data_fd2_shared_menu_party_member_count - MENU_GRID_COLUMNS`、`data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset > MENU_GRID_VISIBLE_CELLS - 1`。0x2EA00 `JL` 也是有號比較，`int32` 全域相減的差本來就是 `int`，不必轉型，寫成 `>= MENU_PORTRAIT_ROW_VISIBLE_CELLS`（設計第 5 項）。0x2E86B `SUB`、0x2E89B `ADD` 是指定，`int32 ± 常數` 存回 int32。
- `DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`：兩個名單迴圈的 `frame_iter` 都是 `int`（0x2E791-0x2E793、0x2E9B8-0x2E9BA `TEST EBX,EBX`／`JGE` 有號），乘加後當 `uint32` 參數傳出，位元與 `* 0xd + 0x70` 相同（0x2E781-0x2E787、0x2E9A8-0x2E9AE）。
- 姿勢座標：`(int)table[索引] - (int)(SCREEN_HEIGHT / 2)` 是有號相減，其後乘畫格計數再除以 10（`fd2_run_chapter_intro_menu_main` 寫 `* frame / 10`，typeB、typeC 寫 `* iVar5 / 10`）是有號乘除（原版是 0x2E615 IMUL、0x2E61D IDIV），`- 0x96` 不變；`* SCALED_BLIT_FP_PIXEL` 與 `+ (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL` 在有號除法之後，乘 0x80（SHL 7）與加 0x3200 的位元與原本相同（0x2E61F、0x2E622），最後整體轉 `(uint32)`；x 同（0x2E63F、0x2E642）。步長（`fd2_run_chapter_intro_menu_main` 寫 `SCALED_BLIT_FP_PIXEL - frame * 9`，typeB、typeC 寫 `iVar5 * -9 + SCALED_BLIT_FP_PIXEL`）以 `uint32` 參數傳出，值同 0x2E5EB-0x2E5F7 的 0x80 − 9 × 畫格。`enum scaled_blit_fixed_point` 最大成員 0xA000，Ghidra 端 2 byte（rest_gfx_blittile 的判斷）；本單位沒有以它註明任何欄位、參數或回傳。
- 本單位沒有 src/ 全域要決定型別（chintro.c 定義的 0x53C57、0x54147、0x5414B、0x5414F 已由 object2_00053a81 與 object2_00053f42 決定），「## 全域型別」一節省略。ghidra.tsv 沒有項目。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。前一次執行的意見與其他紀錄交給本單位的事項：

1. 編排者定案（掃描碼沿用 rest_input_input 的 `enum bios_scancode`，5a4690e9）：同意。input.h 第 23～41 行已有該 enum，本單位只換自己候選中的 17 筆字面值（設計第 3 項）。依據：0002d9c2, 0002d9c9, 0002d9d5, 0002d9e3, 0002d9e8, 0002d9ef, 0002d7d4, 0002e79f, 0002e9c6。
2. 編排者轉交 rest_dialog_dialog（7d880b94）「## 交出的事項」（`fd2_dialog_yes_no_prompt_loop` 回傳值與 1、−1 的比較沿用 `DIALOG_PROMPT_*`；該紀錄列出本檔第 333 行，HEAD 是第 335 行）：同意，0x2FE03 `CMP EBX,-0x1` 寫 `DIALOG_PROMPT_CANCELLED`（設計第 4 項）；本檔沒有與 1 比較的呼叫處。同一紀錄的另一則（選單結果碼若同義可沿用 `enum dialog_prompt_result`）：不沿用，理由見設計第 1 項（0 是迴圈條件、函式是選單選取迴圈而非是非提示框）。依據：0002fdf7, 0002fdfc, 0002fe03, 0002fe06, 0002d853, 0002e8c2, 0002ea83。
3. object2_00053a81.md「## 交出的事項」第 248 行（0x2E8B1 等的結果碼 1 與 −1、0 用同一組 enum，共用 0x2D3F8 的尾段）：成立，新增 `enum menu_select_result` 涵蓋 −1、0、1（設計第 1 項）。0x2D3F8 是 class 迴圈的尾段（0x2EA8B `JMP 0x2d3f8`）；promote.c、save.c 的 0x31367、0x30DA5、0x30711 不在本單位，交給 rest_ui_menu_promote、rest_save_save 沿用（交出的事項）。0x19DA3 屬於 rest_dialog_dialog，已有 `enum dialog_prompt_result`。依據：0002e8b1, 0002e8bd, 0002ea72, 0002ea7e, 0002ea8b, 0002d842, 0002d84e。
4. object2_00053a81.md「## 交出的事項」第 249 行（三個變體的項目索引與 4 項繞回，`MENU_SLOT_COUNT` 是否適用）：成立，`MENU_SLOT_*` 不適用；新增 `FACILITY_OPTION_COUNT` 與三個選項 enum（設計第 2 項）。依據：0002d7f1, 0002d7fa, 0002d823, 0002d8ed, 0002e50d, 0002e533, 0002fd77, 0002fda0, 00030895, 000308b4, 000308c4。
5. object2_00053f42.md「## 交出的事項」第 186～189 行（I:0002e7d9:1、I:0002e9fd:1 沿用 `MENU_GRID_VISIBLE_CELLS`、`MENU_PORTRAIT_ROW_VISIBLE_CELLS`）：成立，照該寫法（行號在 HEAD 是第 606、747 行）。依據：0002e7d3, 0002e7d9, 0002e7dc, 0002e7de, 0002e9f7, 0002e9fd, 0002ea00, 0002ea02。
6. rest_field_chtrans.md「## 交出的事項」第 116 行（未 commit、未審核；姿勢縮放的定點座標沿用 `CHAPTER_POSE_FP_ONE` 與同一套寫法，0x96 保留字面）：寫法（中心列、欄乘一個像素、y 基準 `SCREEN_HEIGHT / 2`、0x96 保留字面）成立並沿用；名稱不採納，改用已審核通過的 rest_gfx_blittile 的 `SCALED_BLIT_FP_PIXEL`（該紀錄交出事項的甲案；同一個 callee 的同一個量，0x2FC15-0x2FC26、0x2FC37、0x2FC5F），通知 rest_field_chtrans 跟著改（設計第 7 項、交出的事項）。依據：0002e5f2, 0002e612, 0002e61f, 0002e622, 0002e62f, 0002e63f, 0002e642, 0002fef0, 0002ff10, 0002ff20, 0002ff2d, 0002ff40, 00030966, 00030986, 00030996, 000309a3, 000309b6。
7. rest_field_chtrans.md「## 交出的事項」第 117 行（給本單位或持有 fd2_run_recruitment_or_branch_screen 的單位：招募門檻與 `RECRUIT_SELECT_COUNT` 的關係）：與本單位無關，該函式在 src/ui_menu/promote.c，應交 rest_ui_menu_promote（交出的事項）。依據：000318be, 000318e0。
8. rest_gfx_rndmenu.md「## 交出的事項」第 83 行（未 commit；選單清單列距 26 與 slot 數 4 若另取名稱要統一）：本單位的候選沒有列距 0x1A 或 slot 數 4；`FACILITY_OPTION_COUNT` 是設施畫面的四個角落選項，不是存檔 slot 數，沒有重複定義。依據：0002d8ed。
9. rest_dialog_dialog 的 `DIALOG_FRAME_BOTTOM_ROW`／`DIALOG_SLIDE_ROWS_PER_FRAME`（該紀錄設計第 11 項，給 rest_ui_menu_status、rest_rsrc_rsrc 的同類事項）：本單位兩個名單迴圈的滑入是同一個列帶、同一個每格列數，沿用（設計第 6 項）。依據：0002e781, 0002e784, 0002e9a8, 0002e9ab, 0002e74c, 0002d339, 0002d33c。
10. rest_gfx_blittile.md（審核通過）「## 交出的事項」甲案（定為 `SCALED_BLIT_FP_*` 時，rest_ui_menu_chintro 把 `CHAPTER_POSE_FP_ONE` 改成 `SCALED_BLIT_FP_PIXEL`，並改照抄該單位第 4 項的整段與錨點）：成立，照做（設計第 7 項、「## 套用」第 2 項）。依據：0002fc15, 0002fc26, 0002fc37, 0002fc5f, 0002e5f2, 0002e61f, 0002e622, 0002e63f, 0002e642, 0002fef0, 0002ff1d, 0002ff20, 0002ff3d, 0002ff40, 00030966, 00030993, 00030996, 000309b3, 000309b6。

## 重大翻案

- src/ui_menu/chintro.c 中 `fd2_run_chapter_intro_menu_typeB` 與 `fd2_run_chapter_intro_menu_typeC` 的函式標頭把兩張姿勢座標表的去向寫反：縮放繪製的第 1 個參數（減 0x96、加 0x5000）來自 x 表 0x52635，第 2 個參數（減 0x64、加 0x3200）來自 y 表 0x52647；程式碼本身是對的（0x2FF09-0x2FF45、0x3097F-0x309BB）。

## 交出的事項

- 給 rest_field_chtrans（`fd2_chapter_transition_with_intro` 0x2D1CB-0x2D222 的姿勢縮放）：同一個 0x80（`fd2_blit_scaled_chapter_pose` 的一個來源像素，0x2FC15-0x2FC26 有號除以 0x80）已由審核通過的 rest_gfx_blittile 定義為 `enum scaled_blit_fixed_point` 的 `SCALED_BLIT_FP_PIXEL`（gfx.h，錨點 `/* Tile pointer table passed to fd2_blit_scaled_tile_map_view as`），本單位已改用它。請該單位跟著把 `CHAPTER_POSE_FP_ONE` 改成 `SCALED_BLIT_FP_PIXEL`，`enum chapter_pose_fixed_point` 那一段改成逐字照抄 rest_gfx_blittile「## 套用」第 4 項的整段與錨點，避免 gfx.h 出現兩個同值同義的 enum（rest_gfx_blittile 交出事項的甲案）。依據：0002e5f2, 0002e61f, 0002e622, 0002e642, 0002fc15-0002fc26, 0002fc37, 0002fc5f。
- 給 rest_ui_menu_shop、rest_ui_menu_status（兩個名單迴圈的呼叫者）：`fd2_party_roster_single_select_loop`、`fd2_party_roster_class_select_loop` 的回傳改註明 `int /* enum menu_select_result */`；呼叫端與 1 的比較（例如 `fd2_run_buy_item_menu` 0x2F34D `CMP ESI,1`，class 迴圈的第 1 階段說明指出）可寫 `MENU_SELECT_CONFIRMED`。依據：0002e8b1, 0002ea72, 0002ea8b。
- 給 rest_ui_menu_promote、rest_save_save（object2_00053a81 退回的同類結果碼 0x31367、0x30DA5、0x30711）：若讀 asm 確認是同樣的 0（繼續）／1（確認）／−1（取消）選取迴圈，請照抄本單位「## 套用」第 1 項 `enum menu_select_result` 的整段（逐字相同，沒有才插入），不另訂同值名稱。
- 給 rest_ui_menu_promote：rest_field_chtrans 交給「本單位或持有 fd2_run_recruitment_or_branch_screen 的單位」的招募門檻（`RECRUIT_PARTY_THRESHOLD` 與 `RECRUIT_SELECT_COUNT` 差 1 的關係）屬於 promote.c 的函式。依據：000318be, 000318e0。

## 套用

**前置單位**：無。用到的既有名稱 `SCANCODE_*`（input.h）、`DIALOG_PROMPT_CANCELLED`、`DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`（dialog.h）、`MENU_GRID_COLUMNS`、`MENU_GRID_VISIBLE_CELLS`、`MENU_PORTRAIT_ROW_VISIBLE_CELLS`（ui_menu.h）、`SCREEN_WIDTH`、`SCREEN_HEIGHT`、`TILE_SIZE`（gfx.h）都已在 HEAD 的 header 中。`enum scaled_blit_fixed_point` 與 rest_gfx_blittile 共用（逐字照抄該紀錄「## 套用」第 4 項），依「沒有才插入」的規則套用，不是前置條件；`enum menu_select_result` 可能被 rest_ui_menu_promote、rest_save_save 照抄，同樣依此規則。

src/ 修改只是新增 enum、改三個原型的註明、修正兩段註解與把字面值換成值相同的常數，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/ui_menu.h`：檔中還沒有 `enum menu_select_result` 時，在 HEAD 中已有的 `/* ---- globals ---- */` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Result of the menu selection loops (fd2_chapter_intro_menu_input_loop,
 * fd2_party_roster_single_select_loop, fd2_party_roster_class_select_loop):
 * the loop runs while the result is MENU_SELECT_PENDING and returns the
 * confirm or cancel key that ended it. */
enum menu_select_result {
    MENU_SELECT_CANCELLED = -1, /* Esc (or Delete) */
    MENU_SELECT_PENDING   = 0,  /* no confirm or cancel key yet: keep looping */
    MENU_SELECT_CONFIRMED = 1   /* Enter or Space (or keypad Enter, Insert) */
};
```

   接著在同一個錨點 `/* ---- globals ---- */` 之前插入下面這一段（只有本單位定義；段後空一行）：

```c
/* Town facility screens (fd2_run_chapter_intro_menu_main,
 * fd2_run_chapter_intro_menu_typeB, fd2_run_chapter_intro_menu_typeC): one
 * option at each corner of the dialog box; fd2_chapter_intro_menu_input_loop
 * moves data_fd2_ui_menu_cursor_idx through them with left/right, wrapping
 * around. */
enum facility_option_count {
    FACILITY_OPTION_COUNT = 4
};

/* Options of the shop screen (fd2_run_chapter_intro_menu_main: weapon shop,
 * item shop and mystery shop). */
enum shop_option {
    SHOP_OPTION_BUY   = 0, /* fd2_run_buy_item_menu */
    SHOP_OPTION_SELL  = 1, /* fd2_run_sell_item_menu */
    SHOP_OPTION_EQUIP = 2, /* fd2_run_equip_member_menu */
    SHOP_OPTION_GIVE  = 3  /* fd2_run_give_item_menu */
};

/* Options of the tavern screen (fd2_run_chapter_intro_menu_typeB). */
enum tavern_option {
    TAVERN_OPTION_STATUS = 0, /* fd2_run_status_screen_member_menu */
    TAVERN_OPTION_SAVE   = 1, /* fd2_save_current_state_to_slot */
    TAVERN_OPTION_LOAD   = 2, /* fd2_load_state_from_selected_slot */
    TAVERN_OPTION_DEPART = 3  /* asks whether to leave; yes starts the battle */
};

/* Options of the church screen (fd2_run_chapter_intro_menu_typeC). */
enum church_option {
    CHURCH_OPTION_STATUS  = 0, /* fd2_run_status_screen_member_menu */
    CHURCH_OPTION_GIVE    = 1, /* fd2_run_give_item_menu */
    CHURCH_OPTION_REVIVE  = 2, /* fd2_run_revive_menu_main */
    CHURCH_OPTION_PROMOTE = 3  /* fd2_run_class_promotion_menu_main */
};
```

2. `src/include/gfx.h`：檔中還沒有 `enum scaled_blit_fixed_point` 時，在 `/* Tile pointer table passed to fd2_blit_scaled_tile_map_view as` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked（本段與 rest_gfx_blittile「## 套用」第 4 項逐字相同）：

```c
/* Fixed-point source coordinates of the scaled blitters
 * (fd2_blit_scaled_tile_map_view, fd2_blit_scaled_chapter_pose):
 * SCALED_BLIT_FP_PIXEL units are one source pixel, so a scale step of
 * SCALED_BLIT_FP_PIXEL draws at 1:1. */
enum scaled_blit_fixed_point {
    SCALED_BLIT_FP_PIXEL         = 0x80,                                 /* one source pixel */
    SCALED_BLIT_FP_TILE          = TILE_SIZE * SCALED_BLIT_FP_PIXEL,     /* 0xC00: one battle tile */
    SCALED_BLIT_FP_SCREEN_WIDTH  = SCREEN_WIDTH * SCALED_BLIT_FP_PIXEL,  /* 0xA000: width of a 320x200 source bitmap */
    SCALED_BLIT_FP_SCREEN_HEIGHT = SCREEN_HEIGHT * SCALED_BLIT_FP_PIXEL  /* 0x6400: height of a 320x200 source bitmap */
};
```

3. `src/include/ui_menu.h` 原型（HEAD 第 172～174 行）：
   - `int  fd2_party_roster_class_select_loop(uint32 candidate_count, uint32 candidate_array_ptr, uint32 item_id);` → `int /* enum menu_select_result */ fd2_party_roster_class_select_loop(uint32 candidate_count, uint32 candidate_array_ptr, uint32 item_id);`
   - `int  fd2_party_roster_single_select_loop(void);` → `int /* enum menu_select_result */ fd2_party_roster_single_select_loop(void);`
   - `int fd2_chapter_intro_menu_input_loop(void);` → `int /* enum menu_select_result */ fd2_chapter_intro_menu_input_loop(void);`
4. `src/ui_menu/chintro.c` fd2_chapter_intro_menu_input_loop：
   - 第 33 行 `int fd2_chapter_intro_menu_input_loop(void)` → `int /* enum menu_select_result */ fd2_chapter_intro_menu_input_loop(void)`。
   - 第 38 行 `    result = 0;` → `    result = MENU_SELECT_PENDING;`（0x2D7C8）。
   - 第 41 行 `scancode == 0x4b` → `scancode == SCANCODE_LEFT`（0x2D7D4）。
   - 第 46 行 `                data_fd2_ui_menu_cursor_idx = 3;` → `                data_fd2_ui_menu_cursor_idx = FACILITY_OPTION_COUNT - 1;`（0x2D7FA）。
   - 第 48 行 `scancode == 0x4d` → `scancode == SCANCODE_RIGHT`（0x2D806）。
   - 第 52 行 `if ((int)data_fd2_ui_menu_cursor_idx > 3) {` → `if ((int)data_fd2_ui_menu_cursor_idx > (int)FACILITY_OPTION_COUNT - 1) {`（0x2D823）。
   - 第 55 行 `scancode == 0x1c || scancode == 0x39` → `scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE`（0x2D838、0x2D83D）。
   - 第 56 行 `            result = 1;` → `            result = MENU_SELECT_CONFIRMED;`（0x2D842）。
   - 第 57 行 `scancode == 0x01` → `scancode == SCANCODE_ESC`（0x2D849）。
   - 第 58 行 `            result = -1;` → `            result = MENU_SELECT_CANCELLED;`（0x2D84E）。
   - 第 60 行 `    } while (result == 0);` → `    } while (result == MENU_SELECT_PENDING);`（0x2D853）。
5. `src/ui_menu/chintro.c` fd2_run_chapter_intro_menu_main：
   - 第 172、179 行 `        if ((sel & 0xff) == 1) {` → `        if ((sel & 0xff) == MENU_SELECT_CONFIRMED) {`（0x2E4D1、0x2E504）；第 203 行 `    } while ((sel & 0xff) == 1);` → `    } while ((sel & 0xff) == MENU_SELECT_CONFIRMED);`（0x2E5A7）。
   - 第 180 行 `            if (data_fd2_ui_menu_cursor_idx == 0) {` → `            if (data_fd2_ui_menu_cursor_idx == SHOP_OPTION_BUY) {`（0x2E50D）。
   - 第 183 行 `            } else if (data_fd2_ui_menu_cursor_idx == 1) {` → `            } else if (data_fd2_ui_menu_cursor_idx == SHOP_OPTION_SELL) {`（0x2E524）。
   - 第 185 行 `            } else if (data_fd2_ui_menu_cursor_idx == 2) {` → `            } else if (data_fd2_ui_menu_cursor_idx == SHOP_OPTION_EQUIP) {`（0x2E533）。
   - 第 214 行 `                          table_off] - 0x96) * iVar5 / 10) * 0x80 + 0x5000),` → `                          table_off] - 0x96) * iVar5 / 10) * SCALED_BLIT_FP_PIXEL + (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL),`（0x2E63F、0x2E642；0x96 不動）。
   - 第 216 行 `                          table_off] - 100) * iVar5 / 10) * 0x80 + 0x3200),` → `                          table_off] - (int)(SCREEN_HEIGHT / 2)) * iVar5 / 10) * SCALED_BLIT_FP_PIXEL + (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL),`（0x2E612、0x2E61F、0x2E622）。
   - 第 217 行 `            pose_bitmap, iVar5 * -9 + 0x80);` → `            pose_bitmap, iVar5 * -9 + SCALED_BLIT_FP_PIXEL);`（0x2E5F2）。
6. `src/ui_menu/chintro.c` fd2_run_chapter_intro_menu_typeB：
   - 第 274 行 ` * y-row table (-0x96, +0x5000), src_cy from the x-column table (-100, +0x3200),` → ` * x-column table (-0x96, +0x5000), src_cy from the y-row table (-100, +0x3200),`（註解，0x2FF09、0x2FF26）。
   - 第 314、319 行 `        if ((sel & 0xff) == 1) {` → `        if ((sel & 0xff) == MENU_SELECT_CONFIRMED) {`（0x2FD4F、0x2FD6E）；第 352 行 `    } while ((sel & 0xff) == 1);` → `    } while ((sel & 0xff) == MENU_SELECT_CONFIRMED);`（0x2FEA5）。
   - 第 320 行 `            if (data_fd2_ui_menu_cursor_idx == 0) {` → `            if (data_fd2_ui_menu_cursor_idx == TAVERN_OPTION_STATUS) {`（0x2FD77）。
   - 第 322 行 `            } else if (data_fd2_ui_menu_cursor_idx == 1) {` → `            } else if (data_fd2_ui_menu_cursor_idx == TAVERN_OPTION_SAVE) {`（0x2FD8A）。
   - 第 324 行 `            } else if (data_fd2_ui_menu_cursor_idx == 2) {` → `            } else if (data_fd2_ui_menu_cursor_idx == TAVERN_OPTION_LOAD) {`（0x2FDA0）。
   - 第 335 行 `typewriter_ret != -1` → `typewriter_ret != DIALOG_PROMPT_CANCELLED`（0x2FE03）。
   - 第 363 行 `                          table_off] - 0x96) * iVar5 / 10) * 0x80 + 0x5000),` → 與第 5 項第 214 行相同的新文字（0x2FF3D、0x2FF40）。
   - 第 365 行 `                          table_off] - 100) * iVar5 / 10) * 0x80 + 0x3200),` → 與第 5 項第 216 行相同的新文字（0x2FF10、0x2FF1D、0x2FF20）。
   - 第 366 行 `            snapshot_buf, iVar5 * -9 + 0x80);` → `            snapshot_buf, iVar5 * -9 + SCALED_BLIT_FP_PIXEL);`（0x2FEF0）。
7. `src/ui_menu/chintro.c` fd2_run_chapter_intro_menu_typeC：
   - 第 427 行 ` * fd2_run_chapter_intro_menu_main: src_cx from the y-row table (-0x96, +0x5000),` → ` * fd2_run_chapter_intro_menu_main: src_cx from the x-column table (-0x96, +0x5000),`；第 428 行 ` * src_cy from the x-column table (-100, +0x3200), both scaled by iVar5/10*0x80;` → ` * src_cy from the y-row table (-100, +0x3200), both scaled by iVar5/10*0x80;`（註解，0x3097F、0x3099C）。
   - 第 482、487 行 `        if ((sel & 0xff) == 1) {` → `        if ((sel & 0xff) == MENU_SELECT_CONFIRMED) {`（0x3086D、0x3088C）；第 504 行 `    } while ((sel & 0xff) == 1);` → `    } while ((sel & 0xff) == MENU_SELECT_CONFIRMED);`（0x3091B）。
   - 第 488 行 `            if (data_fd2_ui_menu_cursor_idx == 0) {` → `            if (data_fd2_ui_menu_cursor_idx == CHURCH_OPTION_STATUS) {`（0x30895）。
   - 第 490 行 `            } else if (data_fd2_ui_menu_cursor_idx == 1) {` → `            } else if (data_fd2_ui_menu_cursor_idx == CHURCH_OPTION_GIVE) {`（0x308A5）。
   - 第 492 行 `            } else if (data_fd2_ui_menu_cursor_idx == 2) {` → `            } else if (data_fd2_ui_menu_cursor_idx == CHURCH_OPTION_REVIVE) {`（0x308B4）。
   - 第 494 行 `            } else if (data_fd2_ui_menu_cursor_idx == 3) {` → `            } else if (data_fd2_ui_menu_cursor_idx == CHURCH_OPTION_PROMOTE) {`（0x308C4）。
   - 第 515 行 `                          table_off] - 0x96) * iVar5 / 10) * 0x80 + 0x5000),` → 與第 5 項第 214 行相同的新文字（0x309B3、0x309B6）。
   - 第 517 行 `                          table_off] - 100) * iVar5 / 10) * 0x80 + 0x3200),` → 與第 5 項第 216 行相同的新文字（0x30986、0x30993、0x30996）。
   - 第 518 行 `            pose_bitmap, iVar5 * -9 + 0x80);` → `            pose_bitmap, iVar5 * -9 + SCALED_BLIT_FP_PIXEL);`（0x30966）。
8. `src/ui_menu/chintro.c` fd2_party_roster_single_select_loop：
   - 第 567 行 `int fd2_party_roster_single_select_loop(void)` → `int /* enum menu_select_result */ fd2_party_roster_single_select_loop(void)`。
   - 第 573 行 `    result = 0;` → `    result = MENU_SELECT_PENDING;`（0x2E6C4）。
   - 第 591 行 `        fd2_slide_panel_down_step(frame_iter * 0xd + 0x70,` → `        fd2_slide_panel_down_step(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,`（0x2E781、0x2E784）。
   - 第 598 行 `scancode == 0x4d` → `scancode == SCANCODE_RIGHT`（0x2E79F）。
   - 第 606 行 `                          data_fd2_ui_menu_scroll_offset) > 5) {` → `                          data_fd2_ui_menu_scroll_offset) > (int)MENU_GRID_VISIBLE_CELLS - 1) {`（0x2E7D9）。
   - 第 615 行 `scancode == 0x4b` → `scancode == SCANCODE_LEFT`（0x2E802）。
   - 第 629 行 `scancode == 0x48` → `scancode == SCANCODE_UP`（0x2E847）。
   - 第 630 行 `            if ((int)data_fd2_ui_menu_cursor_idx > 1) {` → `            if ((int)data_fd2_ui_menu_cursor_idx > (int)MENU_GRID_COLUMNS - 1) {`（0x2E84C）。
   - 第 633 行 `                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - 2;` → `                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - MENU_GRID_COLUMNS;`（0x2E86B）。
   - 第 636 行 `scancode == 0x50` → `scancode == SCANCODE_DOWN`（0x2E874）。
   - 第 638 行 `                (int)data_fd2_shared_menu_party_member_count - 2) {` → `                (int)data_fd2_shared_menu_party_member_count - (int)MENU_GRID_COLUMNS) {`（0x2E87E）。
   - 第 641 行 `                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + 2;` → `                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + MENU_GRID_COLUMNS;`（0x2E89B）。
   - 第 644 行 `scancode == 0x1c || scancode == 0x39` → `scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE`（0x2E8A7、0x2E8AC）。
   - 第 645 行 `            result = 1;` → `            result = MENU_SELECT_CONFIRMED;`（0x2E8B1）。
   - 第 646 行 `scancode == 0x01` → `scancode == SCANCODE_ESC`（0x2E8B8）。
   - 第 647 行 `            result = -1;` → `            result = MENU_SELECT_CANCELLED;`（0x2E8BD）。
   - 第 649 行 `    } while (result == 0);` → `    } while (result == MENU_SELECT_PENDING);`（0x2E8C2）。
9. `src/ui_menu/chintro.c` fd2_party_roster_class_select_loop：
   - 第 707 行 `int fd2_party_roster_class_select_loop(uint32 candidate_count,` → `int /* enum menu_select_result */ fd2_party_roster_class_select_loop(uint32 candidate_count,`（第 708 行的縮排不動）。
   - 第 714 行 `    result = 0;` → `    result = MENU_SELECT_PENDING;`（0x2E8E5）。
   - 第 734 行 `        fd2_slide_panel_down_step(frame_iter * 0xd + 0x70,` → `        fd2_slide_panel_down_step(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,`（0x2E9A8、0x2E9AB）。
   - 第 741 行 `scancode == 0x50` → `scancode == SCANCODE_DOWN`（0x2E9C6）。
   - 第 747 行 `                          data_fd2_ui_menu_scroll_offset) > 2) {` → `                          data_fd2_ui_menu_scroll_offset) > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS - 1) {`（0x2E9FD）。
   - 第 757 行 `scancode == 0x48` → `scancode == SCANCODE_UP`（0x2EA28）。
   - 第 770 行 `scancode == 0x1c || scancode == 0x39` → `scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE`（0x2EA68、0x2EA6D）。
   - 第 771 行 `            result = 1;` → `            result = MENU_SELECT_CONFIRMED;`（0x2EA72）。
   - 第 772 行 `scancode == 0x01` → `scancode == SCANCODE_ESC`（0x2EA79）。
   - 第 773 行 `            result = -1;` → `            result = MENU_SELECT_CANCELLED;`（0x2EA7E）。
   - 第 775 行 `    } while (result == 0);` → `    } while (result == MENU_SELECT_PENDING);`（0x2EA83）。
10. tests/ 與其他 .c 沒有要改的地方（沒有改名；新常數只用在上列各行）。

### 手動

- 無（新增的 enum 由腳本依 header 建立，`menu_select_result` 依三個原型註明的 `int` 取 4 byte 並套到三個函式的回傳；其餘新 enum 沒有註明處，取最小大小（`scaled_blit_fixed_point` 在 `/fd2/gfx`，成員只用整數與 enum 常數，與 rest_gfx_blittile 建立的是同一個）；沒有全域、標籤、參數名或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_chapter_intro_menu_input_loop | 0x1 | 9 | MENU_SELECT_CONFIRMED | 0002d842, 0002d85b, 0002e4ce-0002e4d4, 0002e4ff-0002e507, 0002e5a2-0002e5aa, 0002fd4c-0002fd52, 0002fd69-0002fd71, 0002fea0-0002fea8, 0003086a-00030870, 00030887-0003088f, 00030916-0003091e | 選取迴圈的確認結果 |
| m:g:data_fd2_ui_menu_cursor_idx | 0x2 | 6 | MENU_GRID_COLUMNS | 0002e84c, 0002e853, 0002e86b, 0002e89b | 名單格子每列格數；0x2E84C 寫成 > MENU_GRID_COLUMNS - 1（游標是 int32，0x2E853 的 JL 是有號比較，不必轉型）。三個設施選單的選項 2 另列個別決定 |
| expr:INT_MULT | 0x3200 | 3 | (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL | 0002e61f, 0002e622, 0002ff20, 00030996, 0002fbc3-0002fbcc | 畫面中心列（100）的定點座標，i = 0 時的來源中心 y |
| expr:INT_MULT | 0x5000 | 3 | (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL | 0002e63f, 0002e642, 0002ff40, 000309b6, 0002fbb3-0002fbc1 | 畫面中心欄（160）的定點座標，i = 0 時的來源中心 x |
| m:g:data_fd2_ui_menu_cursor_idx | 0x0 | 3 | SHOP_OPTION_BUY | 0002e50d, 0002e514, 0002e51a | 商店畫面的選項 0（買）；酒店與教會的選項 0 另列個別決定 |
| m:g:data_fd2_ui_menu_cursor_idx | 0x3 | 3 | FACILITY_OPTION_COUNT - 1 | 0002d7f1-0002d7fa, 0002d81d-0002d82a, 0002d8ed | 四個角落選項的最後一項，左右繞回；0x2D823 的有號比較同樣寫 FACILITY_OPTION_COUNT - 1（全域是 int32，不必轉型）。教會的選項 3 另列個別決定 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x1 | 3 | SCANCODE_ESC | 0002d9e3-0002d9ef, 0002d849, 0002e8b8, 0002ea79 | Esc 掃描碼（callee 已把 Delete 併入） |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x1c | 3 | SCANCODE_ENTER | 0002d9c9-0002d9d5, 0002d838, 0002e8a7, 0002ea68 | Enter 掃描碼（callee 已把 0xE0、Insert 併入） |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x39 | 3 | SCANCODE_SPACE | 0002d9ef, 0002d83d, 0002e8ac, 0002ea6d | 空白鍵掃描碼 |
| m:g:data_fd2_chapter_intro_portrait_pose_x_column_table[] | 0x96 | 2 | 0x96 | 0002ff26-0002ff40, 0003099c-000309b6 | 姿勢 x 的基準 150（畫面中心欄減 10），那 10 像素的意義 asm 沒有證據，保留字面，同 rest_field_chtrans |
| m:g:data_fd2_chapter_intro_portrait_pose_y_row_table[] | 0x64 | 2 | SCREEN_HEIGHT / 2 | 0002ff09-0002ff20, 0003097f-00030996, 0002fbc3-0002fbcc | 姿勢 y 的基準：畫面中心列；src/ 寫成 (int)(SCREEN_HEIGHT / 2) 保持有號相減 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x48 | 2 | SCANCODE_UP | 0002d9ef, 0002e847, 0002ea28 | ↑ 掃描碼 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x4b | 2 | SCANCODE_LEFT | 0002d9ef, 0002d7d4, 0002e802 | ← 掃描碼 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x4d | 2 | SCANCODE_RIGHT | 0002d9ef, 0002d806, 0002e79f | → 掃描碼 |
| ret:fd2_wait_input_with_chapter_dialog_blink | 0x50 | 2 | SCANCODE_DOWN | 0002d9ef, 0002e874, 0002e9c6 | ↓ 掃描碼 |
| expr:INT_SUB | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 0002e9f2-0002e9fd, 0002ea00, 0002ea02 | 一頁 3 列，游標離捲動位移達 3 就捲一列；src/ 寫成 >= MENU_PORTRAIT_ROW_VISIBLE_CELLS（0x2E9FD CMP EAX,0x3／JL） |
| expr:INT_SUB | 0x6 | 1 | MENU_GRID_VISIBLE_CELLS | 0002e7ce-0002e7d9, 0002e7dc, 0002e7de | 一頁 6 格，游標離捲動位移達 6 就捲一列；src/ 寫成 > MENU_GRID_VISIBLE_CELLS - 1（游標與捲動位移是 int32，0x2E7DC 的 JL 是有號比較，不必轉型） |
| local:fd2_chapter_intro_menu_input_loop:result | 0x1 | 1 | MENU_SELECT_CONFIRMED | 0002d842, 0002d853, 0002d85b | 確認鍵的結果 |
| local:fd2_chapter_intro_menu_input_loop:result | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 0002d84e, 0002d853, 0002d85b | 取消鍵的結果 |
| local:fd2_party_roster_class_select_loop:frame_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 0002e9a8-0002e9af, 0002e96d | 滑入面板最後停留的頂列，下方對話框列帶的第 0x70 列 |
| local:fd2_party_roster_class_select_loop:result | 0x1 | 1 | MENU_SELECT_CONFIRMED | 0002ea72, 0002ea83, 0002ea8b, 0002d3f8 | 確認鍵的結果 |
| local:fd2_party_roster_class_select_loop:result | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 0002ea7e, 0002ea83, 0002ea8b, 0002d3f8 | 取消鍵的結果 |
| local:fd2_party_roster_single_select_loop:frame_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 0002e781-0002e788, 0002e74c | 滑入面板最後停留的頂列，下方對話框列帶的第 0x70 列 |
| local:fd2_party_roster_single_select_loop:result | 0x1 | 1 | MENU_SELECT_CONFIRMED | 0002e8b1, 0002e8c2, 0002e8ca | 確認鍵的結果 |
| local:fd2_party_roster_single_select_loop:result | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 0002e8bd, 0002e8c2, 0002e8ca | 取消鍵的結果 |
| local:fd2_run_chapter_intro_menu_main:iVar5 | 0x80 | 1 | SCALED_BLIT_FP_PIXEL | 0002e5f2-0002e5f9, 0002fc19-0002fc23 | fd2_blit_scaled_chapter_pose 的 1:1 定點步長（一個來源像素） |
| local:fd2_run_chapter_intro_menu_typeB:iVar3 | 0x80 | 1 | SCALED_BLIT_FP_PIXEL | 0002fef0-0002fef7, 0002fc19-0002fc23 | fd2_blit_scaled_chapter_pose 的 1:1 定點步長（一個來源像素） |
| local:fd2_run_chapter_intro_menu_typeC:iVar2 | 0x80 | 1 | SCALED_BLIT_FP_PIXEL | 00030966-0003096d, 0002fc19-0002fc23 | fd2_blit_scaled_chapter_pose 的 1:1 定點步長（一個來源像素） |
| m:g:data_fd2_shared_menu_party_member_count | 0x2 | 1 | MENU_GRID_COLUMNS | 0002e879-0002e887, 0002e89b | ↓ 要下一列仍有格子；src/ 寫成 data_fd2_shared_menu_party_member_count - MENU_GRID_COLUMNS（人數與游標是 int32，0x2E887 的 JLE 是有號比較，不必轉型） |
| ret:fd2_dialog_yes_no_prompt_loop | 0xffffffff | 1 | DIALOG_PROMPT_CANCELLED | 0002fdf7-0002fe06, 00019dc1 | 出發提示框的取消結果，沿用 rest_dialog_dialog 的 enum dialog_prompt_result |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002e533:1 | SHOP_OPTION_EQUIP | 商店畫面的選項 2，呼叫 fd2_run_equip_member_menu（0x2E533-0x2E53C） |
| I:0002fda0:1 | TAVERN_OPTION_LOAD | 酒店畫面的選項 2，呼叫 fd2_load_state_from_selected_slot（0x2FDA0-0x2FDA9） |
| I:000308b4:1 | CHURCH_OPTION_REVIVE | 教會畫面的選項 2，呼叫 fd2_run_revive_menu_main（0x308B4-0x308BD） |
| I:0002fd77:1 | TAVERN_OPTION_STATUS | 酒店畫面的選項 0，呼叫 fd2_run_status_screen_member_menu（0x2FD77-0x2FD80） |
| I:00030895:1 | CHURCH_OPTION_STATUS | 教會畫面的選項 0，呼叫 fd2_run_status_screen_member_menu（0x30895-0x3089E） |
| I:000308c4:1 | CHURCH_OPTION_PROMOTE | 教會畫面的選項 3，呼叫 fd2_run_class_promotion_menu_main（0x308C4-0x308CD） |
| I:0002e612:1 | SCREEN_HEIGHT / 2 | 不在候選中（plain_value），因 src/ 改寫而認領：姿勢 y 的基準是畫面中心列，同 0x2FF10；src/ 寫成 (int)(SCREEN_HEIGHT / 2) |
| I:0002e781:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 不在候選中（plain_value），因 src/ 改寫而認領：滑入面板每格移動 13 列，同 0x2D339 |
| I:0002e9a8:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 不在候選中（plain_value），因 src/ 改寫而認領：滑入面板每格移動 13 列，同 0x2D339 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002d7d4:1 | SCANCODE_LEFT | ← 掃描碼 |
| I:0002d7fa:1 | FACILITY_OPTION_COUNT - 1 | 四個角落選項的最後一項，左右繞回；0x2D823 的有號比較同樣寫 FACILITY_OPTION_COUNT - 1（全域是 int32，不必轉型）。教會的選項 3 另列個別決定 |
| I:0002d806:1 | SCANCODE_RIGHT | → 掃描碼 |
| I:0002d823:1 | FACILITY_OPTION_COUNT - 1 | 四個角落選項的最後一項，左右繞回；0x2D823 的有號比較同樣寫 FACILITY_OPTION_COUNT - 1（全域是 int32，不必轉型）。教會的選項 3 另列個別決定 |
| I:0002d838:1 | SCANCODE_ENTER | Enter 掃描碼（callee 已把 0xE0、Insert 併入） |
| I:0002d83d:1 | SCANCODE_SPACE | 空白鍵掃描碼 |
| I:0002d842:1 | MENU_SELECT_CONFIRMED | 確認鍵的結果 |
| I:0002d849:1 | SCANCODE_ESC | Esc 掃描碼（callee 已把 Delete 併入） |
| I:0002d84e:1 | MENU_SELECT_CANCELLED | 取消鍵的結果 |
| I:0002e4d1:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:0002e504:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:0002e50d:1 | SHOP_OPTION_BUY | 商店畫面的選項 0（買）；酒店與教會的選項 0 另列個別決定 |
| I:0002e533:1 | SHOP_OPTION_EQUIP | 商店畫面的選項 2，呼叫 fd2_run_equip_member_menu（0x2E533-0x2E53C） |
| I:0002e5a7:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:0002e5f2:1 | SCALED_BLIT_FP_PIXEL | fd2_blit_scaled_chapter_pose 的 1:1 定點步長（一個來源像素） |
| I:0002e612:1 | SCREEN_HEIGHT / 2 | 不在候選中（plain_value），因 src/ 改寫而認領：姿勢 y 的基準是畫面中心列，同 0x2FF10；src/ 寫成 (int)(SCREEN_HEIGHT / 2) |
| I:0002e622:1 | (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL | 畫面中心列（100）的定點座標，i = 0 時的來源中心 y |
| I:0002e642:1 | (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL | 畫面中心欄（160）的定點座標，i = 0 時的來源中心 x |
| I:0002e781:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 不在候選中（plain_value），因 src/ 改寫而認領：滑入面板每格移動 13 列，同 0x2D339 |
| I:0002e784:1 | DIALOG_FRAME_BOTTOM_ROW | 滑入面板最後停留的頂列，下方對話框列帶的第 0x70 列 |
| I:0002e79f:1 | SCANCODE_RIGHT | → 掃描碼 |
| I:0002e7d9:1 | MENU_GRID_VISIBLE_CELLS | 一頁 6 格，游標離捲動位移達 6 就捲一列；src/ 寫成 > MENU_GRID_VISIBLE_CELLS - 1（游標與捲動位移是 int32，0x2E7DC 的 JL 是有號比較，不必轉型） |
| I:0002e802:1 | SCANCODE_LEFT | ← 掃描碼 |
| I:0002e847:1 | SCANCODE_UP | ↑ 掃描碼 |
| I:0002e84c:1 | MENU_GRID_COLUMNS | 名單格子每列格數；0x2E84C 寫成 > MENU_GRID_COLUMNS - 1（游標是 int32，0x2E853 的 JL 是有號比較，不必轉型）。三個設施選單的選項 2 另列個別決定 |
| I:0002e86b:1 | MENU_GRID_COLUMNS | 名單格子每列格數；0x2E84C 寫成 > MENU_GRID_COLUMNS - 1（游標是 int32，0x2E853 的 JL 是有號比較，不必轉型）。三個設施選單的選項 2 另列個別決定 |
| I:0002e874:1 | SCANCODE_DOWN | ↓ 掃描碼 |
| I:0002e87e:1 | MENU_GRID_COLUMNS | ↓ 要下一列仍有格子；src/ 寫成 data_fd2_shared_menu_party_member_count - MENU_GRID_COLUMNS（人數與游標是 int32，0x2E887 的 JLE 是有號比較，不必轉型） |
| I:0002e89b:1 | MENU_GRID_COLUMNS | 名單格子每列格數；0x2E84C 寫成 > MENU_GRID_COLUMNS - 1（游標是 int32，0x2E853 的 JL 是有號比較，不必轉型）。三個設施選單的選項 2 另列個別決定 |
| I:0002e8a7:1 | SCANCODE_ENTER | Enter 掃描碼（callee 已把 0xE0、Insert 併入） |
| I:0002e8ac:1 | SCANCODE_SPACE | 空白鍵掃描碼 |
| I:0002e8b1:1 | MENU_SELECT_CONFIRMED | 確認鍵的結果 |
| I:0002e8b8:1 | SCANCODE_ESC | Esc 掃描碼（callee 已把 Delete 併入） |
| I:0002e8bd:1 | MENU_SELECT_CANCELLED | 取消鍵的結果 |
| I:0002e9a8:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 不在候選中（plain_value），因 src/ 改寫而認領：滑入面板每格移動 13 列，同 0x2D339 |
| I:0002e9ab:1 | DIALOG_FRAME_BOTTOM_ROW | 滑入面板最後停留的頂列，下方對話框列帶的第 0x70 列 |
| I:0002e9c6:1 | SCANCODE_DOWN | ↓ 掃描碼 |
| I:0002e9fd:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 一頁 3 列，游標離捲動位移達 3 就捲一列；src/ 寫成 >= MENU_PORTRAIT_ROW_VISIBLE_CELLS（0x2E9FD CMP EAX,0x3／JL） |
| I:0002ea28:1 | SCANCODE_UP | ↑ 掃描碼 |
| I:0002ea68:1 | SCANCODE_ENTER | Enter 掃描碼（callee 已把 0xE0、Insert 併入） |
| I:0002ea6d:1 | SCANCODE_SPACE | 空白鍵掃描碼 |
| I:0002ea72:1 | MENU_SELECT_CONFIRMED | 確認鍵的結果 |
| I:0002ea79:1 | SCANCODE_ESC | Esc 掃描碼（callee 已把 Delete 併入） |
| I:0002ea7e:1 | MENU_SELECT_CANCELLED | 取消鍵的結果 |
| I:0002fd4f:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:0002fd6e:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:0002fd77:1 | TAVERN_OPTION_STATUS | 酒店畫面的選項 0，呼叫 fd2_run_status_screen_member_menu（0x2FD77-0x2FD80） |
| I:0002fda0:1 | TAVERN_OPTION_LOAD | 酒店畫面的選項 2，呼叫 fd2_load_state_from_selected_slot（0x2FDA0-0x2FDA9） |
| I:0002fe03:1 | DIALOG_PROMPT_CANCELLED | 出發提示框的取消結果，沿用 rest_dialog_dialog 的 enum dialog_prompt_result |
| I:0002fea5:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:0002fef0:1 | SCALED_BLIT_FP_PIXEL | fd2_blit_scaled_chapter_pose 的 1:1 定點步長（一個來源像素） |
| I:0002ff10:1 | SCREEN_HEIGHT / 2 | 姿勢 y 的基準：畫面中心列；src/ 寫成 (int)(SCREEN_HEIGHT / 2) 保持有號相減 |
| I:0002ff20:1 | (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL | 畫面中心列（100）的定點座標，i = 0 時的來源中心 y |
| I:0002ff2d:1 | 0x96 | 姿勢 x 的基準 150（畫面中心欄減 10），那 10 像素的意義 asm 沒有證據，保留字面，同 rest_field_chtrans |
| I:0002ff40:1 | (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL | 畫面中心欄（160）的定點座標，i = 0 時的來源中心 x |
| I:0003086d:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:0003088c:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:00030895:1 | CHURCH_OPTION_STATUS | 教會畫面的選項 0，呼叫 fd2_run_status_screen_member_menu（0x30895-0x3089E） |
| I:000308b4:1 | CHURCH_OPTION_REVIVE | 教會畫面的選項 2，呼叫 fd2_run_revive_menu_main（0x308B4-0x308BD） |
| I:000308c4:1 | CHURCH_OPTION_PROMOTE | 教會畫面的選項 3，呼叫 fd2_run_class_promotion_menu_main（0x308C4-0x308CD） |
| I:0003091b:1 | MENU_SELECT_CONFIRMED | 選取迴圈的確認結果 |
| I:00030966:1 | SCALED_BLIT_FP_PIXEL | fd2_blit_scaled_chapter_pose 的 1:1 定點步長（一個來源像素） |
| I:00030986:1 | SCREEN_HEIGHT / 2 | 姿勢 y 的基準：畫面中心列；src/ 寫成 (int)(SCREEN_HEIGHT / 2) 保持有號相減 |
| I:00030996:1 | (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL | 畫面中心列（100）的定點座標，i = 0 時的來源中心 y |
| I:000309a3:1 | 0x96 | 姿勢 x 的基準 150（畫面中心欄減 10），那 10 像素的意義 asm 沒有證據，保留字面，同 rest_field_chtrans |
| I:000309b6:1 | (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL | 畫面中心欄（160）的定點座標，i = 0 時的來源中心 x |
