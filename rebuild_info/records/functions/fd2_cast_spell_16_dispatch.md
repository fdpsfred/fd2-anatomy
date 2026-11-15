# fd2_cast_spell_16_dispatch

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者清除；結尾是不帶位元組數的 RET）：施法者的 `runtime_char` 索引，轉傳給 fd2_cast_status_inflict_spell_wrapper 的第 1 個參數。依據：00022bf7, 00022bfb, 00022c03
- 第 2 個堆疊參數（入口 ESP +8）：目標數，原樣轉傳給 fd2_cast_status_inflict_spell_wrapper 的第 3 個參數。依據：00022bf1, 00022bfb
- 第 3 個堆疊參數（入口 ESP +0xC）：目標的 `runtime_char` 索引 byte 陣列位址，原樣轉傳給 fd2_cast_status_inflict_spell_wrapper 的第 4 個參數。依據：00022bed, 00022bfb
- 沒有回傳值的用途：callee 返回後只做 ADD ESP,0x14 就 RET，本體沒有設定 EAX。依據：00022c00, 00022c03

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是一次 cdecl 呼叫與 `ADD ESP` 清除；0x22BF7 起的尾段被 fd2_cast_spell_1a_dispatch 與 fd2_cast_spell_1b_dispatch 跳入共用，是編譯器合併相同尾段的結果。依據：00022be1, 00022be6, 00022bf7, 00022c00, 00022cd5, 00022e57

## 時序敏感
- 否：本體是沒有迴圈的直線程式，只推入參數並呼叫狀態附加施法函式；動畫時序在 callee 中。依據：00022beb-00022c03

## 計算類函式
- 否：本體沒有任何運算，只轉交參數與常數；附加判斷在 callee 中。依據：00022beb-00022bfb

## 痕跡候選
- 無。依據：00022be1

## 只以位址傳出的堆疊實體
- 無：函式沒有配置框架，也沒有把堆疊位址複製到其他暫存器或傳給 callee；傳出的都是呼叫者傳入的參數值與常數。依據：00022beb-00022bf7
