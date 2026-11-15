# fd2_get_job_allowed_items_table_entry

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：職業編號（呼叫者傳入 `runtime_char` +0x20 `job_id` 的 MOVZX 值），乘 7 後加上 0x6188A 得到 `data_fd2_battle_job_allowed_items_table` 中該列的位址，以 EAX 回傳；不檢查範圍。依據：0001c1e2, 0001c1e7, 0001c1ed, 0004e541, 0004e544, 0004e549, 0004e54b, 0004e551

## 手寫組語函式
- 否：入口是 PUSH EBP、MOV EBP,ESP 的框架序言，以 [EBP+8] 讀參數、乘法加基底後 POP EBP、RET，與同類存取函式 fd2_get_char_growth_entry（0x4E4D1）的編碼相同，是 Watcom 對堆疊參數小函式的一般編碼，沒有字串指令或 LOOP。依據：0004e53e, 0004e53f, 0004e553, 0004e554

## 時序敏感
- 否：只做一次乘法與加法求出表格列位址，沒有迴圈、沒有硬體存取。依據：0004e53e-0004e554

## 計算類函式
- 否：只計算表格列的位址，不計算遊戲數值。依據：0004e541-0004e551

## 痕跡候選
- 表起點 0x6188A 唯一的參考是本函式 0x4E54B 的 LEA，本函式唯一的呼叫者 fd2_check_job_can_equip_item 只以 0..5 的位移讀回傳列的 byte（0x1C206 CMP EAX,0x6 後 JGE 離開），每列第 6 byte（位移 +6）沒有被讀取。依據：0004e54b, 0001c206, 0001c209, 0001c20b

## 只以位址傳出的堆疊實體
- 無：0x4E53F 的 MOV EBP,ESP 只用來建立框架、以 [EBP+8] 讀取參數，沒有把堆疊位址傳給任何函式。依據：0004e53f, 0004e541
