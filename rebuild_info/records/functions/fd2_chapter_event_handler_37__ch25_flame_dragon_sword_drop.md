# fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除）：章節事件處理表 0x51B91 第 0x37 項（0x51C6D）統一傳入的參數，當 `runtime_char` 陣列索引使用；只有值為 0 時進入事件，此時它是 fd2_play_full_combat_cinematic 的防守方與 fd2_process_battle_drop_entries 的掉落接收者。依據：000353f3, 000353f8, 0003542f, 00035435, 0003546c, 00035470
- 沒有回傳值的用途：所有路徑在 0x35478 清除 `data_fd2_battle_pending_xp_credit` 後 JMP 到 0x34FC5 的共用收尾（ADD ESP,4、POP EDI、POP ESI、RET），EAX 是最後一次 callee 呼叫或 0x35450 載入的值。依據：00035478, 00035482, 00034fc5-00034fca

## 手寫組語函式
- 否：入口是 `PUSH 0x34` 加 `CALL __CHK` 的編譯器序言，3 byte 區域初始化以 MOVSW＋MOVSB 搬移是編譯器的小型結構複製，結尾 JMP 進 fd2_chapter_event_handler_27__ch15_light_eye_drop 的收尾，是編譯器的尾段合併。依據：000353da, 000353df, 000353f0, 000353f2, 00035482, 00034fc5

## 時序敏感
- 否：沒有迴圈、沒有直接存取硬體，只依條件依序呼叫各個 callee；動畫與等待在 callee 內。依據：000353da-00035482

## 計算類函式
- 否：依參數與格事件旗標決定是否播放事件，以單位 0x11 是否死亡決定是否交付固定的掉落紀錄（道具 0x0B），不計算遊戲數值。依據：000353f3, 00035403, 00035444, 0003544c, 00035470

## 痕跡候選
- 無：入口由章節事件處理表 0x51C6D 參考，經間接呼叫進入；各分支都依執行時的參數與旗標決定。依據：000353da

## 只以位址傳出的堆疊實體
- 框架 −0xC 起 3 byte（`SUB ESP,4` 配置的 4 byte 中前 3 byte）的掉落紀錄複本（種類 byte＋uint16 值，內容複製自 0x5274B）：0x353E9 `MOV EDI,ESP` 當複製目的，0x35467 `MOV EAX,ESP` 取位址後以第 3 個參數傳給 fd2_process_battle_drop_entries。依據：000353e6, 000353e9, 00035467, 00035469, 00035470
