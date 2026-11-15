# fd2_spell_handler_id_5_via_full_screen_flash

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，經 fd2_spell_handler_id_4_via_full_screen_flash 的共用尾段以不帶位元組數的 RET 返回）：施法者的 runtime_char 索引，由共用尾段 0x213AA 讀出轉給 fd2_execute_offensive_full_screen_flash_spell 的第 1 個參數。依據：0002145d, 000213aa, 000213ae, 000213b6
- 第 2 個堆疊參數（入口 ESP +8）：目標數，轉給 fd2_execute_offensive_full_screen_flash_spell 的第 3 個參數。依據：00021457, 000213ae
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色 runtime_char 索引 byte 陣列的位址，轉給 fd2_execute_offensive_full_screen_flash_spell 的第 4 個參數。依據：00021453, 000213ae
- 沒有回傳值：JMP 進共用尾段後呼叫、清堆疊並返回，EAX 是 fd2_execute_offensive_full_screen_flash_spell 的殘值。依據：0002145d, 000213ae-000213b6

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，推入兩個參數與法術編號後 JMP 進 fd2_spell_handler_id_4_via_full_screen_flash 的相同呼叫段，是編譯器的尾段合併。依據：00021449-0002144e, 0002145b, 0002145d

## 時序敏感
- 否：只推入參數並經共用尾段呼叫一次 fd2_execute_offensive_full_screen_flash_spell，沒有迴圈與硬體存取，畫格節奏在 callee 內。依據：00021453-0002145d, 000213ae

## 計算類函式
- 否：不做任何運算，只把參數連同固定的法術編號 5 轉給施法函式。依據：00021453-0002145d

## 痕跡候選
- 無。依據：00021449

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址複製到暫存器或傳給 callee；第 3 個參數的陣列由呼叫者提供。依據：00021453-0002145d
