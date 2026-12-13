# fd2_chapter_event_handler_2a__ch18_dialog

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003505f-00035064 | src/field/chevt1.c:1900-1902 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器；堆疊參數 `event_arg` 由呼叫者清除（cdecl），本體與借用的尾段 0x34C0F-0x34C1D 都沒有讀它，src/ 以 `(void)event_arg` 表示 |
| 00035069-00035070 | src/field/chevt1.c:1904 | 行為相同 | `PUSH 0x1` 後 `CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`），唯一的參數是出場群組 1（callee 0x10BE4-0x10BEA 只建立出場紀錄 +0x15 等於它的角色），與 `fd2_load_chapter_portraits_and_dump_tmp(1)` 相同；`ADD ESP,0x4` 清除；回傳值不使用 |
| 00035073-0003508a | src/field/chevt1.c:1906-1907 | 行為相同 | 由右到左推入肖像眨眼旗標 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）與頁編號 6，共 8 個，與 src/ 呼叫的第 9 到第 2 個參數依序相同 |
| 0003508c | src/field/chevt1.c:1905-1908 | 行為相同 | `JMP 0x34C0F` 進入 fd2_show_chapter_dialog_with_portrait_set_1 的共用尾段：`PUSH dword ptr [0x53A79]` 推 `data_fd2_current_chapter_text_ptr` 的指標值當第 1 個參數，`CALL 0x15F84` 呼叫 `fd2_display_dialog_scene`，`ADD ESP,0x24` 清除 9 個參數，`RET` 回到本函式的呼叫者；回傳值不用。進入尾段時 ESP 是本函式入口減 0x20，整段等於 src/ 的單一 cdecl 呼叫加函式結尾 |
