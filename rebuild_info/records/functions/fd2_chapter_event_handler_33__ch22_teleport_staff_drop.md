# fd2_chapter_event_handler_33__ch22_teleport_staff_drop

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除）：章節事件處理表 0x51B91 第 0x33 項（0x51C5D）統一傳入的參數，經擊倒掉落路徑時是 fd2_process_battle_drop_entries 傳入的掉落接收者 `runtime_char` 索引；本函式原樣把它當 fd2_process_battle_drop_entries 的接收者。依據：000352b8, 000352bc, 0001ac19, 0001ac1a, 0001ac21
- 沒有回傳值的用途：結尾 JMP 到 0x34FB7 的共用尾段，最後一次寫 EAX 的是 0x34FBD 的 fd2_display_dialog_scene，之後只清堆疊、POP 後 RET。依據：000352dd, 00034fbd, 00034fc2-00034fca

## 手寫組語函式
- 否：入口是 `PUSH 0x34` 加 `CALL __CHK` 的編譯器序言，3 byte 區域初始化以 MOVSW＋MOVSB 搬移是編譯器的小型結構複製，結尾推完 8 個參數後 JMP 進 fd2_chapter_event_handler_27__ch15_light_eye_drop 的尾段，是編譯器的尾段合併。依據：0003529a, 0003529f, 000352b0, 000352b2, 000352dd, 00034fb7

## 時序敏感
- 否：沒有迴圈、沒有直接存取硬體，只依序呼叫兩個函式。依據：0003529a-000352dd, 00034fb7-00034fca

## 計算類函式
- 否：把固定的掉落紀錄（道具 0x65）交給 fd2_process_battle_drop_entries，再顯示對話第 3 段，不計算遊戲數值。依據：000352ab, 000352bc, 000352db, 00034fbd

## 痕跡候選
- 無：入口由章節事件處理表 0x51C5D 參考，經間接呼叫進入；本體沒有分支。依據：0003529a

## 只以位址傳出的堆疊實體
- 框架 −0xC 起 3 byte（`SUB ESP,4` 配置的 4 byte 中前 3 byte）的掉落紀錄複本（種類 byte＋uint16 值，內容複製自 0x52748）：0x352A9 `MOV EDI,ESP` 當複製目的，0x352B3 `MOV EAX,ESP` 取位址後以第 3 個參數傳給 fd2_process_battle_drop_entries。依據：000352a6, 000352a9, 000352b3, 000352b5, 000352bc
