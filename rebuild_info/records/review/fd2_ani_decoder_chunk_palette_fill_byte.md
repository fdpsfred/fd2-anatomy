# fd2_ani_decoder_chunk_palette_fill_byte

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036ae7-00036b00 | src/anim/anidec.c:233-241、243-248（組語版）、221-229（可攜 C 版） | 行為相同 | 手寫組語、沒有 `__CHK` 與框架，只經分派表 0x5276A 進入（0x36CBC），ESI 是串流游標。`LODSB` 讀填色 byte（ESI 加 1）；`MOV AH,AL`／`MOV BX,AX`／`SHL EAX,0x10`／`MOV AX,BX` 把它複製到 EAX 的四個 byte；`MOV ECX,0xC0`、`MOV EDI,[0x52766]`（fixup 指向 `data_fd2_animation_ani_decoder_palette_buf`）、`REP STOSD` 由前往後寫 0xC0 個 dword＝0x300 byte，DF 由呼叫者維持 0。返回時 EAX、EBX、ECX、EDI 改變、ESI 前進 1。組語版九條逐條相同，0xC0 是字面值（組語字串只能寫字面值），區段 `modify [eax ebx ecx esi edi]` 在檔首 `#pragma aux` 宣告的集合內，外層不補保存指令。C 版 `fill = *g_ani_cursor++; memset(palette_buf, fill, VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color))`，寫入的 0x300 byte 與值相同；填色與方向無關 |
