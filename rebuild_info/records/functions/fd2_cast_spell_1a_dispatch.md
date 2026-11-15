# fd2_cast_spell_1a_dispatch

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者清除）：施法者的 `runtime_char` 索引；本體不讀它，JMP 進 fd2_cast_spell_16_dispatch 的 0x22BF7 尾段後在 ESP 為入口 −0x10 時以 [ESP+0x14] 推入，成為 fd2_cast_status_inflict_spell_wrapper 的第 1 個參數。依據：00022cd5, 00022bf7, 00022bfb
- 第 2 個堆疊參數（入口 ESP +8）：目標數，原樣轉傳給 fd2_cast_status_inflict_spell_wrapper 的第 3 個參數。依據：00022ccf, 00022bfb
- 第 3 個堆疊參數（入口 ESP +0xC）：目標的 `runtime_char` 索引 byte 陣列位址，原樣轉傳給 fd2_cast_status_inflict_spell_wrapper 的第 4 個參數。依據：00022ccb, 00022bfb
- 沒有回傳值的用途：共用尾段在 callee 返回後只做 ADD ESP,0x14 就以不帶位元組數的 RET 返回，沒有設定 EAX。依據：00022c00, 00022c03

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，推入三個值後 JMP 進 fd2_cast_spell_16_dispatch 的相同尾段，是編譯器合併尾段的結果。依據：00022cbf, 00022cc4, 00022cd5

## 時序敏感
- 否：本體與共用尾段都是沒有迴圈的直線程式，只推入參數並呼叫狀態附加施法函式；動畫時序在 callee 中。依據：00022cc9-00022cd5, 00022bf7-00022c03

## 計算類函式
- 否：本體沒有任何運算，只轉交參數與常數；附加判斷在 callee 中。依據：00022cc9-00022cd3

## 痕跡候選
- 無。依據：00022cbf

## 只以位址傳出的堆疊實體
- 無：函式沒有配置框架，也沒有把堆疊位址複製到其他暫存器或傳給 callee；傳出的都是呼叫者傳入的參數值與常數。依據：00022cc9-00022cd3
