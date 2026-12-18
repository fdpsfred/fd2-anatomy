# fd2_ani_decoder_chunk_palette_load_rle

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036b0f-00036b18 | src/anim/anidec.c:350-353、385-390（組語版）、331-332（可攜 C 版） | 行為相同 | 手寫組語、沒有 `__CHK` 與框架，只經分派表進入，ESI 是串流游標。`SUB BX,BX` 已寫入數 16 位元清 0、`SUB ECX,ECX` 清整個 ECX（之後只寫 CL，REP 次數的高位維持 0）、`MOV DX,0x300` 目標數、`MOV EDI,[0x52766]`（fixup 指向 `data_fd2_animation_ani_decoder_palette_buf`）。組語版四條逐條相同，0x300 是字面值。C 版 `written = 0`（uint16）、`dst = palette_buf`；目標數是 `VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)` |
| 00036b1e-00036b26 | src/anim/anidec.c:354-359（組語版）、333（可攜 C 版） | 原本不同、已由行為修正 commit「src/anim: ANI 區塊處理函式的迴圈照原版（行為修正）」修正 | `CMP BX,DX`／`JZ 0x36B50`：16 位元已寫入數「等於」0x300 才結束，run 使它越過 0x300 時繼續解碼到 16 位元繞回相等；之後四個 `NOP` 是原版的填充，組語版照寫（`jz P3` 短跳）。C 版原本是 int 的 `pos < 0x300`，修正後是 uint16 的 `while (written != VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color))`（前測，與原版迴圈頭的判斷相同） |
| 00036b27-00036b35 | src/anim/anidec.c:360-368（組語版）、334-335（可攜 C 版） | 行為相同 | `LODSB` 讀命令 byte、`MOV AH,AL`／`AND AH,0xC0`／`CMP AH,0xC0`／`JNZ 0x36B4B`：高 2 bit 都是 1 才是 run 標頭，其餘跳到字面 byte；`JNZ` 後四個 `NOP` 是原版填充。組語版逐條相同（0xC0 即 `ANI_RLE_RUN_TAG`）。C 版 `code = *g_ani_cursor++; if ((code & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG)` |
| 00036b36-00036b49 | src/anim/anidec.c:369-378（組語版）、336-340（可攜 C 版） | 行為相同 | `AND AL,0x3F`／`MOV CL,AL` 取 run 長度（0～63，ECX 高位為 0）、`ADD BX,CX` 16 位元加到已寫入數、`LODSB` 讀填色 byte（長度 0 也讀掉）、`MOV AH,AL`、`SHR ECX,1`／`REP STOSW`／`RCL ECX,1`／`REP STOSB` 寫長度 / 2 個 word 加奇數的 1 byte（REP 結束 ECX＝0，RCL 帶入 CF），之後 `JMP 0x36B1E`。組語版逐條相同（`jmp short P1` 是原版的短跳 EB）。C 版 `run_length = code & ANI_RLE_RUN_LENGTH_MASK; written += run_length; fill = *g_ani_cursor++; memset(dst, fill, run_length); dst += run_length;`：填色與方向無關，寫入的 byte 與 EDI 的終點相同 |
| 00036b4b-00036b4e | src/anim/anidec.c:379-381（組語版）、341-343（可攜 C 版） | 行為相同 | 字面 byte：`STOSB` 寫命令 byte 本身（AL）、`INC BX` 16 位元加 1、`JMP 0x36B1E`。組語版三條逐條相同。C 版 `*dst++ = code; written++;`（uint16） |
| 00036b50-00036b50 | src/anim/anidec.c:382（組語版）、346（可攜 C 版） | 行為相同 | 迴圈唯一的出口跳到本體自己的 `RET`。組語版以 `P3: ret` 結束本體，編譯器在外層函式結尾再補的 `RET`（+42）走不到，已記在 `tests/asm_align/flow_exceptions.tsv` 的 `unreached` 列。返回時 EAX、EBX、ECX、EDX、EDI 改變、ESI 已推進；區段 `modify [eax ebx ecx edx esi edi]` 與檔首宣告相同 |
