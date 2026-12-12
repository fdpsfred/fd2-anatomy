# fd2_palette_overbright_settle_step_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00025052-00025062 | src/gfx/palette.c:418-421 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`。兩個推入後 ESP 是入口 −8：`MOV ESI,[ESP+0x10]` 讀入口 +8 的第 2 個參數 `step_delay_ms`，`MOV EBX,[ESP+0xC]` 讀入口 +4 的第 1 個參數 `start_intensity`，都是 32 位元、從堆疊讀（cdecl，`watcom_abi.md`），與 src/ 的兩個 `uint32` 參數一致；本體不讀 EAX、EDX、ECX |
| 00025066-00025066 | src/gfx/palette.c:423 | 行為相同 | `intensity = (int)start_intensity` 不改變位元，就是 EBX；`JMP 0x25082` 直接到迴圈條件，第一次進入不經過遞減 |
| 00025068-00025075 | src/gfx/palette.c:425-426 | 行為相同 | 由右到左推入 `intensity`（EBX，`(uint32)intensity` 不改變位元）、`0xFF`（`VGA_DAC_LAST_INDEX`）與 `0`，`CALL 0x11DF2` 呼叫 fd2_set_vga_palette_range_with_add，`ADD ESP,0xc` 由呼叫者清除 3 個參數；回傳值不使用 |
| 00025078-0002507e | src/gfx/palette.c:427 | 行為相同 | `PUSH ESI`、`CALL 0x375B2`（CRT `delay`，以毫秒計）等待 `step_delay_ms`，`ADD ESP,0x4` 由呼叫者清除；每一步都在寫色盤之後等待，包括最後一步（亮度量 0） |
| 00025081-00025084 | src/gfx/palette.c:423-424 | 行為相同 | `DEC EBX` 是 `intensity--`；`TEST EBX,EBX`、`JGE 0x25068` 是有號比較 `intensity >= 0`，src/ 的 `intensity` 是 int。從起始值遞減到 0（含），共 起始值 + 1 次；起始值以有號看是負值（0x80000000 以上）時 0 次，src/ 相同。唯一的呼叫者 fd2_chapter_27_end 的 6 個呼叫點都傳 0x50 |
| 00025086-00025088 | src/gfx/palette.c:428-429 | 行為相同 | `POP ESI`、`POP EBX` 恢復被呼叫者保存的暫存器，`RET` 不帶清除量（cdecl 由呼叫者清除）；函式是 `void`，不設定 EAX |
