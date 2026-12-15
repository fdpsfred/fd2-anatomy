# fd2_chapter_event_handler_17__ch6_captain_defeat

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034844-00034849 | src/field/chevt1.c:964-966 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與共用尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有保存暫存器、沒有區域變數，沒有回傳值（兩條路徑在 RET 前都沒有設定 EAX，src/ 為 void） |
| 0003484e-00034859 | src/field/chevt1.c:968 | 行為相同 | 依 cdecl 由右到左推入 AI 行為類別 0（`AI_CLASS_ATTACK_SEEK_ADVANCE`）、結束索引 0x1C、起始索引 8，與 src/ 的引數順序相同；`CALL 0x3419C`（fd2_set_combat_aux_block_byte_d_low4_for_char_range，cdecl）後 `ADD ESP,0xc` 清除，沒有回傳值 |
| 0003485c-00034880 | src/field/chevt1.c:969-970 | 行為相同 | 依 cdecl 由右到左推入 9 個參數：肖像眨眼旗標 1、行高 0x13（`DIALOG_LINE_HEIGHT`）、字形背景、陰影、本體的色盤索引 0x4A、0x4C、0xCD（`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`）、列距 0x140（`SCREEN_PITCH`）、輸出起點 0xA0000（`SCREEN_BASE`）、段落編號 4，再 `PUSH dword ptr [0x53A79]` 以 32 位元推入 data_fd2_current_chapter_text_ptr（fixup 指向 0x53A79；src/ 的 `(uint32)` 轉型不改值），`CALL 0x15F84`（fd2_display_dialog_scene，cdecl）後 `ADD ESP,0x24` 清除，回傳值不用 |
| 00034883-0003488a | src/field/chevt1.c:971 | 行為相同 | `CMP dword ptr [0x53BEF],0xf` 以 32 位元讀 data_fd2_battle_turn_counter（fixup 指向 0x53BEF），`JGE 0x35C22` 是有號比較，回合數大於等於 0xF 時直接跳到共用尾段的 `RET`，不寫游標疊圖模式；src/ 的 `data_fd2_battle_turn_counter` 是 `int32`，`< 0xF` 是有號比較，條件不成立時跳過整個區塊、不寫全域後返回，邊界 0xF 與負值的行為相同 |
| 00034890-00034897 | src/field/chevt1.c:972 | 行為相同 | 推入出場群組值 2，`CALL 0x10B4E`（fd2_load_chapter_portraits_and_dump_tmp，cdecl）後 `ADD ESP,4` 清除 |
| 0003489a-000348a3 | src/field/chevt1.c:973 | 行為相同 | 推入目標 Y 0x11、目標 X 5，`CALL 0x135DD`（fd2_pan_cursor_and_window，cdecl）後 `ADD ESP,8` 清除，參數順序與 src/ 相同 |
| 000348a6-000348ad | src/field/chevt1.c:974 | 行為相同 | 推入過場事件編號 0x19，`CALL 0x1366A`（fd2_cutscene_event_trigger，cdecl）後 `ADD ESP,4` 清除 |
| 000348b0-000348d4 | src/field/chevt1.c:975-976 | 行為相同 | 依 cdecl 由右到左推入 9 個參數：肖像眨眼旗標 1、行高 0x13（`DIALOG_LINE_HEIGHT`）、字形背景、陰影、本體的色盤索引 0x4A、0x4C、0xCD（`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`）、列距 0x140（`SCREEN_PITCH`）、輸出起點 0xA0000（`SCREEN_BASE`）、段落編號 5，再 `PUSH dword ptr [0x53A79]` 以 32 位元推入 data_fd2_current_chapter_text_ptr（fixup 指向 0x53A79；src/ 的 `(uint32)` 轉型不改值），`CALL 0x15F84`（fd2_display_dialog_scene，cdecl）後 `ADD ESP,0x24` 清除，回傳值不用 |
| 000348d7-000348e0 | src/field/chevt1.c:977 | 行為相同 | 再次推入目標 Y 0x11、目標 X 5，`CALL 0x135DD`（fd2_pan_cursor_and_window）後 `ADD ESP,8` 清除 |
| 000348e3-000348ea | src/field/chevt1.c:978 | 行為相同 | 推入過場事件編號 0x1A，`CALL 0x1366A`（fd2_cutscene_event_trigger）後 `ADD ESP,4` 清除 |
| 000348ed-000348f7 | src/field/chevt1.c:979-982 | 行為相同 | 推入角色槽 0x21，`CALL 0x32975`（fd2_mark_char_as_dead，cdecl）後 `ADD ESP,4` 清除，ESP 回到入口；`JMP 0x35C18` 進入共用尾段的 `MOV dword ptr [0x51A83],1`、`RET`（那兩條指令歸片段 fd2_set_battle_anim_phase_to_1 的紀錄），也就是以 32 位元把 data_fd2_battle_cursor_overlay_mode 寫成 1 後回到本函式的呼叫者。0x35C15～0x35C22 是 handler_17、25、48、52 共用的尾段，不是獨立函式（`rebuild_info/equivalence/watcom_abi.md`「Shared epilogue / out-of-line tail」），src/ 沒有它的定義；src/ 在區塊結尾寫 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY`（值 1、32 位元寫入）後返回，寫入的位置、寬度、值與時機都相同；全函式沒有迴圈與亂數抽取 |
