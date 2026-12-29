# fd2_chapter_event_handler_05__ch13_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034d68-00034d6d | src/field/chevt1.c:1410-1415 | 行為相同 | `PUSH 0x28` 是 `__CHK` 堆疊探測的大小，`JMP 0x34BE7` 跳到 fd2_spawn_group_1_and_show_dialog_page_1 開頭的 `CALL __CHK`；`__CHK` 取走 0x28 後 ESP 等於本函式入口，本體載入出場群組 1、顯示章節文字第 1 頁，0x34C1D 的 `RET` 直接回到本函式的呼叫者。src/ 省略探測，以呼叫該函式表示，副作用相同（同一組參數的兩次呼叫，沒有其他全域寫入）；入口 ESP+4 的 event_arg 沒有被讀取（src/ `(void)event_arg`），回傳 void |
