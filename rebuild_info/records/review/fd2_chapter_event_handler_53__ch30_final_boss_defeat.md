# fd2_chapter_event_handler_53__ch30_final_boss_defeat

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036088-0003608d | src/field/chevt2.c:1567-1569 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。唯一的堆疊參數 `event_arg` 是事件處理表 0x51B91 第 0x53 項（0x51CDD）的單一 dword cdecl 參數，本體與借用的尾段都不讀它，由呼叫端清除，與 `void (uint32)` 的 cdecl 宣告與 `(void)event_arg` 相同 |
| 00036092-000360b6 | src/field/chevt2.c:1571-1572 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的第 9 到第 1 個參數：1（`blink_flag`）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、8（段落編號，依 `param_fd2_display_dialog_scene_1` 的決定保留字面值），最後推入 `[0x53A79]`（`data_fd2_current_chapter_text_ptr`）的值當第 1 個參數；全部是 dword，與 src/ 的實參依序相同。`CALL 0x15F84`（`fd2_display_dialog_scene`）後 `ADD ESP,0x24` 清除 9 個參數，回傳值不使用，與 src/ 不取回傳值的呼叫相同 |
| 000360b9-000360bb | src/field/chevt2.c:1573-1574 | 行為相同 | `PUSH 0x14` 後 `JMP 0x35354` 進 `fd2_chapter_event_handler_35__ch23_mech_captain_defeat` 的尾段：0x35354 `CALL 0x35BBA`（`fd2_kill_runtime_chars_from_index_to_end`）時 0x14 是它唯一的 dword 參數（`int32 start_char_idx`，依 `runtime_char` 的決定保留字面值），0x35359 `ADD ESP,0x4` 清除，0x3535C `RET` 不帶位元組數、EAX 未再改寫，直接返回本函式的呼叫者。與 src/ 的 `fd2_kill_runtime_chars_from_index_to_end(0x14)` 後函式結束相同；先顯示對話、再清 HP 的呼叫順序與次數一致。共用尾段是編譯器合併相同程式碼的結果，src/ 寫成直接呼叫 |
