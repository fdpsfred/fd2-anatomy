# rest_spell_spellsel
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/spell/spellsel.c 中其他單位沒有列為候選的必要紀錄，共 21 筆（含 rest_ui_menu_menu 退回的 I:0001901b:1）。逐一讀過的函式：`fd2_build_usable_spell_list`（0x1C269）、`fd2_draw_spell_selection_list`（0x1CEED）、`fd2_spell_selection_menu_main`（0x1CFF0）、`fd2_spell_select_input_loop`（0x1D51D）、`fd2_play_spell_palette_flash_with_sfx`（0x1D6C8），以及 `fd2_spell_selection_menu_main` 唯一的呼叫者 `fd2_player_inline_action_menu_dispatch` 在 0x1900F 之後的回傳值比較。分成八類：

1. **INT 16h 掃描碼：沿用 rest_input_input 在 input.h 定義的 `enum bios_scancode`（編排者定案）。** `fd2_spell_select_input_loop` 在 0x1D569 `CALL 0x16c57`（fd2_wait_for_input_dialog_with_blink）後直接以 EAX 比較：0x1D574 `CMP EAX,0x48`（↑，游標減 1，在 0 時 0x1D594 繞到 EDI = 法術數 − 1）、0x1D5BE `CMP EAX,0x50`（↓）、0x1D60B `CMP EAX,0x4b`（←，0x1D631 減 4）、0x1D63D `CMP EAX,0x4d`（→，0x1D665 加 4）、0x1D671 `CMP EAX,0x1c`／0x1D676 `CMP EAX,0x39`（Enter／空白鍵，進 0x1D67B 的 MP 檢查）、0x1D6B2 `CMP EAX,0x1`（Esc）。分別寫 `SCANCODE_UP`、`SCANCODE_DOWN`、`SCANCODE_LEFT`、`SCANCODE_RIGHT`、`SCANCODE_ENTER`、`SCANCODE_SPACE`、`SCANCODE_ESC`。全部是等值比較（`JNZ`／`JZ`），enum 常數不必轉型。
2. **法術選單一次輸入的結果：spell.h 新增 `enum spell_select_result`。** `fd2_spell_select_input_loop` 只有三種回傳：0x1D6A8 `MOV EAX,0x1`（MP 足夠，確認目前游標的法術；0x1D6A4 `CMP ESI,EAX`／0x1D6A6 `JL` 不夠時落到 0）、0x1D6B7 `MOV EAX,0xffffffff`（Esc）、其餘路徑都是 `XOR EAX,EAX`（0x1D5B1、0x1D5FE、0x1D62F、0x1D663、0x1D6C1，留在選單）。呼叫者 `fd2_spell_selection_menu_main` 在 0x1D0D9 `TEST EAX,EAX`／0x1D0DB `JZ 0x1d0c8` 為 0 時再呼叫一次，0x1D144 `CMP EDI,-0x1`／0x1D147 `JNZ` 判斷取消。成員 `SPELL_SELECT_CANCELLED = -1`、`SPELL_SELECT_PENDING = 0`、`SPELL_SELECT_CONFIRMED = 1`。0 沒有立即數（`XOR`），不是候選紀錄，但它是同一組三值結果的一員，src/ 的 `return 0;` 與 `while (loop_result == 0)` 一併改寫成 `SPELL_SELECT_PENDING`。
3. **法術選單整體的結果：spell.h 新增 `enum spell_menu_result`。** `fd2_spell_selection_menu_main` 的回傳：0x1D149 `MOV EAX,EDI`（EDI 已確認是 −1，法術清單按 Esc）、0x1D3EC `XOR EAX,EAX`（0x1D3C4 選目標時取消）、0x1D4BB `MOV EAX,0x1`（已施法）。唯一呼叫者 0x1900F 之後 0x19017 `TEST EAX,EAX`／0x19019 `JZ 0x1900e` 為 0 時回到 0x1900E 再開一次法術選單、0x1901B `CMP EAX,-0x1`／0x1901E `JZ 0x18fac` 為 −1 時回到行動選單，其餘才繼續施法後的收尾。−1 與 0 的意義不同於 `spell_select_result`（0 在這裡是「重開法術選單」而不是「同一輪繼續等輸入」），所以另立 enum：`SPELL_MENU_CANCELLED = -1`、`SPELL_MENU_RETRY = 0`、`SPELL_MENU_CAST = 1`。src/ 第 392 行的 `return -1;` 對應 0x1D149 的 `MOV EAX,EDI`（傳回的是值 −1 的 EDI，沒有立即數），寫 `SPELL_MENU_CANCELLED`；第 473 行 `return 0;` 對應 0x1D3EC，寫 `SPELL_MENU_RETRY`。呼叫端 src/ui_menu/menu.c 的兩個比較也屬於本 enum（本單位認領 I:0001901b:1）：0x1900F `CALL 0x1cff0` 後 0x19017 `TEST EAX,EAX`／0x19019 `JZ 0x1900e`（回到 0x1900E `PUSH EBP` 重開法術選單）寫 `SPELL_MENU_RETRY`，0x1901B `CMP EAX,-0x1`／0x1901E `JZ 0x18fac` 寫 `SPELL_MENU_CANCELLED`；跳到的 0x18FAC `XOR EAX,EAX` 是 fd2_player_inline_action_menu_dispatch 自己的回傳值，屬於 rest_ui_menu_menu 的 `INLINE_ACTION_REOPEN`，不是本 enum。
4. **目標選取的取消：沿用 rest_input_input 的 `TARGET_RESULT_CANCELLED`（input.h `enum target_select_result`）。** 0x1D1DA `CALL 0x115b6`（fd2_wait_for_action_target_input）後 0x1D1DF `MOV EBP,EAX`，0x1D229 `CMP EBP,-0x1`／0x1D22C `JZ` 跳過第二段；0x1D242 `CMP EDI,-0x1`／0x1D245 `JZ 0x1d3b6`；三個分支在 0x1D3B6 匯合後 0x1D3C4 `CMP EDI,-0x1`／0x1D3C7 `JNZ` 走取消路徑。依 rest_input_input 的定義（0x117B9）−1 是 Esc 取消。
5. **狀態畫面滑動的畫格數：anim.h 新增 `enum status_slide_frame` 的 `STATUS_SLIDE_FRAME_COUNT = 0xC`。** 0x1D097 `MOV EBX,0xb` 起 0x1D0B1 `CALL 0x18409`（fd2_render_status_screen_slide_frame），0x1D0B9 `DEC EBX`／0x1D0BC `JGE`：畫格 0xB 倒數到 0；0x1D0DD `XOR EBX,EBX` 起 0x1D0FC `INC EBX`、0x1D0FD `CMP EBX,0xb`／0x1D100 `JLE`：畫格 0 到 0xB。fd2_render_status_screen_slide_frame 的畫格索引範圍是 0～0xB（src/anim/aniwalk.c 標頭）。常數取「畫格數 12」而不是「最後畫格 0xB」，這樣滑入的初值寫 `STATUS_SLIDE_FRAME_COUNT - 1`、滑出的條件寫 `< STATUS_SLIDE_FRAME_COUNT`，兩處都保持 HEAD 的運算式形式（`0xb`、`< 0xc`）與常數值，重建版的程式碼不變；status.c、promote.c 的同類迴圈都寫成 `< 0xc`，一樣可以沿用。放在 anim.h：`fd2_render_status_screen_slide_frame` 的原型在 anim.h。
6. **既有常數的沿用。**
   - 0x1CF39 `MOVZX EAX,byte ptr [ESP+ESI+0x1c]`（法術 ID）、0x1CF3E `ADD EAX,0x1b9`、0x1CF43 `PUSH EAX` 作 0x1CF4A `CALL 0x15f84`（fd2_display_dialog_scene）的頁編號，文字基底是 0x1CF44 推入的 [0x53A7D]（`data_fd2_all_game_text_ptr`）：沿用 dialog.h `enum game_text_page` 的 `GAME_TEXT_SPELL_NAME_BASE`（rest_battle_btl_turn 交給本單位）。
   - 0x1D33B `MOVZX EAX,byte ptr [EBP+0x3]`（`spell_effect.cast_range`）、0x1D33F `SUB EAX,0x10`，結果是 0x1D35C `CALL 0x149f8`（fd2_scan_chars_along_line_with_team_filter）的直線長度：沿用 common.h `enum range_code` 的 `RANGE_CODE_STRAIGHT_BASE`（params_battle_btl_aitg 與 spell_effect 交給本單位）。
