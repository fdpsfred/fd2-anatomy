# fd2_blit_sprite_with_stride_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e9ff-0004ea06 | src/gfx/blitspr.c:1249-1253（組語版）、1228-1230（可攜 C 版） | 行為相同 | 沒有 `__CHK` 與堆疊框架，只由 fd2_blit_sprite_with_stride_setup 在 0x4E9F7 呼叫；參數是入口的 ESI（圖起點）與 EDI（目的列起點），不讀堆疊。組語版的外層函式在 `#pragma off (check_stack)` 之下只展開本體，不讀它的兩個堆疊參數。兩個 `LODSW` 各讀 16 位元：`image_header.width` 存進 BP（改作資料暫存器）、`image_header.height` 存進 DX；ESI 停在標頭之後 4 byte，即像素起點。組語版 `lodsw`、`mov bp,ax`、`lodsw`、`mov dx,ax` 逐條相同（`MOV r16,r16` 的方向位元編碼不同，屬於關卡容許的編碼差異）。C 版讀同兩個 uint16 欄位，`src_pixel = sprite_hdr + sizeof(image_header)` |
| 0004ea09-0004ea0d | src/gfx/blitspr.c:1254-1256（組語版）、1231（可攜 C 版） | 行為相同 | `XOR ECX,ECX` 清整個 ECX（之後只載入 CX，高半保持 0）；`XOR EBX,EBX` 後 `MOV BX,[0x627A3]` 讀 `data_fd2_graphics_glyph_blit_state.pitch`（+0 的 uint16，呼叫者剛在 0x4E9F1 寫入），零擴展成 32 位元列距；只讀一次。組語版 `xor ecx,ecx`、`xor ebx,ebx`、`mov bx,word ptr data_fd2_graphics_glyph_blit_state` 逐條相同，fixup 指向同一個全域的 +0。C 版 uint32 的 `stride` 取 uint16 欄位（零擴展） |
| 0004ea14-0004ea15 | src/gfx/blitspr.c:1257-1258（組語版）、1233-1234（可攜 C 版） | 行為相同 | 列迴圈的開頭（`JNZ` 的目標）：`PUSH EDI` 保存這一列的起點，`MOV CX,BP` 把每列像素數載入 CX（ECX 高半為 0）。組語版標籤 `S1` 在 `push edi`，逐條相同；C 版 `dst_pixel = dst_buf`（dst_buf 本身保留為列起點）、`col_remain = width`（uint16 零擴展成 uint32） |
| 0004ea18-0004ea1f | src/gfx/blitspr.c:1259-1263（組語版）、1236-1240（可攜 C 版） | 行為相同 | 欄迴圈的開頭（`LOOP` 的目標）：`LODSB` 讀一個像素到 AL、ESI 加 1（方向旗標由呼叫者維持清除）；`OR AL,AL`／`JZ` 像素為 0 時跳過寫入（透明），否則 `MOV [EDI],AL` 寫一個 byte；不論是否寫入都 `INC EDI`。組語版 `S2: lodsb`、`or al,al`、`jz S3`、`mov [edi],al`、`S3: inc edi` 逐條相同（`jz S3` 是短跳）。C 版 `*src_pixel != 0` 才寫 `*dst_pixel`，再 `src_pixel++`、`dst_pixel++`；來源跨列連續前進 |
| 0004ea20-0004ea20 | src/gfx/blitspr.c:1264（組語版）、1241-1242（可攜 C 版） | 行為相同 | `LOOP`（不帶 0x67 前綴）：ECX 減 1、不為 0 就回到 `LODSB`；32 位元計數、後測，寬度為 0 時每列 2^32 個像素。組語版 `loop S2` 同樣編成不帶前綴的短 `LOOP`；C 版 uint32 的 `col_remain--` 與 `!= 0` 的後測迴圈 |
| 0004ea22-0004ea29 | src/gfx/blitspr.c:1265-1268、1269-1275（組語版）、1243-1246（可攜 C 版） | 行為相同 | `POP EDI` 取回列起點、`ADD EDI,EBX` 加列距（32 位元）；`DEC DX`（16 位元）後 `JNZ` 回到列迴圈開頭，後測，高度為 0 時 65536 列；`RET` 不帶清除位元組數。組語版 `pop edi`、`add edi,ebx`、`dec dx`、`jnz S1` 逐條相同，`RET` 由編譯器在外層函式本體之後產生（組語逐條比對 20 對全部相同）。返回時 EAX、EBX、ECX、EDX、ESI、EDI、BP 都已改變而不還原：區段與 gfx.h 的原型都宣告 `modify [eax ebx ecx edx esi edi ebp]`，所以外層函式不補任何保存與還原；唯一的呼叫者以 POPAD 還原。C 版 `dst_buf += stride`、uint16 的 `row_remain--` 與 `!= 0`；沒有全域寫入，只寫目的緩衝區 |
