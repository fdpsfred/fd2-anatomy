# fd2_chapter_event_handler_22__ch10_boss_defeat

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034c6c | src/field/chevt1.c:1485-1487 | 行為相同 | `PUSH 0x28` 是編譯器序言的堆疊探測大小，與緊接的 `JMP 0x34901` 合起來等於 fd2_chapter_event_handler_18__ch7_captain_defeat 自己的 `PUSH 0x28`、`CALL __CHK`（0x36CD7）序言，由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x22 項 0x51C19 的統一單參數 cdecl）在本體與借用的 0x34901、0x34906-0x3491F、0x34C0F-0x34C1D 都沒有被讀取，src/ 以 `(void)event_arg;` 表示不使用；沒有回傳值 |
| 00034c71 | src/field/chevt1.c:1489-1490 | 行為相同 | `JMP 0x34901` 進入 handler_18 的 `CALL __CHK`，之後落入 0x34906 起的推參數本體：由右到左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、對話段落編號 3，再 0x3491F `JMP 0x34C0F` 進入 fd2_spawn_group_1_and_show_dialog_page_1 的共用尾段：0x34C0F `PUSH dword ptr [0x53A79]` 以 32 位元讀取推入 `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數，src/ 以 `(uint32)` 轉型原值傳入），0x34C15 `CALL 0x15F84`（`fd2_display_dialog_scene`），0x34C1A `ADD ESP,0x24` 清除九個參數，回傳值不使用；0x34C1D `RET` 由呼叫者清除本函式的參數。九個引數的順序與值與 src/ 相同；原版借用整個本體是編譯器合併相同函式本體的結果，src/ 寫出完整呼叫 |
