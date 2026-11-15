# fd2_spell_handler_id_8_via_targeted_blink

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，經 fd2_spell_handler_id_0_via_targeted_blink 的共用尾段以不帶位元組數的 RET 返回）：施法者的 runtime_char 索引，由共用尾段 0x2121A 讀出轉給 fd2_execute_offensive_targeted_spell 的第 1 個參數。依據：000214a8, 0002121a, 0002121e, 00021226
- 第 2 個堆疊參數（入口 ESP +8）：目標數，轉給 fd2_execute_offensive_targeted_spell 的第 3 個參數。依據：000214a2, 0002121e
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色 runtime_char 索引 byte 陣列的位址，轉給 fd2_execute_offensive_targeted_spell 的第 4 個參數。依據：0002149e, 0002121e
- 沒有回傳值：JMP 進共用尾段後呼叫、清堆疊並返回，EAX 是 fd2_execute_offensive_targeted_spell 的殘值。依據：000214a8, 0002121e-00021226

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，推入兩個參數與法術編號後 JMP 進 fd2_spell_handler_id_0_via_targeted_blink 的相同呼叫段，是編譯器的尾段合併。依據：00021494-00021499, 000214a6, 000214a8

## 時序敏感
- 否：只推入參數並經共用尾段呼叫一次 fd2_execute_offensive_targeted_spell，沒有迴圈與硬體存取，畫格節奏在 callee 內。依據：0002149e-000214a8, 0002121e

## 計算類函式
- 否：不做任何運算，只把參數連同固定的法術編號 8 轉給施法函式。依據：0002149e-000214a8

## 痕跡候選
- 無。依據：00021494

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址複製到暫存器或傳給 callee；第 3 個參數的陣列由呼叫者提供。依據：0002149e-000214a8
