# BIOS tick 讀取

`fd2_read_bios_midnight_tick()`（`src/input/input.c`）讀出 BIOS 資料區 0x46C 計時器 tick 計數的低 16 位元（0x4DFC3 `MOV ESI,0x46c`、0x4DFC8 `LODSW`），以先清成 0 的 EAX（0x4DFC1）零延伸後回傳，ESI 保存還原（0x4DFC0、0x4DFCA）。沒有參數與緩衝區，也不寫任何記憶體。

唯一的輸入是 0x46C 的 tick（雙字組，從午夜起算，到 0x1800B0 歸零），由案例以 `bda` 寫入整個雙字組：原版 CH01 顯示移動範圍的快照中的值 0x00000665；低 16 位元是 0xFFFF（最高位元為 1）的 0x000FFFFF；下一個 tick 進位到高 16 位元、低 16 位元為 0 的 0x00100000；歸零前最後一個值 0x001800AF（高 16 位元不為 0）。快照的值之後連呼兩次，確認讀取不改變狀態（模擬中沒有計時中斷）。回傳值比低 16 位元：原型的回傳型別是 `uint16`，唯一的呼叫者 `fd2_update_palette_cycle_anim` 只用 AX（0x4DFD3 `SUB AX,[0x60000]`、0x4E028 `MOV [0x60000],AX`），組語版 EAX 的高半沒有人讀。ESI 的保存由 callee-saved 暫存器的比對涵蓋。

```funcio
snapshot range 1
returns fd2_read_bios_midnight_tick 16
case sequence
bda 0x46C 0x65 0x06 0x00 0x00
call fd2_read_bios_midnight_tick
call fd2_read_bios_midnight_tick
bda 0x46C 0xFF 0xFF 0x0F 0x00
call fd2_read_bios_midnight_tick
bda 0x46C 0x00 0x00 0x10 0x00
call fd2_read_bios_midnight_tick
bda 0x46C 0xAF 0x00 0x18 0x00
call fd2_read_bios_midnight_tick
```
