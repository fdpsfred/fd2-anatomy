# rest_ui_menu_status
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/ui_menu/status.c` 中沒有被其他單位認領的常數，以及別的單位退回、由 status.c 的函式定義的回傳值。設計分成下列幾項。

**1. 背包格選取一步的結果（新增 `enum inventory_select_result`，ui_menu.h）。** `fd2_inventory_grid_input_step`（0x1B9DE）只回傳三種值：確認鍵（0x1BB3F `CMP EAX,0x1c`、0x1BB44 `CMP EAX,0x39`）後 0x1BB50 `MOV EAX,0x1`；Esc（0x1BB78 `CMP EAX,0x1`）後 0x1BB7D `MOV EAX,0xffffffff`；方向鍵移動回傳 0（0x1BA7A、0x1BAC6、0x1BAF6、0x1BB32 `XOR EAX,EAX`），道具沒有使用效果時回傳 0x1BB6C 讀到的 0（0x1BB72 `JNZ` 不成立，0x1BB77 RET），其他按鍵經 0x1BB86 `XOR EAX,EAX` 回傳 0。兩個呼叫者以 0 為「繼續」（0x1B966 `TEST EAX,EAX`／0x1B968 `JZ 0x1b95a`、0x1C02F／0x1C031 `JZ 0x1c022`），以 −1 為取消（0x1B9D1 `CMP ESI,-0x1`、0x1C044 `CMP ESI,-0x1`）。成員 `INVENTORY_SELECT_CANCELLED = -1`、`INVENTORY_SELECT_PENDING = 0`、`INVENTORY_SELECT_CONFIRMED = 1`，與 spell.h 的 `enum spell_select_result` 同一種三值寫法。不沿用 `enum menu_select_result`：那個 enum 的註解明定是三個名單／選單選取迴圈的結果，這裡是一步輸入而且確認鍵受道具能否使用的條件限制（0x1BB49-0x1BB72）。

**2. 道具指令選單的結果（新增 `enum item_menu_result`，ui_menu.h）。** `fd2_item_command_menu_dispatch`（0x1BBDC）的回傳：沒有道具時 0x1BC1E `MOV EAX,0xffffffff`；選單按 Esc 時 0x1BCC5 `CMP ESI,-0x1` 後 0x1BCCA `MOV EAX,ESI`（−1）；使用道具完成時 0x1BE56 `MOV EAX,0x1`；其餘（使用時背包選取取消 0x1BCED `JZ 0x1be82` 經 0x1BE8B、給予、整理裝備、丟棄）都到 0x1BFF4 `XOR EAX,EAX`。唯一的呼叫者 `fd2_player_inline_action_menu_dispatch` 在 0x19056 `CALL 0x1bbdc` 後 0x1905E `TEST EAX,EAX`／0x19060 `JZ 0x19055` 回到 0x19055 `PUSH EBP` 再呼叫一次（0 是「再開一次道具選單」），0x19062 `CMP EAX,-0x1`／0x19065 `JZ 0x18fac` 回到行動選單，其他值落到 0x1906B 清 `data_fd2_battle_pending_xp_credit` 後結束行動。成員 `ITEM_MENU_CANCELLED = -1`、`ITEM_MENU_RETRY = 0`、`ITEM_MENU_USED = 1`，與 spell.h 的 `enum spell_menu_result` 同一種寫法。

**3. 放入背包的結果（新增 `enum inventory_add_result`，ui_menu.h）。** `fd2_add_item_to_inventory`（0x1BB8C）放入時 0x1BBCE `MOV EAX,0x1`，8 格都不是空格時 0x1BBB5 `JGE 0x1bbd5`、0x1BBD5 `MOV EAX,0xffffffff`。呼叫者都以 −1 判斷背包已滿：0x1C261（`fd2_give_item_to_first_player_char`）、0x1BF3B（`fd2_item_command_menu_dispatch` 給予）、0x1ACD4（`fd2_process_battle_drop_entries`）、0x19241（menufld.c 的地上道具拾取）。成員 `INVENTORY_ADD_FULL = -1`、`INVENTORY_ADD_DONE = 1`。

**4. 背包中找不到道具（新增 `enum inventory_slot_search`，ui_menu.h）。** `fd2_find_inventory_slot_with_item`（0x31860）找到時回傳格索引 0～7，非空格數為 0（0x31883 `JZ`）或前 count 格都不相符（0x3188C `JGE`）時 0x318A3 `MOV EAX,0xffffffff`。呼叫者以 −1 判斷：0x241C5、0x24211（`fd2_chapter_21_end`）、0x35705（`fd2_chapter_event_handler_3d__ch26_ward_recruit`）。回傳值大多是格索引，所以原型不註明 enum，只有一個成員 `INVENTORY_SLOT_NOT_FOUND = -1`。

**5. 隊伍狀態總覽的滑動畫格（新增 `enum party_overview_slide_frame`，ui_menu.h）。** `fd2_open_party_status_overview_screen`（0x1B1E7）滑入時 EBX 從 0 起每格 INC，0x1B2E9 `CMP EBX,0xc`／0x1B2EC `JL 0x1b294`；滑出時 0x1B38E `MOV EBX,0xb` 倒數到 0。畫格傳給 `fd2_slide_panel_step_*`（例如 aniwalk.c `fd2_slide_panel_step_right_main` 以 `frame_idx > 4` 判斷停住），與 `fd2_render_status_screen_slide_frame` 的 12 格（anim.h `STATUS_SLIDE_FRAME_COUNT`）是不同的動畫，所以另取 `PARTY_OVERVIEW_SLIDE_FRAME_COUNT = 0xC`；滑入條件寫 `< PARTY_OVERVIEW_SLIDE_FRAME_COUNT`、滑出初值寫 `PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1`。

**6. 角色狀態畫面下方面板的滑動畫格（新增 `enum status_lower_panel_slide`，ui_menu.h）。** `fd2_open_char_status_screen`（0x17AED）有法術時把下方寬面板滑下（EBX 0～6：0x17B36 `XOR EBX,EBX`、0x17BB5 `CMP EBX,0x6`／0x17BB8 `JLE`），畫上法術清單後再滑上（0x17C5E `MOV EBX,0x6`，0x17CE0 `TEST EBX,EBX`／0x17CE2 `JGE`）；兩個迴圈是同一段 7 格。`STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT = 7`；滑下條件照 0x17BB5 的 `CMP EBX,0x6` 寫 `frame <= (int)STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1`，滑上初值寫 `STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1`。每格的列位移 0x10（0x17B8D、0x17CB8 `SHL EAX,0x4`）與停住的列 0x5E（0x17B90、0x17CBB `ADD EAX,0x5e`）保留字面：與已審核的 params_anim_aniwalk 對 `fd2_render_status_screen_slide_frame` 同一個公式（0x1849B、0x1849E）的決定一致，0x5E 也是 `PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E)`（0x17C2A）中保留的畫面座標。

**7. 狀態畫面滑入／滑出：沿用 anim.h `STATUS_SLIDE_FRAME_COUNT`（rest_spell_spellsel 定義，已在 HEAD）。** 滑入初值 0x17EA3 `MOV EBX,0xb` 與第一格的音效判斷 0x17ECA `CMP EBX,0xb` 寫 `STATUS_SLIDE_FRAME_COUNT - 1`；滑出迴圈 0x17D0E（`CMP EBX,0xb`／有號 `JG` 離開）、0x1B98A 與 0x1C0F9（`CMP EBX,0xb`／有號 `JLE`）寫 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1`。

**8. 對話框列帶滑出：沿用 dialog.h `enum dialog_slide_out` 與 `DIALOG_FRAME_BOTTOM_ROW`（rest_dialog_dialog 定義，已在 HEAD）。** `fd2_close_battle_dialog_with_slide_out`（0x196CB）的 0x196D6 `MOV EBX,0x1`、0x196E9 `IMUL EAX,EBX,0xd`、0x196EC `ADD EAX,0x70`、0x196F9 `CMP EBX,0x6`／`JL` 與 `fd2_close_intro_dialog_with_slide_out` 逐條相同（dialog.c 第 1198～1199 行），寫法照抄。

