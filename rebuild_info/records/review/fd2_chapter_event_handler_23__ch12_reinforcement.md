# fd2_chapter_event_handler_23__ch12_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034c76-00034c7b | src/field/chevt1.c:1519-1521 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存任何 callee-saved 暫存器。本體不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x23 項（0x51C1D）的單一 dword cdecl 參數，由呼叫端清除 |
| 00034c80-00034c89 | src/field/chevt1.c:1523 | 行為相同 | `PUSH 0x5`（Y，[ESP+4]）、`PUSH 0xC`（X，[ESP]）、`CALL 0x135DD`（`fd2_pan_cursor_and_window`）、`ADD ESP,0x8` 由呼叫端清除，對應 `fd2_pan_cursor_and_window(0xC, 5)`，參數順序與值相同，回傳值不使用 |
| 00034c8c-00034c9d | src/field/chevt1.c:1524-1526 | 行為相同 | `MOV byte ptr [0x53AFA],0x1` 以 byte 把 `data_fd2_chapter_spawn_exact_position_flag`（`uint8`）設成 1；`PUSH 0x2`、`CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`）、`ADD ESP,0x4` 以出場群組 2 呼叫；返回後 `MOV byte ptr [0x53AFA],0x0` 清回 0。寫入順序與大小都和 src/ 的三句相同，callee 經 `fd2_init_runtime_char_for_battle`（0x10CB7 `MOVZX` 讀旗標、0x10CC0 不為 0 時跳過空格掃描）讀到的是 1 |
| 00034ca4-00034cab | src/field/chevt1.c:1527 | 行為相同 | `PUSH 0x2A`、`CALL 0x1366A`（`fd2_cutscene_event_trigger`）、`ADD ESP,0x4`，對應 `fd2_cutscene_event_trigger(0x2A)`，回傳值不使用 |
| 00034cae-00034cae | src/field/chevt1.c:1528-1529 | 行為相同 | `JMP 0x134E4`（`fd2_clear_all_chars_facing`）在 ESP 回到入口值時尾端呼叫，由 callee 的 `RET` 直接返回本函式的呼叫者；等同 src/ 的最後一個無參數呼叫加函式結束。本體不設定 EAX，與 `void` 相同 |
