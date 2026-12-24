# fd2_chapter_17_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000335aa-000335af | src/field/chinit.c:850-851 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個執行路徑沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 000335b4-000335b4 | src/field/chinit.c:852 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 000335b9-000335c5 | src/field/chinit.c:853 | 行為相同 | 推入角色編號 0x12 `CHAR_MITTI`，呼叫 0x33499 fd2_check_party_has_char_id（cdecl 一個參數），`ADD ESP,4` 清除；`TEST EAX,EAX`／`JNZ 0x3344D` 以整個 32 位元回傳值判斷，不是 0（蜜蒂在名冊中）就略過載入、直接跳到對話尾段。src/ 的回傳型別是 `uint32`，`== 0` 編成同樣的 `TEST EAX,EAX`，不成立時略過 if 區塊；重建版的 `JNZ` 同樣跳到 fd2_chapter_12_init+0x58 |
| 000335cb-000335d2 | src/field/chinit.c:854 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_place_spawn_group_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除；前後沒有寫入 `data_fd2_chapter_spawn_exact_position_flag`，src/ 也沒有 |
| 000335d5-000335d5 | src/field/chinit.c:855-859 | 行為相同 | `JMP 0x3344D`：落點在 fd2_chapter_12_init 本體，由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0 後 `JMP 0x33206`（fd2_chapter_07_init 本體）；0x33206 以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數），呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用，再 `JMP 0x33140`；0x33140 推入角色槽 0、呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4`、不帶位元組數的 `RET`（不設定 EAX，對應 void 回傳）。以 `JMP` 進入，堆疊頂端是本函式的返回位址，`RET` 直接回到呼叫者。途中沒有清除朝向，也沒有寫入 [0x51A83]。src/ 寫成第 0 頁的對話呼叫（九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入）與 fd2_pan_cursor_to_char(0)。重建版在同一個位移以同一條跳躍接到同一個落點（建置的 FD2.EXE 中跳到 fd2_chapter_12_init+0x58，原版是 0x3344D＝0x333F5+0x58），所以 src/ 把整段寫出來與原版行為相同 |
