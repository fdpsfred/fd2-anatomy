# fd2_show_portrait_dialog_with_input

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002c39b-0002c3a5 | src/dialog/dialog.c:1191-1192 | 行為相同 | 編譯器序言 `PUSH 0x2c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器。沒有 `SUB ESP`，沒有堆疊上的區域變數；兩個參數都在堆疊（cdecl），不讀呼叫者傳入的暫存器 |
| 0002c3a6-0002c3a6 | src/dialog/dialog.c:1193 | 行為相同 | `CALL 0x4E031` 是 fd2_clear_keyboard_buffer，無參數，回傳值不用 |
| 0002c3ab-0002c3b4 | src/dialog/dialog.c:1194 | 行為相同 | PUSH EBX 之後 ESP 為入口 −4，`[ESP+0x8]` 是入口 +4 的第 1 個參數 `portrait_id`，以 32 位元原樣推入；`CALL 0x1956B` 是 fd2_dialog_open_speaker_portrait，`ADD ESP,0x4` 由呼叫者清除 |
| 0002c3b7-0002c3b7 | src/dialog/dialog.c:1195 | 行為相同 | 第二次 `CALL 0x4E031`（fd2_clear_keyboard_buffer） |
| 0002c3bc-0002c3e2 | src/dialog/dialog.c:1196-1198 | 行為相同 | 由右到左推 9 個 dword：`blink_flag` 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 84, 119)`（0xA9514 = 0xA0000 + 119 × 320 + 84）；此時 ESP 為入口 −0x20，`[ESP+0x28]` 是入口 +8 的第 2 個參數 `page_idx`；`PUSH dword ptr [0x53A79]` 以 32 位元讀 data_fd2_current_chapter_text_ptr 當第 1 個參數。`CALL 0x15F84` 是 fd2_display_dialog_scene，參數順序與 src/ 相同；`ADD ESP,0x24` 清除 9 個參數，回傳的輸出位址不用 |
| 0002c3e5-0002c3ec | src/dialog/dialog.c:1199 | 行為相同 | `PUSH 0x0`、`CALL 0x16559`（fd2_paint_portrait_to_dialog_area，畫格 0）、`ADD ESP,0x4` |
| 0002c3ef-0002c3f6 | src/dialog/dialog.c:1200 | 行為相同 | `PUSH 0x0`、`CALL 0x16C57`（fd2_wait_for_input_dialog_with_blink，animated_cursor_mode 0：不畫動畫游標）、`ADD ESP,0x4`；回傳的掃描碼沒有被讀取，src/ 同樣捨棄 |
| 0002c3f9-0002c3f9 | src/dialog/dialog.c:1201 | 行為相同 | `CALL 0x2D31B` 是 fd2_close_intro_dialog_with_slide_out，無參數 |
| 0002c3fe-0002c3fe | src/dialog/dialog.c:1202 | 行為相同 | 第三次 `CALL 0x4E031`（fd2_clear_keyboard_buffer） |
| 0002c403-0002c404 | src/dialog/dialog.c:1203 | 行為相同 | `POP EBX` 還原、`RET` 不清堆疊（cdecl）；void 函式，EAX 是最後一次 fd2_clear_keyboard_buffer 留下的值，呼叫者不讀。函式沒有分支、迴圈與全域寫入 |
