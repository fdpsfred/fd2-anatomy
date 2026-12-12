# fd2_play_palette_fade_in

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f525-0001f52f | src/gfx/palette.c:434-436 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 唯一的區域變數 `subtract` 在 EBX。沒有參數，本體不讀 EAX、EDX、ECX，也不讀入口 ESP 以上的堆疊槽，與 src/ 的 `(void)` 原型一致 |
| 0001f530-0001f535 | src/gfx/palette.c:438 | 行為相同 | `MOV EBX,0x40` 是 `subtract = VGA_DAC_LEVEL_COUNT`（0x40）；`JMP 0x1F552` 直接到迴圈條件，第一次進入不經過遞減 |
| 0001f537-0001f544 | src/gfx/palette.c:439 | 行為相同 | 由右到左推入 `subtract`（EBX，32 位元，`(uint32)subtract` 不改變位元）、`0xFF`（`VGA_DAC_LAST_INDEX`）與 `0`，`CALL 0x11D40` 呼叫 fd2_set_vga_palette_range，`ADD ESP,0xc` 由呼叫者清除 3 個參數（cdecl，`watcom_abi.md`）；回傳值不使用 |
| 0001f547-0001f54e | src/gfx/palette.c:440 | 行為相同 | `PUSH 0x2`、`CALL 0x375B2`（CRT `delay`，以毫秒計，轉交 `__delay`）等待 2 毫秒，`ADD ESP,0x4` 由呼叫者清除；src/ 的 `delay(2)` 相同。每一步都在寫色盤之後等待，包括最後一步（亮度減量 0） |
| 0001f551-0001f554 | src/gfx/palette.c:438 | 行為相同 | `DEC EBX` 是 `subtract--`；`TEST EBX,EBX`、`JGE 0x1F537` 是有號比較 `subtract >= 0`，src/ 的 `subtract` 是 int。EBX 從 0x40 遞減到 0（含），本體固定執行 65 次（`VGA_DAC_LEVEL_COUNT + 1`），不會是 0 次；亮度減量依序是 0x40 到 0，由全黑到基底色盤 |
| 0001f556-0001f557 | src/gfx/palette.c:442 | 行為相同 | `POP EBX` 恢復被呼叫者保存的暫存器，`RET` 不帶清除量（沒有參數）；函式是 `void`，不設定 EAX 作為回傳值 |
