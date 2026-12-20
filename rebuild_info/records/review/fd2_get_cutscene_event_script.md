# fd2_get_cutscene_event_script

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e7f8-0004e7f9 | src/table/table.c:658-709；src/include/table.h:469-470 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，入口直接是 `PUSH EBP`，0x4E7F9 的 `MOV EBP,ESP` 編碼為 8B EC。預設建置是 `#pragma aux fd2_get_cutscene_event_script_body` 的內嵌組語（`value [eax]`、`modify [eax]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳表的元素。原版只改 EAX，唯一呼叫者 `fd2_cutscene_event_trigger` 是 C，table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 宣告一般 C 函式的暫存器約定。回傳型別是 `const uint8 *`（請求第 48 則）：呼叫者把回傳值當腳本 byte 串的游標，0x13687 `MOV DL,[EAX]` 讀第 0 byte、0x13692 `LEA EBP,[EAX+0x1]` 前進，src/ 的 `script`／`cursor` 同型別；指標寬度不變，型別只影響 C 的寫法。組語逐條比對與 fndiff 對原版 7 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e7fb-0004e801 | src/table/table.c:687-689, 696-698 | 行為相同 | 0x4E7FB 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `int event_id`），0x4E7FE `SHL EAX,2` 乘上指標大小，0x4E801 `MOV EAX,[EAX+0x627D8]` 讀 `data_fd2_chapter_cutscene_event_script_ptr_table_106` 的元素（fixup 指向 0x627D8）；C 版對 `const uint8 *const` 陣列索引，同樣乘 4。兩者都不檢查範圍。表只有這一處讀取、沒有寫入，宣告成 const，106 個初值是 chtab3.c 的 static `cutscene_event_script_data` 的位移，指向的 bytes 與原版 0x62980 起的腳本逐 byte 相同 |
| 0004e807-0004e808 | src/table/table.c:699-701, 704-707 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上，呼叫者清除參數（0x13684 `ADD ESP,4`）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
