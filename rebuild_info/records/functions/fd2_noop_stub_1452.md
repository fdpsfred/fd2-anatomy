# fd2_noop_stub_1452

判斷者：agent

## 參數
- 沒有參數：以落入（fd2_init_runtime_char_from_base_growth 在 0x1144C 的 INC 之後）或條件／無條件跳躍（fd2_assemble_dialog_frame_layered 的 0x16B39、fd2_render_inventory_item_grid 的 0x186E4、fd2_animate_spell_projectile_paths 的 0x1DF7F 與 0x1E0D6）進入入口 0x11452，進入時 ESP 為進入者入口 −0x30；fd2_save_runtime_char_to_template 在 0x1151F 以 ESP 入口 −0x10 跳進 0x11455；EAX 原樣當進入者的回傳值。依據：0001144c, 00011452, 00011455

## 手寫組語函式
- 否：是 Watcom 把框架相同（保存 EBX／ESI／EDI／EBP 加 0x20 byte 區域）的函式結尾合併成的共用尾段：`ADD ESP,0x20`、POP EBP／EDI／ESI／EBX、RET。依據：00011452-00011459

## 時序敏感
- 否：只有釋放堆疊、還原暫存器與返回 6 條指令，沒有迴圈與硬體存取。依據：00011452-00011459

## 計算類函式
- 否：不做任何計算，只還原進入者的框架。依據：00011452-00011459

## 痕跡候選
- 無。依據：00011452

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製，也沒有呼叫。依據：00011452-00011459
