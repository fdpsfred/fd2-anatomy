# fd2_spawn_group_1_and_show_dialog_page_1

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034be7 | src/field/chevt1.c:1387-1388 | 行為相同 | `CALL __CHK`（0x36CD7）是堆疊探測序言，消耗進入者推入的 0x28（0x34BE2 落入、0x34D68 推入後 0x34D6D JMP；沒有 CALL 指向 0x34BE7），返回後 ESP 等於進入的處理函式入口；src/ 省略探測。本體不讀入口 ESP 以上的堆疊、不使用進入時的暫存器，與 src/ 的 `void (void)` 原型一致 |
| 00034bec-00034bf3 | src/field/chevt1.c:1389 | 行為相同 | `PUSH 1`、`CALL fd2_load_chapter_portraits_and_dump_tmp`（0x10B4E）、`ADD ESP,4`：cdecl 單參數呼叫，參數是出場群組 1（callee 在 0x10BE4 讀出場紀錄 +0x15 的 `spawn_group`、0x10BE8 與參數比較），回傳值不用；與 src/ 字面值 1 相同 |
| 00034bf6-00034c1a | src/field/chevt1.c:1390-1391 | 行為相同 | 由右往左推 `1`（眨眼旗標）、`0x13`（`DIALOG_LINE_HEIGHT`）、`0x4A`（`DIALOG_TEXT_BG_COLOR`）、`0x4C`（`DIALOG_TEXT_SHADOW_COLOR`）、`0xCD`（`DIALOG_TEXT_FILL_COLOR`）、`0x140`（`SCREEN_PITCH`）、`0xA0000`（`SCREEN_BASE`）、頁 `1`，0x34C0F `PUSH dword ptr [0x53A79]` 推 `data_fd2_current_chapter_text_ptr` 的值當第 1 個參數，0x34C15 `CALL fd2_display_dialog_scene`（0x15F84），0x34C1A `ADD ESP,0x24` 清除 9 個參數；與 src/ 的第 1 到第 9 個參數逐一相同，回傳值不用。0x34BF6 與 0x34C0F 另被其他處理函式 JMP 進入（0x34FEB；0x3491F、0x34DC8、0x34F6F、0x3508C），那些路徑由各自的函式在 src/ 寫出同一呼叫，不影響本函式 |
| 00034c1d | src/field/chevt1.c:1392 | 行為相同 | `RET` 回到進入的處理函式的呼叫者，等於 src/ 函式結尾；0x3482F 另以條件跳躍借用這個 `RET`，由該處理函式自己的 src/ 表示 |
