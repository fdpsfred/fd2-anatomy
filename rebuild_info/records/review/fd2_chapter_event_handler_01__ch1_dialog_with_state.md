# fd2_chapter_event_handler_01__ch1_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000342b5-000342bf | src/field/chevt1.c:222-224 | 行為相同 | 編譯器序言 `PUSH 0x2C`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存 EBX，與 0x3431B 的 `POP EBX` 成對，本體沒有其他使用 EBX 的指令，重建版同樣產生這一對。本體與尾段都不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x01 項的單一 dword cdecl 參數，由呼叫端清除，尾段的 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 000342c0-000342c9 | src/field/chevt1.c:226 | 行為相同 | `PUSH 0x10`、`PUSH 0xB`、`CALL 0x135DD`（`fd2_pan_cursor_and_window`）、`ADD ESP,0x8`：由右到左推入，第 1 個參數 X=0xB、第 2 個參數 Y=0x10，呼叫端清除兩個 dword，回傳值不使用，對應 `fd2_pan_cursor_and_window(0xB, 0x10)`；兩個值是地圖座標字面值 |
| 000342cc-000342d3 | src/field/chevt1.c:227 | 行為相同 | `PUSH 0x4`、`CALL 0x32999`（`fd2_animate_party_addition_with_appear_effect`）、`ADD ESP,0x4`：單一堆疊參數 4，呼叫端清除，回傳值不使用，對應 `fd2_animate_party_addition_with_appear_effect(4)`；callee 在 0x329FE-0x32A02 把它原樣傳給 `fd2_load_chapter_portraits_and_dump_tmp`，是出場群組值，依 `params_anim_aniui` 的決定保留字面值 |
| 000342d6-000342d6 | src/field/chevt1.c:228 | 行為相同 | `CALL 0x4E031`（`fd2_clear_keyboard_buffer`），沒有參數、不清堆疊，回傳值不使用，對應 `fd2_clear_keyboard_buffer()` |
| 000342db-000342e2 | src/field/chevt1.c:229 | 行為相同 | `PUSH 0x1`、`CALL 0x11CAC`（`fd2_composite_battle_frame`）、`ADD ESP,0x4`：單一 dword 參數 1，呼叫端清除，回傳值不使用，對應 `fd2_composite_battle_frame(1)`；callee 以此參數是否為 0 決定是否呼叫 `fd2_update_palette_cycle_anim`（0x11CBC-0x11CC3） |
| 000342e5-000342ec | src/field/chevt1.c:230 | 行為相同 | `PUSH 0x3`、`CALL 0x1366A`（`fd2_cutscene_event_trigger`）、`ADD ESP,0x4`：單一 dword 參數 3，呼叫端清除，回傳值不使用，對應 `fd2_cutscene_event_trigger(3)`；3 是過場事件編號，依 `param_fd2_cutscene_event_trigger` 的決定保留字面值 |
| 000342ef-000342ef | src/field/chevt1.c:231 | 行為相同 | `CALL 0x134E4`（`fd2_clear_all_chars_facing`），沒有參數、不清堆疊，回傳值不使用，對應 `fd2_clear_all_chars_facing()` |
| 000342f4-0003431c | src/field/chevt1.c:232-234 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的第 9 到第 2 個參數：1（`blink_flag`）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、4（段落編號），全部是 dword 立即數；0x3430D 推入 `[0x53A79]`（`data_fd2_current_chapter_text_ptr`）當第 1 個參數，`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24` 清除 9 個參數、`POP EBX`、`RET`；實參依序與 src/ 相同，回傳值不使用，與 src/ 不取回傳值的呼叫相同。0x3430D 起的這段同時是 `fd2_chapter_event_handler_02__ch1_dialog_with_state`（0x34375）與 `fd2_chapter_event_handler_03__ch1_dialog_with_state`（0x343DD）JMP 進來的共用尾段，是編譯器合併相同尾段的結果，不影響本函式的執行路徑；重建版的指令序列與原版逐條相同 |
