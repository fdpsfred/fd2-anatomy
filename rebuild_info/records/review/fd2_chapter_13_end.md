# fd2_chapter_13_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002389f-000238a4 | src/field/chend1.c:604-605 | 行為相同 | `PUSH 0x28`／`CALL __CHK` 是編譯器的堆疊探測；沒有保存暫存器、沒有框架與區域堆疊槽。沒有參數、沒有回傳值（`void`），經由章節結束處理函式表 0x51E19 間接呼叫 |
| 000238a9-000238cd | src/field/chend1.c:606-607 | 行為相同 | `fd2_display_dialog_scene(data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1)`：由右往左推入 1、0x13、0x4A、0x4C、0xCD、0x140、0xA0000、9，最後推入 [0x53A79]（`data_fd2_current_chapter_text_ptr` 的 dword 值），9 個參數 cdecl `ADD ESP,0x24` |
| 000238d0 | src/field/chend1.c:608 | 行為相同 | `fd2_save_runtime_char_to_template()`：沒有參數的直接呼叫 |
| 000238d5-000238d7 | src/field/chend1.c:609-611 | 行為相同 | 原版 `PUSH 3` 後 `JMP 0x237C8`，借用 fd2_chapter_11_end 的尾段：`CALL fd2_init_runtime_char_from_base_growth`（0x237C8）、`ADD ESP,4`（0x237CD）、`JMP 0x231F2`（0x237D0），再由 fd2_chapter_04_end 的 `INC dword [0x53C03]`（0x231F2）與 `RET`（0x231F8）結束。重建版依序呼叫 `fd2_init_runtime_char_from_base_growth(CHAR_HAWAT)`（值 3）並把 int32 的 `data_fd2_chapter_current_chapter_id`（0x53C03）加 1 後返回：呼叫目標、參數、清除與全域寫入的順序都相同，呼叫者不使用 EAX |
