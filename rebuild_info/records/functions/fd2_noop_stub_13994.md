# fd2_noop_stub_13994

判斷者：agent

## 參數
- 沒有參數：fd2_cutscene_event_trigger 在 0x13991 的 ADD ESP,4 之後落入、fd2_title_attract_and_main_menu 在 0x1FF74 以 JMP 進入入口 0x13994，進入時 ESP 都是進入者入口 −0x6C；EAX 原樣當進入者的回傳值（fd2_title_attract_and_main_menu 在 0x1FF72 設成 EBP）。依據：00013991, 0001ff72, 0001ff74, 00013994

## 手寫組語函式
- 否：是 Watcom 把框架相同（保存 EBX／ESI／EDI／EBP 加 0x5C byte 區域）的函式結尾合併成的共用尾段：`ADD ESP,0x5C`、POP EBP／EDI／ESI／EBX、RET。依據：00013994-0001399b

## 時序敏感
- 否：只有釋放堆疊、還原暫存器與返回 6 條指令，沒有迴圈與硬體存取。依據：00013994-0001399b

## 計算類函式
- 否：不做任何計算，只還原進入者的框架。依據：00013994-0001399b

## 痕跡候選
- 無。依據：00013994

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製，也沒有呼叫。依據：00013994-0001399b
