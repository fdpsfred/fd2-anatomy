# fd2_chapter_event_handler_19__ch7_spawn_cutscene

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034924-00034929 | src/field/chevt1.c:1096-1099 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器；唯一的堆疊參數 `event_arg` 不被讀取（`(void)event_arg`），由呼叫者清除（cdecl），沒有回傳值 |
| 0003492e-0003493a | src/field/chevt1.c:1100 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_chapter_event_state_ptr` 的指標值（`uint8 *`），`MOVZX EAX,byte [EAX+0x10]` 零擴展讀第 0x10 項，`CMP EAX,1`／`JNZ 0x3499A`：不等於 1 時直接跳到 RET，與 `[0x10] == 1` 的條件區塊相同；相等比較沒有號性問題 |
| 0003493c-0003493c | src/field/chevt1.c:1101 | 行為相同 | `MOV byte [0x53AFA],1` 把 `data_fd2_chapter_spawn_exact_position_flag`（uint8）寫成 1 |
| 00034943-0003494a | src/field/chevt1.c:1102 | 行為相同 | `PUSH 2`、`CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`），參數是出場群組 2，`ADD ESP,4` 清除；回傳值不使用 |
| 0003494d-0003494d | src/field/chevt1.c:1103 | 行為相同 | `MOV byte [0x53AFA],0` 把 `data_fd2_chapter_spawn_exact_position_flag` 清回 0 |
| 00034954-0003495d | src/field/chevt1.c:1104 | 行為相同 | 由右到左 `PUSH 0xA`、`PUSH 0x10` 後 `CALL 0x135DD`（`fd2_pan_cursor_and_window`），參數依序是目標 X 0x10、目標 Y 10，`ADD ESP,8` 清除 |
| 00034960-00034967 | src/field/chevt1.c:1105 | 行為相同 | `PUSH 0x1E`、`CALL 0x1366A`（`fd2_cutscene_event_trigger`），過場事件編號 0x1E，`ADD ESP,4` 清除 |
| 0003496a-0003498e | src/field/chevt1.c:1106-1107 | 行為相同 | 由右到左推入 1、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、頁 2，最後 `PUSH dword [0x53A79]`（`data_fd2_current_chapter_text_ptr` 的值，以 `(uint32)` 傳入），`CALL 0x15F84`（`fd2_display_dialog_scene`），`ADD ESP,0x24` 清除 9 個參數；回傳值不使用 |
| 00034991-00034996 | src/field/chevt1.c:1108 | 行為相同 | 呼叫後重新 `MOV EAX,[0x53AD5]` 讀指標，`MOV byte [EAX+0x11],1` 把格事件已觸發旗標第 0x11 項寫成 1，byte 大小的寫入 |
| 0003499a-0003499a | src/field/chevt1.c:1109-1110 | 行為相同 | `RET`：兩條路徑都在這裡返回，bare RET 由呼叫者清除參數；EAX 不是回傳值 |
