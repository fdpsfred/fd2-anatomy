# fd2_chapter_event_handler_35__ch23_mech_captain_defeat

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035321-00035326 | src/field/chevt2.c:316-318 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg（經擊倒掉落路徑進入時是 fd2_process_battle_drop_entries 推入的接收者索引），本體與 0x35354 起的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 0003532b-0003534f | src/field/chevt2.c:320-321 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 5、`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數），`CALL fd2_display_dialog_scene`（0x15F84），`ADD ESP,0x24` 由呼叫者清除 9 個參數；回傳值不使用 |
| 00035352-0003535c | src/field/chevt2.c:322-323 | 行為相同 | 推入起始槽 0x12 後 `CALL fd2_kill_runtime_chars_from_index_to_end`（0x35BBA），`ADD ESP,4` 清除，`RET` 返回；0x35354 起的三條指令同時是 fd2_chapter_event_handler_53__ch30_final_boss_defeat 在 0x360BB 以 JMP 借用的尾段，src/ 各自寫成完整的呼叫，與編譯器合併相同程式碼的結果一致 |
