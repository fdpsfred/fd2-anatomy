# fd2_paint_status_panel_layer_left

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000182ad-000182ba | src/gfx/rndstat.c:261-283 | 行為相同 | 整個函式：原版與重建版都是 42 條指令，`fndiff.py` differing 0。這一段：`PUSH 0x20`／`CALL __CHK` 是編譯器的堆疊探測，接著保存 EBX、ESI、EDI、EBP；沒有堆疊區域變數。cdecl、三個 32 位元堆疊參數，沒有回傳值（四個呼叫點 0x17B61、0x17BE1、0x17C8C、0x18452 都不使用 EAX） |
| 000182bb-000182c4 | src/gfx/rndstat.c:285-286 | 行為相同 | `MOV EBP,[ESP+0x14]` 是第 1 個參數 x_offset；EDI = 0x56 是 row_bytes 的初值 `STATUS_PANEL_LEFT_WIDTH`，ESI = 0 是 src_x_skip |
| 000182c6-000182d0 | src/gfx/rndstat.c:287-291 | 行為相同 | `TEST EBP,EBP`／`JGE` 是有號判斷，src/ 以 `(int32)x_offset < 0` 對應（參數型別是 uint32）。負值時 `ADD EDI,EBP` 縮短每列長度、`MOV ESI,EBP`／`NEG ESI` 得到要跳過的來源欄數、`XOR EBP,EBP` 把目的欄歸 0；原版沒有防護 x_offset 小於等於 -0x56，src/ 同樣沒有。呼叫者傳入的最小值是畫格 11 的 5 - (11 × 0x10 - 0x60) = -0x4B（0x18439-0x18448），每列還有 11 byte |
| 000182d2-000182d4 | src/gfx/rndstat.c:294 | 行為相同 | EBX = 0 是列計數 row，先跳到 0x18308 的測試 |
| 000182d6-000182ef | src/gfx/rndstat.c:296-297 | 行為相同 | 推入 memmove 的第 3 個引數 EDI（row_bytes）；第 3 個參數 src_buffer 加 0x8C5（第 7 列第 5 欄：7 × 0x140 + 5），再加 ESI 與 row × 0x140（`SHL 2`、加 EBX、`SHL 6`），推入為來源位址 |
| 000182f0-000182fe | src/gfx/rndstat.c:295 | 行為相同 | 第 2 個參數 dst_workspace 加 0x8C0（第 7 列第 0 欄：7 × 0x140），再加 EBP（歸 0 或原值的 x_offset）與同一個 row × 0x140，推入為目的位址。src/ 的目的位址寫成 byte 指標運算才編出這幾條指令，都是 32 位元加法，結果與整數運算相同 |
| 000182ff-00018304 | src/gfx/rndstat.c:295-297 | 行為相同 | `CALL 0x373C4` 是 C 程式庫的 memmove（目的、來源、長度），`ADD ESP,0xC` 清除引數，回傳值不使用 |
| 00018307-0001830b | src/gfx/rndstat.c:294 | 行為相同 | `INC EBX`、`CMP EBX,0x56`、`JL` 回到 0x182D6：有號比較，固定 `STATUS_PANEL_HEIGHT` 列；src/ 的 row 是 int |
| 0001830d-00018311 | src/gfx/rndstat.c:299 | 行為相同 | 還原四個暫存器後返回，不清除參數（cdecl） |