7. **閃光次數：spell.h 新增 `enum spell_palette_flash` 的 `SPELL_PALETTE_FLASH_COUNT = 4`。** `fd2_play_spell_palette_flash_with_sfx` 的 ESI 從 0 起（0x1D6EA），每輪把 DAC 色盤 0 設成法術的閃光色、等一個 tick、改回黑色、再等一個 tick，0x1D78F `INC ESI`、0x1D790 `CMP ESI,0x4`／0x1D793 `JL 0x1d6f1`。這是狀態類法術施放效果的閃光次數，具名讓意義清楚。有號比較，寫 `(int)SPELL_PALETTE_FLASH_COUNT`。
8. **保留字面：位元圖測試的遮罩 1。** 0x1C2B6 `MOV CL,AL`、0x1C2B8 `MOV EDX,EDI`、0x1C2BA `SAR EDX,CL`、0x1C2BC `TEST DL,0x1`／0x1C2BF `JZ`：把位元圖 byte 右移位元索引後測第 0 位，是一般的位元運算，`& 1` 保留字面。

不屬於本單位：法術編號 0x17 傳送術（0x1D1A7、0x1D29D）與 0x1E 音速刃（0x1D308）由 `consts_spell_id` 認領（`SPELL_TELEPORT`、`SPELL_SONIC_BLADE`），已不在本單位的候選中。

