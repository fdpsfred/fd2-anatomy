# rest_ui_menu_menu
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 30 筆必要候選都是 src/ui_menu/menu.c 四個函式（`fd2_game_main_loop`、`fd2_field_command_menu_loop`、`fd2_player_action_menu_loop`、`fd2_player_inline_action_menu_dispatch`）中與 callee 回傳值比較的立即數，或本單位函式自己的回傳值。沒有 struct、陣列或全域要設計。依值的意義分成五類：

1. **本單位新增：`enum field_command_result`（ui_menu.h）。** `fd2_field_command_menu_loop` 的三值結果碼。asm：主選單按 Esc（0x16FD3 `CMP EBX,-0x1` 後落入）、行軍完成（0x1716A `JMP 0x16FD8`）、回答「否」的「那就算了」（0x171AB `JMP 0x16FD8`）都到 0x16FD8 `MOV EAX,0x1`；結束回合完成在 0x1727E `MOV EAX,EBX`（EBX 是確認值 1）；OPTIONS 與游標不在 0～3 時到 0x17285 `XOR EAX,EAX`。SAVE/LOAD 槽 0x16FED `CALL 0x19DF7` 後 `JMP 0x16FDD`，把 `fd2_field_menu_status_save_load_quit_dispatch` 的回傳原樣傳出：它在子選單按 Esc 時 0x19EF3 回 0、存讀檔與回答「否」時跳到 0x16FD8 回 1（0x19F08、0x1A198），確認離開戰場（文字 0x1A0 `GAME_TEXT_LEAVE_BATTLEFIELD_REPLY`）後 0x1A301 `MOV EAX,0xffffffff`。唯一呼叫者 `fd2_game_main_loop` 在 0x118CA 結果為 0 時重呼叫、0x118CE 為 1 時 0x118D3 改成 0、其餘（−1）原樣回傳，在 main 那邊就是 life.h `enum play_loop_result` 的 `PLAY_LOOP_QUIT`（見第 3 類）。成員：`FIELD_COMMAND_LEAVE_BATTLEFIELD = -1`、`FIELD_COMMAND_REOPEN = 0`、`FIELD_COMMAND_CLOSED = 1`。本單位認領 0x16FD8 與 0x118CE 兩筆，src/ 中同義的其他 `return 0`／`return 1` 與 0x118CA 的 `== 0` 一起換。
2. **本單位新增：`enum inline_action_result`（ui_menu.h）。** `fd2_player_inline_action_menu_dispatch` 的三值結果碼。asm：行動選單按 Esc 時 0x18F16 `CMP EBX,-0x1` 後 0x18F1B `MOV EAX,EBX` 回 −1；攻擊選目標取消（0x18F97）、法術清單 −1（0x1901E）、道具選單 −1（0x19065）都到 0x18FAC `XOR EAX,EAX` 回 0；攻擊、法術、道具、待機四條完成路徑（0x19000、0x1904A、0x19075、落入 0x1909C）都到 0x1909C `MOV EAX,0x1`。唯一呼叫者 `fd2_player_action_menu_loop` 在 0x18A8E／0x18B3D 結果為 0 時重開選單，0x18A90／0x18B3F 等於 −1 時 free 後依 `data_fd2_battle_player_action_result_code` 撤回移動或結束行動，其他值（1）在 0x18B01／0x18B5B 檢查格子事件。成員：`INLINE_ACTION_CANCELLED = -1`、`INLINE_ACTION_REOPEN = 0`、`INLINE_ACTION_DONE = 1`。本單位認領 0x1909C、0x18A90、0x18B3F 三筆，src/ 中同義的 `return -1`、三處 `return 0`（攻擊取消 0x18F97、法術清單 −1 0x1901E、道具選單 −1 0x19065，都跳到 0x18FAC）與兩處 `== 0` 一起換；法術與道具兩處 `if` 的比較值屬於 callee 的結果碼，不由本單位換（第 5 類）。
3. **沿用 rest_life_main 的 `enum play_loop_result`（前置單位）。** `fd2_game_main_loop` 的回傳只有兩個值：0x1187F、0x119CD、0x11A1F、0x11A40、0x11A61、0x11A82、0x11AA3 都是 `XOR EAX,EAX`，0x118D5 `MOV EAX,EBX` 傳出的是 0（0x118D3 `XOR EBX,EAX` 把 `FIELD_COMMAND_CLOSED` 變 0）或原樣的 −1。唯一呼叫者 main 在 0x25DD3 `MOV ESI,EAX` 收下，0x25E74 `TEST ESI,ESI`／0x25E76 `JZ 0x25dce` 為 0 時再呼叫、0x25E7C `CMP ESI,-0x1`／0x25E81 `MOV EDI,0x1` 為 −1 時結束程式。這正是 rest_life_main 為 main 的內層迴圈結果設計的 `enum play_loop_result`（`PLAY_LOOP_QUIT = -1`、`PLAY_LOOP_CONTINUE = 0`、`PLAY_LOOP_TO_TITLE = 1`；1 由 main 自己在 0x25DFB 設定，`fd2_game_main_loop` 不會傳出），所以 `fd2_game_main_loop` 的回傳註明 `int /* enum play_loop_result */`，9 個 `return 0` 與第 224 行的 `cmd_result = 0` 寫 `PLAY_LOOP_CONTINUE`。第 226 行 `return cmd_result;` 傳出的 −1 是 `FIELD_COMMAND_LEAVE_BATTLEFIELD`，值與 `PLAY_LOOP_QUIT` 相同；兩個 enum 分屬不同函式的回傳，以註解說明這個對應，不改程式。
4. **沿用已 commit 的定義。**
   - 掃描碼（編排者定案，rest_input_input「## 交出的事項」第 1 則）：`fd2_game_main_loop` 0x117F3 `CALL 0x11AA8`（`fd2_wait_for_input_with_idle`）的回傳在 0x117F8～0x11A87 與 14 個值比較，全部換成 input.h `enum bios_scancode` 的 `SCANCODE_*`。0x119B5 的 0x22 是 G 鍵（rest_input_input 第 1 則：F8 是 0x42），相等時 JZ 0x11AA3 直接回 0。
   - `fd2_dialog_yes_no_prompt_loop`（0x19953）的確認值 1：0x17053、0x1721A `CMP EBX,0x1` → dialog.h `DIALOG_PROMPT_CONFIRMED`。
   - `fd2_find_char_at_cursor_pos`（0x12C0D）的「沒有角色」−1：0x118BC、0x119E3 `CMP EAX,-0x1` → battle.h `CHAR_IDX_NONE`。src/ 的變數 `i` 是 `uint32`，寫成 `(uint32)CHAR_IDX_NONE`（值 0xFFFFFFFF，與現在的字面相同）。
   - `fd2_wait_for_action_target_input`（0x115B6）的取消 −1：0x1899B `CMP dword ptr [ESP+0x10],-0x1`、0x18F97 `CMP EDI,-0x1` → input.h `TARGET_RESULT_CANCELLED`。
   - `fd2_pathfind_to_destination`（0x4E1A6）的「到不了」0xFF：0x18A40 `CMP EDI,0xff` → util.h `PATHFIND_UNREACHABLE`。
