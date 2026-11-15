# fd2_restore_screen_block_from_buffer

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者 ADD ESP,0xC 清除）：備份緩衝區的基底位址，依序讀 8 byte 檔頭（+0 寬度 uint16 寫入寬度全域 0x627B4、+2 高度 uint16 寫入高度全域 0x627B6、+4 位移 uint32 加到目的基底），之後的寬度×高度 byte 像素由 fd2_restore_block_loop 從 ESI=緩衝區 +8 起讀取。依據：0004e930, 0004e933, 0004e935, 0004e93b, 0004e93d, 0004e946, 0004e94c, 00015e8d
- 第 2 個堆疊參數（入口 ESP +8）：目的像素區的基底線性位址，加上檔頭 +4 的位移後作為 fd2_restore_block_loop 的 EDI。依據：0004e943, 0004e947, 0004e94c
- 第 3 個堆疊參數（入口 ESP +0xC）：目的每列的列距，載入 EBP 交給 fd2_restore_block_loop。依據：0004e949, 0004e94c

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測開頭，以 PUSH EBP、MOV EBP,ESP、PUSHAD 開始並以 POPAD、POP EBP、RET 結束，用 LODSW/LODSW/LODSD 字串指令讀檔頭，並把框架指標 EBP 覆蓋成列距、以 ESI/EDI/EBP 暫存器把參數交給 fd2_restore_block_loop，不是 Watcom 從 C 產生的寫法。依據：0004e92c, 0004e92d, 0004e92f, 0004e933, 0004e946, 0004e949, 0004e94c, 0004e951, 0004e953

## 時序敏感
- 否：本體是固定的十幾條設定指令後呼叫一次 fd2_restore_block_loop，沒有迴圈、沒有直接存取硬體；逐列複製的時間在 callee 內，callee 的時序屬於 callee。依據：0004e92c-0004e953, 0004e94c

## 計算類函式
- 否：只讀檔頭、設定兩個全域與暫存器後呼叫像素複製迴圈，唯一的運算是目的基底加位移，不計算遊戲數值。依據：0004e930-0004e94c

## 痕跡候選
- 無。依據：0004e92c

## 只以位址傳出的堆疊實體
- 無：MOV EBP,ESP 只用來以 [EBP+8]～[EBP+0x10] 讀取堆疊參數，沒有任何堆疊位址傳給 callee。依據：0004e92d, 0004e949
