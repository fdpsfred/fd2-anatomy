# fd2_chapter_04_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000231bc-000231c1 | src/field/chend1.c:173-174 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符；經由 `data_fd2_chapter_end_handler_table` 的 CH04 項（0x51DF5）間接呼叫，呼叫者不使用 EAX。重建版的探測量同為 0x28 |
| 000231c6-000231ea | src/field/chend1.c:175-176 | 行為相同 | 由右至左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 4，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入。原版 0x231C6 起是 fd2_chapter_09_end（0x235F4）跳入的共用尾段，0x231DF 起是 fd2_chapter_06_end（0x232E3）與 fd2_chapter_28_end（0x25487）推完其餘八個參數後跳入的共用尾段；重建版那些函式各自寫出尾段，與本函式無關 |
| 000231ed-000231ed | src/field/chend1.c:177 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值 |
| 000231f2-000231f8 | src/field/chend1.c:178-179 | 行為相同 | `INC dword [0x53C03]`：int32 的 `data_fd2_chapter_current_chapter_id` 加 1（讀出再寫回，不是寫入固定章號），之後 `RET` 不清參數，與沒有參數的 cdecl 相符。原版 0x231F2 起也是 fd2_chapter_11_end（0x237D0）與 fd2_chapter_19_end（0x23E6F）跳入的共用尾段；重建版那兩個函式各自寫出尾段 |
