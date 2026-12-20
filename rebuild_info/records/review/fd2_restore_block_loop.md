# fd2_restore_block_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e954-0004e956 | src/gfx/blitspr.c:1149-1150（組語版）、1131-1132（可攜 C 版） | 行為相同 | 沒有 `__CHK` 與堆疊框架，只由 fd2_restore_screen_block_from_buffer 在 0x4E94C 呼叫；參數是入口的 ESI（第一個保存的像素）、EDI（第 0 列的目的列起點）與 EBP（目的列距），不讀堆疊。組語版的外層函式在 `#pragma off (check_stack)` 之下只展開本體，不讀它的三個堆疊參數。`XOR ECX,ECX` 清整個 ECX（之後只載入 CX，高半保持 0）；`MOV DX,[0x627B6]` 讀 `data_fd2_graphics_rle_blit_remaining_rows`（uint16）當列計數，只讀一次。組語版 `xor ecx,ecx`、`mov dx,data_fd2_graphics_rle_blit_remaining_rows` 逐條相同，fixup 指向同名全域。C 版 `src_pixel = src`、uint16 的 `row_remain` 取同一個全域 |
| 0004e95d-0004e967 | src/gfx/blitspr.c:1151-1154（組語版）、1134-1141（可攜 C 版） | 行為相同 | 列迴圈的開頭（`JNE` 的目標）：`MOV CX,[0x627B4]` 每列重讀 `data_fd2_graphics_rle_blit_cur_width`（uint16，ECX 高半為 0，零擴展）；`PUSH EDI` 保存列起點；`REP MOVSB` 從 DS:ESI 往 ES:EDI 由前往後複製 ECX 個 byte（方向旗標由呼叫者維持清除），ECX 為 0 時不複製，ESI、EDI 都前進、結束時 ECX 為 0；`POP EDI` 取回列起點。組語版標籤 `R1` 在 `mov cx,data_fd2_graphics_rle_blit_cur_width`，四條逐條相同（`REP MOVSB` 沒有 0x67 前綴）。C 版 `dst_pixel = dst`（dst 本身保留為列起點），uint32 的 `col_remain` 每列取全域，前測的逐 byte 由前往後複製迴圈（REP 在計數為 0 時不執行），`src_pixel` 跨列連續前進 |
| 0004e968-0004e96e | src/gfx/blitspr.c:1155-1157、1161-1164（組語版）、1142-1145（可攜 C 版） | 行為相同 | `ADD EDI,EBP` 加 32 位元列距；`DEC DX`（16 位元）後 `JNE` 回到列迴圈開頭，後測，高度為 0 時 65536 列；`RET` 不帶清除位元組數。組語版 `add edi,ebp`、`dec dx`、`jnz R1` 逐條相同，`RET` 由編譯器在外層函式本體之後產生（組語逐條比對 10 條全部相同）。返回時 ECX、EDX、ESI、EDI 已改變而不還原（EAX、EBX、EBP 不變）：區段宣告 `modify [ecx edx esi edi]`、gfx.h 的原型宣告 `modify [eax ecx edx esi edi]`（只被組語函式呼叫，預設集合加上超出的 ESI、EDI，不加 EBX），所以外層函式不補任何保存與還原；唯一的呼叫者以 0x4E951 的 POPAD 還原全部。C 版 `dst += stride`、uint16 的 `row_remain--` 與 `!= 0` 的後測；沒有全域寫入，只寫目的緩衝區 |