**9. 背包格數：沿用 common.h `INVENTORY_SLOT_COUNT`。** 五個迴圈的 `CMP reg,0x8`／`JGE`（0x1BBB2、0x2F030、0x1B8CE、0x1C178、0x1BA1F）都從 0 起逐格掃 `runtime_char.inventory`（+0xA，每格 2 byte），寫 `(int)INVENTORY_SLOT_COUNT`。

**10. 背包格每欄 4 格：保留字面 4 與 3。** 0x1BAD7 `CMP [cursor],0x4`／`JL`、0x1BAF8 `SUB [cursor],0x4`、0x1BB08 `CMP [cursor],0x3`／`JG`、0x1BB15 `SUB EBX,0x4`、0x1BB34 `ADD [cursor],0x4` 都是 `fd2_render_inventory_item_grid` 2 欄 × 4 列版面（0x18703-0x1870F 的除以 4、0x1872B `AND EDI,0x3`）的欄高。已審核的 rest_gfx_rndstat 對同一個版面的除數 4、遮罩 3、欄寬與列高全部保留字面（該紀錄設計第 35 行），本單位一致保留，不讓同一個版面有兩套寫法。兩個比較在 src/ 寫成與 asm 相同的字面：游標 `data_fd2_ui_menu_cursor_idx` 是 `int32`，`data_fd2_ui_menu_cursor_idx >= 4` 編成 0x1BAD7 `CMP x,0x4`／`JL`（跳過的條件 `x < 4`，有號），`data_fd2_ui_menu_cursor_idx <= 3` 編成 0x1BB08 `CMP x,0x3`／`JG`（跳過的條件 `x > 3`，有號），所以 I:0001bad7:1 的保留寫法是 `4`、I:0001bb08:1 的是 `3`（個別決定）。

**11. 掃描碼：沿用 input.h `enum bios_scancode`（編排者定案）。** 0x1BA3D `0x48` `SCANCODE_UP`、0x1BA86 `0x50` `SCANCODE_DOWN`、0x1BAD2 `0x4b` `SCANCODE_LEFT`、0x1BB03 `0x4d` `SCANCODE_RIGHT`、0x1BB3F `0x1c` `SCANCODE_ENTER`、0x1BB44 `0x39` `SCANCODE_SPACE`、0x1BB78 `0x1` `SCANCODE_ESC`，都是與 `fd2_wait_for_input_dialog_with_blink`（0x1BA32）回傳值的相等比較，不需轉型。

**12. 目標選取取消：沿用 input.h `TARGET_RESULT_CANCELLED`（rest_input_input 定義）。** `fd2_item_command_menu_dispatch` 中 0x1BDDE `MOV EDI,0xffffffff`（不是希爾法或 `mp_max` 不足時把結果改成取消）與 0x1BDE3、0x1BDFC、0x1BE32 `CMP EDI,-0x1`、0x1BF15 `CMP [ESP+0x54],-0x1`，EDI 與 [ESP+0x54] 都是 `fd2_wait_for_action_target_input`（0x115B6）的回傳值（0x1BD5C、0x1BDFA、0x1BEE0）。

**13. 名單選取取消：沿用 ui_menu.h `MENU_SELECT_CANCELLED`（rest_ui_menu_chintro 定義）。** `fd2_run_status_screen_member_menu` 的 0x2FFD0 `CMP EBX,-0x1` 與 0x30009 `CMP ESI,-0x1`，EBX 與 ESI 都是 `fd2_party_roster_single_select_loop` 的回傳值（0x2FFC3 `MOV ESI,EAX`）；0x2FFD0 是 `do`-`while` 本體內的 `sel != MENU_SELECT_CANCELLED`，0x30009 是迴圈條件 `while (sel != MENU_SELECT_CANCELLED)`，兩處同一個寫法。

**14. 裝備預覽的輸出區塊（新增 struct `equip_preview_stats`，ui_menu.h）。** `fd2_compute_equipped_stats_with_item_preview`（0x2EFB7）把四個 32 bit 合計寫進第 3 個參數指向的區塊：0x2F098 `MOV [EDX],EAX`（AP，框架 −0x18）、0x2F09A `MOV [EDX+0x4],EBP`（DP）、0x2F0A1 `MOV [EDX+0x8],EAX`（命中，框架 −0x14：`base_dx` 加道具 +3 的 `ht`）、0x2F0A8 `MOV [EDX+0xc],EAX`（閃避，框架 −0x1C：`base_dx` 加道具 +7 的 `ev`）；EDX 是 0x2F094 讀入的第 3 個參數。四個欄位意義各異，切成 `int32 ap`、`dp`、`hit`、`evade`，名稱沿用 `runtime_char` 的 `ap`、`dp`、`hit`、`evade`（唯一的呼叫者 rndmenu.c 第 528～531 行拿它們與這四個欄位比較）。參數改成 `equip_preview_stats *stats_out`；呼叫者的 `uint32 preview[4]` 不改宣告，只把傳入的轉型改成指標型別，避免改動呼叫者的堆疊版面。

**15. 道具指令十字選單的輸入結果：沿用 ui_menu.h `enum menu_select_result`（rest_ui_menu_chintro 定義，已在 HEAD）。** `fd2_item_command_menu_dispatch` 在 0x1BC89 `CALL 0x177fc`（`fd2_settings_menu_input_step`）後 0x1BC8E `MOV ESI,EAX`，0x1BC93 `TEST EAX,EAX`／0x1BC95 `JZ 0x1bc7f` 為 0 時重新輪詢，關閉對話框後 0x1BCC5 `CMP ESI,-0x1`／0x1BCC8 `JNZ 0x1bcd1` 判斷取消。callee 只回傳三個值：Esc（0x17818 `CMP EAX,0x1`）時 0x1781D `MOV EAX,0xffffffff`，確認鍵（0x17824、0x17829）時 0x1782E `MOV EAX,0x1`，其餘（方向鍵與其他鍵）0x17849、0x17862、0x1787B、0x17894 `XOR EAX,EAX`，與 `enum menu_select_result` 的三個成員同義；rest_ui_menu_menucfg 把這個 callee 的回傳註明為該 enum。所以第 697 行的輪詢寫 `MENU_SELECT_PENDING`、第 703 行的比較寫 `MENU_SELECT_CANCELLED`；`input_result` 是 `int`，等值比較不需轉型。同一個 `if` 內第 704 行的回傳是本單位的 `ITEM_MENU_CANCELLED`（0x1BCCA `MOV EAX,ESI` 傳出的同一個 −1）。

## 型別、長度、邊界與依據

- 四個新 enum 都有負值成員或只有小正值；`inventory_select_result`、`item_menu_result`、`inventory_add_result` 有 −1 成員。與 `uint32` 變數比較時轉成 `(uint32)`，指令不變（`CMP reg,-0x1` 與 `CMP reg,0xffffffff` 是同一個立即數）。
- `party_overview_slide_frame`、`status_lower_panel_slide` 的常數在有號大小比較中寫成 `(int)常數`，這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）；初值 `X - 1` 指定給 `int` 變數不必轉型（0x1B38E、0x17C5E 都是 `MOV EBX,imm`）。
- 回傳註明 `int /* enum ... */` 的三個函式（`fd2_inventory_grid_input_step`、`fd2_item_command_menu_dispatch`、`fd2_add_item_to_inventory`）回傳值都在 EAX 的完整 32 bit 中被比較（0x1B964 `MOV ESI,EAX`／`TEST EAX,EAX`、0x19062 `CMP EAX,-0x1`、0x1C261 `CMP EAX,-0x1`），所以 Ghidra 的 enum 取 4 byte。這三個 enum 都是新建，`ghidra_apply.py` 依註明的 `int` 建成 4 byte。
- `fd2_find_inventory_slot_with_item` 的回傳大多是格索引，不註明 enum；`enum inventory_slot_search` 沒有被註明，新建時取最小大小（1 byte，放得下 −1）。`party_overview_slide_frame`（0xC）、`status_lower_panel_slide`（7）同樣新建為 1 byte。
- `equip_preview_stats`：定義與斷言以 `#pragma pack(1)`／`#pragma pack()` 包住（src_conventions.md「header 組織」，寫法照 anim.h；建置旗標是 -zp4，四個 `int32` 欄位在 pack(1) 下版面不變，ghidra_align 也只計算 pack(1) 區段內的版面）；大小 0x10，`ap` +0x0、`dp` +0x4、`hit` +0x8、`evade` +0xC，依據 0x2F098、0x2F09A、0x2F0A1、0x2F0A8；四個欄位都是 `int32`：值是 `int16` 加成的有號累加（0x2F086 `MOVSX EAX,word ptr [EAX+0x7]` 等），寫入時不截短，呼叫者以 `(int32)` 傳給 `fd2_pick_stat_compare_color` 做有號比較。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。本次接續處理的意見與別的單位交給本單位的事項：

