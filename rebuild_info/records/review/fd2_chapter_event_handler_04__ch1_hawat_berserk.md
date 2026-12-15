# fd2_chapter_event_handler_04__ch1_hawat_berserk

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000343e2-000343e7 | src/field/chevt1.c:352-354 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與共用尾段都不讀入口 ESP 以上的位置（src/ 以 `(void)event_arg` 表示），沒有回傳值；不保存也不使用 EBX |
| 000343ec-000343f6 | src/field/chevt1.c:356 | 行為相同 | `MOV EAX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr` 的指標值，`ADD EAX,0x410` 是常數索引 0xD 乘 `RUNTIME_CHAR_SIZE`（0x50）折成的位移，`MOV byte ptr [EAX+6],1` 以 byte 寫入第 0xD 個元素的 `team`（+0x06，uint8）為 `TEAM_NPC`（1）；寫前不讀原值，沒有範圍檢查，與 src/ 的指派相同 |
| 000343fa-00034421 | src/field/chevt1.c:357-358 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 7，再 `PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數），`CALL fd2_display_dialog_scene`（0x15F84），`ADD ESP,0x24` 清除 9 個參數後 `RET`；回傳值不使用；這段同時是 fd2_chapter_event_handler_11__ch5_dialog_with_state 在 0x34711 跳進來的共用尾段，跳入時堆疊與本函式入口相同 |
