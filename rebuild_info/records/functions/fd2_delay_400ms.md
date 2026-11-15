# fd2_delay_400ms

判斷者：agent

## 參數
- 無：本體不讀任何暫存器或堆疊參數，只自己推入 0x190 呼叫 fd2_delay_ms 後返回。依據：000353cc-000353d9

## 手寫組語函式
- 否：沒有堆疊探測開頭是因為本體只有 PUSH、CALL、ADD ESP、RET 四條指令，是 C 函式以固定值呼叫 fd2_delay_ms 的 cdecl 寫法，沒有字串指令、LOOP 或其他編譯器產不出的寫法。依據：000353cc-000353d9

## 時序敏感
- 否：自己只有四條指令，可觀察時序完全由傳給 fd2_delay_ms 的 400 毫秒決定，指令數不影響時序。依據：000353cc, 000353d1

## 計算類函式
- 否：不計算任何遊戲數值，只以固定的 400 毫秒呼叫延遲函式。依據：000353cc, 000353d1

## 痕跡候選
- 沒有 CALL 指向入口 0x353CC：唯一的參考是 fd2_cinematic_chapter_portrait_dump_with_white_flash 在 0x35893 的 JMP（Ghidra 把這筆參考標成 UNCONDITIONAL_CALL），另外 fd2_chapter_event_handler_36__ch24_cinematic 在 0x353C9 的 ADD ESP,0x8 之後直接落入入口。依據：000353cc
- 本體中段 0x353D1 的 CALL 另被 fd2_chapter_event_handler_1b__ch8_cinematic（0x34A09，先 PUSH 0x64）與 fd2_chapter_event_handler_1f__ch9_reinforcement（0x34BDD，先 PUSH 0xC8）以 JMP 借用為共用尾段。依據：000353d1, 000353d6, 000353d9

## 只以位址傳出的堆疊實體
- 無。依據：000353cc-000353d9
