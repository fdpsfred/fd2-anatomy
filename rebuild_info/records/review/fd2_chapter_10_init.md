# fd2_chapter_10_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003332b-00033330 | src/field/chinit.c:573-576 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個執行路徑沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033335-00033335 | src/field/chinit.c:577 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 0003333a-00033343 | src/field/chinit.c:578 | 行為相同 | 先推入 Y＝0、後推入 X＝0xA，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0xA, 0) 相同 |
| 00033346-00033350 | src/field/chinit.c:580-583 | 行為相同 | 以 32 位元讀取 [0x53A45] `data_fd2_battle_runtime_char_array_ptr`，`ADD EAX,0xFA0`（0x32 × `runtime_char` 大小 0x50）求出槽 0x32 的位址，再以 `MOV byte [EAX+0x26],0x64` 8 位元寫入 100；+0x26 是 `status_turns`（+0x22）的第 `STATUS_PARALYSIS`（4）項，`uint8`。src/ 把位址存進區域指標 `unit`（`data_fd2_battle_runtime_char_array_ptr + 0x32`）再寫入欄位，編出的就是先 `ADD` 位址、欄位位移留在定址模式的這兩條（直接寫 `ptr[0x32].status_turns[...]` 會把兩個位移併成一條 `MOV byte [EAX+0xFC6]`，行為相同、指令不同） |
| 00033354-0003335e | src/field/chinit.c:584-585 | 行為相同 | 重新讀取 [0x53A45]，`ADD EAX,0xFF0`（0x33 × 0x50）求出槽 0x33 的位址，`MOV byte [EAX+0x26],0x64` 寫入 100，與上一段相同的寫法；指標在兩次寫入之間重讀，與 src/ 每次重新取全域相同 |
| 00033362-00033362 | src/field/chinit.c:586-589 | 行為相同 | `JMP 0x3344D`：落點在 fd2_chapter_12_init 本體，由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0 後 `JMP 0x33206`（fd2_chapter_07_init 本體）；0x33206 以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數），呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用，再 `JMP 0x33140`；0x33140 推入角色槽 0、呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4`、不帶位元組數的 `RET`（不設定 EAX，對應 void 回傳）。以 `JMP` 進入，堆疊頂端是本函式的返回位址，`RET` 直接回到呼叫者。途中沒有清除朝向，也沒有寫入 [0x51A83]。src/ 寫成第 0 頁的對話呼叫（九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入）與 fd2_pan_cursor_to_char(0)。重建版在同一個位移以同一條跳躍接到同一個落點（建置的 FD2.EXE 中跳到 fd2_chapter_12_init+0x58，原版是 0x3344D＝0x333F5+0x58），所以 src/ 把整段寫出來與原版行為相同 |
