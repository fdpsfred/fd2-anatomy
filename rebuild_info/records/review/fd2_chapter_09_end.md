# fd2_chapter_09_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000235bc-000235c1 | src/field/chend1.c:406-407 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器（EAX 在 0x235C6 先載入才使用），與 `void (void)` 相符；經由 `data_fd2_chapter_end_handler_table` 的 CH09 項（0x51E09）間接呼叫，呼叫者不使用 EAX。重建版的探測量同為 0x28 |
| 000235c6-000235d0 | src/field/chend1.c:408-409 | 行為相同 | `MOV EAX,[0x53A45]` 以 32 位元讀出 `data_fd2_battle_runtime_char_array_ptr` 的指標值，`ADD EAX,0x370` 是元素 0xB 的位移（0xB × `runtime_char` 大小 0x50，常數索引與元素大小折成一個數），`MOV byte [EAX+5],0` 對 `runtime_char.flags`（+0x05，uint8）整 byte 寫 0，不是遮罩運算，`CHARFLAG_DEAD` 等全部旗標一併清除。src/ 的 `data_fd2_battle_runtime_char_array_ptr[0xb].flags = 0` 是同一個位置與寬度的寫入；第 9 章這個槽是 萊汀（出場紀錄 0，由 fd2_chapter_event_handler_1e__ch9_laiting_defeat 改成 `TEAM_NPC`） |
| 000235d4-000235dd | src/field/chend1.c:410 | 行為相同 | 先推入 1、再推入 6，呼叫 0x135DD fd2_pan_cursor_and_window：第 1 個參數（入口 +4）是目標 X 6，第 2 個參數（入口 +8）是目標 Y 1，cdecl `ADD ESP,8` 清除，回傳值不使用；src/ 的 `(6, 1)` 順序相同 |
| 000235e0-000235e7 | src/field/chend1.c:411 | 行為相同 | `PUSH 4`、呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp，唯一參數是出場群組 4（篩選出場紀錄 +0x15 byte），`ADD ESP,4` 清除，回傳值不使用 |
| 000235ea-000235f1 | src/field/chend1.c:412 | 行為相同 | `PUSH 0x24`、呼叫 0x1366A fd2_cutscene_event_trigger，唯一參數是過場事件編號 0x24，`ADD ESP,4` 清除，回傳值不使用 |
| 000235f4-000235f4 | src/field/chend1.c:413-417 | 行為相同 | `JMP 0x231C6` 跳進 fd2_chapter_04_end 本體的共用尾段（編譯器的尾段合併）：該段推入 1、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 4 與 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值，呼叫 0x15F84 fd2_display_dialog_scene 後 `ADD ESP,0x24`（0x231C6-0x231EA），呼叫 0x11506 fd2_save_runtime_char_to_template（0x231ED），`INC dword [0x53C03]` 把 `data_fd2_chapter_current_chapter_id` 加 1（0x231F2），`RET`（0x231F8）。進入尾段時本函式沒有留下框架或推入的值，ESP 與從 fd2_chapter_04_end 入口走到 0x231C6 時相同，`RET` 直接回到本函式的呼叫者。src/ 把這段寫成本函式自己的四句，呼叫順序、引數與寫入相同 |
