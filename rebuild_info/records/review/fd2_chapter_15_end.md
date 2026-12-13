# fd2_chapter_15_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000239bd-000239c2 | src/field/chend1.c:691-693 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體與它跳入的 0x237C8 尾段、0x231F2 都沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。區域變數 `page` 只活在暫存器 AL／EAX，原版也沒有堆疊槽 |
| 000239c7-000239d3 | src/field/chend1.c:695 | 行為相同 | 推入 0xC `CHAR_KELLY`，呼叫 0x33499 fd2_check_party_has_char_id（cdecl 一個參數），`ADD ESP,4` 清除；只用回傳的低 8 位元 AL，對應 `(uint8)` 轉型。`XOR AL,1` 對應 `^ 1`，`ADD AL,0xC` 對應 `+ 0xc`，都是 8 位元運算，結果截成 8 位元，對應外層 `(uint8)` 與 `uint8 page`。callee 只回傳 0 或 1，所以頁是 0xD（不在隊中）或 0xC（在隊中）。頁基底 0xC 是章節文字的頁編號，依資料設計紀錄保留字面 |
| 000239d5-000239fb | src/field/chend1.c:696-697 | 行為相同 | 由右至左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`；`MOVZX EAX,AL`／`PUSH EAX` 把 8 位元的 `page` 零延伸成第 2 個 `uint32` 參數；最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）。呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 000239fe-000239fe | src/field/chend1.c:698 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值 |
| 00023a03-00023a05 | src/field/chend1.c:699-701 | 行為相同 | 推入 0xF `CHAR_SECOBANLE` 後 `JMP 0x237C8` 跳進 fd2_chapter_11_end 本體的共用尾段（不屬於本函式本體）：在那裡 `CALL 0x112A5` fd2_init_runtime_char_from_base_growth（cdecl 一個參數），0x237CD `ADD ESP,4` 清除、回傳值不使用，再 0x237D0 `JMP 0x231F2` 到 `INC dword [0x53C03]`，把 32 位元的 `data_fd2_chapter_current_chapter_id` 讀出加一寫回（與 `= ... + 1` 相同），0x231F8 `RET` 不清參數，與沒有參數的 cdecl 相符。src/ 把共用尾段寫成本函式自己的呼叫與加一，參數、堆疊平衡與寫入相同 |
