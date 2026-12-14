# fd2_chapter_event_handler_16__ch6_char_cond

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034819-0003481e | src/field/chevt1.c:890-892 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x16 項的統一單參數 cdecl）在本體、跳入的 fd2_show_chapter_intro_text_dialog_mode_3 與借用的 `RET` 都沒有被讀取，src/ 以 `(void)event_arg;` 表示不使用；沒有回傳值 |
| 00034823-0003482f | src/field/chevt1.c:894 | 行為相同 | `PUSH 0x8`（runtime_char 欄位 8，第 6 章的王國軍小隊長，對話段落 3 中回答萊汀的人）後 `CALL 0x3453E`（`fd2_check_char_is_dead`，cdecl、參數 `uint32`），本函式以 `ADD ESP,0x4` 清除；`TEST EAX,EAX` 後 `JNZ 0x34C1D`：回傳值非 0（已死亡）跳到 fd2_spawn_group_1_and_show_dialog_page_1 尾段的單獨 `RET`，此時 ESP 等於本函式入口 ESP，直接返回本函式的呼叫者，與 src/ 的 `== 0` 條件不成立時結束函式相同；只測零、沒有號性問題 |
| 00034835-0003483c | src/field/chevt1.c:895 | 行為相同 | `PUSH 0x1`（出場群組 1，`char_spawn_record.spawn_group` 等於 1 的出場紀錄）後 `CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`，cdecl、參數 `uint32 spawn_group`），`ADD ESP,0x4` 清除，回傳值不使用 |
| 0003483f-0003483f | src/field/chevt1.c:896-898 | 行為相同 | `JMP 0x34906`：以跳躍代替呼叫進入 fd2_show_chapter_intro_text_dialog_mode_3（推入八個對話參數後跳到 0x34C0F 推入 `data_fd2_current_chapter_text_ptr`、呼叫 `fd2_display_dialog_scene` 顯示段落 3、`ADD ESP,0x24`、`RET`），進入時 ESP 等於本函式入口 ESP，最後的 `RET` 直接返回本函式的呼叫者；src/ 寫成無參數呼叫後結束函式，呼叫者看到的效果相同。這是編譯器的尾段合併，不影響行為 |
