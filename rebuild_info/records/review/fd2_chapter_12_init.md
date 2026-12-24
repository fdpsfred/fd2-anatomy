# fd2_chapter_12_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000333f5-000333fa | src/field/chinit.c:659-660 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個執行路徑沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 000333ff-000333ff | src/field/chinit.c:661 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00033404-0003340d | src/field/chinit.c:662 | 行為相同 | 先推入 Y＝4、後推入 X＝4，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (4, 4) 相同 |
| 00033410-00033410 | src/field/chinit.c:663 | 行為相同 | `MOV byte [0x53AFA],1`：8 位元寫入 `data_fd2_chapter_spawn_exact_position_flag`（src/ 宣告為 `uint8`），寫入的先後與呼叫的相對位置與 src/ 相同 |
| 00033417-0003341e | src/field/chinit.c:664 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_place_spawn_group_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033421-00033421 | src/field/chinit.c:665 | 行為相同 | `MOV byte [0x53AFA],0`：8 位元寫入 `data_fd2_chapter_spawn_exact_position_flag`，寫入的先後與 src/ 相同 |
| 00033428-0003342f | src/field/chinit.c:666 | 行為相同 | 推入過場事件編號 0x28，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033432-0003343b | src/field/chinit.c:667 | 行為相同 | 先推入 Y＝0x28、後推入 X＝0xB，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0xB, 0x28) 相同 |
| 0003343e-00033445 | src/field/chinit.c:668 | 行為相同 | 推入過場事件編號 0x29，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除。0x33440 的 `CALL` 也是 fd2_chapter_22_init（0x3369B，已推入 0x43）跳進來的落點，不經過 0x3343E 的 `PUSH 0x29` |
| 00033448-00033448 | src/field/chinit.c:669 | 行為相同 | 呼叫 0x134E4 fd2_clear_all_chars_facing，沒有參數；排在對話之前，src/ 的順序相同 |
| 0003344d-00033466 | src/field/chinit.c:670-673 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0（八個參數）後 `JMP 0x33206`：落點在 fd2_chapter_07_init 本體，0x33206 以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數），呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用，再 `JMP 0x33140`；0x33140 推入角色槽 0、呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4`、不帶位元組數的 `RET`（不設定 EAX，對應 void 回傳）。以 `JMP` 進入，堆疊頂端是本函式的返回位址，`RET` 直接回到呼叫者。src/ 寫成第 0 頁的對話呼叫（九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入）與 fd2_pan_cursor_to_char(0)；整段沒有寫入 [0x51A83]，src/ 也沒有。0x3344D 的 `PUSH 1` 也是 fd2_chapter_06_init（0x33164）、_10_（0x33362）、_13_（0x3347A）、_14_（0x33497）、_17_（0x335C5、0x335D5）跳進來的落點。重建版在同一個位移以同一條跳躍接到同一個落點（建置的 FD2.EXE 中跳到 fd2_chapter_07_init+0x9D，原版是 0x33206＝0x33169+0x9D），所以 src/ 把整段寫出來與原版行為相同 |
