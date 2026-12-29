# fd2_chapter_event_handler_20__ch10_ally_spawn

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，事件處理表 0x51B91 第 0x20 項（0x51C11）的統一單參數 cdecl 呼叫）：事件參數，本函式與落入的本體 fd2_spawn_group_1_and_show_dialog_page_1（0x34BE7-0x34C1D）都沒有讀取。依據：00034be2, 00034be7-00034c1d

## 手寫組語函式
- 否：本函式只有 `PUSH 0x28`，落入 0x34BE7 的 `CALL __CHK`，兩者合起來是編譯器的堆疊探測序言；之後是一般的 cdecl 呼叫與 ADD ESP 清除，Ghidra 把序言後的本體另切成 fd2_spawn_group_1_and_show_dialog_page_1，是編譯器合併相同本體的產物。依據：00034be2, 00034be7, 00034bf3, 00034c1a

## 時序敏感
- 否：本體只有兩次呼叫，沒有迴圈或硬體存取；對話逐字輸出的節奏在 fd2_display_dialog_scene 內。依據：00034be2-00034c1d

## 計算類函式
- 否：以固定參數載入出場群組 1 並顯示章節文字第 1 段對話，不計算遊戲數值。依據：00034bec, 00034bee, 00034c0d, 00034c15

## 痕跡候選
- 傳入的事件參數沒有被讀取。依據：00034be2-00034c1d
- 本函式與 fd2_chapter_event_handler_05__ch13_reinforcement（0x34D68，`PUSH 0x28` 後 JMP 0x34BE7）執行完全相同的本體，事件處理表的第 0x05 項與第 0x20 項效果相同。依據：00034be2, 00034d68, 00034d6d

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製。依據：00034be2-00034c1d
