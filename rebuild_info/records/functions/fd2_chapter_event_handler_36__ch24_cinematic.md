# fd2_chapter_event_handler_36__ch24_cinematic

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，事件處理表 0x51B91 第 0x36 項的統一單參數 cdecl 呼叫，例如 fd2_fire_chapter_turn_events_for_phase 在 0x1A858 PUSH 0x0 後 0x1A85A 間接呼叫、0x1A861 ADD ESP,0x4 清除）：事件參數，本函式與它落入的 fd2_delay_400ms 都沒有讀取。依據：0001a858, 0001a85a, 0003535d-000353c9, 000353cc-000353d9

## 手寫組語函式
- 否：入口是 `PUSH 0xC` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫與 ADD ESP 清除；結尾 0x353C9 ADD ESP,0x8 後直接落入 fd2_delay_400ms 的本體（PUSH 0x190、CALL fd2_delay_ms、ADD ESP、RET）作為第四次延遲與返回，0x353C4 起的平移加延遲尾段另被 fd2_chapter_event_handler_39__ch26_cinematic 以 JMP 借用，都是編譯器的尾段合併。依據：0003535d, 00035362, 000353c4, 000353c9, 000353cc, 000354f9

## 時序敏感
- 否：本身是直線的呼叫序列，沒有迴圈或硬體存取；四個鏡頭停點的停留長度由傳給 fd2_delay_ms 的 400 毫秒決定，與本體指令數無關。依據：00035375-000353c9, 000353cc

## 計算類函式
- 否：沒有分支與運算，只以回合計數值當出場群組值建立角色，再以固定座標平移視窗四次並各停 400 毫秒。依據：00035367, 0003536d, 00035375-000353c9

## 痕跡候選
- 傳入的事件參數沒有被讀取。依據：0003535d-000353c9
- 以 `data_fd2_battle_turn_counter` 的值直接當出場群組值傳給 fd2_load_chapter_portraits_and_dump_tmp。依據：00035367, 0003536d

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製，只以值推入常數與全域值。依據：00035367-000353c9
