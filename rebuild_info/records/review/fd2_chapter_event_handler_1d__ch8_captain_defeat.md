# fd2_chapter_event_handler_1d__ch8_captain_defeat

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034a3c-00034a41 | src/field/chevt1.c:1226-1227 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。唯一的堆疊參數 `event_arg` 是事件處理表 0x51B91 第 0x1D 項的單一 dword cdecl 參數（擊殺掉落路徑傳入接收掉落者的角色索引），由呼叫端清除，結尾 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 00034a46-00034a6a | src/field/chevt1.c:1228-1229 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的第 9 到第 1 個參數：1（`blink_flag`）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、2（段落編號，依 `param_fd2_display_dialog_scene_1` 的決定保留字面值），最後推入 `[0x53A79]`（`data_fd2_current_chapter_text_ptr`）的值當第 1 個參數；全部是 dword，與 src/ 的實參依序相同。`CALL 0x15F84`（`fd2_display_dialog_scene`）後 `ADD ESP,0x24` 清除 9 個參數，回傳值不使用，與 src/ 不取回傳值的呼叫相同 |
| 00034a6d-00034a79 | src/field/chevt1.c:1230-1231 | 行為相同 | 上一段清除參數後 ESP 回到入口，`PUSH dword ptr [ESP+4]` 推入的是入口的 `event_arg`，原樣當 `CALL 0x34A0E`（`fd2_chapter_event_handler_1c__ch8_ai_ctrl`）的唯一參數，`ADD ESP,0x4` 由呼叫端清除，回傳值不使用；`RET` 不帶位元組數。與 src/ 的 `fd2_chapter_event_handler_1c__ch8_ai_ctrl(event_arg)` 後函式結束相同；呼叫次數與順序（先顯示對話、再呼叫 handler_1c）一致 |
