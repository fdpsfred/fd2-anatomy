# fd2_chapter_05_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033049-0003304e | src/field/chinit.c:364-365 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033053-00033053 | src/field/chinit.c:366 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00033058-0003307c | src/field/chinit.c:367-368 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 0003307f-0003307f | src/field/chinit.c:369 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00033089-00033092 | src/field/chinit.c:370 | 行為相同 | 先推入 Y＝3、後推入 X＝3，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (3, 3) 相同 |
| 00033095-0003309f | src/field/chinit.c:371 | 行為相同 | 推入 0xC8（200 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000330a2-000330a9 | src/field/chinit.c:372 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000330ac-000330b3 | src/field/chinit.c:373 | 行為相同 | 推入 0（不略過調色盤循環），呼叫 0x11CAC fd2_composite_battle_frame（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000330b6-000330c0 | src/field/chinit.c:374 | 行為相同 | 推入 0xC8（200 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000330c3-000330ca | src/field/chinit.c:375 | 行為相同 | 推入過場事件編號 0x16，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000330cd-000330f1 | src/field/chinit.c:376-377 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 1，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 000330f4-000330f4 | src/field/chinit.c:378 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 000330fe-00033107 | src/field/chinit.c:379 | 行為相同 | 先推入 Y＝0xE、後推入 X＝8，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (8, 0xE) 相同 |
| 0003310a-00033111 | src/field/chinit.c:380 | 行為相同 | 推入過場事件編號 0x15，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除。0x3310C 的 `CALL` 也是 fd2_chapter_11_init（0x333F0，已推入 0x27）與 fd2_chapter_18_init（0x3366F，已推入 0x37）跳進來的落點，兩者不經過 0x3310A 的 `PUSH 0x15` |
| 00033114-00033138 | src/field/chinit.c:381-382 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 2，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入。0x3312D 的 `PUSH dword [0x53A79]` 也是 fd2_chapter_03_init（0x32FAD）、_04_（0x33044）、_26_（0x33AEC）、_27_（0x33C98）、_29_（0x33E37）跳進來的落點，各自已推入前八個參數（頁編號各不相同），不經過 0x3312B 的 `PUSH 2` |
| 0003313b-0003313b | src/field/chinit.c:383 | 行為相同 | 呼叫 0x134E4 fd2_clear_all_chars_facing，沒有參數。0x3313B 也是 fd2_chapter_30_init（0x33F73）跳進來的落點 |
| 00033140-0003314a | src/field/chinit.c:384-385 | 行為相同 | 推入角色槽 0，呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4` 清除；不帶位元組數的 `RET`，不設定 EAX，對應 void 回傳。0x33140 的 `PUSH 0` 也是 fd2_chapter_07_init（0x33214）跳進來的落點，那條路徑不經過 0x3313B 的清除朝向。跳進尾段的函式都以 `JMP` 進入，堆疊頂端是它們自己的返回位址，這裡的 `RET` 直接回到它們的呼叫者 |
