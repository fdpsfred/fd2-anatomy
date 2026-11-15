# fd2_cast_spell_0a_basic

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，以不帶位元組數的 RET 返回）：施法者的角色索引，轉給 fd2_cast_earthquake_spell_with_screen_shake 的第 1 個參數。依據：0002153b, 0002153f, 00021547
- 第 2 個堆疊參數（入口 ESP +8）：目標數，轉給 fd2_cast_earthquake_spell_with_screen_shake 的第 3 個參數。依據：00021535, 0002153f
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色 runtime_char 索引 byte 陣列的位址，轉給 fd2_cast_earthquake_spell_with_screen_shake 的第 4 個參數。依據：00021531, 0002153f
- 沒有回傳值：呼叫後只 ADD ESP,0x10 與 RET，EAX 是 fd2_cast_earthquake_spell_with_screen_shake 的殘值。依據：00021544, 00021547

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是推入四個參數的 cdecl 呼叫與 `ADD ESP` 清除；0x2153B 起的呼叫段被兩個兄弟函式 JMP 共用，是編譯器的尾段合併。依據：00021527, 0002152c, 0002153b, 00021544

## 時序敏感
- 否：只推入參數並呼叫一次 fd2_cast_earthquake_spell_with_screen_shake，沒有迴圈與硬體存取，畫格節奏在 callee 內。依據：00021531-00021547

## 計算類函式
- 否：不做任何運算，只把參數連同固定的法術編號 0xA 轉給施法函式。依據：00021531-0002153f

## 痕跡候選
- 無。依據：00021527

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址複製到暫存器或傳給 callee；第 3 個參數的陣列由呼叫者提供。依據：00021531-0002153f
