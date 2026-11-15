# fd2_show_chapter_dialog_with_portrait_set_1

判斷者：agent

## 參數
- 無自己的參數：0x34BE7 進入時堆疊頂是進入者推入的 __CHK 大小 0x28（0x34BE2 落入、0x34D68 推入後 0x34D6D JMP），CALL __CHK 以 RET 4 取走後 ESP 等於所屬處理函式的入口；本體之後不讀入口 ESP 以上的任何位置，也不使用進入時的暫存器，RET 直接回到處理函式的呼叫者。依據：00034be2, 00034d68, 00034d6d, 00034be7, 00036ce4, 00034c1a, 00034c1d
- 0x34BF6 另有進入路徑：fd2_chapter_event_handler_28__ch17_dialog_with_state 在 0x34FEB 以 ESP 等於其入口 JMP 進來，跳過 0x34BEC 的出場群組載入；0x34C0F 與 0x34C1D 被其他處理函式借為共用尾段，都不帶額外參數。依據：00034feb, 00034bf6, 00034c0f, 00034c1d

## 手寫組語函式
- 否：本體是 fd2_chapter_event_handler_20__ch10_dialog 的 `PUSH 0x28` 之後的 `CALL __CHK` 序言與一般 cdecl 呼叫、ADD ESP 清除；多個處理函式跳進 0x34BE7、0x34BF6、0x34C0F、0x34C1D 是編譯器合併相同程式碼的產物。依據：00034be2, 00034be7, 00034bf3, 00034c1a, 00034c1d

## 時序敏感
- 否：只有兩次呼叫，沒有迴圈或硬體存取；對話逐字輸出的節奏在 fd2_display_dialog_scene 內。依據：00034be7-00034c1d

## 計算類函式
- 否：以固定參數載入出場群組 1 並顯示章節文字第 1 段對話，不計算遊戲數值。依據：00034bec-00034c15

## 痕跡候選
- 入口 0x34BE7 沒有 CALL 指向它，只由 0x34BE2 落入與 0x34D6D 的 JMP 進入。依據：00034be7, 00034be2, 00034d6d
- 0x34C15 呼叫 fd2_display_dialog_scene 的回傳值 EAX 沒有被使用，ADD ESP,0x24 後直接 RET。依據：00034c15, 00034c1a, 00034c1d

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製，推給 callee 的都是立即數與全域 [0x53A79]。依據：00034be7-00034c1d
