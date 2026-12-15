# fd2_set_battle_anim_phase_to_1

判斷者：agent

## 參數
- 沒有參數：本體只有 `ADD ESP,0xC`、寫入 [0x51A83] 與 RET，沒有讀取任何暫存器或入口 ESP 以上的堆疊位置；入口的 `ADD ESP,0xC` 丟棄的是進入者為前一個呼叫推入的 3 個參數（fd2_chapter_event_handler_48 在 0x35C0A-0x35C0E 推入、0x35C10 CALL 後順序落入；fd2_chapter_event_handler_52 在 0x36073、0x36083 以入口 ESP −12 JMP 進入）。依據：00035c15, 00035c18, 00035c22, 00035c10, 00036073, 00036083
- 沒有回傳值：RET 前沒有設定 EAX，EAX 是進入者最後一個 callee 留下的值；進入者都是 src/ 宣告為 void 的章節事件處理函式。依據：00035c18, 00035c22

## 手寫組語函式
- 否：這是編譯器把多個章節事件處理函式相同的結尾（清除最後一次呼叫的 3 個參數、把 `data_fd2_battle_cursor_overlay_mode` 設為 1、RET）合併而成的共用尾段，沒有自己的 __CHK 序言，各進入者以 JMP 或順序落入共用；進入時沿用進入者的堆疊，RET 回到進入者的呼叫者，不能獨立宣告，src/ 沒有定義，四個進入者各自寫出 `data_fd2_battle_cursor_overlay_mode` 的寫入。依據：00035c15, 00035c18, 00035c22, 000348f7, 00034d63

## 時序敏感
- 否：只寫一個全域並返回，沒有迴圈、等待或硬體存取。依據：00035c15-00035c22

## 計算類函式
- 否：只把游標疊圖模式全域寫成固定值 1，不計算遊戲數值。依據：00035c18

## 痕跡候選
- 入口 0x35C15 沒有 CALL 呼叫者：只由 fd2_chapter_event_handler_48 的 0x35C10 CALL 返回後順序落入，以及 fd2_chapter_event_handler_52 在 0x36073、0x36083 JMP 進入；另有 fd2_chapter_event_handler_17 與 fd2_chapter_event_handler_25 在 0x348F7、0x34D63 JMP 進本體中段 0x35C18，fd2_chapter_event_handler_17 在 0x3488A JGE 直接跳到 0x35C22 的 RET。依據：00035c15, 00035c10, 00036073, 00036083, 000348f7, 00034d63, 0003488a, 00035c22

## 只以位址傳出的堆疊實體
- 無：本體沒有把堆疊位址複製到其他暫存器。依據：00035c15-00035c22
