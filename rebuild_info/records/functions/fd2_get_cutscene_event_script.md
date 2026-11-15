# fd2_get_cutscene_event_script

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：過場事件編號，左移 2 後加上 0x627D8 讀出 `data_fd2_chapter_cutscene_event_script_ptr_table_106` 該項的腳本 byte 串指標，以 EAX 回傳；不檢查範圍。唯一呼叫者 fd2_cutscene_event_trigger 傳入它自己的第 1 個堆疊參數。依據：0001367b, 0001367f, 00013684, 0004e7fb, 0004e7fe, 0004e801, 0004e808

## 手寫組語函式
- 否：入口是 PUSH EBP、MOV EBP,ESP 的框架序言，以 [EBP+8] 讀參數、移位加基底讀表後 POP EBP、RET，與同類存取函式 fd2_get_movement_cost_table_for_job（0x4E555）、fd2_get_char_base_entry（0x4E4E8）的編碼相同，是 Watcom 對堆疊參數小函式的一般編碼，沒有字串指令或 LOOP。依據：0004e7f8, 0004e7f9, 0004e807, 0004e808

## 時序敏感
- 否：只做一次移位與一次讀表，沒有迴圈、沒有硬體存取。依據：0004e7f8-0004e808

## 計算類函式
- 否：只以索引讀出指標表的一項，不計算遊戲數值。依據：0004e7fb-0004e801

## 痕跡候選
- 無。依據：0004e7f8

## 只以位址傳出的堆疊實體
- 無：0x4E7F9 的 MOV EBP,ESP 只用來建立框架、以 [EBP+8] 讀取參數，沒有把堆疊位址傳給任何函式。依據：0004e7f9, 0004e7fb