1. （編排者定案）掃描碼沿用 rest_input_input 的 `enum bios_scancode`：成立，見設計第 11 項。只換本單位候選的 7 個字面（0x1BA3D、0x1BA86、0x1BAD2、0x1BB03、0x1BB3F、0x1BB44、0x1BB78）。
2. （編排者轉交）rest_battle_btl_ai「## 交出的事項」：與 `fd2_find_char_at_cursor_pos`、`fd2_find_char_by_id_or_template` 回傳 −1 的比較可沿用 `CHAR_IDX_NONE`。結論：本單位沒有這種比較。status.c 唯一呼叫 `fd2_find_char_at_cursor_pos` 的地方是 0x1BEE7 `CALL 0x12c0d`，回傳值在 0x1BEEC `MOV ESI,EAX` 後直接當給予對象推入 0x1BF32、0x1BF59、0x1BF6C、0x1BF7D、0x1BF87，沒有與 −1 比較（給予是否成立看的是 0x1BF15 的目標選取結果）；`fd2_find_char_by_id_or_template` 在 status.c 沒有呼叫。不必改。
3. rest_battle_btl_turn「## 交出的事項」（I:0001acd4:1，btl_turn.c 第 728 行）：成立，0x1ACCC `CALL 0x1bb8c` 後 0x1ACD4 `CMP EAX,-0x1`／0x1ACD7 `JZ 0x1aa56` 進入背包已滿流程，寫 `INVENTORY_ADD_FULL`（設計第 3 項）。
4. rest_field_chend2「## 交出的事項」（I:000241c5:1、I:00024211:1，chend2.c 第 217、227 行）：成立，0x241BD／0x24209 `CALL 0x31860` 後 `CMP EAX,-0x1`／`JZ`，與 0x318A3 一起寫 `INVENTORY_SLOT_NOT_FOUND`（設計第 4 項）。同一則點名的 rest_ui_menu_promote、rest_util_misc 的同類比較見「## 交出的事項」。
5. rest_field_chevt2「## 設計」（I:00035705:1，chevt2.c 第 670 行）：成立，0x356FD `CALL 0x31860` 後 0x35705 `CMP EAX,-0x1`／0x35708 `JNZ 0x3574d`；src/ 的 `slot` 是 `uint32`，寫 `(uint32)INVENTORY_SLOT_NOT_FOUND`。
6. rest_dialog_dialog「## 交出的事項」（0x196E9、0x196F9 與 0x70 起點）：成立，見設計第 8 項，依據 0x196D6-0x196FC。
7. rest_spell_spellsel「## 交出的事項」（`STATUS_SLIDE_FRAME_COUNT`，I:00017d0e:1、I:00017ea3:1 與 status.c 第 224、334、465、581、1007 行附近的迴圈）：I:00017d0e:1、I:00017ea3:1 與 0x17ECA、0x1B98A、0x1C0F9 成立（設計第 7 項）。第 465 行（與第 496 行）是 `fd2_open_party_status_overview_screen` 的迴圈，畫格傳給 `fd2_slide_panel_step_*` 而不是 `fd2_render_status_screen_slide_frame`（0x1B2A6-0x1B2D0 的四個 CALL），是另一段動畫，不沿用，另取 `PARTY_OVERVIEW_SLIDE_FRAME_COUNT`（設計第 5 項）。
8. rest_ui_menu_chintro「## 交出的事項」（`fd2_party_roster_single_select_loop` 的回傳寫 `enum menu_select_result`）：成立，0x2FFD0、0x30009 寫 `MENU_SELECT_CANCELLED`（設計第 13 項）。
9. rest_ui_menu_menu「## 交出的事項」（menu.c 第 607～608 行，I:00019062:1）：成立，0x19060 `JZ 0x19055` 與 0x19062 `CMP EAX,-0x1` 是本單位 `enum item_menu_result` 的 0 與 −1；本單位認領 I:00019062:1（個別決定），第 607、608 行的比較值換成 `ITEM_MENU_RETRY`、`ITEM_MENU_CANCELLED`，第 609 行由該單位換。該紀錄尚未 commit；它對這一筆寫的是 `-`（退回），所以本單位認領不會重複。
10. rest_ui_menu_menufld「## 交出的事項」（I:00019241:1，menufld.c 第 103 行）：成立，0x19239 `CALL 0x1bb8c` 後 0x19241 `CMP EAX,-0x1`／0x19244 `JZ 0x19272`，寫 `INVENTORY_ADD_FULL`；本單位認領（個別決定）。該紀錄對這一筆寫的是 `-`。
11. item_effect「## 交出的事項」給本單位的三項：（1）`fd2_equip_item_in_slot` 標頭把 0x80 以上寫成法術書，該紀錄已說明與 inventory_slot 交給第 36 張的是同一件事，本單位不另做；（2）`fd2_compute_equipped_stats_with_item_preview` 的有號跳躍在改寫時對齊，與本單位無關；（3）`fd2_item_command_menu_dispatch` 標頭的 `kind=item[0x15]` 是 `item_effect.player_target_side`，屬於逐函式改寫的標頭更正，本單位不改。三項都不影響本設計。
12. consts_item_use_effect、inventory_slot、base_work_area_geometry 的事項：都是已由該單位認領、本單位只需寫 `-` 或不必處理的紀錄（I:0001bd1e:1、I:0001bdb1:1、I:0001c18a:1、I:0001c19e:1、I:0001b273:1），它們已不在本單位的候選中，不必改。
13. rest_ui_menu_menucfg「## 交出的事項」給本單位的一則（I:0001bcc5:1，status.c 第 703 行的比較與第 697 行的輪詢，依據 0x1781D、0x1782E）：成立，本單位認領（「## 決定」ret:fd2_settings_menu_input_step 列），寫 `MENU_SELECT_CANCELLED`，第 697 行寫 `MENU_SELECT_PENDING`（設計第 15 項）。讀過 callee 0x177FC 全部回傳路徑（0x1781D −1、0x1782E 1、0x17849／0x17862／0x1787B／0x17894 為 0）與呼叫處 0x1BC89 `CALL 0x177fc`、0x1BC8E `MOV ESI,EAX`、0x1BC93 `TEST EAX,EAX`／0x1BC95 `JZ 0x1bc7f`、0x1BCC5 `CMP ESI,-0x1`／0x1BCC8 `JNZ`。本單位不再把這一筆交給 menucfg。
14. rest_ui_menu_promote 對 I:0003181e:1、I:0003183c:1 的處置（promote.c 第 466～472 行）：讀過 0x31816 `CALL 0x31860`／0x3181E `CMP EAX,-0x1`／0x31821 `JZ 0x31829` 與 0x31834 `CALL 0x31860`／0x3183C `CMP EAX,-0x1`／0x3183F `JZ 0x3184a`，比較的都是 callee 0x318A3 寫出的找不到值，與 `INVENTORY_SLOT_NOT_FOUND` 同義。該紀錄現在的版本已在「## 決定」的 ret:fd2_find_inventory_slot_with_item 列（筆數 2）與紀錄對應第 243～244 列認領這兩筆、寫 `INVENTORY_SLOT_NOT_FOUND`，「## 後續事項」第 11、17 項接受本單位的交出事項，「## 套用」第 6 項改第 468、472 行並以本單位為前置單位。所以本單位不認領，以免同一筆有兩個單位認領；結論以 promote 的紀錄對應為準，本單位不改 promote.c。promote.c 第 468 行的比較對象是 `int` 回傳（ui_menu.h 原型），`!= INVENTORY_SLOT_NOT_FOUND` 是 int 與 int 的等值比較，不需 `(uint32)` 轉型。
15. rest_util_misc「## 交出的事項」原先退回本單位的 I:00024b38:1（misc.c 第 84 行，0x24B30 `CALL 0x31860`、0x24B38 `CMP EAX,-0x1`／0x24B3B `JZ 0x24B28`）：成立，同一個找不到值。該紀錄現在的版本在「## 決定」第 80 列與紀錄對應第 93 列自己認領、寫 `INVENTORY_SLOT_NOT_FOUND`，「## 交出的事項」已改為無，並以本單位為前置單位。以它的紀錄對應為準，本單位不認領、不改 misc.c。