## 型別、長度、邊界與依據

- 本單位的 ghidra.tsv 沒有項目，「## Ghidra 標籤」表沒有列；followups.tsv 沒有線索。
- 不新增 struct、陣列或全域；本單位沒有自己的全域（`data_fd2_ui_menu_cursor_idx`、`data_fd2_battle_cursor_overlay_mode` 等屬於其他已 commit 的單位，本單位不改它們的型別），「## 全域型別」一節省略。
- `enum spell_select_result`：新 enum，有負值成員。`fd2_spell_select_input_loop` 的回傳註明 `int /* enum spell_select_result */`；Ghidra 中還沒有這個 enum，腳本依註明的 4 byte 新建，回傳仍在 EAX（4 byte），storage 不變。src/ 的區域變數 `loop_result` 是 `int`，`== SPELL_SELECT_PENDING`、`== SPELL_SELECT_CANCELLED` 是等值比較，值是 `0`、`-1`。
- `enum spell_menu_result`：同上，`fd2_spell_selection_menu_main` 的回傳註明 `int /* enum spell_menu_result */`，Ghidra 新建 4 byte。
- `enum spell_palette_flash`：新 enum，值 4，沒有註明處，Ghidra 新建 1 byte。0x1D793 `JL` 有號：迴圈變數 `flash_iter` 是 `int`，src/ 寫 `flash_iter < (int)SPELL_PALETTE_FLASH_COUNT`，比較本來就是有號的，這個 `(int)` 不影響指令（src_conventions.md「enum 常數在三種用法要寫成 `(int)常數`」）。
- `enum status_slide_frame`：新 enum，值 0xC，沒有註明處，Ghidra 新建 1 byte。`frame` 是 `uint32`：`frame = STATUS_SLIDE_FRAME_COUNT - 1` 的值 11 與 HEAD 的 `0xb` 相同；`(int)frame < (int)STATUS_SLIDE_FRAME_COUNT` 與 HEAD 的 `(int)frame < 0xc` 同為有號比較、常數值相同（0x1D100 `JLE` 有號）。
- `GAME_TEXT_SPELL_NAME_BASE`（0x1B9）：`uint8` 法術 ID 提升成 int 後相加，與 HEAD 的 `+ 0x1b9` 相同。
- `RANGE_CODE_STRAIGHT_BASE`（0x10）：`uint8 cast_range` 提升成 int 後相減，再轉 `uint32`，與 HEAD 的 `- 0x10` 相同。
- `TARGET_RESULT_CANCELLED`（−1，有號 int）：`result_or_aoe` 是 `int`，與 HEAD 的 `-1` 相同。
- `SCANCODE_*`：`scancode` 是 `uint32`，等值比較；常數值與 HEAD 的字面值相同。
- 預期 FD2.EXE 逐 byte 不變：所有替換都是值相同的常數，迴圈運算式的形式不變。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。已 commit 的紀錄交給本單位的事項：

