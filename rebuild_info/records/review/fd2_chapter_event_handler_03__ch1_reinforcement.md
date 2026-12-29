# fd2_chapter_event_handler_03__ch1_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034377-00034381 | src/field/chevt1.c:292-294 | 行為相同 | 編譯器序言 `PUSH 0x2C`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`PUSH EBX` 保存 callee-saved 暫存器，本體不使用 EBX，由共用尾段 0x3431B `POP EBX` 還原；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀入口 ESP 以上的位置（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00034382-0003438b | src/field/chevt1.c:296 | 行為相同 | 依 cdecl 由右到左推入目標 Y 0xB、目標 X 0xB，與 src/ 的引數順序相同；`CALL fd2_pan_cursor_and_window`（0x135DD），`ADD ESP,8` 由呼叫者清除；回傳值不使用 |
| 0003438e-0003438e | src/field/chevt1.c:297 | 行為相同 | `MOV byte ptr [0x53AFA],1` 以 byte 寫入 `data_fd2_chapter_spawn_exact_position_flag`（uint8），寫前不讀原值，與 src/ 的指派相同 |
| 00034395-0003439c | src/field/chevt1.c:298 | 行為相同 | 推入出場群組 6，`CALL fd2_place_spawn_group_and_dump_tmp`（0x10B4E），`ADD ESP,4` 清除；回傳值不使用；旗標在呼叫期間為 1，callee 經 fd2_init_runtime_char_for_battle 在 0x10CB7 讀它 |
| 0003439f-0003439f | src/field/chevt1.c:299 | 行為相同 | `MOV byte ptr [0x53AFA],0` 在 callee 返回後把 `data_fd2_chapter_spawn_exact_position_flag` 寫回 0，先 1、呼叫、再 0 的順序與 src/ 相同 |
| 000343a6-000343ad | src/field/chevt1.c:300 | 行為相同 | 推入 1（略過調色盤循環的推進），`CALL fd2_composite_battle_frame`（0x11CAC），`ADD ESP,4` 清除；回傳值不使用 |
| 000343b0-000343b7 | src/field/chevt1.c:301 | 行為相同 | 推入過場事件編號 6，`CALL fd2_cutscene_event_trigger`（0x1366A），`ADD ESP,4` 清除；回傳值不使用 |
| 000343ba-000343ba | src/field/chevt1.c:302 | 行為相同 | `CALL fd2_clear_all_chars_facing`（0x134E4），沒有參數；回傳值不使用 |
| 000343bf-000343bf | src/field/chevt1.c:303 | 行為相同 | `CALL fd2_clear_keyboard_buffer`（0x4E031），沒有參數；在清除面向之後，與 src/ 順序相同；回傳值不使用 |
| 000343c4-000343dd | src/field/chevt1.c:304-305 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 6，再 `JMP 0x3430D` 進入 fd2_chapter_event_handler_01__ch1_dialog_with_state 的尾段：`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數）、`CALL fd2_display_dialog_scene`（0x15F84）、`ADD ESP,0x24` 清除 9 個參數、`POP EBX`、`RET`，與 src/ 直接呼叫後返回相同；回傳值不使用；本體沒有其他全域寫入 |
