# fd2_ani_decoder_chunk_sparse_copy_literal

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036c56-00036c65 | src/anim/anidec.c:863-868、882-887（組語版）、842-844（可攜 C 版） | 行為相同 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標。`LODSW` 讀 16 位元筆數、`MOV EBX,[0x52762]`（fixup 指向 `data_fd2_animation_ani_decoder_dst_buf`）讀一次、`SUB ECX,ECX`、`MOVZX EDX,AX`、`SUB EAX,EAX`、`MOV EDI,EBX`。組語版六條逐條相同。C 版 `records_left = *(uint16 *)g_ani_cursor`（uint32）、游標加 2、`base = dst_buf` |
| 00036c67-00036c75 | src/anim/anidec.c:869-876（組語版）、846-856（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | `LODSW` 讀 16 位元位移、`ADD EDI,EAX`、`LODSB`／`MOV CL,AL` 長度、`SHR ECX,1`／`REP MOVSW`／`RCL ECX,1`／`REP MOVSB` 由前往後複製長度 / 2 個 word 加奇數的 1 byte；位移與長度不檢查。組語版逐條相同。C 版原本以 `memcpy`，來源與輸出區重疊時結果不同；修正後 `dst = base + *(uint16 *)g_ani_cursor`、`length = *g_ani_cursor++`、以 `uint16` 指標由前往後複製 `length >> 1` 次、`length & 1` 時再複製 1 byte |
| 00036c77-00036c7c | src/anim/anidec.c:877-879、886（組語版）、857-859（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | `MOV EDI,EBX`、`DEC EDX`／`JNZ 0x36C67` 32 位元計數在尾端判斷：筆數 0 時跑 2^32 次。`RET` 由編譯器在外層函式結尾補上；返回時 EAX、EBX、ECX、EDX、EDI 改變，區段 `modify [eax ebx ecx edx esi edi]`。C 版原本前測，修正後 `do { ... records_left--; } while (records_left != 0);`（uint32） |
