# fd2_fill_palette_blink_pattern_6byte

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033fc1-00033fd3 | src/gfx/palette.c:491-497 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器，`SUB ESP,4` 配置一格編譯器暫存（之後放除數 8，src/ 沒有對應變數）。此時 ESP 是入口 −8：`[ESP+0xC]` 是第 1 個堆疊參數 `input_index`（int，載入 EDX），`[ESP+0x10]` 是第 2 個堆疊參數 `output_buffer_addr`（載入 EBX）。兩個參數都經堆疊傳入、`RET` 不帶數字由呼叫者清除，與 src/ 的原型相同；回傳 void，EAX 的值沒有意義 |
| 00033fd7-00033fd7 | src/gfx/palette.c:498 | 行為相同 | `XOR CL,CL` 是 `bump = 0`；bump 是 uint8，放在 CL |
| 00033fd9-00033fdb | src/gfx/palette.c:499 | 行為相同 | `MOV CH,DL`、`AND CH,0xF8` 是 `base = (uint8)input_index & 0xF8`：只取 input_index 的低 8 bit，清掉低 3 bit，得到 8 個一組的組起點（0～0xF8），放在 CH |
| 00033fde-00033ff2 | src/gfx/palette.c:500-502 | 行為相同 | `MOV [ESP],8` 把除數放進暫存格；`MOV EAX,EDX`、`SAR EDX,0x1F`、`IDIV dword ptr [ESP]` 是 32 位元有號的 `input_index % 8`，餘數在 EDX（與 src/ 的 int `%` 相同，負數的餘數在 −7～0）；`CMP EDX,3`、`JLE 0x33FF4` 是有號比較，餘數大於 3（4～7）才執行 `MOV CL,2`，即 `bump = 2`。input_index 為負時餘數不大於 0，不加 2，src/ 相同 |
| 00033ff4-00033ff6 | src/gfx/palette.c:503 | 行為相同 | `XOR DL,DL` 是 `i = 0`（uint8，放在 DL，覆寫已用完的餘數）；`JMP 0x34003` 先檢查條件 |
| 00033ff8-00033ffe | src/gfx/palette.c:504 | 行為相同 | `MOV DH,CH`、`ADD DH,CL`、`ADD DH,DL` 是 8 位元的 `base + bump + i`（最大 0xF8 + 2 + 5 = 0xFF，不會進位），`(uint8)` 截斷與 8 位元相加相同；`MOV byte ptr [EBX+EAX],DH` 寫到 `((uint8 *)output_buffer_addr)[i]`，EAX 是上一次條件檢查以 `MOVZX` 擴展的 i。只寫第 2 個參數指向的緩衝區，沒有全域寫入 |
| 00034001-00034009 | src/gfx/palette.c:503 | 行為相同 | `INC DL` 是 `i++`；`MOVZX EAX,DL`、`CMP EAX,6`、`JL 0x33FF8` 是 `i < 6`：uint8 擴展成 int 後有號比較，i 從 0 起，迴圈 6 次，寫入第 0～5 byte |
| 0003400b-0003400f | src/gfx/palette.c:506 | 行為相同 | `ADD ESP,4` 釋放暫存格，`POP EBX` 還原，`RET` 返回 |
