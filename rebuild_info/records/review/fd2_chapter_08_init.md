# fd2_chapter_08_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033219-0003321e | src/field/chinit.c:494-495 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033223-00033223 | src/field/chinit.c:496 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00033228-00033231 | src/field/chinit.c:497 | 行為相同 | 先推入 Y＝0x20、後推入 X＝7，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (7, 0x20) 相同 |
| 00033234-0003323b | src/field/chinit.c:498 | 行為相同 | 推入過場事件編號 0x1F，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 0003323e-00033262 | src/field/chinit.c:499-500 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00033265-0003326e | src/field/chinit.c:501 | 行為相同 | 先推入 Y＝0x17、後推入 X＝7，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (7, 0x17) 相同 |
| 00033271-00033278 | src/field/chinit.c:502-507 | 行為相同 | 推入過場事件編號 0x20，呼叫 0x1366A fd2_cutscene_event_trigger，返回後 `JMP 0x33028`：落點在 fd2_chapter_04_init 本體，`ADD ESP,4` 清除這個參數，再推入第 1 頁對話的八個參數（0x3302B-0x33042，頁編號 1）並 `JMP 0x3312D` 到 fd2_chapter_05_init 的尾段（推入文字指標、對話呼叫、清除朝向、游標移到角色槽 0、`RET`）。src/ 寫成 fd2_cutscene_event_trigger(0x20)、第 1 頁的對話呼叫、fd2_clear_all_chars_facing()、fd2_pan_cursor_to_char(0)；本函式沒有寫入 [0x51A83] 的指令，src/ 也沒有。重建版在同一個位移以同一條跳躍接到同一個落點（目的檔 chinit.obj 的跳躍落點與原版逐一相同），所以 src/ 把整段寫出來與原版行為相同 |
