# fd2_field_command_menu_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00016f55-00016f81 | src/ui_menu/menu.c:49-61 | 行為相同 | 入口 `PUSH 0x54`／`CALL 0x36CD7` 是編譯器的堆疊探測；保存 EBX、ESI、EDI 後 `SUB ESP,0x20`。框架 [ESP]～[ESP+0xF] 是區域陣列 `sprite_groups`，以 0x51E9F 的 16 byte（7、5、6、4）為初值；[ESP+0x10]～[ESP+0x1F] 是 `slot_disabled`，以 0x53EF2 的 16 byte（全 0）為初值；兩段都是 `MOV ECX,4`（`MENU_SLOT_COUNT`）加 `REP MOVSD`，排在第一個呼叫之前，重建版的來源 fixup 指向 menu.c 自己放區域陣列初值的資料段。之後本函式不再讀寫這兩個陣列，只把位址交給 callee，所以 `slot_disabled` 4 項恆為 0。沒有參數，回傳 `enum field_command_result`（EAX）。原版的結尾在 0x16FD8（回傳 1）／0x16FDD（回傳 EAX），fd2_field_menu_status_save_load_quit_dispatch 也跳進這段結尾，0x1716F 的取消區塊也被它借用；src/ 把兩個函式放在不同的檔，重建版各有自己的結尾與取消區塊，是檔案分法造成的版面差別，執行的指令與副作用相同 |
| 00016f83-00016f9c | src/ui_menu/menu.c:62-63 | 行為相同 | 游標 0x53C57（`data_fd2_ui_menu_cursor_idx`）寫 0（`MENU_SLOT_UP`）；推入 `slot_disabled`（[ESP+0x10]）再推入 `sprite_groups`（推了 4 byte 後的 [ESP+4]），呼叫 fd2_open_settings_dialog_with_slide（0x1741C），cdecl 呼叫者清除 8 byte |
| 00016f9f-00016fb5 | src/ui_menu/menu.c:64-67 | 行為相同 | 同樣兩個參數呼叫 fd2_settings_menu_input_step（0x177FC），回傳存進 EBX（`input_result`）；`TEST EAX,EAX`／`JE` 在回傳 0（`MENU_SELECT_PENDING`）時重跑，迴圈至少執行一次 |
| 00016fb7-00016fd0 | src/ui_menu/menu.c:68-69 | 行為相同 | 同樣兩個參數呼叫 fd2_close_settings_dialog_with_slide（0x176B4），再以 0 呼叫 fd2_composite_battle_frame（0x11CAC） |
| 00016fd3-00016fe3 | src/ui_menu/menu.c:71-73 | 行為相同 | `CMP EBX,-1`（`MENU_SELECT_CANCELLED`）相等時 EAX=1（`FIELD_COMMAND_CLOSED`）落入共用結尾 `ADD ESP,0x20`、還原 EDI、ESI、EBX、`RET` |
| 00016fe4-00016ff2 | src/ui_menu/menu.c:75-77 | 行為相同 | 游標等於 0（`MENU_SLOT_UP`）時呼叫 fd2_field_menu_status_save_load_quit_dispatch（0x19DF7），`JMP 0x16FDD` 把它的 EAX 原樣回傳 |
| 00016ff4-0001703a | src/ui_menu/menu.c:79-86 | 行為相同 | 游標等於 1（`MENU_SLOT_LEFT`）時，以 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）第 0 個角色的 +7 byte（`form_id`，零擴展）呼叫 fd2_dialog_open_speaker_portrait（0x1956B）；fd2_display_dialog_scene（0x15F84）9 個參數由右而左是 1、0x13、0x4A、0x4C、0xCD、0x140、0xA9F23（第 127 列第 99 行）、0x1A1（`GAME_TEXT_MARCH_PROMPT`）、0x53A7D 的文字指標，呼叫者清除 0x24 byte；不是 1 時 `JNE 0x171B0` |
| 0001703d-0001704e | src/ui_menu/menu.c:87-89 | 行為相同 | 以 0 呼叫 fd2_paint_portrait_to_dialog_area（0x16559）；fd2_dialog_yes_no_prompt_loop（0x19953）的回傳存進 EBX（`dialog_result`）；呼叫 fd2_animate_dialog_page_advance_collapse（0x197E5） |
| 00017053-00017063 | src/ui_menu/menu.c:91-92, 132 | 行為相同 | `dialog_result` 不等於 1（`DIALOG_PROMPT_CONFIRMED`）或游標不等於 0（`DIALOG_CHOICE_YES`）時跳到 0x1716F 的取消訊息；`&&` 的短路順序相同 |
| 00017069-0001709f | src/ui_menu/menu.c:93-99 | 行為相同 | 第 9 個參數推入 EBX（此時已確定是 1），其餘同前、輸出位址 0xAB6E3（第 146 列第 99 行）、頁 0x1A2（`GAME_TEXT_MARCH_REPLY`）；`delay(200)`（0x375B2）；fd2_close_battle_dialog_with_slide_out（0x196CB） |
| 000170a4-000170c3 | src/ui_menu/menu.c:100-104 | 行為相同 | 游標格座標 0x53AB1、0x53AB5 先存進 ESI（`cursor_world_x`）、EDI（`cursor_world_y`）；0x51A83（`data_fd2_battle_cursor_overlay_mode`）寫 dword 0（`CURSOR_OVERLAY_NONE`），0x51AAC（`data_fd2_ui_play_active_flag`）寫 byte 0；EBX（`char_idx`）= 0 後跳到條件 |
| 000170c5-000170cc | src/ui_menu/menu.c:104-106 | 行為相同 | `INC EBX`；`CMP EBX,[0x53BEB]`／`JGE` 是有號比較，與 `(int)char_idx < (int)data_fd2_battle_runtime_char_count` 相同；角色數為 0 時迴圈 0 次 |
| 000170d2-000170f1 | src/ui_menu/menu.c:107-109 | 行為相同 | `char_idx * 0x50`（`SHL 2`、加自己、`SHL 4`）加陣列指標得 `pchar`；`TEST byte [EAX+5],0x85`（`CHARFLAG_DEAD`、`CHARFLAG_CANNOT_ACT`、`CHARFLAG_ACTED`）非 0 時跳到下一圈；+6 byte（`team`，零擴展）不等於 2（`TEAM_PLAYER`）時跳到下一圈 |
| 000170f3-00017101 | src/ui_menu/menu.c:110-112 | 行為相同 | 零擴展讀 +0 byte（`pos_x`）與 +1 byte（`pos_y`），先推 y 再推 x，呼叫 fd2_pan_cursor_to_tile_animated（0x12CEA） |
| 00017104-00017118 | src/ui_menu/menu.c:113-115 | 行為相同 | 0x51A8F（`data_fd2_chapter_pending_event_handler_idx`）寫 0xFF（`CHAPTER_EVENT_HANDLER_NONE`）；由右而左推入 1、EBX、EDI、ESI，呼叫 fd2_ai_walk_to_target_tile（0x14B78），清除 0x10 byte |
| 0001711b-00017134 | src/ui_menu/menu.c:116-121 | 行為相同 | 0x51A8F 不等於 0xFF 時，以它為索引從 0x51B91（`data_fd2_chapter_event_handler_table`）取函式指標，以 `char_idx` 為參數間接呼叫 |
| 00017137-00017145 | src/ui_menu/menu.c:122-124 | 行為相同 | 呼叫 fd2_clear_all_chars_facing（0x134E4），再以 `char_idx` 呼叫 fd2_mark_char_acted_this_turn（0x13512），回到 0x170C5 |
| 0001714a-0001716a | src/ui_menu/menu.c:126-130 | 行為相同 | 以 0 呼叫 fd2_composite_battle_frame；呼叫 fd2_run_full_turn_cycle（0x1A30B）；0x51A83 寫 dword 1（`CURSOR_OVERLAY_CURSOR_ONLY`）、0x51AAC 寫 byte 1；`JMP 0x16FD8` 回傳 1（`FIELD_COMMAND_CLOSED`） |
| 0001716f-000171ab | src/ui_menu/menu.c:132-139, 172-179 | 行為相同 | 取消訊息：頁 0x19C（`GAME_TEXT_CANCELLED`）、輸出位址 0xAB6E3、第 9 個參數 1，其餘參數同前；`delay(200)`、fd2_close_battle_dialog_with_slide_out，`JMP 0x16FD8` 回傳 1。原版行軍與結束回合兩條取消路徑（0x17056、0x17063、0x1721D、0x1722A）以及 fd2_field_menu_status_save_load_quit_dispatch 拒絕離開戰場（0x1A2A8、0x1A2B5，src/ui_menu/menufld.c:419-426）共用這一段；src/ 各寫一份，執行的指令相同 |
| 000171b0-000171be | src/ui_menu/menu.c:142-145 | 行為相同 | 游標等於 2（`MENU_SLOT_RIGHT`）時呼叫 fd2_game_options_menu_loop（0x1728C），`JMP 0x17285` 回傳 0（`FIELD_COMMAND_REOPEN`） |
| 000171c3-000171ca | src/ui_menu/menu.c:147, 182 | 行為相同 | 游標不等於 3（`MENU_SLOT_DOWN`）時 `JNE 0x17285` 回傳 0 |
| 000171d0-00017201 | src/ui_menu/menu.c:148-153 | 行為相同 | 以 0x4B（`UNIT_UNUSED_4B`）呼叫 fd2_dialog_open_speaker_portrait；fd2_display_dialog_scene 頁 0x1A3（`GAME_TEXT_END_TURN_PROMPT`）、輸出位址 0xA9F23、第 9 個參數 1，其餘同前 |
| 00017204-00017215 | src/ui_menu/menu.c:154-156 | 行為相同 | 以 0 呼叫 fd2_paint_portrait_to_dialog_area；是否回答的回傳存進 EBX；呼叫 fd2_animate_dialog_page_advance_collapse |
| 0001721a-0001722a | src/ui_menu/menu.c:158-159, 172 | 行為相同 | 同 0x17053 的兩個條件，不成立時跳到 0x1716F 的取消訊息 |
| 00017230-00017266 | src/ui_menu/menu.c:160-166 | 行為相同 | 第 9 個參數推入 EBX（1），頁 0x1A4（`GAME_TEXT_END_TURN_REPLY`）、輸出位址 0xAB6E3；`delay(200)`；fd2_close_battle_dialog_with_slide_out |
| 0001726b-00017280 | src/ui_menu/menu.c:167-170 | 行為相同 | 0x51AAC 寫 byte 0、呼叫 fd2_run_full_turn_cycle、寫 byte 1；游標疊圖模式不動；`MOV EAX,EBX`（1，`FIELD_COMMAND_CLOSED`）跳到共用結尾 |
| 00017285-00017287 | src/ui_menu/menu.c:144, 182 | 行為相同 | `XOR EAX,EAX` 回傳 0（`FIELD_COMMAND_REOPEN`），跳到共用結尾 |
