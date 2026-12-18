# fd2_ani_decoder_chunk_pixels_copy_literal

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036bb2-00036bcd | src/anim/anidec.c:567-575、577-582（組語版）、547-563（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標。`MOVZX EBX,word ptr [0x52760]`（fixup 指向 `data_fd2_animation_ani_decoder_target_size`）、`MOV ECX,EBX`、`MOV EDI,[0x52762]`（`data_fd2_animation_ani_decoder_dst_buf`）、`SHR ECX,2`／`REP MOVSD` 由前往後複製 size / 4 個 dword、`AND BL,3`／`MOV CL,BL`／`REP MOVSB` 再複製剩下的 0～3 byte（整個像素輸出區，不是一列）。EAX 不變，返回時 EBX、ECX、EDI 改變。組語版八條逐條相同，區段 `modify [ebx ecx esi edi]`。C 版原本以 `memcpy`，來源與輸出區重疊時結果不同；修正後 `byte_count = target_size`（uint32）、以 `uint32` 指標由前往後複製 `byte_count >> 2` 次、再逐 byte 複製 `byte_count & 3` 次，順序與寬度同原版 |
