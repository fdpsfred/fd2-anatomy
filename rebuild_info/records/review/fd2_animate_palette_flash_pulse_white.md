# fd2_animate_palette_flash_pulse_white

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035e5a-00035e64 | src/anim/aniui.c:853-855 | 行為相同 | `PUSH 0x14`／`CALL 0x36CD7`（__CHK）是編譯器產生的堆疊探測序言，src/ 不寫；`PUSH EBX` 保存迴圈計數用的 callee-saved 暫存器。函式沒有參數（不讀入口 ESP 以上的位置），回傳 void，與 `void fd2_animate_palette_flash_pulse_white(void)` 一致 |
| 00035e65-00035e67 | src/anim/aniui.c:857 | 行為相同 | `XOR EBX,EBX` 是 `brightness = 0`，`JMP 0x35E84` 先跳到測試：for 迴圈的一般排列（本體沒有 `continue`），初值 0 小於 0x40，本體至少跑一次 |
| 00035e69-00035e76 | src/anim/aniui.c:858 | 行為相同 | 由右往左推入 EBX（亮度增量）、0xFF（`VGA_DAC_LAST_INDEX`）、0（起始索引）後 `CALL 0x11DF2`（fd2_set_vga_palette_range_with_add），`ADD ESP,0xC` 由呼叫者清除三個參數，cdecl 與 gfx.h 的原型 `(uint32, uint32, uint32)` 相符；`(uint32)brightness` 只是型別轉換，推入的仍是 EBX 的 32 位元值 |
| 00035e79-00035e80 | src/anim/aniui.c:859 | 行為相同 | `PUSH 8`／`CALL 0x375B2`（CRT delay）／`ADD ESP,4`：每一步等 8 毫秒 |
| 00035e83-00035e87 | src/anim/aniui.c:857 | 行為相同 | `INC EBX` 是 `brightness++`；`CMP EBX,0x40`／`JL` 是有號比較，與 `int brightness < VGA_DAC_LEVEL_COUNT`（0x40）相同：有號數與 enum 常數比大小時條件跳躍是有號的，不必轉型（src_conventions.md）。增量走 0～0x3F 共 64 次，最後一次每個分量都截到 0x3F |
| 00035e89-00035e93 | src/anim/aniui.c:861 | 行為相同 | `PUSH 0x190`／`CALL 0x375B2`／`ADD ESP,4`：全白停留 delay(400) |
| 00035e96-00035e9b | src/anim/aniui.c:862 | 行為相同 | `MOV EBX,0x3E` 是 `brightness = VGA_DAC_COMPONENT_MAX - 1`（0x3F - 1），`JMP 0x35EB8` 先跳到測試；0x3E 不小於 0，本體至少跑一次 |
| 00035e9d-00035eaa | src/anim/aniui.c:863 | 行為相同 | 同 0x35E69-0x35E76：推入 EBX、0xFF、0 後呼叫 fd2_set_vga_palette_range_with_add，`ADD ESP,0xC` |
| 00035ead-00035eb4 | src/anim/aniui.c:864 | 行為相同 | `PUSH 8`／`CALL 0x375B2`／`ADD ESP,4`：delay(8) |
| 00035eb7-00035eba | src/anim/aniui.c:862 | 行為相同 | `DEC EBX` 是 `brightness--`；`TEST EBX,EBX`／`JGE` 是有號的 `brightness >= 0`，增量走 0x3E～0 共 63 次。寫成 `>= 0` 才編成原版的 `TEST`／`JGE`；等價的 `-1 < brightness` 編成 `CMP EBX,-1`／`JG`（original_compiler.md「比較、遮罩、常數與迴圈」中 `x >= N` 與 `x > N-1` 的那一列） |
| 00035ebc-00035ebd | src/anim/aniui.c:866 | 行為相同 | `POP EBX`／`RET`：還原 EBX，不清除參數（沒有參數） |
