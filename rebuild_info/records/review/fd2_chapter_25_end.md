# fd2_chapter_25_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00024df2-00024df7 | src/field/chend2.c:559-560 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體與 0x237C8、0x231F2 的共用尾段都沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00024dfc-00024e20 | src/field/chend2.c:561-562 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 6，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00024e23-00024e2c | src/field/chend2.c:563 | 行為相同 | 先推入 0x10（第 2 個參數 `target_origin_y`）、再推入 4（第 1 個參數 `target_origin_x`），呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個 int 參數），`ADD ESP,8` 清除，沒有回傳值。src/ 的 `(4, 0x10)` 順序與值相同 |
| 00024e2f-00024e36 | src/field/chend2.c:564 | 行為相同 | 推入出場群組值 2，呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp（cdecl 一個參數 `uint32 spawn_group`），`ADD ESP,4` 清除，沒有回傳值 |
| 00024e39-00024e40 | src/field/chend2.c:565 | 行為相同 | 推入過場事件編號 0x4B，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數 `uint32 event_id`），`ADD ESP,4` 清除，沒有回傳值 |
| 00024e43-00024e67 | src/field/chend2.c:566-567 | 行為相同 | 與第一次對話呼叫相同的九個參數，只有頁編號是 7；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除，回傳值不使用 |
| 00024e6a-00024e71 | src/field/chend2.c:568 | 行為相同 | 推入角色編號 0x1A `CHAR_SAINT_KOLAS`（聖寇拉斯），呼叫 0x112A5 fd2_init_runtime_char_from_base_growth（cdecl 一個參數 `uint32 char_id`），`ADD ESP,4` 清除，回傳值不使用 |
| 00024e74-00024e74 | src/field/chend2.c:569 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值；位在加入聖寇拉斯之後、加入亞齊梅吉之前，src/ 的順序相同 |
| 00024e79-00024e7b | src/field/chend2.c:570-572 | 行為相同 | 推入角色編號 0x1D `CHAR_AZIMEGI`（亞齊梅吉）後 `JMP 0x237C8` 跳進 fd2_chapter_11_end 本體（fd2_chapter_13_end 0x238D7、fd2_chapter_15_end 0x23A05 也跳到同一處，不經過 0x237C6 的 `PUSH 0xE`）：0x237C8 呼叫 0x112A5 fd2_init_runtime_char_from_base_growth，0x237CD `ADD ESP,4` 清除，0x237D0 `JMP 0x231F2` 跳進 fd2_chapter_04_end 的最後兩條：0x231F2 `INC dword [0x53C03]` 對 `data_fd2_chapter_current_chapter_id`（int32）做 32 位元加 1，0x231F8 `RET` 返回，不清除參數。src/ 依序寫出呼叫與 `+ 1` 的指派後自然結束；重建版在本函式內自己產生這些指令與 `RET`，執行的呼叫、寫入與返回相同，只少兩條 JMP。本函式不是時序敏感函式，不影響行為 |
