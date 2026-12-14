# fd2_chapter_event_handler_42__ch28_dialog_only

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000359c8-000359cd | src/field/chevt2.c:864-866 | 行為相同 | `PUSH 0x28`／`CALL 0x36CD7`（`__CHK`）是編譯器序言的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；沒有保存暫存器、沒有區域框架。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x42 項 0x51C99 的統一單參數 cdecl）在本體沒有被讀取，src/ 以 `(void)event_arg;` 表示不使用 |
| 000359d2-000359f6 | src/field/chevt2.c:868-869 | 行為相同 | 由右到左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、對話段落編號 3，0x359EB `PUSH dword ptr [0x53A79]` 以 32 位元讀取推入 `data_fd2_current_chapter_text_ptr` 的值（src/ 以 `(uint32)` 轉型原值傳入）；0x359F1 `CALL 0x15F84`（`fd2_display_dialog_scene`），0x359F6 `ADD ESP,0x24` 由呼叫者清除九個參數，回傳值不使用。九個引數的順序與值與 src/ 相同 |
| 000359f9-00035a04 | src/field/chevt2.c:870 | 行為相同 | 推入出場群組值 1、目標 Y 0x12、目標 X 0x11，0x359FF `CALL 0x35822`（`fd2_cinematic_chapter_portrait_dump_with_white_flash`，cdecl 三個參數），0x35A04 `ADD ESP,0xC` 清除；引數順序與值與 src/ 相同。0x359FF 起也是 fd2_chapter_event_handler_46__ch28_dialog_with_state 從 0x35B66 跳進來的共用尾段，那條路徑的三個參數由 handler_46 自己推入，本段的 CALL 與清除對兩條路徑相同 |
| 00035a07-00035a2e | src/field/chevt2.c:871-873 | 行為相同 | 同第一次對話的八個常數，段落編號改為 6，0x35A20 推入 `data_fd2_current_chapter_text_ptr` 的值，0x35A26 `CALL 0x15F84`，0x35A2B `ADD ESP,0x24` 清除，0x35A2E `RET` 由呼叫者清除本函式的參數；結束時 EAX 是對話函式的回傳值，呼叫者不使用，src/ 宣告為 void。0x35A20 起與 0x35A2E 也被 fd2_chapter_event_handler_31__ch22_turn_gated 借用（0x3525C、0x3523D），是編譯器合併相同尾段的結果，不影響本函式 |
