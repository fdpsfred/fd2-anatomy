# fd2_render_number_white_when_full

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001875d-00018762 | src/gfx/rndstat.c:475-478 | 行為相同 | `PUSH 0x18`／`CALL __CHK` 是編譯器的堆疊探測序言，src/ 沒有對應的敘述；函式是 cdecl，5 個 uint32 堆疊參數，沒有回傳值（gfx.h 原型為 `void`） |
| 00018767-00018776 | src/gfx/rndstat.c:480-483 | 行為相同 | `MOV EAX,0x2a` 預設綠色數字組，取第 3 個參數 current（入口 +0xC）以 `CMP`／`JNZ` 與第 4 個參數 max（入口 +0x10）做相等比較，相等時 `MOV EAX,0x1f` 改成白色數字組；src/ 同樣先指定 `UI_SPRITE_DIGITS_GREEN`（0x2A）、`current == max` 時改成 `UI_SPRITE_DIGITS_WHITE`（0x1F），指令逐條相同；只有相等比較，沒有號性問題 |
| 0001877b-00018791 | src/gfx/rndstat.c:484 | 行為相同 | 依序推入 digits（入口 +0x14）、EAX 中的 digit_set、current（入口 +0xC）、pitch（入口 +8）、dst_off（入口 +4），呼叫 fd2_render_decimal_number_to_buffer（0x187D6），呼叫後 `ADD ESP,0x14` 由呼叫者清除；參數順序與 src/ 的 `(dst_off, pitch, current, digit_set, digits)` 一致，max 不傳給 callee |
| 00018794 | src/gfx/rndstat.c:485 | 行為相同 | `RET` 不帶位元組數，cdecl 返回 |
