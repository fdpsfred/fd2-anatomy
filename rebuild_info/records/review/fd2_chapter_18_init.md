# fd2_chapter_18_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000335da-000335df | src/field/chinit.c:989-990 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 000335e4-000335e4 | src/field/chinit.c:991 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 000335e9-0003360d | src/field/chinit.c:992-993 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00033610-00033610 | src/field/chinit.c:994 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 0003361a-00033623 | src/field/chinit.c:995 | 行為相同 | 先推入 Y＝4、後推入 X＝0x10，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x10, 4) 相同 |
| 00033626-0003362d | src/field/chinit.c:996 | 行為相同 | 推入過場事件編號 0x36，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033630-00033654 | src/field/chinit.c:997-998 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 1，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00033657-00033657 | src/field/chinit.c:999 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00033661-0003366a | src/field/chinit.c:1000 | 行為相同 | 先推入 Y＝4、後推入 X＝0x10，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x10, 4) 相同；目標與 0x3361A-0x3361E 的第一次平移相同 |
| 0003366d-0003366f | src/field/chinit.c:1001-1006 | 行為相同 | 推入過場事件編號 0x37 後 `JMP 0x3310C`：落點是 fd2_chapter_05_init 本體中呼叫 0x1366A fd2_cutscene_event_trigger 的 `CALL`，之後 `ADD ESP,4`、第 2 頁對話的九個參數與呼叫（0x33114-0x33138，0x3312B 推入頁編號 2）、清除朝向、游標移到角色槽 0、`RET`。src/ 寫成 fd2_cutscene_event_trigger(0x37)、第 2 頁的對話呼叫、fd2_clear_all_chars_facing()、fd2_pan_cursor_to_char(0)。重建版在同一個位移以同一條跳躍接到同一個落點（目的檔 chinit.obj 的跳躍落點與原版逐一相同），所以 src/ 把整段寫出來與原版行為相同 |
