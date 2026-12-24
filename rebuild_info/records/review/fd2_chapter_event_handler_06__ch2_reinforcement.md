# fd2_chapter_event_handler_06__ch2_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034422-0003442c | src/field/chevt1.c:358-362 | 行為相同 | 編譯器序言 `PUSH 0x2C`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存迴圈要用的 callee-saved 暫存器，在 0x344C0 `POP EBX` 還原。本體不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 6 項的單一 dword cdecl 參數，由呼叫端清除，結尾 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 0003442d-00034436 | src/field/chevt1.c:364 | 行為相同 | `PUSH 0x1`（Y，[ESP+4]）、`PUSH 0x9`（X，[ESP]）、`CALL 0x135DD`（`fd2_pan_cursor_and_window`）、`ADD ESP,0x8` 由呼叫端清除，對應 `fd2_pan_cursor_and_window(9, 1)`，回傳值不使用 |
| 00034439-00034440 | src/field/chevt1.c:365 | 行為相同 | `PUSH 0x64`、`CALL 0x375B2`（CRT `delay`）、`ADD ESP,0x4`：等 100 毫秒，對應 `delay(100)` |
| 00034443-00034454 | src/field/chevt1.c:366-368 | 行為相同 | `MOV byte ptr [0x53AFA],0x1` 以 byte 把 `data_fd2_chapter_spawn_exact_position_flag`（`uint8`）設成 1；`PUSH 0x3`、`CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`）、`ADD ESP,0x4` 以出場群組 3 呼叫；返回後 `MOV byte ptr [0x53AFA],0x0` 清回 0。寫入順序與大小都和 src/ 的三句相同，旗標在呼叫前後各寫一次，callee 經 `fd2_init_runtime_char_for_battle`（0x10CB7）讀到的是 1 |
| 0003445b-00034462 | src/field/chevt1.c:369 | 行為相同 | `PUSH 0xD`、`CALL 0x1366A`（`fd2_cutscene_event_trigger`）、`ADD ESP,0x4`，對應 `fd2_cutscene_event_trigger(0xD)`，回傳值不使用 |
| 00034465-0003446f | src/field/chevt1.c:370 | 行為相同 | `PUSH 0xC8`、`CALL 0x375B2`（`delay`）、`ADD ESP,0x4`：等 200 毫秒，對應 `delay(200)` |
| 00034472-00034496 | src/field/chevt1.c:371-372 | 行為相同 | 由右到左推入 9 個參數：1（眨眼旗標）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、4（對話段落），最後 `PUSH dword ptr [0x53A79]` 推 `data_fd2_current_chapter_text_ptr` 的值當第 1 個參數；`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24` 清除 9 個參數，回傳值不使用，與 src/ 的參數順序與值相同 |
| 00034499-000344c1 | src/field/chevt1.c:374-378 | 行為相同 | `MOV EDX,0x5` 後 `JMP 0x344BB` 先比較：`CMP EDX,0xB`、`JL`（有號）回到本體，與 `int32 i` 的 `for (i = 5; i < 0xB; i++)` 相同，起點 5 小於 0xB，本體正好執行 6 次（i = 5..0xA），不會 0 次。本體以 `MOV EAX,EDX`、`SHL EAX,2`、`LEA EBX,[EDX+EAX]`、`SHL EBX,4` 算 i×0x50（`runtime_char` 大小），每次重讀 `MOV EAX,[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）的指標值，`MOV byte ptr [EBX+EAX+0x35],0x1A` 與 `MOV byte ptr [EBX+EAX+0x36],0xF` 以 byte 寫入 `ai_param1`（+0x35）與 `ai_param2`（+0x36），順序與值同 src/ 的兩句；`INC EDX` 對應 `i++`。迴圈結束後 `POP EBX`、`RET`，不另設 EAX，與 `void` 相同 |
