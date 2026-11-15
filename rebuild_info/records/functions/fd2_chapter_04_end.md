# fd2_chapter_04_end

判斷者：agent

## 參數
- 無：不讀任何堆疊參數槽或暫存器輸入，九個參數都是立即數或全域值；由章節結束處理指標表的 0x51DF5 槽間接呼叫。沒有回傳值的用途：EAX 是 fd2_save_runtime_char_to_template 留下的值。依據：000231c6-000231df, 000231ed, 000231f8

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫與 `ADD ESP,0x24` 清除；0x231C6 起的尾段由 fd2_chapter_09_end（0x235F4）、0x231DF 起由 fd2_chapter_06_end（0x232E3）與 fd2_chapter_28_end（0x25487）、0x231F2 起由 fd2_chapter_11_end（0x237D0）與 fd2_chapter_19_end（0x23E6F）以 JMP 共用，屬 Watcom 的尾段合併。依據：000231bc, 000231c1, 000231c6, 000231df, 000231ea, 000231f2

## 時序敏感
- 否：本體只依序呼叫顯示對話與保存名冊的函式，再把章節編號加 1；逐字輸出與等待按鍵的時間都由 callee 決定。依據：000231e5, 000231ed, 000231f2

## 計算類函式
- 否：只以固定參數呼叫 callee 並把 `data_fd2_chapter_current_chapter_id` 加 1，不計算遊戲數值。依據：000231c6-000231f8

## 痕跡候選
- 無。依據：000231bc

## 只以位址傳出的堆疊實體
- 無。依據：000231bc