5. **退回 callee 的擁有者。** 下列三個 callee 的結果碼由定義該函式的單位設計（它們的候選中有 callee 自己的 `return` 紀錄），本單位的比較跟著退回；同一個 `if` 內本函式自己的回傳值由本單位換，各換各的值、互不重疊：
   - `fd2_settings_menu_input_step`（src/ui_menu/menucfg.c）的 −1：0x16FD3、0x18F16 → rest_ui_menu_menucfg（該單位候選 I:0001781d:1、I:0001782e:1 是 callee 的 −1、1）。
   - `fd2_spell_selection_menu_main`（src/spell/spellsel.c）的 −1：0x1901B → rest_spell_spellsel。該單位已設計 spell.h `enum spell_menu_result`（0x1D149 回 −1 是 `SPELL_MENU_CANCELLED`、0x1D3EC 回 0 是 `SPELL_MENU_RETRY`、0x1D4BB 回 1 是 `SPELL_MENU_CAST`）；0x19017 `TEST EAX,EAX`／0x19019 `JZ 0x1900e` 與 0x1901B `CMP EAX,-0x1`／0x1901E `JZ 0x18fac` 比較的是這個 enum 的值，名稱由該單位定義。誰認領 I:0001901b:1、誰改第 592～593 行，兩份紀錄都未通過審核，交編排者定案（「## 交出的事項」第 1 則）；本單位同意該單位的建議（它認領並換第 592、593 行），本單位只換第 594 行的 `return 0;`。
   - `fd2_item_command_menu_dispatch`（src/ui_menu/status.c）的 −1：0x19062 → rest_ui_menu_status（該單位候選 I:0001bc1e:1、I:0001be56:1 是 callee 的 −1、1）；本單位只換第 609 行的 `return 0;`（0x19065 `JZ 0x18fac`）。

## 型別、長度、邊界與依據

