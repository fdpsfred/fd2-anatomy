# fd2_chapter_19_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00023e39-00023e3e | src/field/chend1.c:960-961 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體與 0x231F2 的共用尾段都沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00023e43-00023e43 | src/field/chend1.c:962 | 行為相同 | 先呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值；順序在對話之前，與 src/ 相同 |
| 00023e48-00023e6c | src/field/chend1.c:963-964 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 3，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00023e6f-00023e6f | src/field/chend1.c:965-966 | 行為相同 | `JMP 0x231F2` 跳進 fd2_chapter_04_end 本體的最後兩條：0x231F2 `INC dword [0x53C03]` 對 `data_fd2_chapter_current_chapter_id`（int32）做 32 位元加 1，0x231F8 `RET` 返回，不清除參數。src/ 寫成 `+ 1` 的指派後自然結束；重建版在本函式內自己產生 `INC dword` 與 `RET`，執行的寫入與返回相同，只少一條 JMP。本函式不是時序敏感函式，不影響行為 |
