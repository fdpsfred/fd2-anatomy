# fd2_chapter_26_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033aae-00033ab3 | src/field/chinit.c:1368-1369 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033ab8-00033ab8 | src/field/chinit.c:1370 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00033abd-00033ac6 | src/field/chinit.c:1371 | 行為相同 | 先推入 Y＝0x27、後推入 X＝9，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (9, 0x27) 相同 |
| 00033ac9-00033ad0 | src/field/chinit.c:1372 | 行為相同 | 推入過場事件編號 0x4C，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033ad3-00033aec | src/field/chinit.c:1373-1377 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0（八個參數）後 `JMP 0x3312D`：落點在 fd2_chapter_05_init 本體，依序推入 [0x53A79] `data_fd2_current_chapter_text_ptr`（第 1 個參數）、呼叫 0x15F84 fd2_display_dialog_scene、`ADD ESP,0x24`、呼叫 0x134E4 fd2_clear_all_chars_facing、`PUSH 0`／呼叫 0x12D7B fd2_pan_cursor_to_char／`ADD ESP,4`、`RET`（0x3312D-0x3314A，逐條的對照在 fd2_chapter_05_init 的紀錄）。進入落點時堆疊上正好是這八個參數，落點的 `ADD ESP,0x24` 連同它推入的第 1 個參數一起清除，`RET` 取回的是本函式的返回位址。src/ 寫成第 0 頁的對話呼叫、fd2_clear_all_chars_facing()、fd2_pan_cursor_to_char(0) 三句；編譯器把相同的尾段合併，重建版在同一個位移以同一條跳躍接到同一個落點（目的檔 chinit.obj 的跳躍落點與原版逐一相同），所以 src/ 把整段寫出來與原版行為相同 |
