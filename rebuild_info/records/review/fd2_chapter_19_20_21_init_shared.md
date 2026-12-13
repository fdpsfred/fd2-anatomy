# fd2_chapter_19_20_21_init_shared

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033674-00033674 | src/field/chinit.c:1028-1029 | 行為相同 | `PUSH 0x28` 是編譯器堆疊探測的框架大小參數，由跳躍落點 0x33470 的 `CALL` 0x36CD7 __CHK 消耗（__CHK 以 `RET 4` 取走）；不保存暫存器、不配置框架。整個執行路徑沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033679-00033679 | src/field/chinit.c:1030-1034 | 行為相同 | `JMP 0x33470`：落點是 fd2_chapter_13_init（0x3346B）本體中呼叫 __CHK 的 `CALL`，之後呼叫 0x205DA fd2_init_battle_state_for_chapter（沒有參數，不使用回傳值）、`JMP 0x3344D`；0x3344D-0x33466 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0 後 `JMP 0x33206`；0x33206 以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數），呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用，再 `JMP 0x33140`；0x33140 推入 0、呼叫 0x12D7B fd2_pan_cursor_to_char，`ADD ESP,4`、`RET`。途中沒有清除朝向，也沒有寫入 [0x51A83]。src/ 寫成 fd2_init_battle_state_for_chapter()、第 0 頁的對話呼叫（九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入）、fd2_pan_cursor_to_char(0)。重建版的 fd2_chapter_19_20_21_init_shared 同樣只有 `PUSH 0x28` 與跳到 fd2_chapter_13_init 呼叫 __CHK 那條 `CALL` 的 `JMP`（建置的 FD2.EXE 中 0x15B9B／0x15BA0 → 0x159CA），所以 src/ 把整段寫出來與原版行為相同 |
