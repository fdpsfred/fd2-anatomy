# fd2_chapter_03_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00032e8c-00032e91 | src/field/chinit.c:267-268 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00032e96-00032e96 | src/field/chinit.c:269 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00032e9b-00032ea4 | src/field/chinit.c:270 | 行為相同 | 先推入 Y＝0x11、後推入 X＝3，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (3, 0x11) 相同 |
| 00032ea7-00032eb1 | src/field/chinit.c:271 | 行為相同 | 推入 0xC8（200 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032eb4-00032ed8 | src/field/chinit.c:272-273 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00032edb-00032edb | src/field/chinit.c:274 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00032ee5-00032eec | src/field/chinit.c:275 | 行為相同 | 推入過場事件編號 0x12，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032eef-00032ef6 | src/field/chinit.c:276 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032ef9-00032f02 | src/field/chinit.c:277 | 行為相同 | 先推入 Y＝6、後推入 X＝3，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (3, 6) 相同 |
| 00032f05-00032f0f | src/field/chinit.c:278 | 行為相同 | 推入 0xC8（200 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032f12-00032f19 | src/field/chinit.c:279 | 行為相同 | 推入過場事件編號 0x11，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032f1c-00032f40 | src/field/chinit.c:280-281 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 1，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00032f43-00032f43 | src/field/chinit.c:282 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00032f4d-00032f54 | src/field/chinit.c:283 | 行為相同 | 推入過場事件編號 0x13，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00032f57-00032f7b | src/field/chinit.c:284-285 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 2，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00032f7e-00032f7e | src/field/chinit.c:286 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00032f88-00032f91 | src/field/chinit.c:287 | 行為相同 | 先推入 Y＝0x11、後推入 X＝3，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (3, 0x11) 相同 |
| 00032f94-00032fad | src/field/chinit.c:288-292 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 3（八個參數）後 `JMP 0x3312D`：落點在 fd2_chapter_05_init 本體，依序推入 [0x53A79] `data_fd2_current_chapter_text_ptr`（第 1 個參數）、呼叫 0x15F84 fd2_display_dialog_scene、`ADD ESP,0x24`、呼叫 0x134E4 fd2_clear_all_chars_facing、`PUSH 0`／呼叫 0x12D7B fd2_pan_cursor_to_char／`ADD ESP,4`、`RET`（0x3312D-0x3314A，逐條的對照在 fd2_chapter_05_init 的紀錄）。進入落點時堆疊上正好是這八個參數，落點的 `ADD ESP,0x24` 連同它推入的第 1 個參數一起清除，`RET` 取回的是本函式的返回位址。src/ 寫成第 3 頁的對話呼叫、fd2_clear_all_chars_facing()、fd2_pan_cursor_to_char(0) 三句；編譯器把相同的尾段合併，重建版在同一個位移以同一條跳躍接到同一個落點（目的檔 chinit.obj 的跳躍落點與原版逐一相同），所以 src/ 把整段寫出來與原版行為相同 |
