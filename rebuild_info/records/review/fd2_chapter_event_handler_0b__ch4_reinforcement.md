# fd2_chapter_event_handler_0b__ch4_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034565-0003456a | src/field/chevt1.c:513-515 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 的統一單參數 cdecl）在本體與跳入的共用尾段 0x3452F-0x3453D 都沒有被讀取，src/ 以 `(void)event_arg;` 表示不使用；沒有回傳值 |
| 0003456f-00034576 | src/field/chevt1.c:517 | 行為相同 | `PUSH 0x2`（出場群組 2）後 `CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`），cdecl 由本函式以 `ADD ESP,0x4` 清除；回傳值不使用 |
| 00034579-00034592 | src/field/chevt1.c:518-520 | 行為相同 | 由右到左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、對話段落編號 2，再 `JMP 0x3452F` 進入 fd2_chapter_event_handler_09__ch3_reinforcement 的共用尾段：0x3452F `PUSH dword ptr [0x53A79]` 以 32 位元讀取推入 `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數，src/ 以 `(uint32)` 轉型原值傳入），0x34535 `CALL 0x15F84`（`fd2_display_dialog_scene`），0x3453A `ADD ESP,0x24` 清除九個參數，回傳值不使用；0x3453D `RET` 由呼叫者清除本函式的參數。九個引數的順序與值與 src/ 相同；原版的尾段合併是編譯器把相同結尾併在一起的結果，src/ 寫出完整呼叫，建置的機器碼與改寫前相同 |
