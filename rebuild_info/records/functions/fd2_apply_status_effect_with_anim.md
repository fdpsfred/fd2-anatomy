# fd2_apply_status_effect_with_anim

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除）：施法者的 `runtime_char` 索引，轉傳給 fd2_deduct_caster_mp 與 fd2_cast_status_cure_spell 的第 1 個參數。依據：00022ac0, 00022ac4, 00022adc, 00022ae0
- 第 2 個堆疊參數（入口 ESP +8）：法術編號，轉傳給 fd2_deduct_caster_mp 與 fd2_cast_status_cure_spell 的第 2 個參數。依據：00022abc, 00022ac4, 00022ad8, 00022ae0
- 第 3 個堆疊參數（入口 ESP +0xC）：目標數，轉傳給 fd2_cast_status_cure_spell 的第 3 個參數。依據：00022ad4, 00022ae0
- 第 4 個堆疊參數（入口 ESP +0x10）：目標的 `runtime_char` 索引 byte 陣列位址，轉傳給 fd2_cast_status_cure_spell 的第 4 個參數。依據：00022ad0, 00022ae0
- 第 5 個堆疊參數（入口 ESP +0x14）：要檢查並清除的狀態 byte 在 `runtime_char` 內的位移，轉傳給 fd2_cast_status_cure_spell 的第 5 個參數。依據：00022acc, 00022ae0
- 沒有回傳值的用途：佇列非空時尾跳到 fd2_animate_spell_projectile_paths 由它返回，否則直接 RET，兩條路徑都不設定 EAX。依據：00022aef, 00022af5

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與條件尾呼叫。依據：00022aa8, 00022aad, 00022ac9, 00022ae5, 00022aef

## 時序敏感
- 否：本體只清佇列長度、依序呼叫扣 MP 與狀態解除函式，再視佇列決定是否播放，沒有迴圈與硬體存取；動畫時序在 callee 中。依據：00022ab2-00022af5

## 計算類函式
- 否：本體不做任何運算，數值計算（MP 扣除、狀態解除與治療）都在 callee 中。依據：00022ab2-00022af5

## 痕跡候選
- 無。依據：00022aa8

## 只以位址傳出的堆疊實體
- 無。依據：00022aa8