16. 審核意見（`equip_preview_stats` 沒有用 `#pragma pack(1)` 包住）：同意，「## 套用」第 1 項的插入段已在 struct 前加 `#pragma pack(1)`、`ASSERT_SIZE` 後加 `#pragma pack()`。版面依據不變：0x2F094 `MOV EDX,[ESP+0x30]` 讀第 3 個參數，0x2F098、0x2F09A、0x2F0A1、0x2F0A8 依序寫 +0x0、+0x4、+0x8、+0xC 四個 dword，大小 0x10。

## 重大翻案

- `fd2_item_command_menu_dispatch` 的函式標頭說回傳 0 是「回到外層行動選單重新選」，其實呼叫者收到 0 是立刻再開一次道具選單，回傳 −1 才回到行動選單（0x1905E `TEST EAX,EAX`／0x19060 `JZ 0x19055`、0x19062 `CMP EAX,-0x1`／0x19065 `JZ 0x18fac`）。

## 交出的事項

- 給 rest_ui_menu_promote：`fd2_find_inventory_slot_with_item` 的找不到值 −1 寫本單位新增的 ui_menu.h `INVENTORY_SLOT_NOT_FOUND`（`enum inventory_slot_search`，有負值成員）；I:0003181e:1、I:0003183c:1 與 promote.c 第 468、472 行由該單位認領與改寫（該紀錄現在的紀錄對應第 243～244 列已認領，見後續事項第 14 項），本單位不認領。名稱在本單位 commit 後才能用。依據：00031816, 0003181e, 00031834, 0003183c, 000318a3。
- 給 rest_util_misc：同上，`fd2_any_char_has_item`（misc.c 第 84 行，I:00024b38:1）的 `!= -1` 寫 `INVENTORY_SLOT_NOT_FOUND`，由該單位認領與改寫（該紀錄現在的紀錄對應第 93 列已認領，見後續事項第 15 項）。依據：00024b30, 00024b38, 000318a3。
- 給編排者：上面兩則都是由對方單位認領、本單位不認領的分工；兩份紀錄都還沒審核通過，若之後對方的審核把這幾筆（I:0003181e:1、I:0003183c:1、I:00024b38:1）改成退回本單位，請編排者定案歸屬，避免沒有單位認領。依據：0003181e, 0003183c, 00024b38。
- 給逐函式改寫（第 36 張）：`fd2_inventory_grid_input_step` 的 ←／→ 判斷在原版是有號比較（0x1BAD7 `CMP [0x53c57],0x4`／0x1BADE `JL`、0x1BB08 `CMP [0x53c57],0x3`／0x1BB0F `JG`），src/ 第 897、904 行把 `data_fd2_ui_menu_cursor_idx` 轉成 `(uint32)` 比較。游標值域 0～7 時結果相同；src/ 為何仍編出有號跳躍未查（推論：待改寫時以編譯結果核對），改寫該函式時對齊號性。依據：0001bad7, 0001bade, 0001bb08, 0001bb0f。

## 套用

src/ 修改只是新增 enum 與一個 struct、改原型的註明與一個參數型別、把字面值換成值相同的常數，以及兩段註解；FD2.EXE 預期逐 byte 不變（`apply.py gate` 判定 identical）。沒有前置單位：用到的 `STATUS_SLIDE_FRAME_COUNT`、`DIALOG_SLIDE_*`、`DIALOG_FRAME_BOTTOM_ROW`、`SCANCODE_*`、`TARGET_RESULT_CANCELLED`、`MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`、`INVENTORY_SLOT_COUNT` 都已在 HEAD。所有 .c 都只 include `fd2.h`，不需新增 include。

1. `src/include/ui_menu.h`：在 HEAD 中已有的 `/* ---- globals ---- */` 這一行之前插入下面這一段（段前段後各留一個空行；與別的單位插在同一行之前的段落順序無關）：

```c
/* Result of fd2_inventory_grid_input_step, one key press in the inventory
 * grid; fd2_inventory_selection_modal_dispatch and
 * fd2_equip_unequip_inventory_menu call it again while it returns
 * INVENTORY_SELECT_PENDING. */
enum inventory_select_result {
    INVENTORY_SELECT_CANCELLED = -1, /* Esc */
    INVENTORY_SELECT_PENDING   = 0,  /* cursor moved, other key, or an item without a use effect where only usable items count */
    INVENTORY_SELECT_CONFIRMED = 1   /* Enter or Space on the slot in data_fd2_ui_menu_cursor_idx */
};

/* Return value of fd2_item_command_menu_dispatch; its caller
 * fd2_player_inline_action_menu_dispatch opens the item menu again on
 * ITEM_MENU_RETRY and goes back to the action menu on ITEM_MENU_CANCELLED. */
enum item_menu_result {
    ITEM_MENU_CANCELLED = -1, /* no item to choose, or Esc in the item menu */
    ITEM_MENU_RETRY     = 0,  /* give, equip or drop done, or the item to use not chosen */
    ITEM_MENU_USED      = 1   /* an item was used: the unit's action is over */
};

/* Return value of fd2_add_item_to_inventory. */
enum inventory_add_result {
    INVENTORY_ADD_FULL = -1, /* all INVENTORY_SLOT_COUNT slots hold an item */
    INVENTORY_ADD_DONE = 1   /* the item is in the first empty slot */
};

/* fd2_find_inventory_slot_with_item returns the slot index of the item, or
 * this value when no occupied slot holds it. */
enum inventory_slot_search {
    INVENTORY_SLOT_NOT_FOUND = -1
};

/* Party status overview (fd2_open_party_status_overview_screen): the
 * fd2_slide_panel_step_* panels slide in over frames 0 ..
 * PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1 and out over the same frames counted
 * down. */
enum party_overview_slide_frame {
    PARTY_OVERVIEW_SLIDE_FRAME_COUNT = 0xC
};

/* Character status screen (fd2_open_char_status_screen): the lower wide
 * panel slides down over frames 0 .. STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1
 * and, with the spell list drawn, back up over the same frames counted down;
 * frame f puts its top row at f * 0x10 + 0x5E. */
enum status_lower_panel_slide {
    STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT = 7
};

/* Stats fd2_compute_equipped_stats_with_item_preview writes: the unit's
 * attack, defense, hit and evasion as if the previewed item replaced the
 * equipped item of its class (weapon or armor). */
#pragma pack(1)
typedef struct {
    int32 ap;     /* +0x0 */
    int32 dp;     /* +0x4 */
    int32 hit;    /* +0x8 */
    int32 evade;  /* +0xC */
} equip_preview_stats;
ASSERT_OFFSET(equip_preview_stats, ap, 0x0);
ASSERT_OFFSET(equip_preview_stats, dp, 0x4);
ASSERT_OFFSET(equip_preview_stats, hit, 0x8);
ASSERT_OFFSET(equip_preview_stats, evade, 0xC);
ASSERT_SIZE(equip_preview_stats, 0x10);
#pragma pack()
```

