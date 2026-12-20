# BIOS tick 讀取

`fd2_read_bios_midnight_tick()`（`src/input/input.c`）讀出 BIOS 資料區 0x46C 計時器 tick 計數的低 16 位元（0x4DFC3 `MOV ESI,0x46c`、0x4DFC8 `LODSW`），以先清成 0 的 EAX（0x4DFC1）零延伸後回傳，ESI 保存還原（0x4DFC0、0x4DFCA）。輸入只有快照中 0x46C 的 tick，是遊戲執行中的真實值：CH01 顯示移動範圍的快照。

沒有參數與緩衝區，也不寫任何記憶體。一個案例連續呼叫 4 次，每次讀同一個 tick（模擬中沒有計時中斷）。回傳值比低 16 位元：原型的回傳型別是 `uint16`，兩個呼叫者也只用 AX（0x4DFD3 `SUB AX,[0x60000]`、0x4E028 `MOV [0x60000],AX`），組語版 EAX 的高半沒有人讀。ESI 的保存由 callee-saved 暫存器的比對涵蓋。

```funcio
snapshot range 1
returns fd2_read_bios_midnight_tick 16
case sequence
call fd2_read_bios_midnight_tick
call fd2_read_bios_midnight_tick
call fd2_read_bios_midnight_tick
call fd2_read_bios_midnight_tick
```
