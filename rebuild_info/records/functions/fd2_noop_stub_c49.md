# fd2_noop_stub_c49

判斷者：agent

## 參數
- 沒有參數：以落入（fd2_load_chapter_portraits_and_dump_tmp 在 0x10C44 呼叫 fclose 之後）或 JMP（fd2_convert_battle_tiles_to_24px 的 0x13A3F、fd2_open_party_status_overview_screen 的 0x1B418、fd2_equip_unequip_inventory_menu 的 0x1C13D）進入，進入時 ESP 為進入者入口 −0x10；EAX 原樣當進入者的回傳值。依據：00010c43, 00010c44, 00010c49

## 手寫組語函式
- 否：是 Watcom 把框架相同（保存 EBX／ESI／EDI 加 4 byte）的函式結尾合併成的共用尾段：`ADD ESP,4`、POP EDI／ESI／EBX、RET。依據：00010c49-00010c4f

## 時序敏感
- 否：只有釋放堆疊、還原暫存器與返回 5 條指令，沒有迴圈與硬體存取。依據：00010c49-00010c4f

## 計算類函式
- 否：不做任何計算，只還原進入者的框架。依據：00010c49-00010c4f

## 痕跡候選
- 無。依據：00010c49

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製，也沒有呼叫。依據：00010c49-00010c4f
