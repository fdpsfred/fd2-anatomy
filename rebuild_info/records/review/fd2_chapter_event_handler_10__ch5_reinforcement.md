# fd2_chapter_event_handler_10__ch5_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034696-0003469b | src/field/chevt1.c:699-701 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。本體與跳入的共用尾段（0x3452F-0x3453D）都不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x10 項的單一 dword cdecl 參數，由呼叫端清除，尾段的 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 000346a0-000346a7 | src/field/chevt1.c:703 | 行為相同 | `PUSH 0x3`、`CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`）、`ADD ESP,0x4`：單一堆疊參數 3，呼叫端清除，回傳值（`void`）沒有使用，對應 `fd2_place_spawn_group_and_dump_tmp(3)`；3 是出場群組（callee 0x10BE4-0x10BEA 只建立出場紀錄 `spawn_group` 等於它的角色），依 `param_fd2_load_chapter_portraits_and_dump_tmp` 的決定保留字面值 |
| 000346aa-000346c3 | src/field/chevt1.c:704-705 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的第 9 到第 2 個參數：1（`blink_flag`）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、5（段落編號），全部是 dword 立即數，與 src/ 的實參依序相同。0x346C3 `JMP 0x3452F` 進入與 `fd2_chapter_event_handler_09__ch3_reinforcement` 共用的尾段：推入 `[0x53A79]`（`data_fd2_current_chapter_text_ptr`）當第 1 個參數、`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24` 清除 9 個參數、`RET`；回傳值不使用，與 src/ 不取回傳值的呼叫相同。重建版同樣把這次呼叫合併進 handler_09 的尾段（JMP 到推入文字指標的那條指令），呼叫次數與副作用沒有差別 |
