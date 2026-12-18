# fd2_ani_decoder_chunk_sparse_set_run_byte

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036c2c-00036c3b | src/anim/anidec.c:783-788、804-809（組語版）、768-770（可攜 C 版） | 行為相同 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標。`LODSW` 讀 16 位元筆數、`MOV EBX,[0x52762]`（fixup 指向 `data_fd2_animation_ani_decoder_dst_buf`）讀一次、`SUB ECX,ECX`、`MOVZX EDX,AX` 筆數放進 32 位元 EDX、`SUB EAX,EAX`、`MOV EDI,EBX`。組語版六條逐條相同。C 版 `records_left = *(uint16 *)g_ani_cursor`（uint32）、游標加 2、`base = dst_buf` |
| 00036c3d-00036c4e | src/anim/anidec.c:789-798（組語版）、772-776（可攜 C 版） | 行為相同 | `LODSW` 讀 16 位元位移、`ADD EDI,EAX`、`LODSB`／`MOV CL,AL` 長度（ECX 高位為 0）、`LODSB`／`MOV AH,AL` 填色 byte、`SHR ECX,1`／`REP STOSW`／`RCL ECX,1`／`REP STOSB` 寫長度 / 2 個 word 加奇數的 1 byte；位移與長度不檢查是否超出 target_size。組語版逐條相同。C 版 `offset`、`length`、`fill` 依序讀出後 `memset(base + offset, fill, length)`：填色與方向無關，寫入的 byte 相同 |
| 00036c50-00036c55 | src/anim/anidec.c:799-801、808（組語版）、777-779（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | `MOV EDI,EBX`、`DEC EDX`／`JNZ 0x36C3D` 32 位元計數在尾端判斷：筆數 0 時跑 2^32 次。`RET` 由編譯器在外層函式結尾補上；返回時 EAX、EBX、ECX、EDX、EDI 改變，區段 `modify [eax ebx ecx edx esi edi]`。C 版原本前測，修正後 `do { ... records_left--; } while (records_left != 0);`（uint32） |
