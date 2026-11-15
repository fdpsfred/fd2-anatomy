# fd2_cast_spell_15_dispatch

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者清除；經 JMP 進入 fd2_cast_spell_14_dispatch 的共用尾段後由其 RET 返回）：施法者的 `runtime_char` 索引，在共用尾段 0x22A9B 推入，成為 fd2_apply_status_effect_with_anim 的第 1 個參數。依據：00022bdc, 00022a9b, 00022a9f, 00022aa7
- 第 2 個堆疊參數（入口 ESP +8）：目標數，原樣轉傳給 fd2_apply_status_effect_with_anim 的第 3 個參數。依據：00022bd6, 00022a9f
- 第 3 個堆疊參數（入口 ESP +0xC）：目標的 `runtime_char` 索引 byte 陣列位址，原樣轉傳給 fd2_apply_status_effect_with_anim 的第 4 個參數。依據：00022bd2, 00022a9f
- 沒有回傳值的用途：共用尾段在 callee 返回後只做 ADD ESP,0x14 就 RET，沒有設定 EAX。依據：00022aa4, 00022aa7

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，推入三個值後 JMP 到 fd2_cast_spell_14_dispatch 的相同尾段，是編譯器合併相同尾段的結果。依據：00022bc6, 00022bcb, 00022bdc

## 時序敏感
- 否：本體是沒有迴圈的直線程式，只推入參數並跳到共用尾段呼叫狀態解除施法函式；動畫時序在 callee 中。依據：00022bd0-00022bdc

## 計算類函式
- 否：本體沒有任何運算，只轉交參數與常數；狀態解除在 callee 中。依據：00022bd0-00022bdc

## 痕跡候選
- 無。依據：00022bc6

## 只以位址傳出的堆疊實體
- 無：函式沒有配置框架，也沒有把堆疊位址複製到其他暫存器或傳給 callee；傳出的都是呼叫者傳入的參數值與常數。依據：00022bd0-00022bdc
