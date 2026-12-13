# fd2_chapter_event_handler_2f__ch21_turn_gated

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035112-00035117 | src/field/chevt2.c:28-30 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存任何暫存器。本體不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x2F 項的單一 dword cdecl 參數，由呼叫端清除，0x351C5 的 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 0003511c-00035130 | src/field/chevt2.c:32 | 行為相同 | `MOV EAX,[0x53BEF]` 讀整個 dword 的 `data_fd2_battle_turn_counter`（`int32`），`MOV EDX,EAX`、`SAR EDX,0x1F`、`SUB EAX,EDX`、`SAR EAX,1` 是有號除以 2、向零取整的寫法，對應 src/ 的 `int32 / 2`；結果推入 `CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`）的唯一參數（出場群組，callee 只建立出場紀錄 `spawn_group` 等於它的角色），`ADD ESP,0x4` 由呼叫端清除，回傳值不使用。`(uint32)` 轉型只配合參數型別，不產生指令 |
| 00035133-0003513a | src/field/chevt2.c:33 | 行為相同 | `PUSH 0x1`、`CALL 0x17AA9`（`fd2_wait_n_bios_ticks`）、`ADD ESP,0x4`：等待 1 個 tick，回傳值不使用 |
| 0003513d-00035192 | src/field/chevt2.c:35-43 | 行為相同 | 四組「平移、等待」：每組先由右到左推入 Y、X 後 `CALL 0x135DD`（`fd2_pan_cursor_and_window`）、`ADD ESP,0x8`，再 `PUSH 0x8`、`CALL 0x17AA9`、`ADD ESP,0x4`。(X,Y) 依序是 (0,0)、(0x1C,0)、(0x1C,0x20)、(0,0x20)，與 src/ 的四次呼叫的參數與順序相同；回傳值都不使用 |
| 00035195-0003519c | src/field/chevt2.c:45 | 行為相同 | `CMP dword ptr [0x53BEF],0x2` 重新讀整個 dword 的回合計數，`JNZ 0x351C5` 在不等於 2 時跳到 `RET`、略過對話；相等比較與號性無關，對應 `data_fd2_battle_turn_counter == 2` |
| 0003519e-000351c2 | src/field/chevt2.c:46-47 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的 9 個參數：1（眨眼旗標）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、3（段落編號）、`[0x53A79]`（`data_fd2_current_chapter_text_ptr`），`CALL 0x15F84`，`ADD ESP,0x24` 由呼叫端清除；回傳值不使用，與 src/ 的呼叫相同 |
| 000351c5-000351c5 | src/field/chevt2.c:48-49 | 行為相同 | 兩條路徑共用的 `RET`，沒有回傳值 |
