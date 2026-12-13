# fd2_chapter_event_handler_47__ch28_mech_defeat_seq

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035b6b-00035b70 | src/field/chevt2.c:1048-1050 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器、沒有區域變數。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x47 項的統一單參數 cdecl）本體沒有讀取（`(void)event_arg`），由呼叫者清除，沒有回傳值 |
| 00035b75-00035b7e | src/field/chevt2.c:1052 | 行為相同 | `MOV EAX,[0x53AD5]` 讀指標全域 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`），`CMP byte ptr [EAX+0x13],0x0`／`JZ 0x35BB1`：第 0x13 個 byte 為 0 時跳過對話與清 HP、直接到遞增，與 src/ 的真假判斷 `if (data_fd2_field_map_tile_event_consumed_flags_ptr[0x13])` 相同；寫成不加比較的判斷才產生 byte 的 `CMP`（寫成 `!= 0` 產生 `MOVZX`／`TEST`，結果相同），標頭註解附上 0x35B7A |
| 00035b80-00035ba4 | src/field/chevt2.c:1053-1054 | 行為相同 | 由右到左推入 9 個參數：眨眼旗標 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 2，最後 `PUSH dword [0x53A79]` 以 32 位元推 `data_fd2_current_chapter_text_ptr` 的值（src/ 以 `(uint32)` 轉型原值傳入）；`CALL 0x15F84`（`fd2_display_dialog_scene`）後 `ADD ESP,0x24` 清除 9 個參數（cdecl）；回傳值不使用 |
| 00035ba7-00035bae | src/field/chevt2.c:1055 | 行為相同 | `PUSH 0x14`、`CALL 0x35BBA`（`fd2_kill_runtime_chars_from_index_to_end`，參數 `int32 start_char_idx`）後 `ADD ESP,0x4` 由本函式清除參數（cdecl）；字面值 0x14 在 `int32` 參數中不變；回傳值不使用 |
| 00035bb1-00035bb9 | src/field/chevt2.c:1057-1058 | 行為相同 | 兩條路徑在 0x35BB1 會合：`MOV EAX,[0x53AD5]` 在呼叫後重新讀指標全域，`INC byte ptr [EAX+0x13]` 以 8 位元讀改寫同一項，與 `data_fd2_field_map_tile_event_consumed_flags_ptr[0x13]++`（`uint8` 元素，0xFF 加 1 繞回 0）相同；bare `RET` 由呼叫者清除參數，EAX 不是回傳值 |
