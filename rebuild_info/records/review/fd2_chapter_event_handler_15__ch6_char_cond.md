# fd2_chapter_event_handler_15__ch6_char_cond

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000347d9-000347de | src/field/chevt1.c:889-891 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 的統一單參數 cdecl）在本體沒有被讀取，src/ 以 `(void)event_arg;` 表示不使用；沒有回傳值 |
| 000347e3-000347ef | src/field/chevt1.c:893 | 行為相同 | `PUSH 0x8`（runtime_char 欄位 8，第 6 章對話段落 2 開頭說話的王國軍小隊長）後 `CALL 0x3453E`（`fd2_check_char_is_dead`，cdecl、參數 `uint32`），本函式以 `ADD ESP,0x4` 清除；`TEST EAX,EAX` 後 `JNZ 0x34818`：回傳值非 0（已死亡）跳到 `RET`，與 src/ 的 `== 0` 條件相同，只測零、沒有號性問題 |
| 000347f1-00034815 | src/field/chevt1.c:894-895 | 行為相同 | 由右到左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、對話段落編號 2，0x3480A `PUSH dword ptr [0x53A79]` 以 32 位元讀取推入 `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數，src/ 以 `(uint32)` 轉型原值傳入），0x34810 `CALL 0x15F84`（`fd2_display_dialog_scene`），0x34815 `ADD ESP,0x24` 清除九個參數，回傳值不使用。這一段同時是 fd2_chapter_event_handler_32__ch22_sara_recruit 由 0x35295 跳入的共用尾段，那是編譯器的尾段合併，不影響本函式 |
| 00034818-00034818 | src/field/chevt1.c:896-897 | 行為相同 | `RET`：兩條路徑（已死亡跳過、顯示對話後）都在此返回，由呼叫者清除本函式的參數 |
