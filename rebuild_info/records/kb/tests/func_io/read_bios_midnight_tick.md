# tests/func_io/read_bios_midnight_tick.md

判斷者：agent
commit：7220d33ce

## L3-3 1:396de15cb9e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀 0x46C 的低 16 位元，以先清成 0 的 EAX 零延伸後回傳，ESI 保存還原；各指令的位址 | ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；src src/input/input.c:125-146 fd2_read_bios_midnight_tick | 保留 | |
| 沒有參數與緩衝區，除了堆疊以外不寫記憶體 | ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；src src/include/input.h:80 | 修改 | 原寫「不寫任何記憶體」；0x4DFC0 的 PUSH ESI 會寫堆疊 |

## L5-5 1:d157dad45589

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的輸入是 0x46C，由案例以 `bda` 寫入整個雙字組 | ghidra 0x4DFC3-0x4DFC8 fd2_read_bios_midnight_tick；repo tools/func_io/func_io.py:362-366；run 以 `func_io.py` 的 `parse_spec` 解析規格：一個案例，4 次 bda 各寫 4 byte，共 5 次呼叫 | 保留 | |
| tick 從午夜起算，數到 0x1800B0 時歸零，最大是 0x1800AF | ext IBM PC BIOS 的計時器中斷：0x46C 的雙字組計數到 0x1800B0 時歸零 | 修改 | 原寫「到 0x1800B0 歸零」，補上這個值本身不會留在計數器裡 |
| 0x00000665 取自一份原版 CH01 顯示移動範圍的快照 | run 自寫腳本讀原版 CH01 顯示移動範圍快照的 0x46C：0x00000665，C 版與正式建置的快照是別的值 | 修改 | 原寫「原版快照中的值」，像是固定的值；它隨拍攝時刻而定，註明重拍後可能不同 |
| 其餘三個值：0x000FFFFF 的低 16 位元是 0xFFFF；0x00100000 是它的下一個 tick，低 16 位元為 0；0x001800AF 是歸零前最後一個值 | run 以 `func_io.py` 的 `parse_spec` 解析規格，4 個值依序是 0x00000665、0x000FFFFF、0x00100000、0x001800AF；ext IBM PC BIOS 的計時器中斷：0x46C 的雙字組計數到 0x1800B0 時歸零 | 保留 | |
| 第一個值之後連續呼叫兩次，確認讀取不改變狀態；模擬中沒有計時器中斷 | repo tools/func_io/FuncIo.java:295-325；run 以 `func_io.py` 的 `parse_spec` 解析規格：第一個 bda 之後有 2 次呼叫，其餘各 1 次 | 修改 | 原寫「快照的值之後連呼兩次」，看不出是案例寫入的第一個值；並說明沒有中斷時 tick 不會自己前進 |
| 回傳值比低 16 位元：原型是 `uint16` | src src/include/input.h:80；repo tools/func_io/func_io.py:624-640 | 保留 | |
| 唯一的呼叫者只用 AX，EAX 的高 16 位元沒有人讀 | ghidra 0x4DFCE-0x4DFDE, 0x4DFF6, 0x4E023-0x4E02E fd2_update_palette_cycle_anim；run 以 Ghidra 列出 0x4DFC0 的引用：只有 0x4DFCE 與 0x4E023 兩個呼叫點，都在這個函式內 | 修改 | 原寫「組語版 EAX 的高半沒有人讀」；呼叫者不讀高半與版本無關，刪掉「組語版」 |
| ESI 的保存由 callee-saved 暫存器的比對涵蓋 | repo tools/func_io/func_io.py:638-639,680-692；src src/include/input.h:80 | 保留 | |

## L7-20 14:1d8293dfac4c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 顯示移動範圍快照、回傳值比 16 位元、4 個 tick 與 5 次呼叫 | run 以 `func_io.py` 的 `parse_spec` 解析規格，與正文相同；repo tools/func_io/func_io.py:121-255；repo tools/timing/timing.py:272-289 | 保留 | |
