# fd2_chapter_event_handler_25__ch12_orc_captain_defeat

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034ccc-00034cd1 | src/field/chevt1.c:1578-1580 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與共用尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有保存暫存器、沒有區域變數，沒有回傳值 |
| 00034cd6-00034cfa | src/field/chevt1.c:1582-1583 | 行為相同 | 依 cdecl 由右到左推入 9 個參數：肖像眨眼旗標 1、行高 0x13（`DIALOG_LINE_HEIGHT`）、字形背景、陰影、本體的色盤索引 0x4A、0x4C、0xCD（`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`）、列距 0x140（`SCREEN_PITCH`）、輸出起點 0xA0000（`SCREEN_BASE`）、段落編號 1，再 `PUSH dword ptr [0x53A79]` 以 32 位元推入 data_fd2_current_chapter_text_ptr（fixup 指向 0x53A79；src/ 的 `(uint32)` 轉型不改值），`CALL 0x15F84`（fd2_display_dialog_scene，cdecl）後 `ADD ESP,0x24` 清除，回傳值不用 |
| 00034cfd-00034d06 | src/field/chevt1.c:1585 | 行為相同 | 推入目標 Y 0x22、目標 X 0xF，`CALL 0x135DD`（fd2_pan_cursor_and_window，cdecl）後 `ADD ESP,8` 清除 |
| 00034d09-00034d1a | src/field/chevt1.c:1586-1588 | 行為相同 | `MOV byte ptr [0x53AFA],1` 以 8 位元把 data_fd2_chapter_spawn_exact_position_flag（`uint8`，fixup 指向 0x53AFA）設為 1，推入出場群組值 3、`CALL 0x10B4E`（fd2_place_spawn_group_and_dump_tmp）、`ADD ESP,4`，`MOV byte ptr [0x53AFA],0` 再設回 0；src/ 依同樣順序寫 1、呼叫、寫 0 |
| 00034d21-00034d2b | src/field/chevt1.c:1589-1590 | 行為相同 | 推入過場事件編號 0x2B，`CALL 0x1366A`（fd2_cutscene_event_trigger）後 `ADD ESP,4`；`CALL 0x134E4`（fd2_clear_all_chars_facing，無參數） |
| 00034d30-00034d39 | src/field/chevt1.c:1592 | 行為相同 | 推入目標 Y 0x1A、目標 X 0，`CALL 0x135DD`（fd2_pan_cursor_and_window）後 `ADD ESP,8` 清除 |
| 00034d3c-00034d4d | src/field/chevt1.c:1593-1595 | 行為相同 | 與 0x34D09 起相同：8 位元把 data_fd2_chapter_spawn_exact_position_flag 寫成 1，以出場群組值 4 呼叫 fd2_place_spawn_group_and_dump_tmp 並清除參數，再寫回 0 |
| 00034d54-00034d63 | src/field/chevt1.c:1596-1600 | 行為相同 | 推入過場事件編號 0x2C，`CALL 0x1366A`（fd2_cutscene_event_trigger）後 `ADD ESP,4`；`CALL 0x134E4`（fd2_clear_all_chars_facing），ESP 在入口；`JMP 0x35C18` 進入共用尾段的 `MOV dword ptr [0x51A83],1`、`RET`（那兩條指令歸片段 fd2_set_battle_anim_phase_to_1 的紀錄）。0x35C15～0x35C22 是 handler_17、25、48、52 共用的尾段，不是獨立函式（`rebuild_info/equivalence/watcom_abi.md`「Shared epilogue / out-of-line tail」），src/ 沒有它的定義；src/ 最後寫 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY`（值 1、32 位元）後返回，與原版相同；全函式沒有分支、迴圈與亂數抽取 |
