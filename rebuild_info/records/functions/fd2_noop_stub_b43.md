# fd2_noop_stub_b43

判斷者：agent

## 參數
- 沒有參數：以落入（fd2_load_chapter_battle_data 在 0x10B3E 呼叫 fd2_load_chapter_portraits_and_dump_tmp 之後）或 JMP（fd2_play_rising_pre_cast_effect 的 0x219A8、fd2_play_variant_b_slide_pre_effect 的 0x22041）進入入口 0x10B43，進入時 ESP 為進入者入口 −0x1C；第二入口 0x10B46 由十多個函式以 ESP 為入口 −0x18 跳入；EAX 原樣當進入者的回傳值。依據：00010b3c, 00010b3e, 00010b43, 00010b46

## 手寫組語函式
- 否：是 Watcom 把框架相同（保存 EBX／ESI／EDI／EBP 加 8 byte 區域）的函式結尾合併成的共用尾段：`ADD ESP,4` 清掉呼叫者最後推入的參數，`ADD ESP,8` 釋放區域，POP EBP／EDI／ESI／EBX 後 RET。依據：00010b43-00010b4d

## 時序敏感
- 否：只有釋放堆疊、還原暫存器與返回 7 條指令，沒有迴圈與硬體存取。依據：00010b43-00010b4d

## 計算類函式
- 否：不做任何計算，只還原進入者的框架。依據：00010b43-00010b4d

## 痕跡候選
- 無。依據：00010b43

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製，也沒有呼叫。依據：00010b43-00010b4d