- 本單位的 ghidra.tsv 沒有項目，「## Ghidra 標籤」表沒有列。
- 不新增 struct、陣列或全域；menu.c 檔尾的四個全域（0x51A42、0x51A8F、0x53AE9、0x53C53）已由 object2_000514ca、object2_00053a81 設計，不在本單位候選中，「## 全域型別」一節省略。
- `enum field_command_result`、`enum inline_action_result`：新 enum，都有負值成員。回傳以 `int /* enum ... */` 註明；Ghidra 中兩個 enum 都還不存在（`get_enum_values` 回報 not found），`ghidra_apply.py` 新建時取註明的 4 byte，與現在的 `int` 回傳相同，回傳仍在 EAX，storage 不變。比較的對象 `cmd_result`、`dispatch_result`、`input_result` 都是 `int`，等值比較的指令不變（0x118CE `CMP EAX,0x1`、0x18A90 `CMP EAX,-0x1`）。
- `enum play_loop_result`：由前置單位 rest_life_main 在 life.h 新增，在 Ghidra `/fd2/life` 以 1 byte 新建（它沒有註明在任何儲存上）。本單位在 `fd2_game_main_loop` 的回傳註明 `int /* enum play_loop_result */`：回傳是完整的 EAX（0x118D5 `MOV EAX,EBX`、各處 `XOR EAX,EAX`），main 0x25DD3 `MOV ESI,EAX` 後以 32 位元比較（0x25E74 `TEST ESI,ESI`、0x25E7C `CMP ESI,-0x1`），所以 Ghidra 端要把這個 enum 改成 4 byte 再設為回傳型別（`ghidra_apply.py` 不改既有 enum 的大小，列在「### 手動」）。現在 Ghidra 中還沒有這個 enum（`get_enum_values` 回報 not found），也沒有其他儲存使用它，改大小不影響別處。src/ 的值 0、−1 與現在的字面相同，指令不變。
- 掃描碼：`scancode` 是 `int`，與 `enum bios_scancode` 常數只做等值比較（JZ／JNZ），指令不變。
- `(uint32)CHAR_IDX_NONE`：−1 轉 `uint32` 是 0xFFFFFFFF，與 `uint32 i` 比較時的值與 0x118BC、0x119E3 的 `CMP EAX,-0x1` 相同。
- `(uint32)FIELD_COMMAND_CLOSED`：`fd2_game_main_loop` 把選單結果存進與找角色迴圈共用的 `uint32 j`（原版的 EBX，0x118C8），0x118CE 以轉型後的 1 比較，值不變。
- `PATHFIND_UNREACHABLE`：值 0xFF；`path_step_count` 是 `int`（來自 `uint8` 回傳），0x18A40 等值比較，不變。
- `TARGET_RESULT_CANCELLED`、`DIALOG_PROMPT_CONFIRMED`：與 `int` 變數等值比較，值 −1、1 與現在相同。
- 預期 FD2.EXE 逐 byte 不變：所有替換都是值相同的常數。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。編排者轉交與已 commit 紀錄交給本單位的事項：

1. （編排者定案，rest_input_input「## 交出的事項」第 1 則，0x117F3 之後的比較）：照辦。本單位 14 筆掃描碼候選全部寫成 `SCANCODE_*`（「## 決定」），0x119BE、0x119C3、0x119D2、0x119D7 的 F1、PgUp、F2、Home 正好用該紀錄為本單位預留的成員。
2. （編排者轉交 rest_dialog_dialog「## 交出的事項」，menu.c 第 91、144 行的回傳值）：讀 0x17047／0x1704C `MOV EBX,EAX`、0x17053 `CMP EBX,0x1`，與 0x1720E／0x17213、0x1721A 核對，比較的是確認值 1，換成 `DIALOG_PROMPT_CONFIRMED`（第 94、147 行）。−1 沒有在本單位出現。
3. （編排者轉交 rest_battle_btl_ai「## 交出的事項」第 5 則，menu.c 中與 −1 的比較）：讀 0x118B3 `CALL 0x12C0D` 後 0x118BC `CMP EAX,-0x1`、0x119DC `CALL 0x12C0D` 後 0x119E3 `CMP EAX,-0x1` 核對，是同一個「沒有角色」值，換成 `(uint32)CHAR_IDX_NONE`（第 219、277 行）。0x18FB3 的 `fd2_find_char_at_cursor_pos` 回傳（第 578 行）沒有與 −1 比較，不用改。`fd2_find_char_by_id_or_template` 不在 menu.c 中呼叫。
4. （rest_input_input「## 交出的事項」第 2 則，`fd2_wait_for_action_target_input` 的 −1）：讀 0x1897B～0x1899B（返回值存 [ESP+0x10] 後比較 −1）與 0x18F76～0x18F97 核對，換成 `TARGET_RESULT_CANCELLED`（第 386、574 行）。
5. （rest_battle_battle「## 交出的事項」，I:00018dd9:1 與第 519 行）：已由該紀錄認領為 `EQUIPPED_SLOT_NONE` 並已套用；本單位不處理這筆，也不改第 519 行。
6. （object2_00053a81「## 交出的事項」，掃描碼共用定義）：已由 rest_input_input 定義並由編排者定案沿用，結論同第 1 則。
7. （rest_spell_spellsel.md「## 交出的事項」給編排者的分工一則與「## 後續事項」第 9 則，menu.c 第 592～594 行，0x19017、0x1901B）：讀 0x1900E `PUSH EBP`、0x1900F `CALL 0x1cff0`、0x19017 `TEST EAX,EAX`／0x19019 `JZ 0x1900e`、0x1901B `CMP EAX,-0x1`／0x1901E `JZ 0x18fac`、0x18FAC `XOR EAX,EAX` 核對，與該紀錄的判讀一致：第 592 行的 0 是 `SPELL_MENU_RETRY`、第 593 行的 −1（I:0001901b:1）是 `SPELL_MENU_CANCELLED`，兩個名稱都是 rest_spell_spellsel 定義的 `enum spell_menu_result`；第 594 行 `return 0;` 是本單位的 `INLINE_ACTION_REOPEN`。結論：同意該紀錄的分工建議——I:0001901b:1 與第 592、593 行歸 rest_spell_spellsel，第 594 行歸本單位；兩份紀錄都未通過審核，依共同規則不各自改成對方的寫法，交編排者定案（「## 交出的事項」第 1 則）。本單位的「## 套用」只換第 594 行（以第 595～597 行定位，不依賴第 593 行的文字），任一分工結果下都不必改動，套用順序無關。
8. （rest_life_main.md「## 交出的事項」給本單位一則，`fd2_game_main_loop` 的回傳，0x25DD3、0x25E74～0x25E81）：讀 0x117E7 全函式與 main 0x25DCE～0x25E81 核對。`fd2_game_main_loop` 只回傳 0（0x1187F、0x119CD、0x11A1F、0x11A40、0x11A61、0x11A82、0x11AA3 `XOR EAX,EAX`，0x118D3 把 1 改成 0）與原樣傳出的 −1（0x118D5 `MOV EAX,EBX`），main 0x25DD3 `MOV ESI,EAX`、0x25E74 為 0 時再呼叫、0x25E7C 為 −1 時 0x25E81 結束程式。結論：成立，回傳屬於 life.h `enum play_loop_result`。src/ 在 ui_menu.h 的原型註明 `int /* enum play_loop_result */`，函式內 9 個 `return 0;` 與 `cmd_result = 0;` 寫 `PLAY_LOOP_CONTINUE`，`return cmd_result;` 加註解說明 `FIELD_COMMAND_LEAVE_BATTLEFIELD` 與 `PLAY_LOOP_QUIT` 同值；Ghidra 端在「### 手動」把 `play_loop_result` 由 1 byte 改成 4 byte，再把 0x117E7 的回傳設成它。這依賴 rest_life_main 新增的 enum，所以 rest_life_main 是本單位的前置單位（「## 套用」開頭）。本單位上一輪給 rest_life_main 的交出事項（把 main 的 −1 稱為 `FIELD_COMMAND_LEAVE_BATTLEFIELD`）撤回，main 端沿用該單位的 `PLAY_LOOP_QUIT`。