2. `src/include/ui_menu.h` 的 `/* ---- src/ui_menu/status.c ---- */` 原型（逐行替換，其他行不動）：
   - `int fd2_item_command_menu_dispatch(uint32 char_idx);` → `int /* enum item_menu_result */ fd2_item_command_menu_dispatch(uint32 char_idx);`
   - `int fd2_inventory_grid_input_step(uint32 char_idx, uint32 gate_flag);` → `int /* enum inventory_select_result */ fd2_inventory_grid_input_step(uint32 char_idx, uint32 gate_flag);`
   - `void fd2_compute_equipped_stats_with_item_preview(uint32 char_idx, uint32 item_id, uint32 stats_out_ptr);` → `void fd2_compute_equipped_stats_with_item_preview(uint32 char_idx, uint32 item_id, equip_preview_stats *stats_out);`
   - `int fd2_add_item_to_inventory(uint32 char_idx, uint32 item_id);` → `int /* enum inventory_add_result */ fd2_add_item_to_inventory(uint32 char_idx, uint32 item_id);`

3. `src/ui_menu/status.c`（行號是 HEAD 的行號，每項寫出換前與換後的整行；縮排照原行）：
   - 第 15 行 ` * Output: 4 int32 at stats_out_ptr: [AP, DP, hit, evade].` → ` * Output: *stats_out (equip_preview_stats: AP, DP, hit, evade).`
   - 第 24～26 行的定義改成（第 24、25 行不變，只改第 26 行）：`                                                   uint32 stats_out_ptr)` → `                                                   equip_preview_stats *stats_out)`
   - 第 51 行 `    for (slot_iter = 0; (int)slot_iter < 8; slot_iter++) {` → `    for (slot_iter = 0; (int)slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {`
   - 第 66～69 行改成四行：`    stats_out->ap = (int32)ap;`、`    stats_out->dp = (int32)dp;`、`    stats_out->hit = (int32)dx;`、`    stats_out->evade = (int32)stat4;`
   - 第 132 行 `    for (slot_iter = 0; (int)slot_iter < 8; slot_iter++) {` → `    for (slot_iter = 0; (int)slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {`
   - 第 167 行同上（`    for (slot_iter = 0; (int)slot_iter < 8; slot_iter++) {` → `    for (slot_iter = 0; (int)slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {`）。
   - 第 171 行 `            return 1;` → `            return INVENTORY_ADD_DONE;`
   - 第 174 行 `    return -1;` → `    return INVENTORY_ADD_FULL;`
   - 第 219 行 `    for (frame_iter = 0xb; frame_iter >= 0; frame_iter--) {` → `    for (frame_iter = STATUS_SLIDE_FRAME_COUNT - 1; frame_iter >= 0; frame_iter--) {`
   - 第 220 行 `        if (frame_iter == 0xb || frame_iter == 5) {` → `        if (frame_iter == STATUS_SLIDE_FRAME_COUNT - 1 || frame_iter == 5) {`
   - 第 279 行 `        for (intro_iter = 0; (int)intro_iter < 7; intro_iter++) {` → `        for (intro_iter = 0; (int)intro_iter < (int)STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT; intro_iter++) {`
   - 第 315 行 `        for (outro_back_iter = 6; outro_back_iter >= 0; outro_back_iter--) {` → `        for (outro_back_iter = STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1; outro_back_iter >= 0; outro_back_iter--) {`
   - 第 334 行 `    for (outro_iter = 0; (int)outro_iter < 0xc; outro_iter++) {` → `    for (outro_iter = 0; (int)outro_iter < (int)STATUS_SLIDE_FRAME_COUNT; outro_iter++) {`
   - 第 380 行 `    for (frame_iter = 1; (int)frame_iter < 6; frame_iter++) {` → `    for (frame_iter = 1; (int)frame_iter < (int)DIALOG_SLIDE_OUT_FRAME_END; frame_iter++) {`
   - 第 381 行 `        fd2_slide_panel_down_step(frame_iter * 0xd + 0x70,` → `        fd2_slide_panel_down_step(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,`
   - 第 465 行 `    for (frame_iter = 0; frame_iter < 0xc; frame_iter++) {` → `    for (frame_iter = 0; frame_iter < (int)PARTY_OVERVIEW_SLIDE_FRAME_COUNT; frame_iter++) {`
   - 第 496 行 `    for (frame_idx = 0xb; frame_idx >= 0; frame_idx--) {` → `    for (frame_idx = PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1; frame_idx >= 0; frame_idx--) {`
   - 第 579 行 `    } while (input_result == 0);` → `    } while (input_result == (uint32)INVENTORY_SELECT_PENDING);`
   - 第 581 行 `    for (outro_iter = 0; (int)outro_iter < 0xc; outro_iter++) {` → `    for (outro_iter = 0; (int)outro_iter < (int)STATUS_SLIDE_FRAME_COUNT; outro_iter++) {`
   - 第 595 行 `    return input_result != 0xffffffff;` → `    return input_result != (uint32)INVENTORY_SELECT_CANCELLED;`
   - 第 639～640 行 ` * Returns: 1 = action committed (turn used), 0 = re-prompt the outer inline` 與 ` * menu, -1 = no items (menu not opened) or outer menu cancelled.` 改成兩行 ` * Returns an enum item_menu_result: ITEM_MENU_USED (turn used), ITEM_MENU_RETRY` 與 ` * (the caller opens this menu again), ITEM_MENU_CANCELLED (no items, or Esc).`
   - 第 684 行 `        return -1;` → `        return ITEM_MENU_CANCELLED;`
   - 第 697 行 `    } while (input_result == 0);` → `    } while (input_result == MENU_SELECT_PENDING);`
   - 第 703 行 `    if (input_result == -1) {` → `    if (input_result == MENU_SELECT_CANCELLED) {`
   - 第 704 行 `        return -1;` → `        return ITEM_MENU_CANCELLED;`
   - 第 712 行 `                return 0;` → `                return ITEM_MENU_RETRY;`
   - 第 741 行 `                    target_result = -1;` → `                    target_result = TARGET_RESULT_CANCELLED;`
   - 第 743 行 `                if (target_result != -1) {` → `                if (target_result != TARGET_RESULT_CANCELLED) {`
   - 第 747 行同上（`                if (target_result != -1) {` → `                if (target_result != TARGET_RESULT_CANCELLED) {`）。
   - 第 758 行 `            if (target_result != -1) {` → `            if (target_result != TARGET_RESULT_CANCELLED) {`
   - 第 763 行 `                return 1;` → `                return ITEM_MENU_USED;`
   - 第 775 行 `            return 0;` → `            return ITEM_MENU_RETRY;`
   - 第 782 行 `        return 0;` → `        return ITEM_MENU_RETRY;`
   - 第 796 行 `        if (give_target_result != -1) {` → `        if (give_target_result != TARGET_RESULT_CANCELLED) {`
   - 第 801 行 `            if (add_result == -1) {` → `            if (add_result == INVENTORY_ADD_FULL) {`
   - 第 824 行 `    return 0;` → `    return ITEM_MENU_RETRY;`
   - 第 870 行 `    for (slot_iter = 0; (int)slot_iter < 8; slot_iter++) {` → `    for (slot_iter = 0; (int)slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {`
   - 第 878 行 `    if (scancode == 0x48) {` → `    if (scancode == SCANCODE_UP) {`
   - 第 883、892、901、909、917、926 行的 `return 0;`（縮排照原行）→ `return INVENTORY_SELECT_PENDING;`
   - 第 887 行 `    } else if (scancode == 0x50) {` → `    } else if (scancode == SCANCODE_DOWN) {`
   - 第 896 行 `    } else if (scancode == 0x4b) {` → `    } else if (scancode == SCANCODE_LEFT) {`
   - 第 903 行 `    } else if (scancode == 0x4d) {` → `    } else if (scancode == SCANCODE_RIGHT) {`
   - 第 912 行 `        if (scancode == 0x1c || scancode == 0x39) {` → `        if (scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE) {`
   - 第 920 行 `            return 1;` → `            return INVENTORY_SELECT_CONFIRMED;`
   - 第 922 行 `        if (scancode == 1) {` → `        if (scancode == SCANCODE_ESC) {`
   - 第 923 行 `            return -1;` → `            return INVENTORY_SELECT_CANCELLED;`
   - 第 897、900、904、905、908 行的 `3`、`4` 不動（設計第 10 項）。
   - 第 982 行 `        } while (input_result == 0);` → `        } while (input_result == (uint32)INVENTORY_SELECT_PENDING);`
   - 第 987 行 `        if (input_result == 0xffffffff) {` → `        if (input_result == (uint32)INVENTORY_SELECT_CANCELLED) {`
   - 第 1007 行 `    for (outro_iter = 0; (int)outro_iter < 0xc; outro_iter++) {` → `    for (outro_iter = 0; (int)outro_iter < (int)STATUS_SLIDE_FRAME_COUNT; outro_iter++) {`
   - 第 1062 行 `    for (scan_iter = 0; (int)scan_iter < 8; scan_iter++) {` → `    for (scan_iter = 0; (int)scan_iter < (int)INVENTORY_SLOT_COUNT; scan_iter++) {`
   - 第 1107 行 `            && fd2_add_item_to_inventory(char_idx, item_id) != -1) {` → `            && fd2_add_item_to_inventory(char_idx, item_id) != INVENTORY_ADD_FULL) {`
   - 第 1143 行 `        if (sel == -1) {` → `        if (sel == MENU_SELECT_CANCELLED) {`
   - 第 1190 行 `    return -1;` → `    return INVENTORY_SLOT_NOT_FOUND;`

