# fd2_chapter_event_handler_28__ch17_dialog_with_state

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，事件處理表 0x51B91 第 0x28 項（0x51C31）的統一單參數 cdecl 呼叫）：事件參數，本函式與跳入的借用本體 0x34BF6-0x34C1D 都沒有讀取。依據：00034fcb-00034feb, 00034bf6-00034c1d

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫與 ADD ESP 清除；結尾以 ESP 等於入口 JMP 到 fd2_show_chapter_dialog_with_portrait_set_1 的 0x34BF6，借用它的對話呼叫與 RET，是編譯器的尾段合併。依據：00034fcb, 00034fd0, 00034fdc, 00034fe8, 00034feb, 00034c1d

## 時序敏感
- 否：本體只有三次呼叫，沒有迴圈或硬體存取；平移的畫面合成與對話逐字輸出的節奏都在 callee 內。依據：00034fcb-00034feb

## 計算類函式
- 否：以固定參數載入出場群組 2、把視窗平移到 (0x11,0x25) 並顯示章節文字第 1 段對話，不計算遊戲數值。依據：00034fd5-00034feb, 00034c0d

## 痕跡候選
- 傳入的事件參數沒有被讀取。依據：00034fcb-00034feb
- fd2_load_chapter_portraits_and_dump_tmp 與 fd2_pan_cursor_and_window 的回傳值 EAX 都沒有被使用。依據：00034fd7, 00034fdc, 00034fe3, 00034fe8

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製，推給 callee 的都是立即數。依據：00034fcb-00034feb
