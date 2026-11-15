# fd2_get_spell_learning_entry

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：法術學習表的索引（呼叫者取自成長表項目 +0x0A `spell_learning_idx`，0xFF 時不呼叫），乘 0xC 後加上 0x626B3 得到 `data_fd2_battle_spell_learning_table` 中該筆的位址，以 EAX 回傳；不檢查範圍。依據：0001e4d5, 0001e4d9, 0001e4e4, 0001e4ea, 0004e4a5, 0004e4a8, 0004e4ad, 0004e4af, 0004e4b5

## 手寫組語函式
- 否：入口是 PUSH EBP、MOV EBP,ESP 的框架序言，以 [EBP+8] 讀參數、乘法加基底後 POP EBP、RET，與同類存取函式 fd2_get_char_growth_entry（0x4E4D1）的編碼相同，是 Watcom 對堆疊參數小函式的一般編碼，沒有字串指令或 LOOP。依據：0004e4a2, 0004e4a3, 0004e4b7, 0004e4b8

## 時序敏感
- 否：只做一次乘法與加法求出表格位址，沒有迴圈、沒有硬體存取。依據：0004e4a2-0004e4b8

## 計算類函式
- 否：只計算表格元素的位址，不計算遊戲數值。依據：0004e4a5-0004e4b5

## 痕跡候選
- 無。依據：0004e4a2

## 只以位址傳出的堆疊實體
- 無：0x4E4A3 的 MOV EBP,ESP 只用來建立框架、以 [EBP+8] 讀取參數，沒有把堆疊位址傳給任何函式。依據：0004e4a3, 0004e4a5
