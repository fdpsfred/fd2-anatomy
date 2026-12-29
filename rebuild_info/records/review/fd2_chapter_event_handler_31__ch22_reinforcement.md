# fd2_chapter_event_handler_31__ch22_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000351e9-000351ee | src/field/chevt2.c:102-104 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；本體不保存暫存器。不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x31 項的單一 dword cdecl 參數，由呼叫端清除 |
| 000351f3-00035207 | src/field/chevt2.c:106-107 | 行為相同 | `MOV EAX,[0x53BEF]` 讀整個 dword 的 `data_fd2_battle_turn_counter`（`int32`），`MOV EDX,EAX`、`SAR EDX,0x1F`、`SUB EAX,EDX`、`SAR EAX,1` 是有號除以 2、向零取整，對應 src/ 的 `int32` 除以 2；結果推入後 `CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`）、`ADD ESP,4` 由呼叫端清除，回傳值不使用。參數是出場群組（callee 只建立出場紀錄 `spawn_group` 等於它的角色），`(uint32)` 轉型只是對齊 callee 原型，不改變推入的 32 位元值 |
| 0003520a-00035213 | src/field/chevt2.c:109 | 行為相同 | 由右到左推入 0x23、0x20，`CALL 0x135DD`（`fd2_pan_cursor_and_window`）、`ADD ESP,8`；第 1 參數 X=0x20、第 2 參數 Y=0x23，與 src/ 相同，回傳值不使用 |
| 00035216-0003521d | src/field/chevt2.c:110 | 行為相同 | `PUSH 0x8`、`CALL 0x17AA9`（`fd2_wait_n_bios_ticks`）、`ADD ESP,4` |
| 00035220-00035229 | src/field/chevt2.c:111 | 行為相同 | 推入 0x23、0，`CALL 0x135DD`、`ADD ESP,8`：X=0、Y=0x23 |
| 0003522c-00035233 | src/field/chevt2.c:112 | 行為相同 | `PUSH 0x8`、`CALL 0x17AA9`、`ADD ESP,4` |
| 00035236-0003523d | src/field/chevt2.c:114 | 行為相同 | `CMP dword ptr [0x53BEF],0x3` 重新讀記憶體中的回合計數（前面的呼叫之後不沿用暫存器），整個 dword 比較是否等於 3；`JNZ 0x35A2E` 跳到 `fd2_chapter_event_handler_42__ch28_spawn_cutscene` 的 `RET`，不等於時直接返回、沒有其他副作用，與 src/ 的 `if` 不成立時結束函式相同 |
| 00035243-0003525c | src/field/chevt2.c:115-116 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的第 9 到第 2 個參數：1（眨眼旗標）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、1（段落編號），再 `JMP 0x35A20` 進 `fd2_chapter_event_handler_42__ch28_spawn_cutscene` 的共用尾段：0x35A20 推入 `[0x53A79]`（`data_fd2_current_chapter_text_ptr`）當第 1 個參數、0x35A26 `CALL 0x15F84`、0x35A2B `ADD ESP,0x24` 清除 9 個參數、0x35A2E `RET`。參數值、順序與清除量與 src/ 的直接呼叫相同，回傳值不使用；尾段共用是編譯器合併相同程式碼的結果，重建版的編譯結果與改寫前相同 |