1. rest_input_input.md「## 交出的事項」第 1 項（掃描碼沿用 `enum bios_scancode`，編排者定案）：成立。0x1D574、0x1D5BE、0x1D60B、0x1D63D、0x1D671、0x1D676、0x1D6B2 都是 fd2_wait_for_input_dialog_with_blink 回傳值的等值比較，值依序是 ↑、↓、←、→、Enter、空白鍵、Esc，寫成對應的 `SCANCODE_*`（設計第 1 類），只換本單位候選中的字面值。依據：0001d569, 0001d574, 0001d5be, 0001d60b, 0001d63d, 0001d671, 0001d676, 0001d6b2。
2. rest_input_input.md「## 交出的事項」第 2 項（`fd2_wait_for_action_target_input` 回傳的 −1 用 `TARGET_RESULT_CANCELLED`）：成立。0x1D229、0x1D242、0x1D3C4 的 −1 都是該函式回傳值（0x1D1DF、0x1D240、0x1D3B4 存入）的比較，寫 `TARGET_RESULT_CANCELLED`（設計第 4 類）。依據：0001d1df, 0001d229, 0001d240, 0001d242, 0001d3b4, 0001d3c4。
3. params_battle_btl_aitg.md「## 交出的事項」（範圍代碼的直線基底 0x10，I:0001d33f:1）：成立。0x1D33B 讀 `cast_range`、0x1D33F `SUB EAX,0x10` 得直線長度傳給 fd2_scan_chars_along_line_with_team_filter，寫 `RANGE_CODE_STRAIGHT_BASE`（common.h 已有，該單位已 commit，不是前置條件）。依據：0001d33b, 0001d33f, 0001d35c。
4. spell_effect.md「## 交出的事項」給本單位的一項：（1）0x1D33F 的 0x10 同第 3 則，成立。（2）區域變數 `aoe_kind` 存的是 `spell_effect.cast_range`（0x1D18D `MOVZX EAX,byte ptr [ESI+0x3]`），函式標頭「0 = single, !=0 = AoE」與分支註解不符：核對成立（0x1D193 `JZ 0x1d287`→0x1D289 `JZ 0x1d366` 為 0 時以施法者所在格選目標，非 0 時 0x1D1B7／0x1D2AD 以它為距離列出可選目標）。該項說明「改寫該函式時一併改」，區域變數改名與函式標頭的改寫屬逐函式改寫，交給第 36 張（「## 交出的事項」）。（3）三個函式標頭以 `pSpell[n]`、`*(byte*)(pSpell + 5)` 描述欄位：同樣交給第 36 張。依據：0001d18d, 0001d193, 0001d1b7, 0001d287, 0001d289, 0001d2ad。
5. rest_battle_btl_turn.md「## 交出的事項」（法術 ID + 0x1B9 寫 `GAME_TEXT_SPELL_NAME_BASE`）：成立。0x1CF39-0x1CF43 是法術 ID 加 0x1B9 作 fd2_display_dialog_scene 的頁編號，文字基底是 `data_fd2_all_game_text_ptr`（0x1CF44 推入 [0x53A7D]）；該成員已在 HEAD 的 dialog.h，直接沿用（設計第 6 類）。依據：0001cf39, 0001cf3e, 0001cf43, 0001cf44, 0001cf4a。
6. params_spell_spellsel.md「## 交出的事項」（spell.h 原型 `fd2_draw_spell_selection_list` 的參數名與定義不一致）：成立。第 2 個參數在 0x1CFDC 與格索引比較，是選取格索引；原型參數名改成與定義相同的 `caster_idx`、`highlighted_idx`、`render_buf`（「## 套用」第 2 項），Ghidra 的 `param_1`～`param_3` 一併改名（「### 手動」）。依據：0001cfdc, 0001cfe0。
7. consts_target_candidate_buffer.md「## 交出的事項」（`target_buf[100]` 可寫成 `TARGET_CANDIDATE_BUFFER_SIZE`）：該項指名給逐函式改寫，陣列大小只能從框架版面看出、沒有立即數紀錄，不屬於本單位的候選；本單位不改，留給第 36 張（該紀錄已指名）。依據：0001d1b8, 0001d1d1, 0001d200。
8. object2_00053a81.md「## 交出的事項」（掃描碼的共用定義）：已由 rest_input_input 定義，處理見第 1 則。

