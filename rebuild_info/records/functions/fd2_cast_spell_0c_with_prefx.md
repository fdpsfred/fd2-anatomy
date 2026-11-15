# fd2_cast_spell_0c_with_prefx

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，經 fd2_cast_spell_0a_basic 的共用尾段以不帶位元組數的 RET 返回）：施法者的角色索引，傳給 fd2_play_rising_pre_cast_effect 的第 1 個參數，並由共用尾段 0x2153B 讀出轉給 fd2_cast_earthquake_spell_with_screen_shake 的第 1 個參數。依據：00021abe, 00021ac2, 00021ad4, 0002153b, 0002153f, 00021547
- 第 2 個堆疊參數（入口 ESP +8）：目標數，轉給 fd2_cast_earthquake_spell_with_screen_shake 的第 3 個參數。依據：00021ace, 0002153f
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色 runtime_char 索引 byte 陣列的位址，轉給 fd2_cast_earthquake_spell_with_screen_shake 的第 4 個參數。依據：00021aca, 0002153f
- 沒有回傳值：JMP 進共用尾段後呼叫、清堆疊並返回，EAX 是 fd2_cast_earthquake_spell_with_screen_shake 的殘值。依據：00021ad4, 0002153f-00021547

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，兩次 cdecl 呼叫後各以 `ADD ESP,0xc` 清除，最後推入三個值後 JMP 進 fd2_cast_spell_0a_basic 的相同呼叫段，是編譯器的尾段合併。依據：00021a9e, 00021aa3, 00021ab7, 00021ac7, 00021ad4

## 時序敏感
- 否：本身沒有迴圈與硬體存取，依序呼叫音效、前置圓形動畫與地震施法函式，動畫節奏在 callee 內。依據：00021aa8-00021ad4

## 計算類函式
- 否：不做任何運算，只以固定的音效索引 2、圓半徑 0x1E 與增量 0x10、法術編號 0xC 呼叫三個 callee。依據：00021aaa, 00021aba, 00021abc, 00021ad2

## 痕跡候選
- 無。依據：00021a9e

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址複製到暫存器或傳給 callee；第 3 個參數的陣列由呼叫者提供。依據：00021abe-00021ad4
