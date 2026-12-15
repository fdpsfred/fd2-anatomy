# fd2_chapter_event_handler_00__ch1_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000341db-000341e5 | src/field/chevt1.c:171-173 | 行為相同 | 編譯器序言 `PUSH 0x2C`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`PUSH EBX` 保存 callee-saved 暫存器；函式以 cdecl 從堆疊取 1 個參數 event_arg（事件處理表 0x51B91 的統一參數），本體不讀它（src/ 以 `(void)event_arg` 表示） |
| 000341e6-000341ed | src/field/chevt1.c:175 | 行為相同 | 推入 `CHAR_HANNO`（1），`CALL fd2_init_runtime_char_from_base_growth`（0x112A5），`ADD ESP,4` 由呼叫者清除；回傳值不使用 |
| 000341f0-000341f7 | src/field/chevt1.c:176 | 行為相同 | 推入出場群組 3，`CALL fd2_load_chapter_portraits_and_dump_tmp`（0x10B4E），`ADD ESP,4` |
| 000341fa-00034203 | src/field/chevt1.c:177 | 行為相同 | 由右到左先推 Y 8、再推 X 5，`CALL fd2_pan_cursor_and_window`（0x135DD），`ADD ESP,8`；參數順序與 src/ 的 (5, 8) 相同 |
| 00034206-0003420d | src/field/chevt1.c:178 | 行為相同 | 推入 1（略過調色盤循環的旗標），`CALL fd2_composite_battle_frame`（0x11CAC），`ADD ESP,4` |
| 00034210-00034217 | src/field/chevt1.c:179 | 行為相同 | 推入 0x64（100 毫秒），`CALL delay`（0x375B2，CRT 的 thunk），`ADD ESP,4` |
| 0003421a-00034221 | src/field/chevt1.c:180 | 行為相同 | 推入過場事件編號 7，`CALL fd2_cutscene_event_trigger`（0x1366A），`ADD ESP,4` |
| 00034224-00034224 | src/field/chevt1.c:181 | 行為相同 | `CALL fd2_clear_keyboard_buffer`（0x4E031），沒有參數 |
| 00034229-0003424d | src/field/chevt1.c:182-183 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 0xB、`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數），`CALL fd2_display_dialog_scene`（0x15F84），`ADD ESP,0x24` 由呼叫者清除 9 個參數；回傳的結束輸出位址不使用 |
| 00034250-00034250 | src/field/chevt1.c:184 | 行為相同 | `MOV dword ptr [0x51A83],0x0`：以 dword 把 `data_fd2_battle_cursor_overlay_mode` 寫成 `CURSOR_OVERLAY_NONE`（0），寫前不讀原值；位在第一段對話之後、載入群組 7 之前，與 src/ 順序相同 |
| 0003425a-00034261 | src/field/chevt1.c:186 | 行為相同 | 推入出場群組 7，`CALL fd2_load_chapter_portraits_and_dump_tmp`（0x10B4E），`ADD ESP,4` |
| 00034264-0003426b | src/field/chevt1.c:187 | 行為相同 | 推入 1，`CALL fd2_composite_battle_frame`（0x11CAC），`ADD ESP,4` |
| 0003426e-00034275 | src/field/chevt1.c:188 | 行為相同 | 推入 0x64，`CALL delay`（0x375B2），`ADD ESP,4` |
| 00034278-0003427f | src/field/chevt1.c:189 | 行為相同 | 推入過場事件編號 8，`CALL fd2_cutscene_event_trigger`（0x1366A），`ADD ESP,4` |
| 00034282-00034282 | src/field/chevt1.c:190 | 行為相同 | `CALL fd2_clear_keyboard_buffer`（0x4E031） |
| 00034287-000342ab | src/field/chevt1.c:191-192 | 行為相同 | 與第一次對話相同的 9 個參數，只有段落編號是 3；`PUSH dword ptr [0x53A79]`、`CALL fd2_display_dialog_scene`（0x15F84）、`ADD ESP,0x24`；回傳值不使用 |
| 000342ae-000342b4 | src/field/chevt1.c:193-194 | 行為相同 | `CALL fd2_clear_all_chars_facing`（0x134E4），沒有參數；`POP EBX` 還原、`RET` 返回，不設定 EAX，與 src/ 的 void 回傳相同；整個本體沒有分支與迴圈，全域寫入只有 0x34250 一處 |
