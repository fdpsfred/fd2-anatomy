# fd2_chapter_event_handler_28__ch17_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034fcb-00034fd0 | src/field/chevt1.c:1746-1748 | 行為相同 | `PUSH 0x28`／`CALL __CHK` 是編譯器的堆疊探測序言，src/ 省略；入口 ESP+4 的 event_arg 在整條路徑上都沒有被讀取（src/ `(void)event_arg`） |
| 00034fd5-00034fdc | src/field/chevt1.c:1750 | 行為相同 | `PUSH 2`、`CALL fd2_load_chapter_portraits_and_dump_tmp`（0x10B4E）、`ADD ESP,4`：出場群組 2（callee 0x10BE4-0x10BEA 以出場紀錄 +0x15 比較），回傳值不用；與 src/ 字面值 2 相同 |
| 00034fdf-00034fe8 | src/field/chevt1.c:1751 | 行為相同 | 先推 `0x25` 再推 `0x11`，`CALL fd2_pan_cursor_and_window`（0x135DD）、`ADD ESP,8`：cdecl 第 1 個參數是目標 X 0x11、第 2 個是目標 Y 0x25（callee 在 0x135FC、0x13631 與視窗原點有號比較，兩值都是小正數），與 src/ `(0x11, 0x25)` 的順序相同；回傳值不用 |
| 00034feb | src/field/chevt1.c:1752-1754 | 行為相同 | `JMP 0x34BF6`，此時 ESP 等於入口，進入 fd2_spawn_group_1_and_show_dialog_page_1 的對話呼叫：0x34BF6-0x34C0F 推 `1`、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、頁 `1` 與 `data_fd2_current_chapter_text_ptr` 的值，0x34C15 `CALL fd2_display_dialog_scene`、0x34C1A `ADD ESP,0x24`、0x34C1D `RET` 回到本函式的呼叫者；跳過該本體 0x34BEC 的出場群組 1 載入。等於 src/ 的單一呼叫與函式結尾，回傳值不用 |