9. rest_ui_menu_menu.md（已 commit，8ffff369）「## 決定」把 I:0001901b:1 退回本單位，「## 交出的事項」第 1 則依第九批編排者的定案分工：本單位認領 I:0001901b:1 並改 src/ui_menu/menu.c 的 `} while (input_result == 0);` 與 `if (input_result == -1) {` 兩行，同一個 `if` 內的 `return INLINE_ACTION_REOPEN;` 已由該單位換好。成立，照做。asm 核對（read_memory 0x1900E 起的 byte `55 e8 dc 3f 00 00 83 c4 04 85 c0 74 f3 83 f8 ff 74 8c`）：0x1900E `PUSH EBP`、0x1900F `CALL 0x1cff0`（fd2_spell_selection_menu_main）、0x19014 `ADD ESP,4`、0x19017 `TEST EAX,EAX`／0x19019 `JZ 0x1900e`（回傳 0 重開法術選單，寫 `SPELL_MENU_RETRY`）、0x1901B `CMP EAX,-0x1`／0x1901E `JZ 0x18fac`（回傳 −1 回到行動選單，寫 `SPELL_MENU_CANCELLED`，值出自 callee 0x1D149）。menu.c 的 `input_result` 是 `int`，與 int 常數等值比較，值與 HEAD 的 `0`、`-1` 相同。「## 決定」加 `ret:fd2_spell_selection_menu_main` 0xffffffff 一組（I:0001901b:1），「## 套用」改 menu.c 兩行。依據：0001900e, 0001900f, 00019017, 00019019, 0001901b, 0001901e, 0001d149, 0001d3ec。

## 重大翻案

無。

## 交出的事項

- 給 rest_ui_menu_status、rest_ui_menu_promote：fd2_render_status_screen_slide_frame 的滑入／滑出迴圈用本單位新增的 anim.h `STATUS_SLIDE_FRAME_COUNT`（12 格，索引 0～0xB；滑入初值寫 `STATUS_SLIDE_FRAME_COUNT - 1`、滑出條件寫 `< STATUS_SLIDE_FRAME_COUNT`）。rest_ui_menu_status 的候選 I:00017d0e:1（fd2_open_char_status_screen 的滑出最後畫格）、I:00017ea3:1（fd2_open_status_screen_with_slide_in 的滑入初值）是同一個值；src/ui_menu/status.c 第 224、334、465、581、1007 行附近與 src/ui_menu/promote.c 第 794、853 行附近的迴圈也是。依據（本單位）：0001d097, 0001d0bc, 0001d0fd, 0001d100。
- 給第 36 張（逐函式改寫）：`fd2_spell_selection_menu_main` 的區域變數 `aoe_kind` 存的是 `spell_effect.cast_range`（0x1D18D），函式標頭第 302 行「aoe_kind = pSpell[3] (0 = single, !=0 = AoE)」與第 306-314 行、第 431、444 行的分支註解應依 spell_effect.md「## 交出的事項」改寫（距離為 0 時以施法者所在格為目標，0x1D366-0x1D3AC）；三個函式標頭的 `pSpell[n]`、`*(byte*)(pSpell + 5)` 改寫成欄位名；`target_buf[100]` 依 consts_target_candidate_buffer.md 改寫成 `TARGET_CANDIDATE_BUFFER_SIZE`。依據：0001d18d, 0001d193, 0001d289, 0001d366, 0001d3ac。

