# fd2_slide_panel_step_top_small

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b019-0001b034 | src/anim/aniwalk.c:590-599 | 行為相同 | `PUSH 0x20`／`CALL __CHK` 是堆疊探測，推入 EBX、ESI、EDI、EBP，沒有區域框架。兩個 cdecl 堆疊參數在入口就載入暫存器並在其中改寫：[ESP+0x14] 的 `src_buffer` 在 EDI，[ESP+0x18] 的 `frame_idx` 在 EBX。EBP 是 `row_count`，初值 0x11（`PARTY_OVERVIEW_TOP_PANEL_HEIGHT`）；EAX 是 `src_y`，初值 0x13。沒有回傳值。重建版 58 條指令與原版逐條相同。 |
| 0001b039-0001b03c | src/anim/aniwalk.c:601 | 行為相同 | 畫格索引與 3 比較，`JL`（有號）跳到結尾 0x1B0A8，什麼都不寫；src/ 把 uint32 的 `frame_idx` 轉成 int 再比，0x80000000 以上的值同樣算負。 |
| 0001b03e-0001b045 | src/anim/aniwalk.c:603-604 | 行為相同 | 與 7 比較，`JLE`（有號）進入滑動的計算；大於 7 時目的列（EBX）= 0x13，跳到 0x1B064。 |
| 0001b047-0001b058 | src/anim/aniwalk.c:606-611 | 行為相同 | EBX 減 3，ESI = 4 − EBX，EBX = ESI × 6，目的列 = 0x13 − EBX；畫格 3～7 依序得 −5、1、7、13、19。src/ 同樣把兩個中間值存回 `frame_idx`，都是 32 位元加減與乘法。 |
| 0001b05a-0001b05c | src/anim/aniwalk.c:612 | 行為相同 | 目的列與 0 比較，`JGE`（有號）跳過裁切；`dst_y` 是 int。 |
| 0001b05e-0001b062 | src/anim/aniwalk.c:613-616 | 行為相同 | 來源列減去負的目的列、列數加上負的目的列，目的列歸 0：`XOR EBX,ESI` 時兩個暫存器的值相同（0x1B058），結果是 0。只有畫格 3 走這一段：來源列 0x18、列數 0xC。 |
| 0001b064-0001b071 | src/anim/aniwalk.c:620-621 | 行為相同 | 來源列 × 0x140（×5、×0x40）加 0x6D，再加進 EDI 的 `src_buffer`；src/ 寫成 `PIXEL_ADDR(0, SCREEN_PITCH, 0x6D, src_y)`。 |
| 0001b073-0001b07d | src/anim/aniwalk.c:622 | 行為相同 | ESI = 目的列 × 0x140 + 0x6D，是工作區中的位移 `dst_offset`。 |
| 0001b080-0001b082 | src/anim/aniwalk.c:624 | 行為相同 | `row` 歸零後先跳到 0x1B0A4 的測試。 |
| 0001b084-0001b094 | src/anim/aniwalk.c:625-626 | 行為相同 | 依序推入長度 0x66（`PARTY_OVERVIEW_TOP_PANEL_WIDTH`）、來源 EDI、目的 [0x53A49]（`data_fd2_graphics_work_area_ptr`，每列重讀）+ ESI，呼叫 `memmove`（0x373C4），cdecl，呼叫者清 0xC；回傳值不用。唯一的副作用是寫工作區。 |
| 0001b097-0001b09d | src/anim/aniwalk.c:627-628 | 行為相同 | 來源位址與目的位移各前進一個列距 0x140（`SCREEN_PITCH`）。 |
| 0001b0a3-0001b0a6 | src/anim/aniwalk.c:624 | 行為相同 | `INC EBX` 後與 EBP 比較，`JL`（有號）成立就再做一列；`row` 與 `row_count` 都是 int。 |
| 0001b0a8-0001b0ac | src/anim/aniwalk.c:630 | 行為相同 | POP 四個暫存器後 `RET`，不彈出參數；畫格索引小於 3 時也由這裡返回。 |
