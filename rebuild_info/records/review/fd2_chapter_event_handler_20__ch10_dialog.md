# fd2_chapter_event_handler_20__ch10_dialog

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034be2 | src/field/chevt1.c:1341-1348 | 行為相同 | `PUSH 0x28` 是 `__CHK` 堆疊探測序言的大小（編譯器產生，src/ 沒有對應），之後不跳躍、直接落入 0x34BE7 的 `CALL __CHK`，執行 fd2_spawn_group_1_and_show_dialog_page_1 的本體（逐段對照見該函式的紀錄）：`__CHK` 以 `RET 4` 取走 0x28 後 ESP 等於本函式入口，0x34BEC `PUSH 1`／0x34BEE `CALL fd2_load_chapter_portraits_and_dump_tmp`／0x34BF3 `ADD ESP,4` 等於 src/ 1345 行（出場群組 1），0x34BF6-0x34C1A 以 cdecl 推 9 個參數呼叫 `fd2_display_dialog_scene` 並清除，等於 src/ 1346-1347 行（頁 1、`SCREEN_BASE`、`SCREEN_PITCH`、`DIALOG_TEXT_FILL_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_BG_COLOR`、`DIALOG_LINE_HEIGHT`、眨眼旗標 1），0x34C1D `RET` 回到本函式的呼叫者。入口 ESP+4 的 event_arg 在整條路徑上都沒有被讀取（src/ `(void)event_arg`）；兩個回傳值都不用；沒有其他全域寫入 |
