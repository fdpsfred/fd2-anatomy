# fd2_chapter_event_handler_02__ch1_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003431d-00034327 | src/field/chevt1.c:277-279 | 行為相同 | 編譯器序言 `PUSH 0x2C`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`PUSH EBX` 保存 callee-saved 暫存器，由共用尾段 0x3431B `POP EBX` 還原。函式以 cdecl 從堆疊取 1 個參數 event_arg（章節事件處理表 0x51B91 第 2 項 0x51B99 的統一單參數呼叫），本體與共用尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00034328-00034331 | src/field/chevt1.c:281 | 行為相同 | 由右到左推入 Y 0x10、X 0，`CALL fd2_pan_cursor_and_window`（0x135DD），`ADD ESP,8` 由呼叫者清除 2 個參數；字面值與 src/ 的 `(0, 0x10)` 相同，回傳值不使用 |
| 00034334-0003433b | src/field/chevt1.c:282 | 行為相同 | `PUSH 5`（出場群組 5，callee 0x329FE 原樣轉給 fd2_load_chapter_portraits_and_dump_tmp），`CALL fd2_animate_party_addition_with_appear_effect`（0x32999），`ADD ESP,4` 清除；回傳值不使用 |
| 0003433e-0003433e | src/field/chevt1.c:283 | 行為相同 | 無參數 `CALL fd2_clear_keyboard_buffer`（0x4E031），回傳值不使用 |
| 00034343-0003434a | src/field/chevt1.c:284 | 行為相同 | `PUSH 1`（不推進調色盤循環動畫的旗標），`CALL fd2_composite_battle_frame`（0x11CAC），`ADD ESP,4` 清除；回傳值不使用 |
| 0003434d-00034354 | src/field/chevt1.c:285 | 行為相同 | `PUSH 4`（過場事件編號 4），`CALL fd2_cutscene_event_trigger`（0x1366A），`ADD ESP,4` 清除；回傳值不使用 |
| 00034357-00034357 | src/field/chevt1.c:286 | 行為相同 | 無參數 `CALL fd2_clear_all_chars_facing`（0x134E4），回傳值不使用 |
| 0003435c-00034375 | src/field/chevt1.c:287-288 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 5，0x34375 `JMP 0x3430D` 進 fd2_chapter_event_handler_01__ch1_dialog_with_state 的共用尾段：`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數）、`CALL fd2_display_dialog_scene`（0x15F84）、`ADD ESP,0x24` 清除 9 個參數、`POP EBX`、`RET`。參數順序與值、呼叫後的堆疊與 EBX 還原都與 src/ 的整段呼叫相同；回傳值不使用，src/ 宣告為 void |
