# fd2_apply_palette_remap_run

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004db9c-0004dba0 | src/gfx/palette.c:322-325, 334-340, 355-358 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，預設建置是 `#pragma aux fd2_apply_palette_remap_run_body` 的內嵌組語，`#pragma off (check_stack)` 下的函式定義只呼叫這一段、不使用參數，所以編譯器沒有產生自己的框架，本體的 `PUSH EBP`／`MOV EBP,ESP` 之後 [EBP+8]、[EBP+0xC]、[EBP+0x10] 就是三個堆疊參數。區段 `modify [eax ecx edx]`，gfx.h 的原型另以 `#pragma aux fd2_apply_palette_remap_run modify [eax ebx ecx edx]` 宣告，與其他被 C 呼叫的手寫組語函式相同；呼叫者以 `ADD ESP,0xC` 清除參數（0x21A15）。組語逐條比對與 fndiff 對原版 17 條指令全部相同。這一段：0x4DB9C、0x4DB9D 建框架，0x4DB9F、0x4DBA0 保存 ESI、EDI；C 版的 EBP、ESI、EDI 由編譯器依呼叫慣例保存 |
| 0004dba1-0004dbac | src/gfx/palette.c:323-326, 341-345 | 行為相同 | 0x4DBA1 EDX＝換色表位址（C 版 `table`），0x4DBA4 ECX＝32 位元的計數（C 版 `uint32 byte_count`），0x4DBA7、0x4DBAA ESI 與 EDI 都＝緩衝區位址（C 版只用一個游標 `buf` 讀了再寫回同一個 byte），0x4DBAC 清 EAX 使之後的索引只有 AL，範圍 0..0xFF；C 版以 `uint8` 的 `*buf` 為索引，範圍相同。沒有對計數或位址的檢查，C 版也不補 |
| 0004dbae-0004dbb3 | src/gfx/palette.c:328-332, 346-349 | 行為相同 | `LODSB` 讀原色號、`MOV AL,[EAX+EDX]` 查表、`STOSB` 寫回同一位置、`LOOP` 以 32 位元 ECX 遞減後非 0 才回到迴圈頭：先做一次再判斷，計數 0 時跑 2^32 次；C 版 `do { *buf = table[*buf]; buf++; byte_count--; } while (byte_count != 0);` 同樣在尾端判斷、計數是 `uint32`，次數相同。`LODSB`／`STOSB` 在方向旗標清除時往前，C 版固定往前，標頭寫明兩者在進入時 DF 清除下相同。每個 byte 先讀後寫，讀的位置不會在寫之前被改 |
| 0004dbb5-0004dbb8 | src/gfx/palette.c:333, 350-353, 359-360 | 行為相同 | 還原 EDI、ESI、EBP，0x4DBB8 `RET` 由編譯器在函式定義結尾補上。沒有回傳值：原版結束時 EAX 是最後一個新色號，沒有呼叫者讀它，C 版 `void`。除了就地改寫緩衝區之外沒有寫全域、沒有 I/O |
