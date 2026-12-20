# fd2_read_bios_midnight_tick

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004dfc0-0004dfc0 | src/input/input.c:80-88, 96-98 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測、沒有參數也沒有框架，返回時只改了 EAX（ESI 由本體自己 PUSH／POP）。預設建置是 `#pragma aux fd2_read_bios_midnight_tick_body` 的內嵌組語，`#pragma off (check_stack)` 下的函式定義只 `return` 這一段，區段 `value [ax]`、`modify [eax]`。原版唯一的呼叫者 `fd2_update_palette_cycle_anim` 是手寫組語（0x4DFCE、0x4E023 兩次呼叫），沒有 C 呼叫端可以佐證 EBX，返回時改變的 EAX 在預設可改寫集合內，所以 input.h 的原型不寫 `modify` 宣告（`rules.md`「手寫組語函式」）。目前 src/ 的呼叫者仍是 C 版的 `fd2_update_palette_cycle_anim`，依預設呼叫慣例只讀 AX，機器碼比對中它沒有改變。這一段：0x4DFC0 `PUSH ESI` 保存 ESI；組語逐條比對與 fndiff 對原版 6 條指令全部相同 |
| 0004dfc1-0004dfc8 | src/input/input.c:82-83, 89-91, 93 | 行為相同 | 0x4DFC1 `XOR EAX,EAX` 清 EAX，0x4DFC3 `MOV ESI,0x46c`（立即值，不是 fixup）、0x4DFC8 `LODSW` 從 BIOS 資料區 0x46C 讀 tick 計數的低 word 到 AX，EAX 高 16 位元為 0；ESI 隨方向旗標加減 2，但下一條就還原，所以方向旗標不影響結果。C 版 `return BIOS_TICK_WORD` 以 16 位元讀同一個絕對位址（`volatile uint16 *` 0x46C），回傳 `uint16`；呼叫者只用 AX（0x4DFD3 `SUB AX,[0x60000]`、0x4E028 `MOV [0x60000],AX`），C 版的 EAX 高半是可攜 C 不重現的暫存器殘值 |
| 0004dfca-0004dfcb | src/input/input.c:84, 92, 94, 99-102 | 行為相同 | 0x4DFCA `POP ESI` 還原 ESI，0x4DFCB `RET` 由編譯器在函式定義結尾補上。沒有任何寫入、I/O 或其他副作用，每次呼叫只讀一次 tick |
