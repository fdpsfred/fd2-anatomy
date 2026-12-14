# fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash

判斷者：agent

## 參數
- 入口 ESP +0（進入者在跳入前最後推入的值，入口處尚未有本片段自己的返回位址）：視窗平移的目標 X（tile 單位），在 0x35318 CALL 時成為 fd2_cinematic_chapter_portrait_dump_with_white_flash 的第 1 個參數；進入者是 fd2_chapter_event_handler_34__ch23_portrait_cutscene（0x35316 後落入）與 fd2_chapter_event_handler_3f__ch27_portrait_cutscene（0x358E5 JMP），兩者都在 ESP 為自己入口 −12 時進入。依據：00035316, 000358e5, 00035318
- 入口 ESP +4：視窗平移的目標 Y（tile 單位），成為 fd2_cinematic_chapter_portrait_dump_with_white_flash 的第 2 個參數。依據：00035314, 000358e1, 00035318
- 入口 ESP +8：出場群組值，成為 fd2_cinematic_chapter_portrait_dump_with_white_flash 的第 3 個參數（callee 只用低 byte）；入口 ESP +0xC 是進入者的返回位址。依據：00035313, 000358df, 00035318, 00035320
- 沒有回傳值：0x3531D ADD ESP,0xc 清掉進入者推入的三個參數後 0x35320 RET 直接回到進入者的呼叫者，EAX 是 callee 留下的值，本片段沒有設定結果。依據：0003531d, 00035320

## 手寫組語函式
- 否：這是編譯器把兩個進入者共同的「CALL、ADD ESP,0xc、RET」尾段合併後的片段，沒有自己的序言，進入時沿用進入者的堆疊，不能獨立宣告；src/ 沒有定義，兩個進入者各自直接呼叫 fd2_cinematic_chapter_portrait_dump_with_white_flash。依據：00035318, 0003531d, 00035320

## 時序敏感
- 否：只有一次呼叫與堆疊清除，沒有迴圈、沒有硬體存取；時序由 callee 決定。依據：00035318-00035320

## 計算類函式
- 否：不做任何運算，只轉交進入者推好的三個參數。依據：00035318-00035320

## 痕跡候選
- 沒有 CALL 呼叫入口 0x35318：唯一的參考是 fd2_chapter_event_handler_3f__ch27_portrait_cutscene 的 0x358E5 JMP（Ghidra 記成 UNCONDITIONAL_CALL），另一個進入者 fd2_chapter_event_handler_34__ch23_portrait_cutscene 在 0x35316 後直接落入。依據：000358e5, 00035316, 00035318

## 只以位址傳出的堆疊實體
- 無：片段沒有配置區域框架，也沒有把堆疊位址複製到其他暫存器的指令。依據：00035318-00035320