4. `src/gfx/rndmenu.c` 第 526 行 `            char_idx, item_id, (uint32)preview);` → `            char_idx, item_id, (equip_preview_stats *)preview);`（第 491 行的 `uint32 preview[4];` 不動）。
5. `src/battle/btl_turn.c` 第 728 行 `            if (add_result == -1) {` → `            if (add_result == INVENTORY_ADD_FULL) {`
6. `src/field/chend2.c` 第 217 行 `            if (fd2_find_inventory_slot_with_item(slot, item_id) != -1) {` → `            if (fd2_find_inventory_slot_with_item(slot, item_id) != INVENTORY_SLOT_NOT_FOUND) {`；第 227 行 `                if (slot_idx != -1) {` → `                if (slot_idx != INVENTORY_SLOT_NOT_FOUND) {`
7. `src/field/chevt2.c` 第 670 行 `    if (slot == 0xFFFFFFFF) {` → `    if (slot == (uint32)INVENTORY_SLOT_NOT_FOUND) {`
8. `src/ui_menu/menu.c`：以第 606～608 行三行定位（`            input_result = fd2_item_command_menu_dispatch(char_idx);`、`        } while (input_result == 0);`、`        if (input_result == -1) {`），只改後兩行：`        } while (input_result == ITEM_MENU_RETRY);`、`        if (input_result == ITEM_MENU_CANCELLED) {`。第 609 行由 rest_ui_menu_menu 換，本單位不動。
9. `src/ui_menu/menufld.c` 第 103 行 `        if (add_result == -1) {` → `        if (add_result == INVENTORY_ADD_FULL) {`
10. tests/ 沒有要改的地方（沒有測試原始碼引用這些函式或字面）。

### 手動

