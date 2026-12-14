# fd2_chapter_event_handler_44__ch28_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035a48-00035a4d | src/field/chevt2.c:933-935 | 行為相同 | `PUSH 0x28`、`CALL 0x36CD7`（`__CHK`）是編譯器序言的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；沒有保存暫存器、沒有 `SUB ESP`。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x44 項 0x51CA1 的統一單參數 cdecl，呼叫端如 0x1AC21 以 `ADD ESP,4` 清除）在整個本體都沒有被讀取，src/ 以 `(void)event_arg;` 表示不使用 |
| 00035a52-00035a76 | src/field/chevt2.c:937-938 | 行為相同 | 由右到左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、對話段落編號 4，0x35A6B `PUSH dword ptr [0x53A79]` 以 32 位元讀取推入 `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數，src/ 以 `(uint32)` 轉型原值傳入）；0x35A71 `CALL 0x15F84`（`fd2_display_dialog_scene`），0x35A76 `ADD ESP,0x24` 清除九個參數，回傳值不使用。參數順序與值與 src/ 相同 |
| 00035a79-00035a84 | src/field/chevt2.c:939 | 行為相同 | 依序推入出場群組 2、tile Y 7、tile X 0xE（cdecl 由右到左），0x35A7F `CALL 0x35822`（`fd2_cinematic_chapter_portrait_dump_with_white_flash`），0x35A84 `ADD ESP,0xC` 清除，回傳值不使用 |
| 00035a87-00035aab | src/field/chevt2.c:940-941 | 行為相同 | 與第一次對話相同的八個立即數，段落編號改為 6，再推入 `[0x53A79]`；0x35AA6 `CALL 0x15F84`（`fd2_display_dialog_scene`），0x35AAB `ADD ESP,0x24` 清除 |
| 00035aae-00035ab7 | src/field/chevt2.c:943-944 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`），`MOV byte ptr [EAX+0x12],1` 以 byte 寬度寫入第 0x12 項，與 src/ 的 `uint8` 陣列元素寫入相同；沒有條件，這是本函式唯一的全域寫入，沒有 I/O 或亂數抽取。`RET` 不清堆疊；EAX 留著指標值但呼叫端不使用，與 `void` 相同。這一段也是 `fd2_chapter_event_handler_49__ch29_dragon_down_1` 在 0x35C2D JMP 進入的尾段，是編譯器合併相同指令序列的結果，兩個函式在 src/ 各自寫出這次寫入 |
