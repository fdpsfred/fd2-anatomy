# fd2_chapter_event_handler_38__ch25_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035487-0003548c | src/field/chevt2.c:429-431 | 行為相同 | `PUSH 0x28`／`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，src/ 省略；入口 ESP+4 的 event_arg 在整條路徑上都沒有被讀取（src/ `(void)event_arg`），0x354D8 跳進的 fd2_clear_all_chars_facing 也不讀參數 |
| 00035491-0003549a | src/field/chevt2.c:433 | 行為相同 | 先推 `0x28` 再推 `6`，`CALL fd2_pan_cursor_and_window`（0x135DD）、`ADD ESP,8`：cdecl 第 1 個參數是目標 X 6、第 2 個是目標 Y 0x28（callee 與視窗原點有號比較，兩值都是小正數），與 src/ `(6, 0x28)` 的順序相同；回傳值不用 |
| 0003549d-000354a4 | src/field/chevt2.c:434 | 行為相同 | `PUSH 1`、`CALL fd2_load_chapter_portraits_and_dump_tmp`（0x10B4E）、`ADD ESP,4`：出場群組 1（callee 0x10BE4-0x10BEA 以出場紀錄 +0x15 比較），回傳值不用；與 src/ 字面值 1 相同 |
| 000354a7-000354ae | src/field/chevt2.c:435 | 行為相同 | `PUSH 0x4A`、`CALL fd2_cutscene_event_trigger`（0x1366A）、`ADD ESP,4`：過場事件編號 0x4A，回傳值不用；與 src/ 字面值 0x4A 相同 |
| 000354b1-000354d5 | src/field/chevt2.c:436-437 | 行為相同 | 依序推 `1`、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、頁 `5` 與 `data_fd2_current_chapter_text_ptr`（0x53A79）的值，`CALL fd2_display_dialog_scene`（0x15F84）、`ADD ESP,0x24` 清除 9 個參數；cdecl 參數順序與 src/ 相同，回傳值不用 |
| 000354d8 | src/field/chevt2.c:438-439 | 行為相同 | `JMP 0x134E4`，此時 ESP 等於入口：尾端呼叫 fd2_clear_all_chars_facing，由它的 RET 回到本函式的呼叫者；等於 src/ 的無參數呼叫後返回，回傳值不用（src/ 宣告為 void） |