- Ghidra `fd2_compute_equipped_stats_with_item_preview`（0x2EFB7）的第 3 個參數 `stats_out_ptr`（`uint`，Stack[0xc]:4）改名為 `stats_out`，型別改成 `/fd2/ui_menu/equip_preview_stats *`（4 byte 指標，storage 不變）；`ghidra_apply.py` 只套用 enum 註明的參數，不改這個參數。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_add_item_to_inventory | 0xffffffff | 4 | INVENTORY_ADD_FULL | 0001bbb5, 0001bbd5, 0001c261, 0001bf3b, 0001acd4 | 背包 8 格都有道具時的回傳值與呼叫者的比較 |
| ret:fd2_find_inventory_slot_with_item | 0xffffffff | 4 | INVENTORY_SLOT_NOT_FOUND | 00031883, 0003188c, 000318a3, 000241c5, 00024211, 00035705 | 背包中找不到道具的回傳值與呼叫者的比較 |
| ret:fd2_wait_for_action_target_input | 0xffffffff | 4 | TARGET_RESULT_CANCELLED | 0001bd5c, 0001bdde, 0001bde3, 0001bdfa, 0001bdfc, 0001bee0, 0001bf15 | 目標選取按 Esc 取消（rest_input_input 定義） |
| m:g:data_fd2_ui_menu_cursor_idx | 0x4 | 3 | 4 | 0001baf8, 0001bb34, 0001872b | 背包格每欄 4 格（fd2_inventory_grid_input_step 0x1BAF8 的 `-= 4`、0x1BB34 的 `+= 4`），與 rest_gfx_rndstat 對同一版面保留字面一致；本組 3 名成員中 I:0001bad7:1 是比較 `data_fd2_ui_menu_cursor_idx >= 4`，列在個別決定（筆數照 groups.tsv 的成員數，unit.py 以成員總數核對） |
| ret:fd2_inventory_grid_input_step | 0xffffffff | 3 | INVENTORY_SELECT_CANCELLED | 0001bb78, 0001bb7d, 0001b9d1, 0001c044 | 背包格選取按 Esc 取消 |
| local:fd2_open_status_screen_with_slide_in:frame_iter | 0xb | 2 | STATUS_SLIDE_FRAME_COUNT - 1 | 00017ea3, 00017ec6, 00017eca | 狀態畫面滑入的起始畫格 |
| local:fd2_add_item_to_inventory:slot_iter | 0x8 | 1 | INVENTORY_SLOT_COUNT | 0001bbad, 0001bbb2, 0001bbb5 | 背包格數，有號比較寫成 (int)INVENTORY_SLOT_COUNT |
| local:fd2_close_battle_dialog_with_slide_out:frame_iter | 0x6 | 1 | DIALOG_SLIDE_OUT_FRAME_END | 000196d6, 000196f9, 000196fc | 對話框列帶滑出的畫格上界，與 dialog.c 同一寫法 |
| local:fd2_close_battle_dialog_with_slide_out:frame_iter | 0xd | 1 | DIALOG_SLIDE_ROWS_PER_FRAME | 000196e9 | 對話框列帶每格下移列數 |
| local:fd2_close_battle_dialog_with_slide_out:frame_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 000196ec | 對話框列帶在畫面下方的頂列 |
| local:fd2_compute_equipped_stats_with_item_preview:slot_iter | 0x8 | 1 | INVENTORY_SLOT_COUNT | 0002f02b, 0002f030, 0002f033 | 背包格數 |
| local:fd2_count_occupied_inventory_slots:slot_iter | 0x8 | 1 | INVENTORY_SLOT_COUNT | 0001b8c9, 0001b8ce, 0001b8d1 | 背包格數 |
| local:fd2_equip_item_in_slot:scan_iter | 0x8 | 1 | INVENTORY_SLOT_COUNT | 0001c173, 0001c178, 0001c17b | 背包格數 |
| local:fd2_equip_unequip_inventory_menu:frame_idx | 0xb | 1 | STATUS_SLIDE_FRAME_COUNT - 1 | 0001c0d9, 0001c0f9, 0001c0fc | 狀態畫面滑出迴圈 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1`（`CMP EBX,0xb`／有號 `JLE`） |
| local:fd2_inventory_grid_input_step:active_count | 0x4 | 1 | 4 | 0001bb15, 0001bb18, 0001bb1e | 背包格每欄 4 格，保留字面（設計第 10 項） |
| local:fd2_inventory_grid_input_step:saved_iter | 0x8 | 1 | INVENTORY_SLOT_COUNT | 0001ba1a, 0001ba1f, 0001ba22 | 背包格數 |
| local:fd2_inventory_selection_modal_dispatch:outro_iter | 0xb | 1 | STATUS_SLIDE_FRAME_COUNT - 1 | 0001b96a, 0001b98a, 0001b98d | 狀態畫面滑出迴圈 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1`（`CMP EBX,0xb`／有號 `JLE`） |
| local:fd2_item_command_menu_dispatch:local_EAX_376\|ret:fd2_wait_for_action_target_input\|ret:fd2_wait_for_action_target_input | 0xffffffff | 1 | TARGET_RESULT_CANCELLED | 0001bd5c, 0001bdb4, 0001bdfa, 0001be32, 0001be35 | 目標選取結果（第一次或傳送目的格）是取消 |
| local:fd2_open_char_status_screen:frame_idx | 0xb | 1 | STATUS_SLIDE_FRAME_COUNT - 1 | 00017cee, 00017d0e, 00017d11 | 狀態畫面滑出迴圈 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1`（`CMP EBX,0xb`／有號 `JG` 離開） |
| local:fd2_open_char_status_screen:iVar1 | 0x4 | 1 | 0x10 | 00017cb6, 00017cb8, 00017cbb | 下方面板每畫格列位移 0x10 的 SHL 4，與 params_anim_aniwalk 一致保留字面 |
| local:fd2_open_char_status_screen:iVar1 | 0x6 | 1 | STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1 | 00017c5e, 00017ce0, 00017ce2 | 下方面板滑上的起始畫格 |
| local:fd2_open_char_status_screen:iVar1 | 0x5e | 1 | 0x5E | 00017cbb, 00017c2a | 下方面板停住的列（畫面座標），保留字面 |
| local:fd2_open_char_status_screen:intro_iter | 0x4 | 1 | 0x10 | 00017b8b, 00017b8d, 00017b90 | 下方面板每畫格列位移 0x10 的 SHL 4，保留字面 |
| local:fd2_open_char_status_screen:intro_iter | 0x6 | 1 | STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1 | 00017b36, 00017bb4, 00017bb5, 00017bb8 | 下方面板滑下迴圈 `frame <= (int)STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1`（`CMP EBX,0x6`／有號 `JLE`） |
| local:fd2_open_char_status_screen:intro_iter | 0x5e | 1 | 0x5E | 00017b90, 00017c2a | 下方面板停住的列（畫面座標），保留字面 |
| local:fd2_open_party_status_overview_screen:frame_idx | 0xb | 1 | PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1 | 0001b38e, 0001b3ea | 隊伍狀態總覽滑出的起始畫格 |
| local:fd2_open_party_status_overview_screen:frame_iter_or_tick | 0xc | 1 | PARTY_OVERVIEW_SLIDE_FRAME_COUNT | 0001b2e8, 0001b2e9, 0001b2ec | 隊伍狀態總覽滑入的畫格數 |
| ret:fd2_inventory_grid_input_step | 0x1 | 1 | INVENTORY_SELECT_CONFIRMED | 0001bb3f, 0001bb44, 0001bb50 | 確認鍵選定 |
| ret:fd2_item_command_menu_dispatch | 0x1 | 1 | ITEM_MENU_USED | 0001be56, 0001906b | 使用道具完成、行動結束 |
| ret:fd2_item_command_menu_dispatch | 0xffffffff | 1 | ITEM_MENU_CANCELLED | 0001bc1a, 0001bc1e, 00019062, 00019065 | 沒有道具，回到行動選單 |
| ret:fd2_party_roster_single_select_loop | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 0002ffc3, 0002ffd0, 0002ffd3 | 名單選取按 Esc（rest_ui_menu_chintro 定義） |
| ret:fd2_settings_menu_input_step | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 0001781d, 0001bc89, 0001bc8e, 0001bcc5, 0001bcc8 | 十字選單按 Esc（callee 結果碼是 enum menu_select_result，rest_ui_menu_menucfg 交給本單位） |
| ret:fd2_wait_for_input_dialog_with_blink | 0x1 | 1 | SCANCODE_ESC | 0001bb78 | 掃描碼 Esc |
| ret:fd2_wait_for_input_dialog_with_blink | 0x1c | 1 | SCANCODE_ENTER | 0001bb3f | 掃描碼 Enter |
| ret:fd2_wait_for_input_dialog_with_blink | 0x39 | 1 | SCANCODE_SPACE | 0001bb44 | 掃描碼空白鍵 |
| ret:fd2_wait_for_input_dialog_with_blink | 0x48 | 1 | SCANCODE_UP | 0001ba3d | 掃描碼 ↑ |
| ret:fd2_wait_for_input_dialog_with_blink | 0x4b | 1 | SCANCODE_LEFT | 0001bad2 | 掃描碼 ← |
| ret:fd2_wait_for_input_dialog_with_blink | 0x4d | 1 | SCANCODE_RIGHT | 0001bb03 | 掃描碼 → |
| ret:fd2_wait_for_input_dialog_with_blink | 0x50 | 1 | SCANCODE_DOWN | 0001ba86 | 掃描碼 ↓ |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0002f098:W | equip_preview_stats.ap | 0x2F094 讀第 3 個參數、0x2F098 寫 AP 合計 |
| M:0002f09a:W | equip_preview_stats.dp | 0x2F09A 寫 EBP 的 DP 合計 |
| M:0002f0a1:W | equip_preview_stats.hit | 0x2F0A1 寫命中合計（base_dx 加道具 ht） |
| M:0002f0a8:W | equip_preview_stats.evade | 0x2F0A8 寫閃避合計（base_dx 加道具 ev） |
| I:00030009:1 | MENU_SELECT_CANCELLED | 0x30009 `CMP ESI,-0x1`：ESI 是同一個名單選取回傳值（0x2FFC3），`do`-`while` 的迴圈條件 |
| I:0001bbce:1 | INVENTORY_ADD_DONE | 0x1BBCE `MOV EAX,0x1`：放入成功的回傳值；本設計把第 171 行的字面換成名稱 |
| I:00019062:1 | ITEM_MENU_CANCELLED | 0x19062 `CMP EAX,-0x1`／0x19065 `JZ 0x18fac`：rest_ui_menu_menu 退回，callee 的結果碼 |
| I:00019241:1 | INVENTORY_ADD_FULL | 0x19239 `CALL 0x1bb8c` 後 0x19241 `CMP EAX,-0x1`：rest_ui_menu_menufld 退回，背包已滿 |
| I:0001bad7:1 | 4 | 背包格每欄 4 格，保留字面：`data_fd2_ui_menu_cursor_idx >= 4`（游標在第二欄才能往左）是 asm 0x1BAD7 `CMP [0x53c57],0x4`／0x1BADE `JL`（有號，游標是 `int32`） |
| I:0001bb08:1 | 3 | 背包格每欄 4 格，保留字面：`data_fd2_ui_menu_cursor_idx <= 3`（游標在第一欄才能往右）是 asm 0x1BB08 `CMP [0x53c57],0x3`／0x1BB0F `JG`（有號，游標是 `int32`） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00017b8d:1 | 0x10 | 下方面板每畫格列位移 0x10 的 SHL 4，保留字面 |
| I:00017b90:1 | 0x5E | 下方面板停住的列（畫面座標），保留字面 |
| I:00017bb5:1 | STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1 | 下方面板滑下迴圈 `frame <= (int)STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1`（`CMP EBX,0x6`／有號 `JLE`） |
| I:00017c5e:1 | STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1 | 下方面板滑上的起始畫格 |
| I:00017cb8:1 | 0x10 | 下方面板每畫格列位移 0x10 的 SHL 4，與 params_anim_aniwalk 一致保留字面 |
| I:00017cbb:1 | 0x5E | 下方面板停住的列（畫面座標），保留字面 |
| I:00017d0e:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 狀態畫面滑出迴圈 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1`（`CMP EBX,0xb`／有號 `JG` 離開） |
| I:00017ea3:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 狀態畫面滑入的起始畫格 |
| I:00017eca:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 狀態畫面滑入的起始畫格 |
| I:00019062:1 | ITEM_MENU_CANCELLED | 0x19062 `CMP EAX,-0x1`／0x19065 `JZ 0x18fac`：rest_ui_menu_menu 退回，callee 的結果碼 |
| I:00019241:1 | INVENTORY_ADD_FULL | 0x19239 `CALL 0x1bb8c` 後 0x19241 `CMP EAX,-0x1`：rest_ui_menu_menufld 退回，背包已滿 |
| I:000196e9:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 對話框列帶每格下移列數 |
| I:000196ec:1 | DIALOG_FRAME_BOTTOM_ROW | 對話框列帶在畫面下方的頂列 |
| I:000196f9:1 | DIALOG_SLIDE_OUT_FRAME_END | 對話框列帶滑出的畫格上界，與 dialog.c 同一寫法 |
| I:0001acd4:1 | INVENTORY_ADD_FULL | 背包 8 格都有道具時的回傳值與呼叫者的比較 |
| I:0001b2e9:1 | PARTY_OVERVIEW_SLIDE_FRAME_COUNT | 隊伍狀態總覽滑入的畫格數 |
| I:0001b38e:1 | PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1 | 隊伍狀態總覽滑出的起始畫格 |
| I:0001b8ce:1 | INVENTORY_SLOT_COUNT | 背包格數 |
| I:0001b98a:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 狀態畫面滑出迴圈 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1`（`CMP EBX,0xb`／有號 `JLE`） |
| I:0001b9d1:1 | INVENTORY_SELECT_CANCELLED | 背包格選取按 Esc 取消 |
| I:0001ba1f:1 | INVENTORY_SLOT_COUNT | 背包格數 |
| I:0001ba3d:1 | SCANCODE_UP | 掃描碼 ↑ |
| I:0001ba86:1 | SCANCODE_DOWN | 掃描碼 ↓ |
| I:0001bad2:1 | SCANCODE_LEFT | 掃描碼 ← |
| I:0001bad7:1 | 4 | 背包格每欄 4 格，保留字面：`data_fd2_ui_menu_cursor_idx >= 4`（游標在第二欄才能往左）是 asm 0x1BAD7 `CMP [0x53c57],0x4`／0x1BADE `JL`（有號，游標是 `int32`） |
| I:0001baf8:1 | 4 | 背包格每欄 4 格（fd2_inventory_grid_input_step 0x1BAF8 的 `-= 4`、0x1BB34 的 `+= 4`），與 rest_gfx_rndstat 對同一版面保留字面一致；本組 3 名成員中 I:0001bad7:1 是比較 `data_fd2_ui_menu_cursor_idx >= 4`，列在個別決定（筆數照 groups.tsv 的成員數，unit.py 以成員總數核對） |
| I:0001bb03:1 | SCANCODE_RIGHT | 掃描碼 → |
| I:0001bb08:1 | 3 | 背包格每欄 4 格，保留字面：`data_fd2_ui_menu_cursor_idx <= 3`（游標在第一欄才能往右）是 asm 0x1BB08 `CMP [0x53c57],0x3`／0x1BB0F `JG`（有號，游標是 `int32`） |
| I:0001bb15:1 | 4 | 背包格每欄 4 格，保留字面（設計第 10 項） |
| I:0001bb34:1 | 4 | 背包格每欄 4 格（fd2_inventory_grid_input_step 0x1BAF8 的 `-= 4`、0x1BB34 的 `+= 4`），與 rest_gfx_rndstat 對同一版面保留字面一致；本組 3 名成員中 I:0001bad7:1 是比較 `data_fd2_ui_menu_cursor_idx >= 4`，列在個別決定（筆數照 groups.tsv 的成員數，unit.py 以成員總數核對） |
| I:0001bb3f:1 | SCANCODE_ENTER | 掃描碼 Enter |
| I:0001bb44:1 | SCANCODE_SPACE | 掃描碼空白鍵 |
| I:0001bb50:1 | INVENTORY_SELECT_CONFIRMED | 確認鍵選定 |
| I:0001bb78:1 | SCANCODE_ESC | 掃描碼 Esc |
| I:0001bb7d:1 | INVENTORY_SELECT_CANCELLED | 背包格選取按 Esc 取消 |
| I:0001bbb2:1 | INVENTORY_SLOT_COUNT | 背包格數，有號比較寫成 (int)INVENTORY_SLOT_COUNT |
| I:0001bbce:1 | INVENTORY_ADD_DONE | 0x1BBCE `MOV EAX,0x1`：放入成功的回傳值；本設計把第 171 行的字面換成名稱 |
| I:0001bbd5:1 | INVENTORY_ADD_FULL | 背包 8 格都有道具時的回傳值與呼叫者的比較 |
| I:0001bc1e:1 | ITEM_MENU_CANCELLED | 沒有道具，回到行動選單 |
| I:0001bcc5:1 | MENU_SELECT_CANCELLED | 十字選單按 Esc（callee 結果碼是 enum menu_select_result，rest_ui_menu_menucfg 交給本單位） |
| I:0001bdde:1 | TARGET_RESULT_CANCELLED | 目標選取按 Esc 取消（rest_input_input 定義） |
| I:0001bde3:1 | TARGET_RESULT_CANCELLED | 目標選取按 Esc 取消（rest_input_input 定義） |
| I:0001bdfc:1 | TARGET_RESULT_CANCELLED | 目標選取按 Esc 取消（rest_input_input 定義） |
| I:0001be32:1 | TARGET_RESULT_CANCELLED | 目標選取結果（第一次或傳送目的格）是取消 |
| I:0001be56:1 | ITEM_MENU_USED | 使用道具完成、行動結束 |
| I:0001bf15:1 | TARGET_RESULT_CANCELLED | 目標選取按 Esc 取消（rest_input_input 定義） |
| I:0001bf3b:1 | INVENTORY_ADD_FULL | 背包 8 格都有道具時的回傳值與呼叫者的比較 |
| I:0001c044:1 | INVENTORY_SELECT_CANCELLED | 背包格選取按 Esc 取消 |
| I:0001c0f9:1 | STATUS_SLIDE_FRAME_COUNT - 1 | 狀態畫面滑出迴圈 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1`（`CMP EBX,0xb`／有號 `JLE`） |
| I:0001c178:1 | INVENTORY_SLOT_COUNT | 背包格數 |
| I:0001c261:1 | INVENTORY_ADD_FULL | 背包 8 格都有道具時的回傳值與呼叫者的比較 |
| I:000241c5:1 | INVENTORY_SLOT_NOT_FOUND | 背包中找不到道具的回傳值與呼叫者的比較 |
| I:00024211:1 | INVENTORY_SLOT_NOT_FOUND | 背包中找不到道具的回傳值與呼叫者的比較 |
| I:0002f030:1 | INVENTORY_SLOT_COUNT | 背包格數 |
| M:0002f098:W | equip_preview_stats.ap | 0x2F094 讀第 3 個參數、0x2F098 寫 AP 合計 |
| M:0002f09a:W | equip_preview_stats.dp | 0x2F09A 寫 EBP 的 DP 合計 |
| M:0002f0a1:W | equip_preview_stats.hit | 0x2F0A1 寫命中合計（base_dx 加道具 ht） |
| M:0002f0a8:W | equip_preview_stats.evade | 0x2F0A8 寫閃避合計（base_dx 加道具 ev） |
| I:0002ffd0:1 | MENU_SELECT_CANCELLED | 名單選取按 Esc（rest_ui_menu_chintro 定義） |
| I:00030009:1 | MENU_SELECT_CANCELLED | 0x30009 `CMP ESI,-0x1`：ESI 是同一個名單選取回傳值（0x2FFC3），`do`-`while` 的迴圈條件 |
| I:000318a3:1 | INVENTORY_SLOT_NOT_FOUND | 背包中找不到道具的回傳值與呼叫者的比較 |
| I:00035705:1 | INVENTORY_SLOT_NOT_FOUND | 背包中找不到道具的回傳值與呼叫者的比較 |
