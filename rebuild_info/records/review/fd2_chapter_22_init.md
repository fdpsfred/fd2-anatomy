# fd2_chapter_22_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003367e-00033683 | src/field/chinit.c:950-951 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個執行路徑沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033688-00033688 | src/field/chinit.c:952 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 0003368d-00033696 | src/field/chinit.c:953 | 行為相同 | 先推入 Y＝0x1C、後推入 X＝0x10，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x10, 0x1C) 相同 |
| 00033699-0003369b | src/field/chinit.c:954-959 | 行為相同 | 推入過場事件編號 0x43 後 `JMP 0x33440`：落點在 fd2_chapter_12_init 本體，呼叫 0x1366A fd2_cutscene_event_trigger、`ADD ESP,4`、呼叫 0x134E4 fd2_clear_all_chars_facing，接著 0x3344D 起由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0 後 `JMP 0x33206`；0x33206 以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數），呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用，再 `JMP 0x33140`；0x33140 推入角色槽 0、呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4`、不帶位元組數的 `RET`（不設定 EAX，對應 void 回傳）。以 `JMP` 進入，堆疊頂端是本函式的返回位址，`RET` 直接回到呼叫者。途中沒有寫入 [0x51A83]。src/ 寫成 fd2_cutscene_event_trigger(0x43)、fd2_clear_all_chars_facing()、第 0 頁的對話呼叫（九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入）與 fd2_pan_cursor_to_char(0)。重建版在同一個位移以同一條跳躍接到同一個落點（建置的 FD2.EXE 中跳到 fd2_chapter_12_init+0x4B，原版是 0x33440＝0x333F5+0x4B），所以 src/ 把整段寫出來與原版行為相同 |
