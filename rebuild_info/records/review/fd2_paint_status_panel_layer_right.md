# fd2_paint_status_panel_layer_right

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00018312-00018325 | src/gfx/rndstat.c:326-334 | 行為相同 | `PUSH 0x20`／`CALL __CHK` 是堆疊探測，推入 EBX、ESI、EDI、EBP，沒有區域框架：EBP 是 `row_count`，初值 0x56（`STATUS_PANEL_HEIGHT`）；EDI 是 `src_y_skip`，初值 0；EBX 是 `row`。三個 cdecl 堆疊參數在 [ESP+0x14]、[ESP+0x18]、[ESP+0x1C]，沒有回傳值。重建版 51 條指令與原版逐條相同。 |
| 00018327-0001832c | src/gfx/rndstat.c:335 | 行為相同 | 參數 1 與 0 比較，`JGE`（有號）跳過裁切；src/ 把 uint32 的 `y_offset` 轉成 int32 再與 0 比較，0x80000000 以上的值同樣算負。 |
| 0001832e-0001833b | src/gfx/rndstat.c:336-338 | 行為相同 | 列數 = `y_offset` + 0x56，跳過列數 = −`y_offset`（`NEG`），再把參數槽改寫成 0；三個敘述的次序相同，兩個值都在改寫之前讀出。 |
| 00018343-00018345 | src/gfx/rndstat.c:340 | 行為相同 | `row` 歸零後先跳到 0x18392 的測試，列數為 0 或負時迴圈一次都不執行。 |
| 00018347-00018347 | src/gfx/rndstat.c:345 | 行為相同 | `memmove` 的第 3 個參數 0xDF（`STATUS_PANEL_RIGHT_WIDTH`），最先推入。 |
| 0001834c-0001836e | src/gfx/rndstat.c:344 | 行為相同 | 第 2 個參數（來源）：EDI × 0x140（×5、×0x40）加上（[ESP+0x20]，即參數 3，加 0x91C），再加 EBX × 0x140 後推入。0x91C 是第 7 列第 0x5C 欄，src/ 寫成 `PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7)`。全是 32 位元加法與左移，沒有號性差別；ECX 的列位移留給目的位址沿用。 |
| 0001836f-00018388 | src/gfx/rndstat.c:343 | 行為相同 | 第 1 個參數（目的）：推入兩個參數後 [ESP+0x1C] 是參數 1（裁切時已改成 0），× 0x140 加上（[ESP+0x20]，即參數 2，加 0x5C），再加 ECX 的列位移後推入。 |
| 00018389-0001838e | src/gfx/rndstat.c:343-345 | 行為相同 | 呼叫 `memmove`（0x373C4），cdecl，呼叫者清 0xC；回傳值不用。唯一的副作用是寫目的緩衝區，每次 0xDF byte。 |
| 00018391-00018394 | src/gfx/rndstat.c:340 | 行為相同 | `INC EBX` 後與 EBP 比較，`JL`（有號）成立就再做一列；src/ 的 `row` 與 `row_count` 都是 int32。 |
| 00018396-0001839a | src/gfx/rndstat.c:347 | 行為相同 | POP 四個暫存器後 `RET`，不彈出參數。 |
