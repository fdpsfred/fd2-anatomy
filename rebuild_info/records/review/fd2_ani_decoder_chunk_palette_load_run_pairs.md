# fd2_ani_decoder_chunk_palette_load_run_pairs

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036b51-00036b5f | src/anim/anidec.c:444-449、470-475（組語版）、425-426（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標。`LODSB` 讀色段數、`MOV EBX,[0x52766]`（fixup 指向 `data_fd2_animation_ani_decoder_palette_buf`）只在入口讀一次色盤基底、`SUB ECX,ECX`、`MOVZX EDX,AL` 色段數放進 32 位元 EDX、`SUB EAX,EAX`、`MOV EDI,EBX`。組語版六條逐條相同。C 版原本每段重讀全域，修正後 `runs_left = *g_ani_cursor++`（uint32）、`palette = palette_buf` 讀一次 |
| 00036b61-00036b6d | src/anim/anidec.c:450-455（組語版）、428（可攜 C 版） | 行為相同 | `LODSB` 讀起始色號、`SUB AH,AH`／`MOV CX,AX`／`SHL AX,1`／`ADD AX,CX` 得色號 × 3（16 位元，最大 765，EAX 高位為 0）、`ADD EDI,EAX`。組語版逐條相同。C 版 `dst = palette + *g_ani_cursor++ * sizeof(vga_dac_color)`；色號與色數都不檢查是否超出 256 色 |
| 00036b6f-00036b82 | src/anim/anidec.c:456-464（組語版）、429-437（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | `LODSB` 讀色數、`SUB AH,AH`／`MOV CX,AX`／`SHL AX,1`／`ADD CX,AX` 得 byte 數＝色數 × 3（16 位元，ECX 高位為 0）、`SHR ECX,1`／`REP MOVSW`／`RCL ECX,1`／`REP MOVSB` 由前往後複製 byte 數 / 2 個 word 加奇數的 1 byte。組語版逐條相同。C 版原本以 `memcpy`，來源與色盤區重疊時結果不同；修正後 `byte_count = (uint16)(... * sizeof(vga_dac_color))`、以 `uint16` 指標由前往後複製 `byte_count >> 1` 個 word、`byte_count & 1` 時再複製 1 byte，順序與寬度同原版 |
| 00036b84-00036b89 | src/anim/anidec.c:465-467、474（組語版）、438-440（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | `MOV EDI,EBX` 每段後重設到入口讀的基底、`DEC EDX`／`JNZ 0x36B61` 32 位元計數在尾端判斷：色段數 0 時跑 2^32 次。`RET` 由編譯器在外層函式結尾補上。返回時 EAX、EBX、ECX、EDX、EDI 改變。C 版原本以 `while (count != 0)` 前測，修正後 `do { ... runs_left--; } while (runs_left != 0);`（uint32），色段數 0 同樣跑 2^32 次 |
