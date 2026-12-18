# fd2_blit_sprite_with_stride_setup

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e9e4-0004e9ee | src/gfx/blitspr.c:2087-2092（組語版）、2078-2079（可攜 C 版） | 行為相同 | 沒有 `__CHK`。`PUSH EBP`／`MOV EBP,ESP`／`PUSHAD` 後從 [EBP+8]、[EBP+0xC] 讀前兩個 cdecl 堆疊參數到 EDI（dst）、ESI（sprite_hdr），[EBP+0x10] 讀第 3 個參數 stride 到 EAX，都是 32 位元；9 個呼叫者都以 `ADD ESP,0xC` 清除參數。組語版六條指令逐條相同（外層函式在 `#pragma off (check_stack)` 之下沒有自己的序言，所以本體的 `push ebp` 之後 [EBP+8] 就是第 1 個參數）；C 版是函式的三個 uint32 參數 |
| 0004e9f1-0004e9f1 | src/gfx/blitspr.c:2093（組語版）、2081（可攜 C 版） | 行為相同 | `MOV [0x627A3],AX` 只把 stride 的低 16 位元寫進 `data_fd2_graphics_glyph_blit_state.pitch`（+0 的 uint16），高 16 位元捨去；這是本函式唯一的全域寫入。組語版 `mov word ptr data_fd2_graphics_glyph_blit_state,ax` 逐條相同，fixup 指向同一個全域的 +0。C 版 `pitch = (uint16)stride` |
| 0004e9f7-0004e9f7 | src/gfx/blitspr.c:2094（組語版）、2082（可攜 C 版） | 行為相同 | `CALL fd2_blit_sprite_with_stride_loop`（0x4E9FF），不推參數：目的在 EDI、圖在 ESI，列距經剛寫入的全域傳遞。組語版 `call fd2_blit_sprite_with_stride_loop` 的 fixup 指向同名函式（組語逐條比對以符號比對呼叫目標，calls=1）；C 版以兩個參數 `(dst, sprite_hdr)` 呼叫可攜 C 版的繪製迴圈 |
| 0004e9fc-0004e9fe | src/gfx/blitspr.c:2095-2096、2102-2104（組語版）、2083（可攜 C 版） | 行為相同 | `POPAD` 還原全部通用暫存器（含 EAX，所以沒有回傳值，callee 改寫的 EBX、ESI、EDI、BP 也都還原）、`POP EBP`、`RET` 不清除參數（cdecl）。組語版 `popad`、`pop ebp` 相同，`RET` 由編譯器在外層函式本體之後產生；aux 宣告 `modify []`，外層不保存任何暫存器（組語逐條比對 11 對全部相同）。gfx.h 的 `modify [eax ebx ecx edx]` 讓 C 呼叫者不把值留在 EBX 跨越呼叫，與原版的呼叫者相同。C 版 void 函式返回 |
