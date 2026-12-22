# fd2_slide_panel_up_partial_step

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001839b-000183a7 | src/anim/aniwalk.c:741-746 | 行為相同 | 入口 `PUSH 0x1C`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI，沒有區域框架，`row` 在 EBX、`row_count` 在 ESI。cdecl、三個堆疊參數，沒有回傳值（返回時的 EAX 是 memmove 的回傳或比較的暫值，呼叫者不讀）。整個函式重建版的 41 條指令與原版逐條相同 |
| 000183a8-000183b9 | src/anim/aniwalk.c:748-749 | 行為相同 | EDI 是第 1 個參數 `y_offset`（入口 +4）；ESI = 0x66（`STATUS_PANEL_LOWER_HEIGHT`）。兩者的和與 0xC8（`SCREEN_HEIGHT`）比較，有號的 `JL` 跳過裁切；src/ 兩邊轉成 `int` 比 `>=`，同為有號，和等於 0xC8 時走裁切而算出同樣的 0x66 |
| 000183bb-000183c0 | src/anim/aniwalk.c:750 | 行為相同 | ESI = 0xC8 − `y_offset`；`y_offset` 不小於 0xC8 時結果是 0 或負數，迴圈一次也不跑 |
| 000183c2-000183c4 | src/anim/aniwalk.c:756 | 行為相同 | `row` = 0，先跳到 0x18401 的測試，所以列數不大於 0 時是 0 次 |
| 000183c6-000183e1 | src/anim/aniwalk.c:759-761 | 行為相同 | 先推入第 3 個引數 0x136（`WIDE_PANEL_WIDTH`），再算 `row` × 0x140（EBX×5<<6，留在 EDX）；[ESP+0x1C] 此時是第 3 個參數 `src_buffer`（入口 +0xC），加 0x7585（第 0x5E 列第 5 欄）與 EDX 後推入為 memmove 的來源。`row` 不為負，有號與無號的乘積相同 |
| 000183e2-000183f7 | src/anim/aniwalk.c:757-758 | 行為相同 | EAX = `y_offset` × 0x140；[ESP+0x1C] 此時是第 2 個參數 `dst_workspace`（入口 +8），加 5（`WIDE_PANEL_MARGIN`）後相加，再加 EDX 的 `row` × 0x140，推入為 memmove 的目的。src/ 把欄先加到 `dst_workspace` 上，指令與原版相同 |
| 000183f8-000183fd | src/anim/aniwalk.c:757-761 | 行為相同 | 呼叫 0x373C4 `memmove`（目的、來源、長度），cdecl，呼叫者以 `ADD ESP,0xC` 清除三個引數；回傳值不用 |
| 00018400-00018403 | src/anim/aniwalk.c:756 | 行為相同 | `row` 加 1，與 ESI 做有號比較，`JL 0x183C6` 繼續；`row`、`row_count` 都是 `int` |
| 00018405-00018408 | src/anim/aniwalk.c:763 | 行為相同 | 還原 EDI、ESI、EBX 後以不帶位元組數的 `RET` 返回 |
