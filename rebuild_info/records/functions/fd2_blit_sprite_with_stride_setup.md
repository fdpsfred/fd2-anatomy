# fd2_blit_sprite_with_stride_setup

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，10 個呼叫點都以 ADD ESP,0xc 清除，0x2DA7E 那一處經 JMP 到 0x2DB30 共用）：目的區第 0 列的起點位址，原樣以 EDI 交給 fd2_blit_sprite_with_stride_loop。依據：0004e9e5, 0004e9e8, 0004e9f7, 00015f04, 00017530, 00017778, 00017a57, 000198c6, 00019ab9, 00019d01, 0002d77f, 0002d8e9, 0002da83, 0002db30
- 第 2 個堆疊參數（入口 ESP +8）：精靈資料的起點位址（+0 uint16 寬度、+2 uint16 高度、+4 起逐列像素，0 為透明），原樣以 ESI 交給 fd2_blit_sprite_with_stride_loop。依據：0004e9eb, 0004e9f7
- 第 3 個堆疊參數（入口 ESP +0xC）：目的區每列的間隔 byte 數，只有低 16 位元寫進 `data_fd2_graphics_glyph_blit_state` +0 的 uint16，由 callee 讀回當列距。依據：0004e9ee, 0004e9f1
- 沒有回傳值：PUSHAD／POPAD 包住載入參數與 CALL，EAX 在返回時與進入時相同。依據：0004e9e7, 0004e9fc

## 手寫組語函式
- 是：沒有 `PUSH n`／`CALL __CHK` 的堆疊探測開頭，以 PUSHAD／POPAD 保存全部暫存器，並以 EDI／ESI 暫存器把參數交給不符合 Watcom 暫存器呼叫慣例的手寫 callee，這些都不是編譯器從 C 產生的寫法。依據：0004e9e4-0004e9e7, 0004e9e8, 0004e9eb, 0004e9f7, 0004e9fc

## 時序敏感
- 否：本體是固定 11 條指令，只設定列距與暫存器後呼叫一次繪圖迴圈，沒有迴圈、沒有直接存取硬體；繪圖迴圈的時間在 callee fd2_blit_sprite_with_stride_loop 內，callee 的時序屬於 callee。依據：0004e9e4-0004e9fe, 0004e9f7

## 計算類函式
- 否：只把參數搬進暫存器與全域列距欄位後呼叫繪圖迴圈，沒有計算任何遊戲數值。依據：0004e9e8-0004e9f7

## 痕跡候選
- 無。依據：0004e9e4-0004e9fe

## 只以位址傳出的堆疊實體
- 無：0x4E9E5 的 MOV EBP,ESP 只用來讀三個堆疊參數，EBP 本身沒有傳給 callee（callee 在 PUSHAD 保存後才改寫 BP）；唯一的 CALL 只收 EDI／ESI 中的參數值。依據：0004e9e5, 0004e9e8, 0004e9eb, 0004e9ee, 0004e9f7
