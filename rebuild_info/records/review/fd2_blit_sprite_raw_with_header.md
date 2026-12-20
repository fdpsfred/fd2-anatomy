# fd2_blit_sprite_raw_with_header

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e9bb-0004e9c5 | src/gfx/blitspr.c:1248-1253（組語版）、1222-1223（可攜 C 版） | 行為相同 | 沒有 `__CHK` 堆疊探測；唯一的呼叫點是 fd2_blit_sheet_sprite_at_offset 的 0x1687C（cdecl，呼叫者以 0x16881 的 `ADD ESP,0xc` 清除 3 個參數）。`PUSH EBP`／`MOV EBP,ESP` 建框架、`PUSHAD` 保存全部暫存器，再讀三個堆疊參數：`[EBP+8]`（`dst`）進 EDI、`[EBP+0xC]`（`sprite_hdr`）進 ESI、`[EBP+0x10]`（`stride`，32 位元）進 EBX。組語版 `push ebp`、`mov ebp,esp`、`pushad`、`mov edi,[ebp+8]`、`mov esi,[ebp+0ch]`、`mov ebx,[ebp+10h]` 逐條相同（組語逐條比對 21 對全部相同）；外層函式在 `#pragma off (check_stack)` 之下只展開本體、不讀參數，區段 `modify []`，gfx.h 的原型宣告 `modify [eax ebx ecx edx]`。C 版以同名參數直接使用 |
| 0004e9c8-0004e9d2 | src/gfx/blitspr.c:1254-1258（組語版）、1231-1233（可攜 C 版） | 行為相同 | 兩個 `LODSW` 各讀 16 位元：`image_header.width` 經 `MOV BP,AX` 存進 BP（EBP 改作資料暫存器，框架之後不再用到）、`image_header.height` 經 `MOV DX,AX` 存進 DX；ESI 停在標頭之後 4 byte，即像素起點。`XOR ECX,ECX` 清整個 ECX，之後只載入 CX，高半保持 0。組語版 `lodsw`、`mov bp,ax`、`lodsw`、`mov dx,ax`、`xor ecx,ecx` 逐條相同。C 版讀同兩個 uint16 欄位，`src_pixel = sprite_hdr + sizeof(image_header)` |
| 0004e9d4-0004e9d8 | src/gfx/blitspr.c:1259-1261（組語版）、1234-1240（可攜 C 版） | 行為相同 | 列迴圈的開頭（`JNZ` 的目標）：`PUSH EDI` 保存這一列的起點，`MOV CX,BP` 載入寬度（ECX 高半為 0），`REP MOVSB` 由 ESI 往 EDI 逐 byte 複製 ECX 次、兩者各前進 ECX（方向旗標由呼叫者維持清除）；寬度 0 時不複製。每個像素都寫，值 0 也寫。組語版標籤 `R1` 在 `push edi`，`mov cx,bp`、`rep movsb` 逐條相同。C 版 `dst_pixel = (uint8 *)dst`，uint32 的 `col_remain` 從 uint16 的寬度零擴展、前測為 0 時不執行，逐 byte `*dst_pixel = *src_pixel` 後兩者各加 1：由前往後、元素寬度相同，來源與目的重疊時結果也與 `REP MOVSB` 相同；`src_pixel` 跨列連續前進 |
| 0004e9da-0004e9e3 | src/gfx/blitspr.c:1262-1267、1270-1275（組語版）、1241-1244（可攜 C 版） | 行為相同 | `POP EDI` 取回列起點、`ADD EDI,EBX` 加列距（32 位元）；`DEC DX`（16 位元）後 `JNZ` 回到列迴圈開頭，後測，高度 0 時 65536 列。`POPAD` 還原全部暫存器（EAX 也還原，沒有回傳值），`POP EBP` 還原框架，`RET` 不帶清除位元組數。組語版 `pop edi`、`add edi,ebx`、`dec dx`、`jnz R1`、`popad`、`pop ebp` 逐條相同，`RET` 由編譯器在外層函式本體之後產生。C 版 `dst += stride`、uint16 的 `row_remain--` 與 `!= 0` 的後測迴圈；沒有全域寫入，只寫目的區 |