## 重大翻案

無。

## 交出的事項

- 給編排者（定案分工）：I:0001901b:1 與 src/ui_menu/menu.c 第 592～594 行的分工。兩份未審核紀錄（本紀錄與 rest_spell_spellsel.md）對值與名稱的判讀一致：第 592 行 `} while (input_result == 0);` 是 0x19017 `TEST EAX,EAX`／0x19019 `JZ 0x1900e`，寫 `SPELL_MENU_RETRY`；第 593 行 `if (input_result == -1) {` 是 0x1901B `CMP EAX,-0x1`（I:0001901b:1），寫 `SPELL_MENU_CANCELLED`；第 594 行 `return 0;` 是 0x18FAC `XOR EAX,EAX`，寫 `INLINE_ACTION_REOPEN`。本單位同意 rest_spell_spellsel 的建議：I:0001901b:1 由該單位認領並換第 592、593 行（名稱是它定義的），第 594 行由本單位換（已寫在本紀錄「## 套用」，以第 595～597 行定位）；三行各換各的值、互不重疊，套用順序無關。本紀錄的「## 決定」暫以 `→ rest_spell_spellsel` 退回 I:0001901b:1；若編排者改判由本單位認領，本單位改成 `SPELL_MENU_CANCELLED`、加換第 592 行，並把 rest_spell_spellsel 列為前置單位。依據：0001900f, 00019017, 00019019, 0001901b, 0001901e, 00018fac, 0001d149, 0001d3ec。
- 給 rest_life_main 與 rest_ui_menu_menufld（0x1A301 的名稱）：rest_life_main.md 給 rest_ui_menu_menufld 的一則說 `fd2_field_menu_status_save_load_quit_dispatch` 0x1A301 的 −1 是 `PLAY_LOOP_QUIT`。本單位核對：該函式的回傳由 `fd2_field_command_menu_loop`（0x16FED `CALL 0x19DF7` 後 `JMP 0x16FDD`）原樣傳出，同一函式的 0（0x19EF3）與 1（0x19F08、0x1A198 跳到 0x16FD8）是 `fd2_game_main_loop` 0x118CA、0x118CE 檢查的值，不是 `play_loop_result` 的意義（1 在 `play_loop_result` 是「回到主選單」，在這裡是「關閉選單回到戰場」），所以 0x1A301 的 −1 應寫 `FIELD_COMMAND_LEAVE_BATTLEFIELD`；它到 main 時才成為 `PLAY_LOOP_QUIT`（`fd2_game_main_loop` 0x118D5 原樣傳出）。兩份紀錄都未審核通過，請 rest_ui_menu_menufld 讀 asm 決定時以本則為準，名稱若仍有分歧由編排者定案。依據：00016fed, 00016fdd, 00019ef3, 00019f08, 0001a198, 0001a301, 000118ca, 000118ce, 000118d5。
- 給 rest_ui_menu_menufld：`fd2_field_menu_status_save_load_quit_dispatch`（0x19DF7）與 `fd2_field_command_menu_loop` 共用尾段（0x16FD8、0x16FDD），回傳就是本單位的 `enum field_command_result`：0x19EF3 `XOR EAX,EAX`（子選單按 Esc）是 `FIELD_COMMAND_REOPEN`，跳到 0x16FD8 的 1（0x19F08、0x1A198）是 `FIELD_COMMAND_CLOSED`，0x1A301 `MOV EAX,0xffffffff`（確認離開戰場）是 `FIELD_COMMAND_LEAVE_BATTLEFIELD`。src/ui_menu/menufld.c 該函式的 `return 0;`、`return 1;`、`return -1;` 可沿用，原型可註明 `int /* enum field_command_result */`；讀 asm 核對後處理。
- 給 rest_ui_menu_status：menu.c 第 607～608 行 `} while (input_result == 0);`、`if (input_result == -1) {` 的 0 與 −1（0x19056 之後的比較，I:00019062:1）是 callee `fd2_item_command_menu_dispatch` 的結果碼，退回該單位換；第 609 行 `return 0;` 是本單位的 `INLINE_ACTION_REOPEN`（0x19065 `JZ 0x18fac`），由本單位換（以第 610～611 行定位），該單位只換比較值。依據：00019056, 00019062, 00019065, 00018fac。
- 給 rest_ui_menu_menucfg：menu.c 第 76、561 行的 `input_result == -1` 退回該單位（I:00016fd3:1、I:00018f16:1）；同一個 `if` 內的 `return 1;`（第 77 行，`FIELD_COMMAND_CLOSED`）與 `return -1;`（第 562 行，`INLINE_ACTION_CANCELLED`）由本單位換，該單位只換比較值。

