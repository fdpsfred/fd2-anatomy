# fd2_chapter_event_handler_40__ch27_mech_defeat_seq

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000358ea-000358ef | src/field/chevt2.c:775-780 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存暫存器、沒有堆疊上的區域變數（`defeat_count` 只在 `EAX`）。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x40 項 0x51C91 的統一單參數 cdecl）本體沒有讀取（`(void)event_arg`），由呼叫者清除，沒有回傳值 |
| 000358f4-00035900 | src/field/chevt2.c:782-783 | 行為相同 | `MOV EAX,[0x53AD5]` 讀指標全域 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`），`MOVZX EAX,byte ptr [EAX+0x10]` 以 8 位元零擴展讀第 0x10 項，與 src/ 把 `uint8` 元素存進 `int defeat_count` 相同（存進 `uint8` 區域變數會編成 `MOV AL`／`MOVZX EAX,AL`，註解附 0x358F9）；`CMP EAX,0x1`／`JNZ 0x3595D` 是 `defeat_count == 1` 的相等比較，不等時到 `else if` |
| 00035902-00035924 | src/field/chevt2.c:784-785 | 行為相同 | 由右到左推入 9 個參數：`PUSH EAX` 推眨眼旗標（此時 `EAX` 已知是 1，等於 src/ 的字面值 1）、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、再 `PUSH EAX` 推段落編號 1，最後 `PUSH dword [0x53A79]` 以 32 位元推 `data_fd2_current_chapter_text_ptr` 的值（src/ 以 `(uint32)` 轉型原值傳入）；`CALL 0x15F84`（`fd2_display_dialog_scene`）後 `ADD ESP,0x24` 清除 9 個參數（cdecl）；回傳值不使用 |
| 00035927-0003594e | src/field/chevt2.c:786-788 | 行為相同 | 三次 `fd2_cinematic_chapter_portrait_dump_with_white_flash`（0x35822）：每次由右到左推入出場群組、tile y、tile x（3／0x2C／9、4／9／0、5／9／0x11），`CALL` 後 `ADD ESP,0xc` 由本函式清除（cdecl），呼叫順序與 src/ 相同；參數型別 `int, int, uint32`，字面值都是小正數，推入的 32 位元值不變；回傳值不使用 |
| 00035951-0003595b | src/field/chevt2.c:789 | 行為相同 | `MOV dword ptr [0x51A83],0x1` 以 32 位元寫 `data_fd2_battle_cursor_overlay_mode`（`uint32`）＝`CURSOR_OVERLAY_CURSOR_ONLY`（值 1）；`JMP 0x35992` 跳到共用的遞增尾段，等於 src/ `if` 區塊結束後執行第 796 行 |
| 0003595d-00035960 | src/field/chevt2.c:790 | 行為相同 | `EAX` 仍是 0x358F9 讀出的計數；`CMP EAX,0x2`／`JNZ 0x35992`：不是 2 時直接到遞增尾段（計數 0 或 3 以上什麼都不做），與 `else if (defeat_count == 2)` 相同 |
| 00035962-00035985 | src/field/chevt2.c:791-792 | 行為相同 | 同 0x35902 段：`PUSH 0x1` 推眨眼旗標、6 個顯示參數同值同序、`PUSH EAX` 推段落編號 2（此時 `EAX` 已知是 2）、`PUSH dword [0x53A79]`；`CALL 0x15F84` 後 `ADD ESP,0x24` 清除；回傳值不使用 |
| 00035988-0003598f | src/field/chevt2.c:793 | 行為相同 | `PUSH 0x10`、`CALL 0x35BBA`（`fd2_kill_runtime_chars_from_index_to_end`，參數 `int32 start_char_idx`）後 `ADD ESP,0x4` 由本函式清除（cdecl）；字面值 0x10 在 `int32` 參數中不變；回傳值不使用；之後落入 0x35992 |
| 00035992-0003599a | src/field/chevt2.c:796-797 | 行為相同 | 三條路徑（0x3595B `JMP`、0x35960 `JNZ`、0x3598F 落入）在此會合：`MOV EAX,[0x53AD5]` 在呼叫後重新讀指標全域，`INC byte ptr [EAX+0x10]` 以 8 位元讀改寫同一項，與 `data_fd2_field_map_tile_event_consumed_flags_ptr[0x10]++`（`uint8` 元素，0xFF 加 1 繞回 0）相同；bare `RET` 由呼叫者清除參數，`EAX` 不是回傳值。`fd2_chapter_event_handler_4a__ch29_dyn_turn_event` 也跳進這段尾段（0x35C5E、0x35C74），重建版同樣由編譯器共用 |
