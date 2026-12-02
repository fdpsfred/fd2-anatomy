# fd2_blit_sprite_with_decoded_pixels

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e85b-0004e865 | src/gfx/blitspr.c:1543-1548（組語版）、1512（可攜 C 版） | 行為相同 | 沒有 `__CHK`。`PUSH EBP`／`MOV EBP,ESP`／`PUSHAD` 後從 [EBP+8]、[EBP+0xC]、[EBP+0x10] 讀三個 cdecl 堆疊參數到 EDI（dst）、ESI（sprite_hdr）、EBX（stride），都是 32 位元。組語版六條指令逐條相同（外層函式在 `#pragma off (check_stack)` 之下沒有自己的序言，所以本體的 `push ebp` 之後 [EBP+8] 就是第 1 個參數）；C 版是函式的三個 uint32 參數，暫存器由編譯器保存 |
| 0004e868-0004e86f | src/gfx/blitspr.c:1549-1552（組語版）、1521-1523（可攜 C 版） | 行為相同 | 兩個 `LODSW` 各讀 16 位元：`image_header.width` 存進 BP（覆寫框架指標的低半，之後不再用 EBP 讀參數）、`image_header.height` 存進 DX；ESI 停在標頭之後 4 byte，即串流起點。組語版 `lodsw`、`mov bp,ax`、`lodsw`、`mov dx,ax` 逐條相同（`MOV r16,r16` 的方向位元編碼不同，屬於關卡容許的編碼差異）。C 版讀同兩個 uint16 欄位，`stream = sprite_hdr + sizeof(image_header)` |
| 0004e872-0004e874 | src/gfx/blitspr.c:1553-1554（組語版）、1524（可攜 C 版） | 行為相同 | `XOR ECX,ECX` 清整個 ECX（之後只載入 CX，高半保持 0），`XOR AX,AX` 把解碼狀態（AH 剩餘次數、AL 像素）清 0；兩者都在列迴圈之外，只做一次，所以連續段可以跨列延續。組語版逐條相同；C 版 `state = 0` 在兩層迴圈之外，欄計數是 uint32（高半為 0 的對應） |
| 0004e877-0004e878 | src/gfx/blitspr.c:1555-1556（組語版）、1526-1527（可攜 C 版） | 行為相同 | 列迴圈的開頭（`JNZ` 的目標）：`PUSH EDI` 保存這一列的起點，`MOV CX,BP` 把每列像素數載入 CX（ECX 高半為 0）。組語版標籤 `T1` 在 `push edi`，逐條相同；C 版 `dst_pixel = dst`（dst 本身保留為列起點）、`col_remain = width`（uint16 零擴展成 uint32） |
| 0004e87b-0004e87b | src/gfx/blitspr.c:1557（組語版）、1529（可攜 C 版） | 行為相同 | `CALL fd2_decode_dialog_pixel_byte`（0x4E916）：以 AX（狀態）與 ESI（串流游標）傳入傳出，不經堆疊；每個像素呼叫一次（`LOOP` 的目標）。組語版 `call fd2_decode_dialog_pixel_byte` 的 fixup 指向同名函式（組語逐條比對以符號比對呼叫目標，calls=1）；C 版以參數與回傳值傳遞同一組狀態 |
| 0004e880-0004e886 | src/gfx/blitspr.c:1558-1561（組語版）、1530-1533（可攜 C 版） | 行為相同 | `OR AL,AL`／`JZ`：解出的像素（AL，8 位元）為 0 時跳過寫入（透明），否則 `MOV [EDI],AL` 寫一個 byte；之後不論是否寫入都 `INC EDI`。組語版 `or al,al`、`jz T3`、`mov [edi],al`、`T3: inc edi` 逐條相同；C 版 `(uint8)state != 0` 才寫 `*dst_pixel`，再 `dst_pixel++` |
| 0004e887-0004e887 | src/gfx/blitspr.c:1562（組語版）、1534-1535（可攜 C 版） | 原本不同，已在本單位的行為修正 commit（欄迴圈以 32 位元計數）修正 | `LOOP`（E2 F2，沒有 0x67 前綴）：ECX 減 1、不為 0 就回到 `CALL`；32 位元計數、後測，寬度為 0 時每列 2^32 個像素。組語版 `loop T2` 同樣編成不帶前綴的短 `LOOP`；C 版 uint32 的 `col_remain--` 與 `!= 0`；修正前 C 的欄計數是 uint16，寬度為 0 時只繞 65536 次 |
| 0004e889-0004e88e | src/gfx/blitspr.c:1563-1566（組語版）、1536-1538（可攜 C 版） | 行為相同 | `POP EDI` 取回列起點、`ADD EDI,EBX` 加列距（32 位元）；`DEC DX`（16 位元）後 `JNZ` 回到列迴圈開頭，後測，高度為 0 時 65536 列。組語版 `pop edi`、`add edi,ebx`、`dec dx`、`jnz T1` 逐條相同；C 版 `dst += stride`、uint16 的 `row_remain--` 與 `!= 0` |
| 0004e890-0004e892 | src/gfx/blitspr.c:1567-1568、1574（組語版）、1539（可攜 C 版） | 行為相同 | `POPAD` 還原全部通用暫存器（含 EAX，所以沒有回傳值）、`POP EBP`、`RET` 不清除參數（cdecl，呼叫者 `ADD ESP,0xC`）。組語版 `popad`、`pop ebp` 相同，`RET` 由編譯器在外層函式本體之後產生；aux 宣告 `modify []`，外層不保存任何暫存器（組語逐條比對 27 對全部相同）。C 版 void 函式返回；沒有全域寫入，只寫目的緩衝區 |
