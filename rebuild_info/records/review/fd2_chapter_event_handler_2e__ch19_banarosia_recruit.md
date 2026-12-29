# fd2_chapter_event_handler_2e__ch19_banarosia_recruit

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000350cc-000350d1 | src/field/chevt1.c:2045-2047 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。唯一的堆疊參數 `event_arg` 是事件處理表 0x51B91 第 0x2E 項的單一 dword cdecl 參數，本體沒有任何 `[ESP+4]` 的讀取，與 src/ 的 `(void)event_arg` 相同；呼叫端清除參數，結尾 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 000350d6-000350dd | src/field/chevt1.c:2049 | 行為相同 | `PUSH 0x1` 推入出場群組 1（dword，依 `param_fd2_load_chapter_portraits_and_dump_tmp` 的決定保留字面值），`CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`）後 `ADD ESP,0x4` 由呼叫端清除，回傳值不使用；與 src/ 的 `fd2_place_spawn_group_and_dump_tmp(1)` 相同。沒有寫 `data_fd2_chapter_spawn_exact_position_flag`，src/ 同樣沒有 |
| 000350e0-00035104 | src/field/chevt1.c:2050-2051 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的第 9 到第 1 個參數：1（`blink_flag`）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、1（段落編號，依 `param_fd2_display_dialog_scene_1` 的決定保留字面值），最後推入 `[0x53A79]`（`data_fd2_current_chapter_text_ptr`）的值當第 1 個參數；全部是 dword，與 src/ 的實參依序相同。`CALL 0x15F84`（`fd2_display_dialog_scene`）後 `ADD ESP,0x24` 清除 9 個參數，回傳值不使用 |
| 00035107-00035111 | src/field/chevt1.c:2052-2053 | 行為相同 | `PUSH 0x1b`（`CHAR_BANAROSIA`）當唯一參數，`CALL 0x112A5`（`fd2_init_runtime_char_from_base_growth`）後 `ADD ESP,0x4` 由呼叫端清除，回傳值不使用，接著 `RET`；與 src/ 的 `fd2_init_runtime_char_from_base_growth(CHAR_BANAROSIA)` 後函式結束相同。三次呼叫的次數與順序（出場群組、對話、加入名冊）一致，沒有分支、亂數或全域寫入 |
