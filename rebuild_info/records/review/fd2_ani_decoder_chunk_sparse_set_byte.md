# fd2_ani_decoder_chunk_sparse_set_byte

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036c13-00036c20 | src/anim/anidec.c:720-724、732-737（組語版）、707-709（可攜 C 版） | 行為相同 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標。`LODSW` 讀 16 位元筆數、`MOV EBX,[0x52762]`（fixup 指向 `data_fd2_animation_ani_decoder_dst_buf`）讀一次、`MOVZX ECX,AX` 筆數零擴展到 32 位元、`SUB EAX,EAX`、`MOV EDI,EBX`。組語版五條逐條相同。C 版 `records_left = *(uint16 *)g_ani_cursor`（uint32）、游標加 2、`base = dst_buf` |
| 00036c22-00036c2b | src/anim/anidec.c:725-729（組語版）、710-716（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | `LODSW` 讀 16 位元位移（EAX 高位為 0）、`ADD EDI,EAX`、`MOVSB` 把串流的下一個 byte 複製到基底 + 位移、`MOV EDI,EBX`、`LOOP 0x36C22` 以 32 位元 ECX 在尾端判斷：筆數 0 時跑 2^32 次；位移不檢查是否超出 target_size。`RET` 由編譯器在外層函式結尾補上；返回時 EAX、EBX、ECX、EDI 改變。組語版五條逐條相同，區段 `modify [eax ebx ecx esi edi]`。C 版原本前測，修正後 `do { offset = *(uint16 *)g_ani_cursor; g_ani_cursor += 2; base[offset] = *g_ani_cursor++; records_left--; } while (records_left != 0);` |