## 套用

前置單位：rest_life_main（本單位沿用它在 life.h 新增的 `enum play_loop_result` 與 `PLAY_LOOP_CONTINUE`，Ghidra 的「### 手動」也要在它建立該 enum 之後做）。rest_life_main commit 之前回報 blocked。

### src/include/ui_menu.h

1. 在 `/* The battle cursor moves inside the view until it comes within this many` 這一行之前插入下面整段（後接一個空行）：

```c
/* Result of fd2_field_command_menu_loop, the field command menu that
 * fd2_game_main_loop opens on a tile without a unit; its SAVE/LOAD slot
 * passes on the result of fd2_field_menu_status_save_load_quit_dispatch.
 * fd2_game_main_loop opens the menu again on FIELD_COMMAND_REOPEN, turns
 * FIELD_COMMAND_CLOSED into PLAY_LOOP_CONTINUE and returns
 * FIELD_COMMAND_LEAVE_BATTLEFIELD unchanged, which main takes as
 * PLAY_LOOP_QUIT and ends the program. */
enum field_command_result {
    FIELD_COMMAND_LEAVE_BATTLEFIELD = -1, /* leaving the battlefield was confirmed */
    FIELD_COMMAND_REOPEN            = 0,  /* Esc in a sub-menu, or OPTIONS: show the menu again */
    FIELD_COMMAND_CLOSED            = 1   /* Esc, a finished command or a declined prompt: back to the battlefield */
};

/* Result of fd2_player_inline_action_menu_dispatch, the action menu
 * (attack, spell, item, wait) of fd2_player_action_menu_loop, which opens
 * it again on INLINE_ACTION_REOPEN and, on INLINE_ACTION_CANCELLED, undoes
 * the move unless data_fd2_battle_player_action_result_code is set. */
enum inline_action_result {
    INLINE_ACTION_CANCELLED = -1, /* Esc in the action menu */
    INLINE_ACTION_REOPEN    = 0,  /* a target pick, the spell list or the item menu was cancelled */
    INLINE_ACTION_DONE      = 1   /* an attack, spell, item or wait was carried out */
};
```

2. 原型 `int fd2_field_command_menu_loop(void);` → `int /* enum field_command_result */ fd2_field_command_menu_loop(void);`。
3. 原型第一行 `int fd2_player_inline_action_menu_dispatch(int char_idx,` → `int /* enum inline_action_result */ fd2_player_inline_action_menu_dispatch(int char_idx,`（第二行不變）。
4. 原型 `int fd2_game_main_loop(void);` → `int /* enum play_loop_result */ fd2_game_main_loop(void);`。

### src/ui_menu/menu.c

