# fd2_chapter_event_handler_07__ch13_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034d72-00034d77 | src/field/chevt1.c:429-431 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；不保存任何 callee-saved 暫存器。本體與共用尾段都不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 7 項的單一 dword cdecl 參數，由呼叫端清除，尾段 0x34C1D 的 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 00034d7c-00034d85 | src/field/chevt1.c:433 | 行為相同 | `PUSH 0x5`（Y，[ESP+4]）、`PUSH 0x1B`（X，[ESP]）、`CALL 0x135DD`（`fd2_pan_cursor_and_window`）、`ADD ESP,0x8` 由呼叫端清除，對應 `fd2_pan_cursor_and_window(0x1B, 5)`，回傳值不使用 |
| 00034d88-00034d99 | src/field/chevt1.c:434-436 | 行為相同 | `MOV byte ptr [0x53AFA],0x1` 以 byte 把 `data_fd2_chapter_spawn_exact_position_flag`（`uint8`）設成 1；`PUSH 0x2`、`CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`）、`ADD ESP,0x4` 以出場群組 2 呼叫；返回後 `MOV byte ptr [0x53AFA],0x0` 清回 0。寫入順序與大小都和 src/ 的三句相同 |
| 00034da0-00034da7 | src/field/chevt1.c:437 | 行為相同 | `PUSH 0x2E`、`CALL 0x1366A`（`fd2_cutscene_event_trigger`）、`ADD ESP,0x4`，對應 `fd2_cutscene_event_trigger(0x2E)`，回傳值不使用 |
| 00034daa-00034daa | src/field/chevt1.c:438 | 行為相同 | `CALL 0x134E4`（`fd2_clear_all_chars_facing`），沒有參數，對應 `fd2_clear_all_chars_facing()` |
| 00034daf-00034dc8 | src/field/chevt1.c:439-440 | 行為相同 | 由右到左推入 8 個參數：1（眨眼旗標）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、8（對話段落），然後 `JMP 0x34C0F` 進 `fd2_spawn_group_1_and_show_dialog_page_1` 的尾段：`PUSH dword ptr [0x53A79]` 推 `data_fd2_current_chapter_text_ptr` 的值當第 1 個參數、`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24` 清除 9 個參數、`RET`。跳進尾段時 ESP 比入口低 0x20，尾段推入第 9 個參數後呼叫，堆疊版面與直接呼叫相同；回傳值不使用，不另設 EAX，與 `void` 相同。這是編譯器合併相同的尾段，src/ 寫成直接呼叫，參數順序與值相同 |
