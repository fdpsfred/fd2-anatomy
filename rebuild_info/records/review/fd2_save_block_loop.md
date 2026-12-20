# fd2_save_block_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e9a0-0004e9a2 | src/gfx/blitspr.c:1199-1200、1210-1213（組語版）、1181-1182（可攜 C 版） | 行為相同 | 沒有 `__CHK` 與堆疊框架，只由 fd2_save_screen_block_to_buffer 在 0x4E998 呼叫；參數是入口的 ESI（區塊左上角的來源像素）、EDI（第一個保存像素）與 EBP（來源列距），不讀堆疊。組語版的外層函式在 `#pragma off (check_stack)` 之下只展開本體，不讀它的三個堆疊參數。`XOR ECX,ECX` 清整個 ECX（之後只載入 CX，高半保持 0）；`MOV DX,[0x627B6]` 只讀一次 `data_fd2_graphics_rle_blit_remaining_rows` 當 16 位元列計數。組語版 `xor ecx,ecx`、`mov dx,data_fd2_graphics_rle_blit_remaining_rows` 逐條相同，fixup 指向同名全域。C 版 `dst_pixel = dst`、uint16 的 `row_remain` 取同一個全域 |
| 0004e9a9-0004e9b3 | src/gfx/blitspr.c:1201-1204（組語版）、1184-1191（可攜 C 版） | 行為相同 | 列迴圈的開頭（`JNZ` 的目標）：每列重讀 `MOV CX,[0x627B4]`（`data_fd2_graphics_rle_blit_cur_width`，零擴展，ECX 高半為 0）；`PUSH ESI` 保存列起點，`REP MOVSB` 由前往後從 ESI 複製 CX 個 byte 到 EDI，CX 為 0 時不複製、結束時 ECX 為 0；EDI 跨列連續前進，所以保存的像素逐列緊密排列；`POP ESI` 取回列起點。組語版標籤 `V1` 在 `mov cx,...`，四條逐條相同。C 版 `src_pixel = src`（src 本身保留為列起點），`for` 以 uint32 的 `col_remain` 從全域重讀的寬度數到 0、先判斷再複製（0 時不複製），逐 byte 由前往後複製並遞增兩個指標，來源與目的重疊時結果也與 `REP MOVSB` 相同 |
| 0004e9b4-0004e9ba | src/gfx/blitspr.c:1205-1207、1214（組語版）、1192-1194（可攜 C 版） | 行為相同 | `ADD ESI,EBP` 加來源列距（32 位元）；`DEC DX`（16 位元）後 `JNZ` 回到列迴圈開頭，後測，高度為 0 時 65536 列；`RET` 不帶清除位元組數。組語版 `add esi,ebp`、`dec dx`、`jnz V1` 逐條相同，`RET` 由編譯器在外層函式本體之後產生（組語逐條比對 10 對全部相同）。返回時 ECX、EDX、ESI、EDI 都已改變而不還原，EAX、EBX、EBP 不變：區段宣告 `modify [ecx edx esi edi]`、gfx.h 的原型宣告 `modify [eax ecx edx esi edi]`（只被組語函式呼叫，不加 EBX），所以外層函式不補任何保存與還原；唯一的呼叫者以 0x4E99D 的 POPAD 還原全部。C 版 `src += stride`、uint16 的 `row_remain--` 與 `!= 0` 的後測迴圈；沒有全域寫入，只寫目的緩衝區 |
