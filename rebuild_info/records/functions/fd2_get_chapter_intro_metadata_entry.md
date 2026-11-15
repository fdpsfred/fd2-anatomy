# fd2_get_chapter_intro_metadata_entry

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：從 1 起算的章節 ID（呼叫者推入 `data_fd2_chapter_current_chapter_id`），減 1 乘 0x1F 後加上 0x6238D 得到 `data_fd2_chapter_intro_metadata_table` 中該章那筆的位址，以 EAX 回傳；不檢查範圍。依據：0002cd16, 0002cd1c, 0002cd21, 0004e4bc, 0004e4bf, 0004e4c5, 0004e4c7, 0004e4cd, 0004e4d0

## 手寫組語函式
- 否：入口是 PUSH EBP、MOV EBP,ESP 的框架序言，以 [EBP+8] 讀參數、乘法加基底後 POP EBP、RET，與同類存取函式 fd2_get_spell_learning_entry（0x4E4A2）、fd2_get_char_growth_entry（0x4E4D1）的編碼相同，沒有字串指令或 LOOP。依據：0004e4b9, 0004e4ba, 0004e4cf, 0004e4d0

## 時序敏感
- 否：只做一次減法、乘法與加法求出表格位址，沒有迴圈、沒有硬體存取。依據：0004e4b9-0004e4d0

## 計算類函式
- 否：只計算表格元素的位址，不計算遊戲數值。依據：0004e4bf-0004e4cd

## 痕跡候選
- 無。依據：0004e4b9

## 只以位址傳出的堆疊實體
- 無：0x4E4BA 的 MOV EBP,ESP 只用來建立框架、以 [EBP+8] 讀取參數，沒有把堆疊位址傳給任何函式。依據：0004e4ba, 0004e4bc
