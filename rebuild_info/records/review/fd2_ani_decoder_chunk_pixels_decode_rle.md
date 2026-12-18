# fd2_ani_decoder_chunk_pixels_decode_rle

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036bce-00036bd9 | src/anim/anidec.c:640-643、675-680（組語版）、620-622（可攜 C 版） | 行為相同 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標；格式同 `fd2_ani_decoder_chunk_palette_load_rle`，輸出是整個像素輸出區（不是一列）。`MOV EDI,[0x52762]`（fixup 指向 `data_fd2_animation_ani_decoder_dst_buf`）、`SUB BX,BX`、`SUB ECX,ECX`、`MOV DX,word ptr [0x52760]`（`data_fd2_animation_ani_decoder_target_size`）。組語版四條逐條相同。C 版 `dst = dst_buf; written = 0; total = target_size;`（兩者 uint16） |
| 00036be0-00036be8 | src/anim/anidec.c:644-649（組語版）、623（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | `CMP BX,DX`／`JZ 0x36C12`：16 位元已寫入數等於目標數才結束（目標數 0 時不解碼；run 越過目標數時繼續到 16 位元繞回相等），之後四個 `NOP` 是原版填充。從這裡到 0x36C12 與 palette_load_rle 的 0x36B1E-0x36B50 逐 byte 相同：建置把組語版這一段（含補上的 RET）換成一條跳到 `fd2_ani_decoder_chunk_palette_load_rle+f`（`P1: cmp bx,dx`）的 `JMP`，跳過去執行的指令與原版逐條相同，記在 `tests/asm_align/flow_exceptions.tsv` 的 `tailmerge` 列，計數規格以 `tailmerge` 排除這一條。C 版原本是 int 的 `pos < (int)width`，修正後 `while (written != total)` |
| 00036be9-00036bf7 | src/anim/anidec.c:650-658（組語版）、624-625（可攜 C 版） | 行為相同 | `LODSB`、`MOV AH,AL`／`AND AH,0xC0`／`CMP AH,0xC0`／`JNZ 0x36C0D`，四個 `NOP` 填充；同 palette_load_rle 的 0x36B27-0x36B35（0xC0 即 `ANI_RLE_RUN_TAG`）。C 版 `code = *g_ani_cursor++; if ((code & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG)` |
| 00036bf8-00036c0b | src/anim/anidec.c:659-668（組語版）、626-630（可攜 C 版） | 行為相同 | `AND AL,0x3F`／`MOV CL,AL`／`ADD BX,CX`、`LODSB` 讀填色 byte、`MOV AH,AL`、`SHR ECX,1`／`REP STOSW`／`RCL ECX,1`／`REP STOSB`、`JMP 0x36BE0`；同 palette_load_rle 的 0x36B36-0x36B49。C 版 `run_length = code & ANI_RLE_RUN_LENGTH_MASK; written += run_length; fill = *g_ani_cursor++; memset(dst, fill, run_length); dst += run_length;` |
| 00036c0d-00036c10 | src/anim/anidec.c:669-671（組語版）、631-633（可攜 C 版） | 行為相同 | `STOSB` 寫命令 byte、`INC BX`、`JMP 0x36BE0`。C 版 `*dst++ = code; written++;` |
| 00036c12-00036c12 | src/anim/anidec.c:672（組語版）、636（可攜 C 版） | 行為相同 | 迴圈唯一的出口跳到這個 `RET`（建置中是 palette_load_rle 本體的 `P3: ret`）。返回時 EAX、EBX、ECX、EDX、EDI 改變、ESI 已推進；區段 `modify [eax ebx ecx edx esi edi]` 與檔首宣告相同 |
