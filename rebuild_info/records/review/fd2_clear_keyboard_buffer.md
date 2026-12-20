# fd2_clear_keyboard_buffer

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e031-0004e032 | src/input/input.c:71-73, 76-80, 84-88 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測、沒有參數也沒有框架，ESI 以 PUSH／POP 保存還原，只改寫 AX。預設建置是 `#pragma aux fd2_clear_keyboard_buffer_body` 的內嵌組語，`#pragma off (check_stack)` 下的函式定義只呼叫這一段，區段 `modify [eax]`；input.h 的原型另以 `#pragma aux fd2_clear_keyboard_buffer modify [eax ebx ecx edx]` 宣告，與其他被 C 呼叫的手寫組語函式相同。這一段：0x4E031 `PUSH ESI`，0x4E032 以 `MOV ESI,0x41A` 載入 `BIOS_KBD_HEAD` 的位址當基底（組語字串只能寫字面值 `41ah`，C 版寫 `BIOS_KBD_HEAD`）。組語逐條比對與 fndiff 對原版 6 條指令全部相同 |
| 0004e037-0004e03a | src/input/input.c:74, 81-82 | 行為相同 | 0x4E037 以 16 位元 `MOV AX,[ESI]` 讀 `BIOS_KBD_HEAD`，0x4E03A 以 `MOV [ESI+2],AX` 寫進 0x41C 的 `BIOS_KBD_TAIL`；C 版 `BIOS_KBD_TAIL = BIOS_KBD_HEAD` 對兩個 `volatile uint16` 做同樣的 word 讀寫，先讀 head 再寫 tail，值原樣複製、沒有號性與範圍檢查 |
| 0004e03e-0004e03f | src/input/input.c:75, 83, 89-92 | 行為相同 | 0x4E03E `POP ESI` 還原 ESI，0x4E03F `RET` 由編譯器在函式定義結尾補上。沒有回傳值：EAX 的低 16 位元留下 head 的值、高 16 位元是進入時的值，沒有呼叫者使用；C 版只在這一點與原版不同 |
