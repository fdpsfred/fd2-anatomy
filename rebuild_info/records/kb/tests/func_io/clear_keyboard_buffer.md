# tests/func_io/clear_keyboard_buffer.md

判斷者：agent
commit：f5f5542b4

## L3-3 1:dc844f5e62f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址與所在檔案 | ghidra 0x4E031 fd2_clear_keyboard_buffer；src src/input/input.c:72-90 fd2_clear_keyboard_buffer | 修改 | 補上位址 |
| 把 0x41A 的 head word 複製到 0x41C 的 tail word（0x4E037 讀、0x4E03A 寫），丟掉還沒讀走的按鍵 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；src src/input/input.c:72-90 fd2_clear_keyboard_buffer | 保留 |  |
| 函式只讀 head、只寫 tail | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer | 修改 | 原寫「輸入只有這兩個指標」；asm 沒有讀 tail，tail 只是被覆寫 |
| 以 `bda` 寫入的理由：沒有寫就讀到會失敗；快照的值取決於之前按過幾次鍵；兩種快照的 head 都等於 tail | repo tools/func_io/func_io.py:443-457；repo tools/func_io/spec.md；run 自寫腳本讀 func_io、timing 的原版待命與顯示移動範圍快照：0x480、0x482 都是 0x1E、0x3E，待命的 head 與 tail 都是 0x2E，顯示移動範圍的都是 0x32 | 修改 | 原寫「快照中的值隨拍攝時刻而定」；實際上各章同一狀態的值都相同，差別在按過的鍵數。並補上快照沒有還有按鍵的情形 |
| 緩衝區頭尾 0x1E、0x3E，head、tail 是 0x1E～0x3C 的偶數 | run 自寫腳本讀 func_io、timing 的原版待命與顯示移動範圍快照：0x480、0x482 都是 0x1E、0x3E，待命的 head 與 tail 都是 0x2E，顯示移動範圍的都是 0x32；ext IBM PC BIOS 資料區：0x41E 起 16 格、每格 2 byte 的鍵盤緩衝區，0x480、0x482 是它的起點與終點，指標到終點就繞回起點 | 修改 | 原寫範圍是 0x1E～0x3E 而且 head、tail 是其中的偶數，會誤讀成 0x3E 也是可能的值；0x3E 是終點，不屬於緩衝區 |
| CH01 待命是 0x2E，顯示移動範圍是 0x32 | run 自寫腳本讀 func_io、timing 的原版待命與顯示移動範圍快照：0x480、0x482 都是 0x1E、0x3E，待命的 head 與 tail 都是 0x2E，顯示移動範圍的都是 0x32 | 修改 | 原寫「射程顯示快照」，改用同資料夾的名稱「顯示移動範圍」 |

## L5-9 4:d571f0e7c49c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有參數、緩衝區與分支 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；src src/include/input.h:75 fd2_clear_keyboard_buffer | 保留 |  |
| 各連續呼叫 2 次，第二次時 tail 已等於 head | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；run 以 `func_io.py` 的 `parse_spec` 解析規格：3 個案例，各一次 bda 寫 4 byte、呼叫 2 次，按鍵數（扣掉繞回）依序是 2、3、0 | 保留 |  |
| `pending` 有兩個按鍵 | run 以 `func_io.py` 的 `parse_spec` 解析規格：3 個案例，各一次 bda 寫 4 byte、呼叫 2 次，按鍵數（扣掉繞回）依序是 2、3、0 | 保留 |  |
| `wrapped` 的 head 是最後一格，tail 已繞回，有三個按鍵 | run 以 `func_io.py` 的 `parse_spec` 解析規格：3 個案例，各一次 bda 寫 4 byte、呼叫 2 次，按鍵數（扣掉繞回）依序是 2、3、0 | 修改 | 補上按鍵數；原來的括號看起來像 tail 0x22 就是緩衝區開頭，開頭是 0x1E |
| `empty` 兩者都在開頭 0x1E | run 以 `func_io.py` 的 `parse_spec` 解析規格：3 個案例，各一次 bda 寫 4 byte、呼叫 2 次，按鍵數（扣掉繞回）依序是 2、3、0 | 保留 |  |

## L11-11 1:1d75cdf59025

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版只改 EAX 的低 16 位元，C 版把高 16 位元清成 0 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；src src/input/input.c:72-90 fd2_clear_keyboard_buffer；run 反組譯 C 版快照中的本體：`MOV EAX,0x41A`、`MOV EDX,0x41C`、`MOV AX,[EAX]`、`MOV [EDX],AX` | 修改 | 原寫「留在 EAX 的值與原版不同」；低 16 位元相同，都是 head，只有高 16 位元可能不同 |
| 原版的呼叫者都不使用它留下的 EAX | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；run 自寫腳本從原版 62 個呼叫點的返回位址沿所有分支追蹤到 EAX 被改寫為止，包括進入被呼叫的函式、返回上層與經事件表呼叫的處：沒有一處使用它的值 | 保留 |  |
| 寫入的 tail word 以位址與值比對 | repo tools/func_io/func_io.py:443-479,706-727；repo tools/func_io/FuncIo.java:107 | 保留 |  |

## L13-28 16:a27df6c276cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、回傳值不比、三個案例的 head 與 tail | run 以 `func_io.py` 的 `parse_spec` 解析規格：3 個案例，各一次 bda 寫 4 byte、呼叫 2 次，按鍵數（扣掉繞回）依序是 2、3、0；repo tools/func_io/func_io.py:121-255；repo tools/timing/timing.py:272-289 | 保留 |  |
