# fd2_tick_status_effects_and_show_messages

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001a866-0001a873 | src/battle/btl_turn.c:32-38 | 行為相同 | 編譯器序言 `PUSH 0x38`、`CALL __CHK`（0x36CD7）的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有 `SUB ESP`，區域變數都在暫存器（EBP 是 `char_idx`、ESI 是 `rc`、EDI 先是 `hp` 後是 `slot`）。唯一的參數 `team` 是 cdecl 堆疊參數，推入四個暫存器後在 [ESP+0x14]，與 src/ 的 `(uint32 team)` 相同；沒有回傳值，與 `void` 相同。函式結尾在原版以 0x1A962 的 `JGE` 跳進 fd2_player_inline_action_menu_dispatch 的共用尾段 0x190A7（`POP EBP`、`EDI`、`ESI`、`EBX`、`RET`），那個函式在 src/ui_menu/menu.c，重建版只能有自己的同樣四個 `POP` 與 `RET`，行為相同 |
| 0001a874-0001a87f | src/battle/btl_turn.c:42 | 行為相同 | `XOR EBP,EBP` 是 `char_idx = 0`，`JMP` 先到測試；0x1A878 `INC EBP` 排在測試之前是本體以 `continue` 跳回的 `for` 排列。`CMP EBP,[0x53BEB]`／`JGE` 是 `char_idx < data_fd2_battle_runtime_char_count` 的有號比較（`int` 對 `int32`），計數為 0 或負時本體執行 0 次 |
| 0001a885-0001a895 | src/battle/btl_turn.c:43 | 行為相同 | `char_idx` ×5 再 <<4 得 ×0x50（`sizeof(runtime_char)`），加上 [0x53A45] `data_fd2_battle_runtime_char_array_ptr` 得 `rc = &ptr[char_idx]` |
| 0001a897-0001a89d | src/battle/btl_turn.c:44-46 | 行為相同 | `MOVZX` 讀 +0x25 `status_turns[STATUS_POISON]`，`TEST`／`JE` 為 0 時跳到 0x1A878 遞增，即 `continue` |
| 0001a89f-0001a8a7 | src/battle/btl_turn.c:47-49 | 行為相同 | `MOVZX` 讀 +0x06 `team`（uint8）零擴展後與 32 位元參數 `team` 比較，不等時 `continue`；uint8 與 uint32 的相等比較同樣零擴展 |
| 0001a8a9-0001a8ad | src/battle/btl_turn.c:50-53 | 行為相同 | `TEST byte [ESI+5],1` 測 +0x05 `flags` 的 `CHARFLAG_DEAD`，成立時 `continue`；src/ 寫 `(int)CHARFLAG_DEAD` 才產生這條 byte `TEST` |
| 0001a8af-0001a8c3 | src/battle/btl_turn.c:54-57 | 行為相同 | `MOVZX EDI,word [ESI+0x40]` 是 `hp = rc->hp_current`（uint16 零擴展成 `int`）；`MOVZX EDX,word [ESI+0x42]`、`MOV EBX,10`、`SAR EDX,0x1F`、`IDIV EBX` 是 `(int)rc->hp_max / STATUS_POISON_DAMAGE_DIVISOR` 的有號除法，被除數在 0～0xFFFF，商與無號除法相同；商寫進 [0x53AE1] `data_fd2_dialog_last_action_value_param`（對話頁的 [NUMBER]） |
| 0001a8c8-0001a8d0 | src/battle/btl_turn.c:58-62 | 行為相同 | `SUB EDI,EAX` 是 `hp -= damage`；`TEST`／`JGE` 有號判斷 `hp < 0` 時 `XOR EDI,EDI` 清為 0；`MOV word [ESI+0x40],DI` 取低 16 位元寫回 `hp_current` |
| 0001a8d4-0001a8e7 | src/battle/btl_turn.c:63-65 | 行為相同 | [0x51A83] `data_fd2_battle_cursor_overlay_mode` 寫 0（`CURSOR_OVERLAY_NONE`），以 `char_idx` 呼叫 fd2_pan_cursor_to_char（0x12D7B，cdecl，`ADD ESP,4` 清除），再寫 1（`CURSOR_OVERLAY_CURSOR_ONLY`） |
| 0001a8f1-0001a8fb | src/battle/btl_turn.c:66 | 行為相同 | `MOVZX` 讀 +0x07 `form_id` 零擴展後當第 1 個參數呼叫 fd2_dialog_open_speaker_portrait（0x1956B），呼叫者清除 |
| 0001a8fe-0001a925 | src/battle/btl_turn.c:67-71 | 行為相同 | 由右到左推入 1、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA9F23 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127)`、0x1E7 `GAME_TEXT_POISON_DAMAGE`、[0x53A7D] `data_fd2_all_game_text_ptr`，呼叫 fd2_display_dialog_scene（0x15F84），`ADD ESP,0x24` 清除 9 個參數；回傳值不使用 |
| 0001a928-0001a93c | src/battle/btl_turn.c:72-75 | 行為相同 | 依序呼叫 fd2_clear_keyboard_buffer（0x4E031）、以 10 呼叫 fd2_wait_ticks_or_keypress_with_palette（0x1E5C0，`ADD ESP,4`）、fd2_close_battle_dialog_with_slide_out（0x196CB），再 `JMP` 回 0x1A878 遞增，是本體結束後的下一輪 |
| 0001a941-0001a954 | src/battle/btl_turn.c:77-79 | 行為相同 | 呼叫 fd2_play_death_animation_and_mark_dead（0x1DB65）；讀 [0x53C03] `data_fd2_chapter_current_chapter_id` 當索引，以參數 0 間接呼叫 [0x51B19 + id×4] `data_fd2_chapter_post_action_handler_table` 的項，`ADD ESP,4` 清除 |
| 0001a957-0001a962 | src/battle/btl_turn.c:81 | 行為相同 | `XOR EBP,EBP`、`JMP` 到測試，0x1A95B `INC EBP` 在測試之前；`CMP EBP,[0x53BEB]`／`JGE` 有號比較，不成立時跳到共用尾段 0x190A7 返回（見第一段） |
| 0001a968-0001a978 | src/battle/btl_turn.c:82 | 行為相同 | 同第一輪：`rc = &data_fd2_battle_runtime_char_array_ptr[char_idx]`，元素大小 0x50 |
| 0001a97a-0001a982 | src/battle/btl_turn.c:83 | 行為相同 | `XOR EDI,EDI` 是 `slot = 0`；0x1A97E `INC EDI` 在測試之前（本體有 `continue`）；`CMP EDI,6`／`JGE` 是 `slot < STATUS_SLOT_COUNT` 的有號比較，達到時跳 0x1A95B 換下一個角色；每個角色正好 6 次 |
| 0001a984-0001a98c | src/battle/btl_turn.c:84-86 | 行為相同 | 在內層迴圈中讀 +0x06 `team` 與參數比較，不等時 `continue` 到下一個槽；src/ 同樣把檢查寫在內層，每個槽各做一次 |
| 0001a98e-0001a992 | src/battle/btl_turn.c:87-89 | 行為相同 | `TEST byte [ESI+5],1`，`(int)CHARFLAG_DEAD` 的死亡旗標成立時 `continue` |
| 0001a994-0001a99d | src/battle/btl_turn.c:90-92 | 行為相同 | `LEA EAX,[ESI+EDI]`、`MOVZX EDX,byte [EAX+0x22]` 讀 `status_turns[slot]`，為 0 時 `continue` |
| 0001a99f-0001a9a8 | src/battle/btl_turn.c:93-96 | 行為相同 | `DEC byte [EAX+0x22]` 是 `status_turns[slot]--`（已知非 0，不會繞回 0xFF）；`MOVZX` 重讀，非 0 時 `continue` |
| 0001a9aa-0001a9b8 | src/battle/btl_turn.c:97-99 | 行為相同 | 此時 EAX 是剛讀出的 0，`MOV [0x51A83],EAX` 寫入 `CURSOR_OVERLAY_NONE`；以 `char_idx` 呼叫 fd2_pan_cursor_to_char 後寫 1（`CURSOR_OVERLAY_CURSOR_ONLY`） |
| 0001a9c2-0001a9cc | src/battle/btl_turn.c:100 | 行為相同 | 以 +0x07 `form_id` 呼叫 fd2_dialog_open_speaker_portrait |
| 0001a9cf-0001a9f8 | src/battle/btl_turn.c:101-106 | 行為相同 | 推入的 7 個常數與第一輪相同；頁編號以 `LEA EAX,[EDI+0x1E1]` 算出，是 `GAME_TEXT_STATUS_ENDED_BASE + slot`（0x1E1～0x1E6）；第 1 個參數 [0x53A7D]；呼叫 fd2_display_dialog_scene、`ADD ESP,0x24` |
| 0001a9fb-0001aa18 | src/battle/btl_turn.c:107-110 | 行為相同 | 呼叫 fd2_clear_keyboard_buffer、以 10 呼叫 fd2_wait_ticks_or_keypress_with_palette、fd2_close_battle_dialog_with_slide_out，再以 `char_idx` 呼叫 fd2_recalculate_combat_stats（0x1B750，`ADD ESP,4`），`JMP` 回 0x1A97E 換下一個槽 |