## 套用

本次只寫相對於已套用狀態要改的部分。src/ 修改只是把呼叫端的兩個字面值換成本單位已在 HEAD 的 spell.h 定義的 `enum spell_menu_result` 常數（值相同），FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；使 FD2.EXE 改變時還原並回報 blocked。沒有前置單位：`SPELL_MENU_RETRY`、`SPELL_MENU_CANCELLED` 已在 HEAD 的 src/include/spell.h，menu.c 經 `fd2.h` 取得；同一段的 `return INLINE_ACTION_REOPEN;` 已由 rest_ui_menu_menu 換好，不要動。行號已位移，以原文定位。

1. `src/ui_menu/menu.c`，fd2_player_inline_action_menu_dispatch 中緊接在 `            input_result = fd2_spell_selection_menu_main(char_idx);` 之後的兩行：
   - `        } while (input_result == 0);` → `        } while (input_result == SPELL_MENU_RETRY);`（8 格縮排；本檔其他 `do` 迴圈的結尾比較的是別的常數，以前一行的 fd2_spell_selection_menu_main 呼叫定位）。
   - `        if (input_result == -1) {` → `        if (input_result == SPELL_MENU_CANCELLED) {`（8 格縮排，就是上一行之後的下一行）。
2. tests/：沒有識別字改名，不需修改。

### 手動

