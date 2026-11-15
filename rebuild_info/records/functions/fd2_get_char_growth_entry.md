# fd2_get_char_growth_entry

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：角色（頭像）編號，乘 0xB 後加上 0x620A1 得到 `data_fd2_battle_character_growth_table` 中該筆的位址，以 EAX 回傳；不檢查範圍。依據：0001e2f8, 0001e2fc, 0001e302, 0004e4d4, 0004e4d7, 0004e4dc, 0004e4de, 0004e4e4

## 手寫組語函式
- 否：入口是 PUSH EBP、MOV EBP,ESP 的框架序言，以 [EBP+8] 讀參數、乘法加基底後 POP EBP、RET，與同類存取函式 fd2_get_spell_effect_entry（0x4E516）、fd2_get_item_effect_entry（0x4E56C）的編碼相同，是 Watcom 對堆疊參數小函式的一般編碼，沒有字串指令或 LOOP。依據：0004e4d1, 0004e4d2, 0004e4e6, 0004e4e7

## 時序敏感
- 否：只做一次乘法與加法求出表格位址，沒有迴圈、沒有硬體存取。依據：0004e4d1-0004e4e7

## 計算類函式
- 否：只計算表格元素的位址，不計算遊戲數值。依據：0004e4d4-0004e4e4

## 痕跡候選
- 無。依據：0004e4d1

## 只以位址傳出的堆疊實體
- 無：0x4E4D2 的 MOV EBP,ESP 只用來建立框架、以 [EBP+8] 讀取參數，沒有把堆疊位址傳給任何函式。依據：0004e4d2, 0004e4d4
