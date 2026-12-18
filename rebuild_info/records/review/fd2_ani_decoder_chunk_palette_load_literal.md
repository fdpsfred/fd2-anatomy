# fd2_ani_decoder_chunk_palette_load_literal

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036b01-00036b0e | src/anim/anidec.c:283-286、288-293（組語版）、266-279（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標。`MOV EDI,[0x52766]`（fixup 指向 `data_fd2_animation_ani_decoder_palette_buf`）、`MOV ECX,0xC0`、`REP MOVSD` 由前往後逐 dword 複製 0xC0 個 dword＝0x300 byte，ESI 前進 0x300；EAX 不變，返回時 ECX、EDI 改變。組語版三條逐條相同，區段 `modify [ecx esi edi]`。C 版原本以 `memcpy` 複製，來源與色盤區重疊時結果與逐 dword 由前往後不同；修正後以 `uint32` 指標 `do { *dst++ = *(uint32 *)g_ani_cursor; g_ani_cursor += sizeof(uint32); dwords_left--; } while (dwords_left != 0);` 複製 `VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) / sizeof(uint32)`（0xC0）次，順序與寬度同原版 |
