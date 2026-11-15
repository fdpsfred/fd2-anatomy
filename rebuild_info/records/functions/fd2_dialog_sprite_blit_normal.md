# fd2_dialog_sprite_blit_normal

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 `ADD ESP,0xC` 清除）：目的緩衝區中精靈第一列左上角的線性位址，每列從這裡起逐像素寫入，列尾加上列距。依據：0004e8b3, 0004e8cb, 0004e8d4, 0004e8d7, 0004e8d8, 00016590, 00016596
- 第 2 個堆疊參數（入口 ESP +8）：精靈資料指標，+0 是每列像素數（uint16）、+2 是列數（uint16），+4 起是交給 fd2_decode_dialog_pixel_byte 解碼的編碼像素串流。依據：0004e8b6, 0004e8bc, 0004e8c1, 0004e8cf
- 第 3 個堆疊參數（入口 ESP +0xC）：目的緩衝區的列距（byte），呼叫者 0x1658A 與 0x19BC6 傳 0x140。依據：0004e8b9, 0004e8d8, 0001658a, 00019bc6

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測，以 PUSH EBP／MOV EBP,ESP 後 PUSHAD 包住整個本體，用 LODSW 讀標頭、用 MOV BP,AX 把框架指標的低 16 bit 拿來存每列像素數、以 STOSB 寫像素、以 LOOP 做內層迴圈，並以 AX／ESI 暫存器介面呼叫 fd2_decode_dialog_pixel_byte，這些都不是 Watcom 從 C 產生的寫法。依據：0004e8af, 0004e8b0, 0004e8b2, 0004e8bc, 0004e8be, 0004e8cc, 0004e8cf, 0004e8d4, 0004e8d5, 0004e8de

## 時序敏感
- 是：以兩層迴圈逐像素呼叫解碼器並寫入目的緩衝區，呼叫者包括對白打字迴圈 fd2_text_dialog_typewriter_loop、肖像繪製 fd2_paint_portrait_to_dialog_area 與各種選單、狀態畫面的重畫路徑，指令數直接影響每次繪製所需時間。依據：0004e8cb-0004e8dc, 00019bd8, 00019c3e, 00016591

## 計算類函式
- 否：只把編碼串流解碼成像素並不透明地寫入矩形區域，不計算遊戲數值。依據：0004e8bc-0004e8dc

## 痕跡候選
- 無。依據：0004e8af-0004e8e0

## 只以位址傳出的堆疊實體
- 無：0x4E8B0 的 MOV EBP,ESP 只當框架指標讀三個參數；0x4E8CC 的 MOV CX,BP 複製的是 0x4E8BE 由 MOV BP,AX 寫入的每列像素數，不是堆疊位址；函式沒有把框架內任何位址傳給 callee。依據：0004e8b0, 0004e8be, 0004e8cc
