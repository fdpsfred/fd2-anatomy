# fd2_chapter_event_handler_46__ch28_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035b05-00035b0a | src/field/chevt2.c:1008-1010 | 行為相同 | `PUSH 0x28`／`CALL 0x36CD7`（`__CHK`）是編譯器序言的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；沒有保存暫存器、沒有區域框架。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x46 項 0x51CA9 的統一單參數 cdecl）在本體與借用的尾段 0x359FF-0x35A2E 都沒有被讀取，src/ 以 `(void)event_arg;` 表示不使用 |
| 00035b0f-00035b1a | src/field/chevt2.c:1012 | 行為相同 | 由右到左推入 0（`AI_CLASS_ATTACK_SEEK_ADVANCE`，以 32 位元立即數傳給 uint32 參數）、結束索引 0x2D、起始索引 0x29，0x35B15 `CALL 0x3419C`（`fd2_set_combat_aux_block_byte_d_low4_for_char_range`，cdecl 三個參數），0x35B1A `ADD ESP,0xC` 清除；引數順序與值與 src/ 相同。callee 以有號比較走過 0x29～0x2D 共 5 個元素，只換 `ai_class` 的低 4 bit |
| 00035b1d-00035b41 | src/field/chevt2.c:1013-1014 | 行為相同 | 由右到左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、對話段落編號 5，0x35B36 `PUSH dword ptr [0x53A79]` 推入 `data_fd2_current_chapter_text_ptr` 的值（src/ 以 `(uint32)` 轉型原值傳入），0x35B3C `CALL 0x15F84`（`fd2_display_dialog_scene`），0x35B41 `ADD ESP,0x24` 清除，回傳值不使用 |
| 00035b44-00035b4f | src/field/chevt2.c:1015 | 行為相同 | 推入出場群組值 3、目標 Y 7、目標 X 8，0x35B4A `CALL 0x35822`（`fd2_cinematic_chapter_portrait_dump_with_white_flash`），0x35B4F `ADD ESP,0xC` 清除 |
| 00035b52-00035b5d | src/field/chevt2.c:1016 | 行為相同 | 推入出場群組值 4、目標 Y 7、目標 X 4，0x35B58 `CALL 0x35822`，0x35B5D `ADD ESP,0xC` 清除 |
| 00035b60-00035b66 | src/field/chevt2.c:1017-1020 | 行為相同 | 推入出場群組值 5、目標 Y 7、目標 X 0，0x35B66 `JMP 0x359FF` 進入 fd2_chapter_event_handler_42__ch28_dialog_only 的尾段：0x359FF `CALL 0x35822` 用這三個參數、0x35A04 `ADD ESP,0xC` 清除，接著推入與 src/ 相同的九個參數顯示對話段落 6（0x35A07-0x35A2B），0x35A2E `RET` 由呼叫者清除本函式的參數；EAX 是對話函式的回傳值，呼叫者不使用，src/ 宣告為 void。src/ 寫出完整的第三次立繪過場與第 6 段對話，共用尾段是編譯器合併相同指令序列的結果 |
