# fd2_chapter_11_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00023790-00023795 | src/field/chend1.c:522-523 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體與 0x231F2 的共用尾段都沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 0002379a-000237be | src/field/chend1.c:524-525 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 3，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 000237c1-000237c1 | src/field/chend1.c:526 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值 |
| 000237c6-000237cd | src/field/chend1.c:527 | 行為相同 | 推入角色編號 0xE `CHAR_SHAN`（珊），呼叫 0x112A5 fd2_init_runtime_char_from_base_growth（cdecl 一個參數 `uint32 char_id`），`ADD ESP,4` 清除，回傳值不使用。0x237C8 起這三條也是 fd2_chapter_13_end（0x238D7）、fd2_chapter_15_end（0x23A05）、fd2_chapter_25_end（0x24E7B）JMP 進來的共用尾段，它們各自先推入角色編號，不經過 0x237C6；本函式的行為不受影響 |
| 000237d0-000237d0 | src/field/chend1.c:528-529 | 行為相同 | `JMP 0x231F2` 跳進 fd2_chapter_04_end 本體的最後兩條：0x231F2 `INC dword [0x53C03]` 對 `data_fd2_chapter_current_chapter_id`（int32）做 32 位元加 1，0x231F8 `RET` 返回，不清除參數。src/ 寫成 `+ 1` 的指派後自然結束；重建版在本函式內自己產生 `INC dword` 與 `RET`，執行的寫入與返回相同，只少一條 JMP。本函式不是時序敏感函式，不影響行為 |
