# fd2_slide_panel_down_step

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001974c-00019758 | src/anim/aniwalk.c:770-772 | 行為相同 | `PUSH 0x1C`、`CALL 0x36CD7`（`__CHK`）與保存 EBX、ESI、EDI。三個 cdecl 堆疊參數，沒有堆疊區域變數：EDI 是 `y_offset`，ESI 是 `row_count`，EBX 是 `row`。重建版除結尾（最後一段）外與原版逐條相同 |
| 00019759-0001975d | src/anim/aniwalk.c:774 | 行為相同 | EDI = 入口 ESP+4 的 `y_offset`；ESI = 0x56，在第一次 `memmove` 之前設定。src/ 以宣告的初值寫 `DIALOG_BAND_HEIGHT` |
| 00019762-00019776 | src/anim/aniwalk.c:777 | 行為相同 | 由右到左推入 0xFA00、0x53C5F `data_fd2_ui_slide_bg_snapshot_buf_ptr` 的值、入口 ESP+8 的 `dst_workspace`，呼叫 0x373C4 `memmove`（cdecl，`ADD ESP,0xC`）。長度是 `SCREEN_SIZE` |
| 00019779-00019788 | src/anim/aniwalk.c:780-782 | 行為相同 | `LEA EAX,[EDI+ESI]` 與 0xC8 比，`JL`（有號）跳過；否則 ESI = 0xC8 − EDI。src/ 兩邊都轉成 int，邊界（等於 200 時也重算，結果同為 0x56）相同；`y_offset` 是 200 以上時列數為 0 或負值 |
| 0001978a-0001978c | src/anim/aniwalk.c:786 | 行為相同 | `XOR EBX,EBX`，跳到 0x197C9 的測試：`row` 從 0 開始，先測試再執行 |
| 0001978e-000197c5 | src/anim/aniwalk.c:787-789 | 行為相同 | 推入 0x136（`WIDE_PANEL_WIDTH`）；`row` × 0x140 在 EDX（×4 加自己再 ×64），兩個位址共用；來源是入口 ESP+0xC 的 `src_buffer` + 0x8C05（第 0x70 列第 5 欄）+ EDX；目的是 `y_offset` × 0x140 + `dst_workspace` + 5 + EDX；呼叫 0x373C4 `memmove`。乘法都是 32 位元、取低位，號性不影響結果 |
| 000197c8-000197cb | src/anim/aniwalk.c:786 | 行為相同 | `INC EBX`、`CMP EBX,ESI`、`JL`（有號）：兩個變數都是 int；`row_count` 是 0 或負值時一次也不執行 |
| 000197cd-000197db | src/anim/aniwalk.c:792 | 行為相同 | 推入 0xFA00、`dst_workspace`（PUSH 之後的 ESP+0x18，即入口 ESP+8）、0xA0000，呼叫 0x373C4 `memmove`：整個工作區複製到 `SCREEN_BASE` |
| 000197e0-000197e0 | src/anim/aniwalk.c:793 | 行為相同 | `JMP 0x16F04`，進入 `fd2_scroll_portrait_dialog_text_up_one_line` 的結尾：`ADD ESP,0xC`、還原 EDI、ESI、EBX、`RET`；重建版在另一個編譯單位，結尾是自己的同一組指令（`tests/timing/shared_epilogue.tsv`）。沒有設定回傳值，src/ 是 `void` |
