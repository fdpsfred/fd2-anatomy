# fd2_render_hp_or_mp_bar_proportional

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00018795-0001879a | src/gfx/rndstat.c:511-514 | 行為相同 | `PUSH 0x14`／`CALL __CHK` 是編譯器的堆疊探測序言，src/ 沒有對應的敘述；函式是 cdecl，5 個 uint32 堆疊參數，沒有回傳值（gfx.h 原型為 `void`） |
| 0001879f-000187a4 | src/gfx/rndstat.c:517-518 | 行為相同 | 第 5 個參數 max 與 0 比較（`CMP [ESP+0x14],0x0`），相等時 `JZ 0x187D5` 直接到 RET，不畫任何東西；src/ 的 `max == 0` 時 return |
| 000187a6-000187ab | src/gfx/rndstat.c:519 | 行為相同 | 第 4 個參數 current 與 0 比較，相等時 `JZ 0x187BE` 到 filled_count 為 0 的分支 |
| 000187ad-000187bc | src/gfx/rndstat.c:521-523 | 行為相同 | `IMUL EDX,[ESP+0x10],0x65` 是有號 32 位元乘法，`MOV EAX,EDX`／`SAR EDX,0x1F`／`IDIV [ESP+0x14]` 是有號除法，`INC EAX` 加 1；src/ 以 `(int32)current * (int)(STAT_BAR_FULL_SEGMENTS - 1)`（0x66 − 1 = 0x65）除以 `(int32)max` 再加 1，號性與運算元大小相同，`JMP 0x187C0` 是 if/else 合流 |
| 000187be | src/gfx/rndstat.c:520 | 行為相同 | `XOR EAX,EAX` 得 filled_count 0，接著落到 0x187C0 的呼叫 |
| 000187c0-000187d2 | src/gfx/rndstat.c:524 | 行為相同 | 依序推入 sprite_base（入口 +0xC）、EAX 中的 filled_count、pitch（入口 +8）、dst_off（入口 +4），呼叫 fd2_render_horizontal_bar_segments（0x17D6F），呼叫後 `ADD ESP,0x10` 由呼叫者清除；參數順序與 src/ 的 `(dst_off, pitch, filled_count, sprite_base)` 一致 |
| 000187d5 | src/gfx/rndstat.c:525 | 行為相同 | `RET` 不帶位元組數，cdecl 返回 |
