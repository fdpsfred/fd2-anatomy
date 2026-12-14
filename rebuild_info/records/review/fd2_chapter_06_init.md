# fd2_chapter_06_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003314b-00033150 | src/field/chinit.c:408-409 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個執行路徑沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033155-00033155 | src/field/chinit.c:410 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 0003315a-0003315a | src/field/chinit.c:411 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE`；寫在對話呼叫之前，src/ 的順序相同 |
| 00033164-00033164 | src/field/chinit.c:412-415 | 行為相同 | `JMP 0x3344D`：落點在 fd2_chapter_12_init 本體，由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0 後 `JMP 0x33206`（fd2_chapter_07_init 本體）；0x33206 以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數），呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用，再 `JMP 0x33140`；0x33140 推入角色槽 0、呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4`、不帶位元組數的 `RET`（不設定 EAX，對應 void 回傳）。以 `JMP` 進入，堆疊頂端是本函式的返回位址，`RET` 直接回到呼叫者。途中沒有清除朝向，也沒有寫入 [0x51A83]（0x3315A 那一次在跳躍之前）。src/ 寫成第 0 頁的對話呼叫（九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入）與 fd2_pan_cursor_to_char(0)。重建版在同一個位移以同一條跳躍接到同一個落點（建置的 FD2.EXE 中跳到 fd2_chapter_12_init+0x58，原版是 0x3344D＝0x333F5+0x58），所以 src/ 把整段寫出來與原版行為相同 |
