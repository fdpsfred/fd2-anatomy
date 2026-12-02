# fd2_dialog_sprite_blit_normal

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e8af-0004e8b9 | src/gfx/blitspr.c:1647-1652（組語版）、1618（可攜 C 版） | 行為相同 | 沒有 `__CHK`。`PUSH EBP`／`MOV EBP,ESP`／`PUSHAD` 後從 [EBP+8]、[EBP+0xC]、[EBP+0x10] 讀三個 cdecl 堆疊參數到 EDI（dst）、ESI（sprite_hdr）、EBX（stride），都是 32 位元。組語版六條指令逐條相同（外層函式在 `#pragma off (check_stack)` 之下沒有自己的序言，所以本體的 `push ebp` 之後 [EBP+8] 就是第 1 個參數）；C 版是函式的三個 uint32 參數，暫存器由編譯器保存 |
| 0004e8bc-0004e8c3 | src/gfx/blitspr.c:1653-1656（組語版）、1627-1629（可攜 C 版） | 行為相同 | 兩個 `LODSW` 各讀 16 位元：`image_header.width` 存進 BP（覆寫框架指標的低半，之後不再用 EBP 讀參數）、`image_header.height` 存進 DX；ESI 停在標頭之後 4 byte，即串流起點。組語版 `lodsw`、`mov bp,ax`、`lodsw`、`mov dx,ax` 逐條相同（`MOV r16,r16` 的方向位元編碼不同，屬於關卡容許的編碼差異）。C 版讀同兩個 uint16 欄位，`stream = sprite_hdr + sizeof(image_header)` |
| 0004e8c6-0004e8c8 | src/gfx/blitspr.c:1657-1658（組語版）、1630（可攜 C 版） | 行為相同 | `XOR ECX,ECX` 清整個 ECX（之後只載入 CX，高半保持 0），`XOR AX,AX` 把解碼狀態（AH 剩餘次數、AL 像素）清 0；兩者都在列迴圈之外，只做一次，所以連續段可以跨列延續。組語版逐條相同；C 版 `state = 0` 在兩層迴圈之外，欄計數是 uint32（高半為 0 的對應） |
| 0004e8cb-0004e8cc | src/gfx/blitspr.c:1659-1660（組語版）、1632-1633（可攜 C 版） | 行為相同 | 列迴圈的開頭（`JNZ` 的目標）：`PUSH EDI` 保存這一列的起點，`MOV CX,BP` 把每列像素數載入 CX（ECX 高半為 0）。組語版標籤 `N1` 在 `push edi`，逐條相同；C 版 `dst_pixel = dst`（dst 本身保留為列起點）、`col_remain = width`（uint16 零擴展成 uint32） |
| 0004e8cf-0004e8cf | src/gfx/blitspr.c:1661（組語版）、1635（可攜 C 版） | 行為相同 | `CALL fd2_decode_dialog_pixel_byte`（0x4E916）：以 AX（狀態）與 ESI（串流游標）傳入傳出，不經堆疊；每個像素呼叫一次（`LOOP` 的目標）。組語版 `call fd2_decode_dialog_pixel_byte` 的 fixup 指向同名函式（組語逐條比對以符號比對呼叫目標，calls=1）；C 版以參數與回傳值傳遞同一組狀態 |
| 0004e8d4-0004e8d4 | src/gfx/blitspr.c:1662（組語版）、1636-1637（可攜 C 版） | 行為相同 | `STOSB` 把 AL 寫進 ES:[EDI] 並使 EDI 加 1（方向旗標清除；ES 與 DS 同一個平面段）；不檢查像素值，0 也照寫。組語版 `stosb` 相同；C 版 `*dst_pixel = (uint8)state` 後 `dst_pixel++` |
| 0004e8d5-0004e8d5 | src/gfx/blitspr.c:1663（組語版）、1638-1639（可攜 C 版） | 原本不同，已在本單位的行為修正 commit（欄迴圈以 32 位元計數）修正 | `LOOP`（E2 F8，沒有 0x67 前綴）：ECX 減 1、不為 0 就回到 `CALL`；32 位元計數、後測，寬度為 0 時每列 2^32 個像素。組語版 `loop N2` 同樣編成不帶前綴的短 `LOOP`；C 版 uint32 的 `col_remain--` 與 `!= 0`；修正前 C 的欄計數是 uint16，寬度為 0 時只繞 65536 次 |
| 0004e8d7-0004e8dc | src/gfx/blitspr.c:1664-1667（組語版）、1640-1642（可攜 C 版） | 行為相同 | `POP EDI` 取回列起點、`ADD EDI,EBX` 加列距（32 位元）；`DEC DX`（16 位元）後 `JNZ` 回到列迴圈開頭，後測，高度為 0 時 65536 列。組語版 `pop edi`、`add edi,ebx`、`dec dx`、`jnz N1` 逐條相同；C 版 `dst += stride`、uint16 的 `row_remain--` 與 `!= 0` |
| 0004e8de-0004e8e0 | src/gfx/blitspr.c:1668-1669、1675（組語版）、1643（可攜 C 版） | 行為相同 | `POPAD` 還原全部通用暫存器（含 EAX，所以沒有回傳值）、`POP EBP`、`RET` 不清除參數（cdecl，呼叫者 `ADD ESP,0xC`）。組語版 `popad`、`pop ebp` 相同，`RET` 由編譯器在外層函式本體之後產生；aux 宣告 `modify []`，外層不保存任何暫存器（組語逐條比對 24 對全部相同）。C 版 void 函式返回；沒有全域寫入，只寫目的緩衝區 |
