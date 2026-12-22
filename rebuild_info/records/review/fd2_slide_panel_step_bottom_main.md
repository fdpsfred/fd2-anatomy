# fd2_slide_panel_step_bottom_main

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b0ad-0001b0ba | src/anim/aniwalk.c:675-680 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有區域框架。cdecl、兩個堆疊參數，沒有回傳值（兩個呼叫點 0x1B2BE、0x1B3BF 都不讀 EAX）。整個函式重建版的 51 條指令與原版逐條相同 |
| 0001b0bb-0001b0c3 | src/anim/aniwalk.c:682 | 行為相同 | EDI = 第 1 個參數 `src_buffer`（入口 +4），EAX = 第 2 個參數 `frame_idx`（入口 +8）；EBP = `row_count` = 0x10（`PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT`） |
| 0001b0c8-0001b0cb | src/anim/aniwalk.c:684 | 行為相同 | `frame_idx` 與 5 有號比較，`JL` 跳到 0x1B146 的結尾，不複製任何列；負的畫格同樣返回 |
| 0001b0d1-0001b0db | src/anim/aniwalk.c:686-687 | 行為相同 | `frame_idx` 與 9 有號比較，`JLE` 進入滑動的計算；大於 9 時 EAX = `dst_y` = 0x9B，跳過裁切 |
| 0001b0dd-0001b0ee | src/anim/aniwalk.c:688-692 | 行為相同 | `frame_idx` 減 5 存回同一個暫存器；EBX = 4 − EAX，再加自己的 8 倍（`SHL EAX,3`、`ADD EBX,EAX`）得乘 9；`dst_y` = EBX + 0x9B。畫格 5～9 依序得 191、182、173、164、155 |
| 0001b0f4-0001b102 | src/anim/aniwalk.c:693-698 | 行為相同 | `dst_y` + 0x10 併成 EBX + 0xAB，與 0xC8（`SCREEN_HEIGHT`）有號比較，`JLE` 跳過；大於時 EBP = `dst_y` − 200（不是 200 − `dst_y`）。只有畫格 5 走到這裡（底緣 207），`row_count` = −9 |
| 0001b108-0001b118 | src/anim/aniwalk.c:703-704 | 行為相同 | `dst_y` × 0x140（EAX×5<<6）；EDI 加 0xC20B（第 0x9B 列第 0x4B 欄），來源的起點與畫格無關；ESI = `dst_offset` = 列 × 0x140 + 0x4B |
| 0001b11b-0001b11d | src/anim/aniwalk.c:706 | 行為相同 | `row` = 0，先跳到 0x1B142 的測試，所以 `row_count` 為負時是 0 次 |
| 0001b11f-0001b132 | src/anim/aniwalk.c:707-708 | 行為相同 | 依序推入長度 0xAA（`PARTY_OVERVIEW_WIDE_PANEL_WIDTH`）、來源 EDI、目的 = [0x53A49]（`data_fd2_graphics_work_area_ptr`，每列重讀）+ ESI，呼叫 0x373C4 `memmove`（cdecl，呼叫者以 `ADD ESP,0xC` 清除）；回傳值不用 |
| 0001b135-0001b13b | src/anim/aniwalk.c:709-710 | 行為相同 | 來源與目的位移各前進 0x140（`SCREEN_PITCH`） |
| 0001b141-0001b144 | src/anim/aniwalk.c:706 | 行為相同 | `row` 加 1，與 EBP 有號比較，`JL 0x1B11F` 繼續；`row`、`row_count` 都是 `int` |
| 0001b146-0001b14a | src/anim/aniwalk.c:712 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後以不帶位元組數的 `RET` 返回 |