每項的換前文字以 HEAD 為準、在檔中唯一（標明「兩處」的除外，兩處都換）。

1. `fd2_field_command_menu_loop`：
   - 換前（第 77～81 行）：
     ```
             return 1;
         }

         if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_UP) {
             return fd2_field_menu_status_save_load_quit_dispatch();
     ```
     換後只把第一行改成 `        return FIELD_COMMAND_CLOSED;`（第 76 行的 `input_result == -1` 不動，屬 rest_ui_menu_menucfg）。
   - `if ((dialog_result == 1) && (data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES)) {`（第 94、147 行，兩處）→ `if ((dialog_result == DIALOG_PROMPT_CONFIRMED) && (data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES)) {`。
   - `data_fd2_ui_play_active_flag = 1;` 換行接 `            return 1;`（第 127～128、155～156 行，兩處）→ 第二行改成 `            return FIELD_COMMAND_CLOSED;`。
   - 第 133～138 行：
     ```
                 fd2_game_options_menu_loop();
                 return 0;
             }
             if (data_fd2_ui_menu_cursor_idx != MENU_SLOT_DOWN) {
                 return 0;
             }
     ```
     兩個 `return 0;` → `return FIELD_COMMAND_REOPEN;`。
   - 第 164～168 行：
     ```
         fd2_close_battle_dialog_with_slide_out();
         return 1;
     }

     int fd2_game_main_loop(void)
     ```
     `    return 1;` → `    return FIELD_COMMAND_CLOSED;`。
2. `fd2_game_main_loop`：
   - `if ((scancode == 0x01) || (scancode == 0x2c) || (scancode == 0x4c)) {` → `if ((scancode == SCANCODE_ESC) || (scancode == SCANCODE_Z) || (scancode == SCANCODE_KEYPAD_5)) {`。
   - `if ((scancode == 0x39) || (scancode == 0x1c)) {` → `if ((scancode == SCANCODE_SPACE) || (scancode == SCANCODE_ENTER)) {`。
   - `if (sel == 0xffffffff) {` → `if (sel == (uint32)CHAR_IDX_NONE) {`。
   - 第 222～226 行：
     ```
                 } while (cmd_result == 0);
                 if (cmd_result == 1) {
                     cmd_result = 0;
                 }
                 return cmd_result;
     ```
     → 
     ```
                 } while (cmd_result == FIELD_COMMAND_REOPEN);
                 if (cmd_result == FIELD_COMMAND_CLOSED) {
                     cmd_result = PLAY_LOOP_CONTINUE;
                 }
                 /* otherwise FIELD_COMMAND_LEAVE_BATTLEFIELD, which has the
                  * value of PLAY_LOOP_QUIT */
                 return cmd_result;
     ```
     （縮排照原檔：第一行 12 格、`cmd_result = ...` 16 格、註解與 `return` 12 格。）
   - 函式 `fd2_game_main_loop`（第 168 行 `int fd2_game_main_loop(void)` 到第 306 行的 `}`）內的每一個 `return 0;`，共 9 處（第 203、262、267、272、283、289、294、299、305 行）→ `return PLAY_LOOP_CONTINUE;`，縮排不變。範圍外的 `return 0;` 不動。
   - `if (scancode == 0x22) {` → `if (scancode == SCANCODE_G) {`；同時把下一行註解 `/* placeholder / no-op (chapter-specific reserved) */` 換成 `/* G: no command on the battlefield, returns 0 */`。
   - `if ((scancode == 0x3b) || (scancode == 0x49)) {` → `if ((scancode == SCANCODE_F1) || (scancode == SCANCODE_PAGE_UP)) {`。
   - `if ((scancode == 0x3c) || (scancode == 0x47)) {` → `if ((scancode == SCANCODE_F2) || (scancode == SCANCODE_HOME)) {`。
   - `if ((sel != 0xffffffff)` → `if ((sel != (uint32)CHAR_IDX_NONE)`。
   - `if (scancode == 0x48) {` → `if (scancode == SCANCODE_UP) {`；`if (scancode == 0x50) {` → `if (scancode == SCANCODE_DOWN) {`；`if (scancode == 0x4b) {` → `if (scancode == SCANCODE_LEFT) {`；`if (scancode == 0x4d) {` → `if (scancode == SCANCODE_RIGHT) {`。
3. `fd2_player_action_menu_loop`：
   - `if (target_result == -1) {` → `if (target_result == TARGET_RESULT_CANCELLED) {`。
   - `if ((path_step_count == 0) || (path_step_count == 0xff)) {` → `if ((path_step_count == 0) || (path_step_count == PATHFIND_UNREACHABLE)) {`。
   - `} while (dispatch_result == 0);` 換行接 `        if (dispatch_result != -1) {`（第 409～410、431～432 行，兩處）→ `} while (dispatch_result == INLINE_ACTION_REOPEN);` 與 `        if (dispatch_result != INLINE_ACTION_CANCELLED) {`。
