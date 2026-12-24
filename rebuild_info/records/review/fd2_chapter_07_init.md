# fd2_chapter_07_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033169-0003316e | src/field/chinit.c:454-455 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033173-00033173 | src/field/chinit.c:456 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00033178-0003319c | src/field/chinit.c:457-458 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 0003319f-0003319f | src/field/chinit.c:459 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 000331a9-000331a9 | src/field/chinit.c:460 | 行為相同 | `MOV byte [0x53AFA],1`：8 位元寫入 `data_fd2_chapter_spawn_exact_position_flag`（src/ 宣告為 `uint8`），寫入的先後與呼叫的相對位置與 src/ 相同 |
| 000331b0-000331b7 | src/field/chinit.c:461 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_place_spawn_group_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000331ba-000331ba | src/field/chinit.c:462 | 行為相同 | `MOV byte [0x53AFA],0`：8 位元寫入 `data_fd2_chapter_spawn_exact_position_flag`（src/ 宣告為 `uint8`），寫入的先後與呼叫的相對位置與 src/ 相同 |
| 000331c1-000331ca | src/field/chinit.c:463 | 行為相同 | 先推入 Y＝1、後推入 X＝8，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (8, 1) 相同 |
| 000331cd-000331d4 | src/field/chinit.c:464 | 行為相同 | 推入過場事件編號 0x1C，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000331d7-000331e0 | src/field/chinit.c:465 | 行為相同 | 先推入 Y＝0、後推入 X＝8，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (8, 0) 相同 |
| 000331e3-000331ea | src/field/chinit.c:466 | 行為相同 | 推入過場事件編號 0x1D，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除。0x331EA 的 `ADD ESP,4` 也是 fd2_chapter_24_init 從 0x33965 跳進來的落點（那條路徑清除的是它推入的毫秒數 0x190） |
| 000331ed-00033211 | src/field/chinit.c:467-468 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 1，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入。0x33206 的 `PUSH dword [0x53A79]` 也是 fd2_chapter_02_init（0x32E87）與 fd2_chapter_12_init（0x33466）跳進來的落點，各自已推入前八個參數 |
| 00033214-00033214 | src/field/chinit.c:469-470 | 行為相同 | `JMP 0x33140`：落點在 fd2_chapter_05_init 本體，`PUSH 0`／呼叫 0x12D7B fd2_pan_cursor_to_char／`ADD ESP,4`／`RET`（0x33140-0x3314A），不經過 0x3313B 的 fd2_clear_all_chars_facing，src/ 這裡也沒有那一句。跳躍時堆疊已清乾淨，`RET` 取回本函式的返回位址。重建版在同一個位移以同一條跳躍接到同一個落點（目的檔 chinit.obj 的跳躍落點與原版逐一相同），所以 src/ 把整段寫出來與原版行為相同 |
