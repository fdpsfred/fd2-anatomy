# fd2_chapter_event_handler_32__ch22_sara_recruit

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035261-00035266 | src/field/chevt2.c:139-141 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 的統一單參數 cdecl）在本體與跳入的共用尾段 0x347F1-0x34818 都沒有被讀取，src/ 以 `(void)event_arg;` 表示不使用；沒有回傳值 |
| 0003526b-00035272 | src/field/chevt2.c:143 | 行為相同 | `PUSH 0x2`（出場群組 2；第 22 章的出場紀錄中只有索引 56（從 0 起算，team 2、角色 0x14、等級 12 的我方單位莎拉）屬於這一群）後 `CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`），cdecl 由本函式以 `ADD ESP,0x4` 清除；回傳值不使用 |
| 00035275-0003527e | src/field/chevt2.c:144 | 行為相同 | 先推 0x2A（第 2 個參數，目標 Y）再推 0x10（第 1 個參數，目標 X），`CALL 0x135DD`（`fd2_pan_cursor_and_window`，兩個 `int` 參數），`ADD ESP,0x8` 清除；參數順序與 src/ `(0x10, 0x2A)` 相同 |
| 00035281-00035288 | src/field/chevt2.c:145 | 行為相同 | `PUSH 0x8` 後 `CALL 0x17AA9`（`fd2_wait_n_bios_ticks`），`ADD ESP,0x4` 清除 |
| 0003528b-00035292 | src/field/chevt2.c:146 | 行為相同 | `PUSH 0x14`（`CHAR_SARA`）後 `CALL 0x112A5`（`fd2_init_runtime_char_from_base_growth`，參數 `uint32`），`ADD ESP,0x4` 清除；它在名冊末端加入莎拉並把隊伍人數加 1 |
| 00035295-00035295 | src/field/chevt2.c:148-150 | 行為相同 | `JMP 0x347F1`：此時 ESP 已回到入口值，跳進 fd2_chapter_event_handler_15__ch6_char_cond 的尾段，由右到左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、對話段落編號 2 與 32 位元讀取的 `data_fd2_current_chapter_text_ptr`（0x3480A），0x34810 `CALL 0x15F84`（`fd2_display_dialog_scene`），0x34815 `ADD ESP,0x24` 清除九個參數、回傳值不使用，0x34818 `RET` 由呼叫者清除本函式的參數。九個引數的順序與值與 src/ 相同；尾段合併是編譯器把相同結尾併在一起的結果，src/ 寫出完整呼叫 |
