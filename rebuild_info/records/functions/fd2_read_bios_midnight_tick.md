# fd2_read_bios_midnight_tick

判斷者：agent

## 參數
- 沒有傳入參數，不讀任何呼叫者設定的暫存器或堆疊槽；回傳值在 EAX：BIOS 資料區 0x46C 計時器 tick 計數的低 16 bit，高 16 bit 為 0；ESI 以 PUSH／POP 保存還原。依據：0004dfc0, 0004dfc1, 0004dfc3, 0004dfc8, 0004dfca

## 手寫組語函式
- 是：沒有 `PUSH n`／`CALL __CHK` 的堆疊探測開頭，以 XOR EAX,EAX 加 MOV ESI 與字串指令 LODSW 讀取固定位址的 word，編譯器從 C 不會產生這種寫法（會直接以 MOVZX 或 MOV AX 讀記憶體）；兩個呼叫者都在手寫組語的 fd2_update_palette_cycle_anim 內。依據：0004dfc0, 0004dfc1, 0004dfc3, 0004dfc8, 0004dfce, 0004e023

## 時序敏感
- 否：只有六條指令、沒有迴圈，執行指令數固定；呼叫者以它讀到的 tick 值節流色盤循環，可觀察時序取決於 BIOS 計時器的值而不是本函式的指令數。依據：0004dfc0-0004dfcb, 0004dfd3, 0004dfda

## 計算類函式
- 否：只讀出硬體計時器的值，沒有計算遊戲數值。依據：0004dfc8

## 痕跡候選
- 以 XOR EAX,EAX 清掉的 EAX 高 16 bit 沒有人讀：兩個呼叫者都只使用 AX（0x4DFD3 `SUB AX,[0x60000]`、0x4E028 `MOV [0x60000],AX`），之後 EAX 由 0x4DFF6 的 XOR EAX,EAX 重設或由 0x4E02E 的 POPAD 還原。依據：0004dfc1, 0004dfd3, 0004dff6, 0004e028, 0004e02e

## 只以位址傳出的堆疊實體
- 無。依據：0004dfc0
