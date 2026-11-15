# fd2_cast_status_inflict_spell_wrapper

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，以不帶位元組數的 RET 返回）：施法者的 `runtime_char` 索引，轉傳給 fd2_deduct_caster_mp 與 fd2_cast_status_inflict_spell 的第 1 個參數。依據：00022cf2, 00022cf6, 00022d0e, 00022d12, 00022d1a
- 第 2 個堆疊參數（入口 ESP +8）：法術編號（唯一呼叫者 fd2_cast_spell_16_dispatch 的共用尾段傳 0x16、0x1A、0x1B），轉傳給 fd2_deduct_caster_mp 與 fd2_cast_status_inflict_spell 的第 2 個參數。依據：00022cee, 00022cf6, 00022d0a, 00022d12
- 第 3 個堆疊參數（入口 ESP +0xC）：目標數，只轉傳給 fd2_cast_status_inflict_spell 的第 3 個參數。依據：00022d06, 00022d12
- 第 4 個堆疊參數（入口 ESP +0x10）：目標的 `runtime_char` 索引 byte 陣列位址，只轉傳給 fd2_cast_status_inflict_spell 的第 4 個參數。依據：00022d02, 00022d12
- 第 5 個堆疊參數（入口 ESP +0x14）：要附加的狀態在 `runtime_char` 內的 byte 位移，只轉傳給 fd2_cast_status_inflict_spell 的第 5 個參數。依據：00022cfe, 00022d12
- 沒有回傳值的用途：最後一個呼叫之後只有 ADD ESP,0x14 與 RET，不設定 EAX。依據：00022d17, 00022d1a

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是一次全域歸 0 與兩個 cdecl 呼叫加 `ADD ESP` 清除。依據：00022cda, 00022cdf, 00022cfb, 00022d17

## 時序敏感
- 否：本體沒有迴圈、等待或硬體存取，只清全域並依序呼叫兩個 callee；畫格節奏由 fd2_cast_status_inflict_spell 呼叫的動畫函式決定。依據：00022ce4-00022d1a

## 計算類函式
- 否：自己不做任何運算，只把參數原樣轉傳；計算在 fd2_deduct_caster_mp 與 fd2_cast_status_inflict_spell 內。依據：00022cee-00022d12

## 痕跡候選
- 無。依據：00022cda

## 只以位址傳出的堆疊實體
- 無：函式沒有配置框架，也沒有把堆疊位址複製到其他暫存器；傳給 callee 的都是自己參數槽的值。依據：00022cee, 00022cfe
