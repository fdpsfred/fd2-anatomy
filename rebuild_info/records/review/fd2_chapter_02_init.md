# fd2_chapter_02_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00032d18-00032d1d | src/field/chinit.c:203-204 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體（含 0x32E87 跳進的共用尾段）沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00032d22-00032d22 | src/field/chinit.c:205 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00032d27-00032d30 | src/field/chinit.c:206 | 行為相同 | 先推入 Y＝0xB、後推入 X＝0xD，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0xD, 0xB) 相同 |
| 00032d33-00032d3a | src/field/chinit.c:207 | 行為相同 | 推入過場事件編號 9，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032d3d-00032d44 | src/field/chinit.c:208 | 行為相同 | 推入 0x32（50 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032d47-00032d6b | src/field/chinit.c:209-210 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00032d6e-00032d6e | src/field/chinit.c:211 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00032d78-00032d82 | src/field/chinit.c:212 | 行為相同 | 推入 0xC8（200 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032d85-00032d8c | src/field/chinit.c:213 | 行為相同 | 推入過場事件編號 0xA，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032d8f-00032d99 | src/field/chinit.c:214 | 行為相同 | 推入 0xC8（200 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032d9c-00032dc0 | src/field/chinit.c:215-216 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 1，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00032dc3-00032dc3 | src/field/chinit.c:217 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00032dcd-00032dd7 | src/field/chinit.c:218 | 行為相同 | 推入 0xC8（200 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032dda-00032de1 | src/field/chinit.c:219 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_place_spawn_group_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032de4-00032deb | src/field/chinit.c:220 | 行為相同 | 推入 0（旗標假：照常推進調色盤循環動畫），呼叫 0x11CAC fd2_composite_battle_frame（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032dee-00032df8 | src/field/chinit.c:221 | 行為相同 | 推入 0xC8（200 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032dfb-00032e02 | src/field/chinit.c:222 | 行為相同 | 推入過場事件編號 0xB，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032e05-00032e29 | src/field/chinit.c:223-224 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 2，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00032e2c-00032e2c | src/field/chinit.c:225 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00032e36-00032e36 | src/field/chinit.c:226 | 行為相同 | 呼叫 0x134E4 fd2_clear_all_chars_facing，沒有參數，不使用回傳值 |
| 00032e3b-00032e44 | src/field/chinit.c:227 | 行為相同 | 先推入 Y＝0xC、後推入 X＝6，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (6, 0xC) 相同 |
| 00032e47-00032e47 | src/field/chinit.c:228 | 行為相同 | `MOV byte [0x53AFA],1`：8 位元寫入 `data_fd2_chapter_spawn_exact_position_flag`，值 1（真），在下一個出場群組呼叫之前 |
| 00032e4e-00032e55 | src/field/chinit.c:229 | 行為相同 | 推入出場群組 2，呼叫 0x10B4E fd2_place_spawn_group_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032e58-00032e58 | src/field/chinit.c:230 | 行為相同 | `MOV byte [0x53AFA],0`：8 位元寫入 `data_fd2_chapter_spawn_exact_position_flag`，值 0（假），在出場群組 2 的呼叫返回、參數清除之後 |
| 00032e5f-00032e66 | src/field/chinit.c:231 | 行為相同 | 推入過場事件編號 0xC，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032e69-00032e69 | src/field/chinit.c:232 | 行為相同 | 呼叫 0x134E4 fd2_clear_all_chars_facing，沒有參數，不使用回傳值 |
| 00032e6e-00032e87 | src/field/chinit.c:233-236 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 3（八個參數）後 `JMP 0x33206`：落點在 fd2_chapter_07_init 本體，依序推入 [0x53A79] `data_fd2_current_chapter_text_ptr`（第 1 個參數）、呼叫 0x15F84 fd2_display_dialog_scene、`ADD ESP,0x24`、`JMP 0x33140`；0x33140 在 fd2_chapter_05_init 本體，`PUSH 0`／呼叫 0x12D7B fd2_pan_cursor_to_char／`ADD ESP,4`、`RET`（0x33206-0x33214 與 0x33140-0x3314A 逐條的對照在 fd2_chapter_07_init 與 fd2_chapter_05_init 的紀錄）。進入落點時堆疊上正好是這八個參數，落點的 `ADD ESP,0x24` 連同它推入的第 1 個參數一起清除，`RET` 取回的是本函式的返回位址；這條路徑不呼叫 fd2_clear_all_chars_facing。src/ 寫成第 3 頁的對話呼叫與 fd2_pan_cursor_to_char(0) 兩句；編譯器把相同的尾段合併，重建版在同一個位移以同一條跳躍接到同一個落點（機器碼比對 ALL SAME），所以 src/ 把整段寫出來與原版行為相同 |
