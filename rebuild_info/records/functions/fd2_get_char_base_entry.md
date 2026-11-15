# fd2_get_char_base_entry

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：角色編號，乘 0x18 後加上 0x61DA1 得到 `data_fd2_battle_character_base_table` 中該筆（+0 `race_id`）的位址，以 EAX 回傳；不檢查範圍。依據：00010e28, 00010e2c, 00010e33, 000112ce, 000112d2, 000112d9, 0004e4eb, 0004e4ee, 0004e4f3, 0004e4f5, 0004e4fb

## 手寫組語函式
- 否：入口是 PUSH EBP、MOV EBP,ESP 的框架序言，以 [EBP+8] 讀參數、乘法加基底後 POP EBP、RET，與同類存取函式 fd2_get_char_growth_entry（0x4E4D1）、fd2_get_item_effect_entry（0x4E56C）的編碼相同，是 Watcom 對堆疊參數小函式的一般編碼，沒有字串指令或 LOOP。依據：0004e4e8, 0004e4e9, 0004e4fd, 0004e4fe

## 時序敏感
- 否：只做一次乘法與加法求出表格位址，沒有迴圈、沒有硬體存取。依據：0004e4e8-0004e4fe

## 計算類函式
- 否：只計算表格元素的位址，不計算遊戲數值。依據：0004e4eb-0004e4fb

## 痕跡候選
- 無。依據：0004e4e8

## 只以位址傳出的堆疊實體
- 無：0x4E4E9 的 MOV EBP,ESP 只用來建立框架、以 [EBP+8] 讀取參數，沒有把堆疊位址傳給任何函式。依據：0004e4e9, 0004e4eb
