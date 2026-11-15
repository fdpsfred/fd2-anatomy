# fd2_cast_spell_0e_variant_b

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，經 fd2_cast_spell_0d_variant_b 的共用尾段以不帶位元組數的 RET 返回）：施法者的角色索引，由共用尾段 0x21B0B 讀出轉給 fd2_execute_variant_b_heal_cast 的第 1 個參數。依據：00021bcb, 00021b0b, 00021b0f, 00021b17
- 第 2 個堆疊參數（入口 ESP +8）：目標數，轉給 fd2_execute_variant_b_heal_cast 的第 3 個參數。依據：00021bc5, 00021b0f
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色 runtime_char 索引 byte 陣列的位址，轉給 fd2_execute_variant_b_heal_cast 的第 4 個參數。依據：00021bc1, 00021b0f
- 沒有回傳值：JMP 進共用尾段後呼叫、清堆疊並返回，EAX 是 fd2_execute_variant_b_heal_cast 的殘值。依據：00021bcb, 00021b0f-00021b17

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，兩次 cdecl 呼叫後各以 `ADD ESP` 清除，最後推入三個值後 JMP 進 fd2_cast_spell_0d_variant_b 的相同呼叫段，是編譯器的尾段合併。依據：00021b99, 00021b9e, 00021bb2, 00021bbe, 00021bcb

## 時序敏感
- 否：本身沒有迴圈與硬體存取，依序呼叫音效、前置圓形動畫與治療施法函式，動畫節奏在 callee 內。依據：00021ba3-00021bcb

## 計算類函式
- 否：不做任何運算，只以固定的音效索引 0xB、圓半徑 2 與增量 4、法術編號 0xE 呼叫三個 callee。依據：00021ba5, 00021bb5, 00021bb7, 00021bc9

## 痕跡候選
- 無。依據：00021b99

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址複製到暫存器或傳給 callee；第 3 個參數的陣列由呼叫者提供。依據：00021ba3-00021bcb