4. `fd2_player_inline_action_menu_dispatch`：
   - 第 562～566 行：
     ```
             return -1;
         }

         if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_UP) {
             target_ids_buf = (uint32)malloc(TARGET_CANDIDATE_BUFFER_SIZE);
     ```
     第一行改成 `        return INLINE_ACTION_CANCELLED;`（第 561 行的 `input_result == -1` 不動，屬 rest_ui_menu_menucfg）。
   - 第 574～576 行：
     ```
             if (sel == -1) {
                 fd2_pan_cursor_to_tile_animated(saved_cursor_x, saved_cursor_y);
                 return 0;
     ```
     → `        if (sel == TARGET_RESULT_CANCELLED) {`、第二行不變、`            return INLINE_ACTION_REOPEN;`。
   - 第 621～624 行：
     ```
         return 1;
     }

     /* ---- file-scope data owned by menu.c ---- */
     ```
     `    return 1;` → `    return INLINE_ACTION_DONE;`。
   - 第 594～597 行（法術）：
     ```
                 return 0;
             }
             fd2_mark_char_acted_this_turn(char_idx);
             ap_divisor = pCharArray[char_idx].level;
     ```
     只把第一行改成 `            return INLINE_ACTION_REOPEN;`（12 格縮排）。第 592、593 行不動（比較值交給 rest_spell_spellsel，分工待編排者定案，見「## 交出的事項」第 1 則）；定位不用第 593 行，所以不論它是否已被改寫都能套用。
   - 第 609～611 行（道具）：
     ```
                 return 0;
             }
             data_fd2_battle_pending_xp_credit = 0;
     ```
     只把第一行改成 `            return INLINE_ACTION_REOPEN;`。第 607、608 行不動（比較值交給 rest_ui_menu_status）。

### tests/

- 無：tests/ 沒有引用被改的字面值或新名稱。

### 手動

腳本處理的部分：兩個新 enum 由 `ghidra_apply.py` 依 header 在 `/fd2/ui_menu` 新建（依回傳的註明取 4 byte），`fd2_field_command_menu_loop`（0x16F55）與 `fd2_player_inline_action_menu_dispatch`（0x18D8C）的回傳改成該 enum，storage 不變；沒有全域、標籤、參數名或欄位的修改。腳本不處理、要手動做的：

