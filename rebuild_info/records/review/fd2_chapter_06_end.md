# fd2_chapter_06_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00023296-0002329b | src/field/chend1.c:244-245 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符；經 `data_fd2_chapter_end_handler_table` 的 CH06 項（0x51DFD）間接呼叫，呼叫者不使用 EAX。重建版的探測量同為 0x28 |
| 000232a0-000232a7 | src/field/chend1.c:246 | 行為相同 | `fd2_init_runtime_char_from_base_growth(CHAR_BECKWITH)`：`PUSH 0xD`、`CALL` 0x112A5、`ADD ESP,4`（cdecl 一個參數），回傳值不使用；`CHAR_BECKWITH` 的值是 0x0D |
| 000232aa-000232b1 | src/field/chend1.c:247 | 行為相同 | `fd2_load_chapter_portraits_and_dump_tmp(3)`：`PUSH 3`、`CALL` 0x10B4E、`ADD ESP,4`。3 是出場群組值：callee 在 0x10BE4-0x10BEA 把每筆出場紀錄的 +0x15 byte 與它比較，相等時建立該戰場角色；依資料設計保留字面 |
| 000232b4-000232bd | src/field/chend1.c:248 | 行為相同 | `fd2_pan_cursor_and_window(5, 0xe)`：由右至左推入 0xE（目標 Y）、5（目標 X），`CALL` 0x135DD、`ADD ESP,8`；兩個都是 tile 座標，不使用回傳值 |
| 000232c0-000232c7 | src/field/chend1.c:249 | 行為相同 | `fd2_cutscene_event_trigger(0x1b)`：`PUSH 0x1B`、`CALL` 0x1366A、`ADD ESP,4`；0x1B 是第 27 號過場腳本的編號，依資料設計保留字面 |
| 000232ca-000232e3 | src/field/chend1.c:250-254 | 行為相同 | 由右至左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 6，再 `JMP 0x231DF` 進 fd2_chapter_04_end 的尾段：0x231DF 以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr`（第 1 個參數），0x231E5 `CALL` 0x15F84 fd2_display_dialog_scene、0x231EA `ADD ESP,0x24` 清掉九個參數；0x231ED 呼叫 0x11506 fd2_save_runtime_char_to_template（沒有參數）；0x231F2 `INC dword [0x53C03]` 把 int32 的 `data_fd2_chapter_current_chapter_id` 加 1；0x231F8 `RET`。src/ 把這段尾段寫在本函式內，呼叫順序、參數值與全域寫入相同；尾段合併只是編譯器的版面，重建版各自產生自己的尾段 |
