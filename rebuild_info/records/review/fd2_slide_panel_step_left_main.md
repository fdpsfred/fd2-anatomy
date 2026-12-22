# fd2_slide_panel_step_left_main

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001af1e-0001af2c | src/anim/aniwalk.c:492-497 | 行為相同 | `PUSH 0x20`、`CALL 0x36CD7`（`__CHK`）與保存 EBX、ESI、EDI、EBP，接著把第 1 個參數（入口 ESP +4，此時 [ESP+0x14]）載入 EDI。沒有堆疊區域變數：EBP 是 `row_bytes`，EAX 是 `src_x`，EBX 是 `dst_x`，EDI 是參數 `src_buffer`，ESI 在裁切時暫存目的欄、之後是 `row`。cdecl，沒有回傳值。重建版整個函式 45 條指令與原版逐條相同 |
| 0001af30-0001af3a | src/anim/aniwalk.c:499-501 | 行為相同 | EBP = 0xAA，EAX = 0x4B，EBX = EAX。src/ 的 `PARTY_OVERVIEW_WIDE_PANEL_WIDTH` 是 0xAA，兩個欄的初值都是 0x4B |
| 0001af3c-0001af41 | src/anim/aniwalk.c:503 | 行為相同 | `CMP [ESP+0x18],5`、`JGE 0x1AF5F`（有號）：第 2 個參數大於等於 5 時略過位移。src/ 把 `uint32` 的 `frame_idx` 轉成 `int` 再比較，號性相同 |
| 0001af43-0001af53 | src/anim/aniwalk.c:504 | 行為相同 | EBX = 4 − `frame_idx`，`IMUL` 乘 0x32，ESI = 0x4B − EBX，再存回 EBX。畫格 4 到 0 的結果依序是 75、25、−25、−75、−125 |
| 0001af55-0001af5d | src/anim/aniwalk.c:505-510 | 行為相同 | `TEST ESI,ESI`、`JGE 0x1AF5F`（有號）：目的欄不為負就不裁切。為負時長度加上它（變小）、來源欄減去它（變大），`XOR EBX,ESI` 時兩者相等，所以目的欄變成 0。最小的長度是畫格 0 的 170 − 125 = 45，不會是 0 或負值 |
| 0001af5f-0001af64 | src/anim/aniwalk.c:517 | 行為相同 | EAX（來源欄）加 0x2E40 後加到 EDI：參數就地變成面板第一列的來源位址。src/ 的 `0x25 * SCREEN_PITCH` 是 0x25 × 0x140 = 0x2E40 |
| 0001af66-0001af6e | src/anim/aniwalk.c:518、520 | 行為相同 | `XOR ESI,ESI` 是 `row` = 0；EBX 加 0x2E40，目的欄就地變成工作區中的位移；跳到 0x1AF8F 的測試，先測試再執行 |
| 0001af70-0001af7f | src/anim/aniwalk.c:521-522 | 行為相同 | 由右到左推入長度 EBP、來源 EDI、目的 [0x53A49] + EBX，呼叫 0x373C4 `memmove`（cdecl，`ADD ESP,0xC`）。0x53A49 是 `data_fd2_graphics_work_area_ptr`，每一列重讀一次；src/ 以 byte 指標加位移，位址相同 |
| 0001af82-0001af88 | src/anim/aniwalk.c:523-524 | 行為相同 | 來源與目的各前進 0x140 = `SCREEN_PITCH` |
| 0001af8e-0001af92 | src/anim/aniwalk.c:520 | 行為相同 | `INC ESI`、`CMP ESI,0x75`、`JL 0x1AF70`（有號）：`row` 是 int，0～0x74 共 0x75 次（`PARTY_OVERVIEW_MAIN_PANEL_HEIGHT`） |
| 0001af94-0001af98 | src/anim/aniwalk.c:526 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`；參數由呼叫者清除 |
