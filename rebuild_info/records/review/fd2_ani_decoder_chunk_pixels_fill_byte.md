# fd2_ani_decoder_chunk_pixels_fill_byte

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036b8a-00036bb1 | src/anim/anidec.c:506-519、521-526（組語版）、495-502（可攜 C 版） | 行為相同 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標。`LODSB` 讀填色 byte，`MOV AH,AL`／`MOV BX,AX`／`SHL EAX,0x10`／`MOV AX,BX` 複製到 EAX 的四個 byte；`MOVZX EBX,word ptr [0x52760]`（fixup 指向 `data_fd2_animation_ani_decoder_target_size`，無號 16 位元）、`MOV ECX,EBX`、`MOV EDI,[0x52762]`（`data_fd2_animation_ani_decoder_dst_buf`）、`SHR ECX,2`／`REP STOSD`、`AND BL,3`／`MOV CL,BL`／`REP STOSB` 共寫 target_size byte（整個像素輸出區，遊戲中是 0xFA00，不是一列；大小 0 時不寫）。返回時 EAX、EBX、ECX、EDI 改變、ESI 前進 1。組語版十三條逐條相同（`movzx ebx,word ptr ...` 寫出寬度），區段 `modify [eax ebx ecx esi edi]`。C 版 `fill = *g_ani_cursor++; memset(dst_buf, fill, target_size)`，寫入的 byte 相同、填色與方向無關 |
