# fd2_ani_decoder_decode_frame_bytes

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036c9e-00036ca3 | src/anim/anidec.c:171-175、197-203（組語版）、153-155（可攜 C 版） | 行為相同 | 手寫組語：沒有 `__CHK`，`PUSH EBP`／`MOV EBP,ESP` 建框架後保存 EBX、ESI、EDI（十個處理函式會改這三個，自己保存讓 C 呼叫者看到的只有 EAX、ECX、EDX 改變；anim.h 的 `modify [eax ebx ecx edx]` 是 C 呼叫端的宣告）。組語版的外層函式在 `#pragma off (check_stack)` 下只展開本體，`push ebp` 到 `push edi` 五條逐條相同（建置的組語逐條比對 25 對全部相同）；本體以 `[ebp+8]`、`[ebp+0ch]` 讀兩個 cdecl 堆疊參數，外層函式的具名參數只是原型。可攜 C 版是一般 C 函式，參數 `chunk_count`（uint16）與 `src_buf_ptr`（uint32），沒有回傳值 |
| 00036ca4-00036cae | src/anim/anidec.c:176-181（組語版）、158-160（可攜 C 版） | 行為相同 | `CMP word ptr [EBP+8],0`／`JZ 0x36CC8`：16 位元區塊數為 0 時直接到結尾、不讀串流；JZ 之後的四個 `NOP` 是原版的填充，組語版照寫（`jz D2` 編成短跳，與原版相同）。C 版 `if (chunk_count == 0) return;`，uint16 參數相等比較 |
| 00036caf-00036cc6 | src/anim/anidec.c:182-189（組語版）、161-166（可攜 C 版） | 行為相同 | `MOV ESI,[EBP+0xC]` 載入串流位址一次；迴圈 `LODSB` 讀區塊類型（ESI 加 1，DF 由呼叫者維持 0）、`SUB AH,AH`／`SHL AX,2`／`MOVZX EBX,AX` 得類型 × 4（0～0x3FC，不檢查小於 10）、`CALL [EBX+0x5276A]` 經 `data_fd2_animation_ani_decoder_frame_dispatch_table` 間接呼叫（fixup 指向該表），處理函式從同一個 ESI 讀運算元並推進；`DEC word ptr [EBP+8]`／`JNZ` 以 16 位元記憶體計數在尾端判斷。組語版逐條相同（`dec word ptr [ebp+8]` 寫出寬度）。C 版把游標放進檔案範圍的 `g_ani_cursor`，`do { chunk_type = *g_ani_cursor++; table[chunk_type](); chunk_count--; } while (chunk_count != 0);`，uint8 索引同樣不檢查範圍，計數 16 位元、尾端判斷；處理函式以預設呼叫慣例經表被呼叫 |
| 00036cc8-00036cce | src/anim/anidec.c:190-194、202（組語版）、167（可攜 C 版） | 行為相同 | `POP EDI`／`POP ESI`／`POP EBX`／`MOV ESP,EBP`／`POP EBP` 還原後 `RET`（不帶運算元，cdecl 由呼叫者清堆疊）。組語版五條逐條相同，`RET` 由編譯器在外層函式結尾補上；沒有回傳值，EAX 是最後一個處理函式留下的值，呼叫者 `fd2_play_ani_file_animation_sequence` 不讀。C 版直接返回 |