- `/fd2/life/play_loop_result`（rest_life_main 以 1 byte 建立）：把 enum 的大小改成 4 byte，成員 `PLAY_LOOP_QUIT = -1`、`PLAY_LOOP_CONTINUE = 0`、`PLAY_LOOP_TO_TITLE = 1` 不變。依據：回傳在完整的 EAX（0x118D5 `MOV EAX,EBX`、0x1187F 等 `XOR EAX,EAX`），main 0x25DD3 `MOV ESI,EAX` 後以 32 位元比較（0x25E74 `TEST ESI,ESI`、0x25E7C `CMP ESI,-0x1`）；這個 enum 沒有其他儲存使用。
- `fd2_game_main_loop`（0x117E7）：回傳型別設成 `play_loop_result`（4 byte，storage EAX），參數維持無、calling convention 不變；若 `ghidra_apply.py` 已設好就確認後跳過。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_field_command_menu_loop | 0x1 | 2 | FIELD_COMMAND_CLOSED | 00016fd8, 0001716a, 000171ab, 000118ce, 000118d3 | 選單關閉、回到戰場；0x118CE 呼叫者比較同一個值 |
| ret:fd2_find_char_at_cursor_pos | 0xffffffff | 2 | (uint32)CHAR_IDX_NONE | 000118b3, 000118bc, 000119dc, 000119e3 | 游標格沒有角色；i 是 uint32 |
| ret:fd2_player_inline_action_menu_dispatch | 0xffffffff | 2 | INLINE_ACTION_CANCELLED | 00018f16, 00018f1b, 00018a90, 00018b3f | 行動選單按 Esc |
| ret:fd2_dialog_yes_no_prompt_loop | 0x1 | 2 | DIALOG_PROMPT_CONFIRMED | 0001704c, 00017053, 00017213, 0001721a | 是非提示框以確認鍵離開 |
| ret:fd2_wait_for_action_target_input | 0xffffffff | 2 | TARGET_RESULT_CANCELLED | 0001899b, 00018f7b, 00018f97 | 選目標按 Esc |
| ret:fd2_pathfind_to_destination | 0xff | 1 | PATHFIND_UNREACHABLE | 000189fd, 00018a40 | 找不到路徑 |
| ret:fd2_player_inline_action_menu_dispatch | 0x1 | 1 | INLINE_ACTION_DONE | 00019000, 0001904a, 00019075, 0001909c | 已執行行動 |
| ret:fd2_spell_selection_menu_main | 0xffffffff | 1 | - | 0001900f, 00019017, 0001901b, 0001901e, 0001d149 | → rest_spell_spellsel：值是該單位 enum spell_menu_result 的 SPELL_MENU_CANCELLED（callee 0x1D149 回傳），本單位同意由該單位認領並換第 592、593 行；分工交編排者定案（「## 交出的事項」第 1 則） |
| ret:fd2_wait_for_input_with_idle | 0x1 | 1 | SCANCODE_ESC | 000117f3, 000117f8 | Esc |
| ret:fd2_wait_for_input_with_idle | 0x1c | 1 | SCANCODE_ENTER | 00011889 | Enter |
| ret:fd2_wait_for_input_with_idle | 0x22 | 1 | SCANCODE_G | 000119b5 | G 鍵（不是 F8） |
| ret:fd2_wait_for_input_with_idle | 0x2c | 1 | SCANCODE_Z | 000117fd | Z |
| ret:fd2_wait_for_input_with_idle | 0x39 | 1 | SCANCODE_SPACE | 00011884 | 空白鍵 |
| ret:fd2_wait_for_input_with_idle | 0x3b | 1 | SCANCODE_F1 | 000119be | F1 |
| ret:fd2_wait_for_input_with_idle | 0x3c | 1 | SCANCODE_F2 | 000119d2 | F2 |
| ret:fd2_wait_for_input_with_idle | 0x47 | 1 | SCANCODE_HOME | 000119d7 | Home（數字鍵盤 7） |
| ret:fd2_wait_for_input_with_idle | 0x48 | 1 | SCANCODE_UP | 00011a24 | ↑ |
| ret:fd2_wait_for_input_with_idle | 0x49 | 1 | SCANCODE_PAGE_UP | 000119c3 | PgUp（數字鍵盤 9） |
| ret:fd2_wait_for_input_with_idle | 0x4b | 1 | SCANCODE_LEFT | 00011a66 | ← |
| ret:fd2_wait_for_input_with_idle | 0x4c | 1 | SCANCODE_KEYPAD_5 | 00011802 | 數字鍵盤 5 |
| ret:fd2_wait_for_input_with_idle | 0x4d | 1 | SCANCODE_RIGHT | 00011a87 | → |
| ret:fd2_wait_for_input_with_idle | 0x50 | 1 | SCANCODE_DOWN | 00011a45 | ↓ |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000117f8:1 | SCANCODE_ESC | Esc |
| I:000117fd:1 | SCANCODE_Z | Z |
| I:00011802:1 | SCANCODE_KEYPAD_5 | 數字鍵盤 5 |
| I:00011884:1 | SCANCODE_SPACE | 空白鍵 |
| I:00011889:1 | SCANCODE_ENTER | Enter |
| I:000118bc:1 | (uint32)CHAR_IDX_NONE | 游標格沒有角色；i 是 uint32 |
| I:000118ce:1 | (uint32)FIELD_COMMAND_CLOSED | 選單關閉、回到戰場；0x118CE 呼叫者比較同一個值，j 是 uint32 |
| I:000119b5:1 | SCANCODE_G | G 鍵（不是 F8） |
| I:000119be:1 | SCANCODE_F1 | F1 |
| I:000119c3:1 | SCANCODE_PAGE_UP | PgUp（數字鍵盤 9） |
| I:000119d2:1 | SCANCODE_F2 | F2 |
| I:000119d7:1 | SCANCODE_HOME | Home（數字鍵盤 7） |
| I:000119e3:1 | (uint32)CHAR_IDX_NONE | 游標格沒有角色；i 是 uint32 |
| I:00011a24:1 | SCANCODE_UP | ↑ |
| I:00011a45:1 | SCANCODE_DOWN | ↓ |
| I:00011a66:1 | SCANCODE_LEFT | ← |
| I:00011a87:1 | SCANCODE_RIGHT | → |
| I:00016fd8:1 | FIELD_COMMAND_CLOSED | 選單關閉、回到戰場；0x118CE 呼叫者比較同一個值 |
| I:00017053:1 | DIALOG_PROMPT_CONFIRMED | 是非提示框以確認鍵離開 |
| I:0001721a:1 | DIALOG_PROMPT_CONFIRMED | 是非提示框以確認鍵離開 |
| I:0001899b:1 | TARGET_RESULT_CANCELLED | 選目標按 Esc |
| I:00018a40:1 | PATHFIND_UNREACHABLE | 找不到路徑 |
| I:00018a90:1 | INLINE_ACTION_CANCELLED | 行動選單按 Esc |
| I:00018b3f:1 | INLINE_ACTION_CANCELLED | 行動選單按 Esc |
| I:00018f97:1 | TARGET_RESULT_CANCELLED | 選目標按 Esc |
| I:0001901b:1 | - | → rest_spell_spellsel：值是該單位 enum spell_menu_result 的 SPELL_MENU_CANCELLED（callee 0x1D149 回傳），本單位同意由該單位認領並換第 592、593 行；分工交編排者定案（「## 交出的事項」第 1 則） |
| I:0001909c:1 | INLINE_ACTION_DONE | 已執行行動 |
