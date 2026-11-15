# fd2_get_chapter_intro_metadata_entry

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：從 1 起算的章節 ID（呼叫者推入 `data_fd2_chapter_current_chapter_id`），減 1 乘 0x1F 後加上 0x6238D 得到 `data_fd2_chapter_intro_metadata_table` 中該章那筆的位址，以 EAX 回傳；不檢查範圍。依據：0002cd16, 0002cd1c, 0002cd21, 0004e4bc, 0004e4bf, 0004e4c5, 0004e4c7, 0004e4cd, 0004e4d0

## 手寫組語函式
- 是：入口直接是 PUSH EBP、MOV EBP,ESP，沒有堆疊探測；0x4E4BA 的 MOV EBP,ESP 編成 8B EC、0x4E4CD 的 ADD EAX,EDX 編成 03 C2，這兩種暫存器間編碼在原版帶堆疊探測的編譯器產物中不出現，因此是組合語言寫成的函式。依據：0004e4b9, 0004e4ba, 0004e4cd

## 時序敏感
- 否：雖是手寫組語函式，但只做一次減法、乘法與加法求出表格位址後返回，沒有迴圈、沒有硬體存取，指令數固定且極少，不影響可觀察時序。依據：0004e4b9-0004e4d0

## 計算類函式
- 否：只計算表格元素的位址，不計算遊戲數值。依據：0004e4bf-0004e4cd

## 痕跡候選
- 無。依據：0004e4b9

## 只以位址傳出的堆疊實體
- 無：0x4E4BA 的 MOV EBP,ESP 只用來建立框架、以 [EBP+8] 讀取參數，沒有把堆疊位址傳給任何函式。依據：0004e4ba, 0004e4bc
