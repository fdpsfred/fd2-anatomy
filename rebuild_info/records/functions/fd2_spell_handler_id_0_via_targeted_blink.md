# fd2_spell_handler_id_0_via_targeted_blink

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，以不帶位元組數的 RET 返回）：施法者的 runtime_char 索引，轉給 fd2_execute_offensive_targeted_spell 的第 1 個參數。依據：0002121a, 0002121e, 00021223, 00021226
- 第 2 個堆疊參數（入口 ESP +8）：目標數，轉給 fd2_execute_offensive_targeted_spell 的第 3 個參數。依據：00021214, 0002121e
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色 runtime_char 索引 byte 陣列的位址，轉給 fd2_execute_offensive_targeted_spell 的第 4 個參數。依據：00021210, 0002121e
- 沒有回傳值：呼叫後只清堆疊並返回，EAX 是 fd2_execute_offensive_targeted_spell 的殘值（依其紀錄沒有回傳值）。依據：0002121e-00021226

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是推入參數、cdecl 呼叫與 `ADD ESP,0x10` 清除；0x2121A 起的呼叫段同時被四個同族處理函式以 JMP 共用，是編譯器的尾段合併。依據：00021206-0002120b, 0002121a, 0002121e, 00021223, 0002135f

## 時序敏感
- 否：本體只推入參數並呼叫一次 fd2_execute_offensive_targeted_spell，沒有迴圈與硬體存取，畫格節奏在 callee 內。依據：00021210-00021226

## 計算類函式
- 否：不做任何運算，只把參數連同固定的法術編號 0 轉給施法函式。依據：00021210-0002121e

## 痕跡候選
- 無。依據：00021206

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址複製到暫存器或傳給 callee；第 3 個參數的陣列由呼叫者提供。依據：00021210-00021226
