# fd2_chapter_28_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00025464-00025469 | src/field/chend2.c:833-834 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體與 0x231DF 的共用尾段都沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 0002546e-00025485 | src/field/chend2.c:835-836 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 7。第 1 個參數由 0x25487 跳進的共用尾段在 0x231DF 以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值，0x231E5 呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），0x231EA `ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00025487-00025487 | src/field/chend2.c:837-839 | 行為相同 | `JMP 0x231DF` 跳進 fd2_chapter_04_end 本體（fd2_chapter_06_end 0x232E3 也跳到同一處）：除了上一段的推入與呼叫，0x231ED 呼叫 0x11506 fd2_save_runtime_char_to_template（沒有參數，不使用回傳值），0x231F2 `INC dword [0x53C03]` 對 `data_fd2_chapter_current_chapter_id`（int32）做 32 位元加 1，0x231F8 `RET` 返回，不清除參數。src/ 依序寫出呼叫與 `+ 1` 的指派後自然結束；重建版在本函式內自己產生這些指令與 `RET`，執行的呼叫、寫入與返回相同，只少一條 JMP。本函式不是時序敏感函式，不影響行為 |
