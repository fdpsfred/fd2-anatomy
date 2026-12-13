# fd2_chapter_event_handler_26__ch15_dialog

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034f42-00034f47 | src/field/chevt1.c:1714-1716 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。本體與跳入的共用尾段（0x34C0F-0x34C1D）都不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x26 項的單一 dword cdecl 參數，由呼叫端清除，尾段的 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 00034f4c-00034f53 | src/field/chevt1.c:1718 | 行為相同 | `PUSH 0x1`、`CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`）、`ADD ESP,0x4`：單一堆疊參數 1，呼叫端清除，回傳值（`void`）沒有使用，對應 `fd2_load_chapter_portraits_and_dump_tmp(1)`；1 是出場群組（callee 0x10BE4-0x10BEA 只建立出場紀錄 `spawn_group` 等於它的角色），依 `param_fd2_load_chapter_portraits_and_dump_tmp` 的決定保留字面值 |
| 00034f56-00034f6f | src/field/chevt1.c:1719-1720 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的第 9 到第 2 個參數：1（`blink_flag`）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、0xA（段落編號，依 `param_fd2_display_dialog_scene_1` 保留字面值），全部是 dword 立即數，與 src/ 的實參依序相同。0x34F6F `JMP 0x34C0F` 進入 `fd2_show_chapter_dialog_with_portrait_set_1` 的尾段：推入 `[0x53A79]`（`data_fd2_current_chapter_text_ptr`）當第 1 個參數、`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24` 清除 9 個參數、`RET`；回傳值不使用，與 src/ 不取回傳值的呼叫相同。尾段合併是編譯器合併相同程式碼的結果，呼叫次數與副作用沒有差別 |