無。本次只換呼叫端比較的字面值，沒有型別、名稱或註解要在 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_wait_for_action_target_input | 0xffffffff | 3 | TARGET_RESULT_CANCELLED | 0001d1df, 0001d229, 0001d240, 0001d242, 0001d3b4, 0001d3c4 | 目標選取按 Esc 取消（rest_input_input 的名稱） |
| ret:fd2_spell_select_input_loop | 0xffffffff | 2 | SPELL_SELECT_CANCELLED | 0001d6b7, 0001d0d7, 0001d144, 0001d147 | 法術清單按 Esc 的結果 |
| expr:INT_SRIGHT | 0x1 | 1 | 1 | 0001c2ba, 0001c2bc, 0001c2bf | 右移後測第 0 位的一般位元遮罩，保留字面 |
| local:fd2_play_spell_palette_flash_with_sfx:beep_iter | 0x4 | 1 | (int)SPELL_PALETTE_FLASH_COUNT | 0001d78f, 0001d790, 0001d793 | 色盤閃光次數，有號比較 |
| local:fd2_spell_selection_menu_main:input_result | 0xb | 1 | (int)STATUS_SLIDE_FRAME_COUNT | 0001d0dd, 0001d0fc, 0001d0fd, 0001d100 | 滑出迴圈 0～0xB：原版 CMP 0xB／JLE 即小於畫格數 0xC，src/ 保持 HEAD 的 `<` 形式 |
| local:fd2_spell_selection_menu_main:n_targets_or_x | 0xb | 1 | STATUS_SLIDE_FRAME_COUNT - 1 | 0001d097, 0001d0b1, 0001d0b9, 0001d0bc | 滑入迴圈的初值（最後畫格） |
| m:b:ret:fd2_get_spell_effect_entry+0x3 | 0x10 | 1 | RANGE_CODE_STRAIGHT_BASE | 0001d33b, 0001d33f, 0001d35c | 施法距離代碼的直線基底（params_battle_btl_aitg 的名稱） |
| m:stack[] | 0x1b9 | 1 | GAME_TEXT_SPELL_NAME_BASE | 0001cf39, 0001cf3e, 0001cf43, 0001cf4a | 法術名稱文字頁的基底（rest_battle_btl_turn 的名稱） |
| ret:fd2_spell_select_input_loop | 0x1 | 1 | SPELL_SELECT_CONFIRMED | 0001d6a4, 0001d6a6, 0001d6a8 | MP 足夠時確認選取 |
| ret:fd2_spell_selection_menu_main | 0x1 | 1 | SPELL_MENU_CAST | 0001d4bb, 00019017, 0001901b | 已施法 |
| ret:fd2_spell_selection_menu_main | 0xffffffff | 1 | SPELL_MENU_CANCELLED | 0001900f, 00019017, 0001901b, 0001901e, 0001d149 | 呼叫端比較法術清單按 Esc 的結果（callee 0x1D149 回傳 −1）；rest_ui_menu_menu 退回 |
| ret:fd2_wait_for_input_dialog_with_blink | 0x1 | 1 | SCANCODE_ESC | 0001d6b2, 0001d6b5 | Esc |
| ret:fd2_wait_for_input_dialog_with_blink | 0x1c | 1 | SCANCODE_ENTER | 0001d671, 0001d674 | Enter |
| ret:fd2_wait_for_input_dialog_with_blink | 0x39 | 1 | SCANCODE_SPACE | 0001d676, 0001d679 | 空白鍵 |
| ret:fd2_wait_for_input_dialog_with_blink | 0x48 | 1 | SCANCODE_UP | 0001d574, 0001d577 | ↑ |
| ret:fd2_wait_for_input_dialog_with_blink | 0x4b | 1 | SCANCODE_LEFT | 0001d60b, 0001d60e | ← |
| ret:fd2_wait_for_input_dialog_with_blink | 0x4d | 1 | SCANCODE_RIGHT | 0001d63d, 0001d640 | → |
| ret:fd2_wait_for_input_dialog_with_blink | 0x50 | 1 | SCANCODE_DOWN | 0001d5be, 0001d5c1 | ↓ |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001901b:1 | SPELL_MENU_CANCELLED | 呼叫端比較法術清單按 Esc 的結果（callee 0x1D149 回傳 −1）；rest_ui_menu_menu 退回 |
| I:0001c2bc:1 | 1 | 右移後測第 0 位的一般位元遮罩，保留字面 |
| I:0001cf3e:1 | GAME_TEXT_SPELL_NAME_BASE | 法術名稱文字頁的基底（rest_battle_btl_turn 的名稱） |
| I:0001d097:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 滑入迴圈的初值（最後畫格） |
| I:0001d0fd:1 | (int)STATUS_SLIDE_FRAME_COUNT | 滑出迴圈 0～0xB：原版 CMP 0xB／JLE 即小於畫格數 0xC，src/ 保持 HEAD 的 `<` 形式 |
| I:0001d144:1 | SPELL_SELECT_CANCELLED | 法術清單按 Esc 的結果 |
| I:0001d229:1 | TARGET_RESULT_CANCELLED | 目標選取按 Esc 取消（rest_input_input 的名稱） |
| I:0001d242:1 | TARGET_RESULT_CANCELLED | 目標選取按 Esc 取消（rest_input_input 的名稱） |
| I:0001d33f:1 | RANGE_CODE_STRAIGHT_BASE | 施法距離代碼的直線基底（params_battle_btl_aitg 的名稱） |
| I:0001d3c4:1 | TARGET_RESULT_CANCELLED | 目標選取按 Esc 取消（rest_input_input 的名稱） |
| I:0001d4bb:1 | SPELL_MENU_CAST | 已施法 |
| I:0001d574:1 | SCANCODE_UP | ↑ |
| I:0001d5be:1 | SCANCODE_DOWN | ↓ |
| I:0001d60b:1 | SCANCODE_LEFT | ← |
| I:0001d63d:1 | SCANCODE_RIGHT | → |
| I:0001d671:1 | SCANCODE_ENTER | Enter |
| I:0001d676:1 | SCANCODE_SPACE | 空白鍵 |
| I:0001d6a8:1 | SPELL_SELECT_CONFIRMED | MP 足夠時確認選取 |
| I:0001d6b2:1 | SCANCODE_ESC | Esc |
| I:0001d6b7:1 | SPELL_SELECT_CANCELLED | 法術清單按 Esc 的結果 |
| I:0001d790:1 | (int)SPELL_PALETTE_FLASH_COUNT | 色盤閃光次數，有號比較 |
