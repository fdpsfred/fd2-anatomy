# fd2_show_chapter_intro_text_dialog_mode_3

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034906-0003491d | src/field/chevt1.c:1065-1068 | 行為相同 | 本體沒有序言、不保存也不讀任何暫存器、不讀入口 ESP 以上的堆疊（src/ 的原型是 `void (void)`）。由右往左推 8 個立即數：`1`（肖像眨眼旗標）、`0x13`（`DIALOG_LINE_HEIGHT`）、`0x4A`（`DIALOG_TEXT_BG_COLOR`）、`0x4C`（`DIALOG_TEXT_SHADOW_COLOR`）、`0xCD`（`DIALOG_TEXT_FILL_COLOR`）、`0x140`（`SCREEN_PITCH`）、`0xA0000`（`SCREEN_BASE`）、頁編號 `3`，與 src/ 的第 9 到第 2 個參數逐一相同 |
| 0003491f | src/field/chevt1.c:1067-1069 | 行為相同 | `JMP 0x34C0F` 進入 fd2_show_chapter_dialog_with_portrait_set_1 的共用尾段：`PUSH dword ptr [0x53A79]` 推 `data_fd2_current_chapter_text_ptr` 的指標值當第 1 個參數，`CALL 0x15F84` 呼叫 `fd2_display_dialog_scene`，`ADD ESP,0x24` 清除 9 個參數，`RET` 返回；回傳值不用。整段等於 src/ 的單一 cdecl 呼叫加函式結尾。原版沒有 CALL 進入本函式：0x3483F 的 JMP（fd2_chapter_event_handler_16__ch6_char_cond）與 0x34901 的 `CALL __CHK` 返回後落入（fd2_chapter_event_handler_18__ch7_captain_defeat，fd2_chapter_event_handler_22__ch10_boss_defeat 在 0x34C71 JMP 到 0x34901）進入時 ESP 都是處理函式的入口，RET 回到處理函式的呼叫者；src/ 的處理函式 16 以呼叫本函式、18 與 22 以內嵌同一呼叫表示，副作用相同 |
