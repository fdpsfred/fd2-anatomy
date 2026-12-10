# fd2_play_palette_fade_to_black

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f882-0001f88f | src/gfx/palette.c:401-405 | 行為相同 | 入口 `PUSH 0x14`、`CALL __CHK` 是編譯器的堆疊探測；`PUSH EBX`、`XOR EBX,EBX`：亮度減量從 0 開始；`JMP 0x1F51E` 到迴圈的測試（`CMP EBX,0x40`、`JL 0x1F503`），迴圈本體與結尾在 0x1F503-0x1F524（Ghidra 算在 fd2_load_and_fade_in_cinematic_image 的本體，對照見那份紀錄）：每次以（0, 0xFF, EBX）呼叫 fd2_set_vga_palette_range、delay(2)，EBX 從 0 到 0x3F 共 0x40 次，`POP EBX`、`RET`。沒有參數，cdecl。src/ 的 `for (subtract = 0; subtract < (int)VGA_DAC_LEVEL_COUNT; subtract++)` 相同；重建版的序言、迴圈與結尾連在一起，執行的指令序列與原版逐條相同（序言 4 條、`JMP` 到測試、迴圈每次 11 條、結尾 2 條） |
