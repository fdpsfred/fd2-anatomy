# fd2_get_char_base_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e4e8-0004e4e9 | src/table/table.c:48-103, 86-87；src/include/table.h:453-454 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC、0x4E4FB `ADD EAX,EDX` 編碼為 03 C2。預設建置是 `#pragma aux fd2_get_char_base_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳 `&data_fd2_battle_character_base_table[idx]`。原版改寫 EAX 與 EDX 而不保存，table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴兩個呼叫者 `fd2_init_runtime_char_for_battle`（0x10E2C）與 `fd2_init_runtime_char_from_base_growth`（0x112D2）這幾個暫存器不保存。回傳型別 `const character_base *`、參數 `uint32 idx` 不變。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e4eb-0004e4fb | src/table/table.c:79-82, 88-92 | 行為相同 | 0x4E4EB 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `uint32 idx`），0x4E4EE `MOV EDX,0x18`、0x4E4F3 無號 `MUL EDX` 只留 EAX 的低 32 bit（EDX 的高位結果被 0x4E4F5 覆寫），0x4E4F5 `LEA EDX,[0x61DA1]` 取 `data_fd2_battle_character_base_table` 的位址（fixup 指向 0x61DA1），0x4E4FB `ADD EAX,EDX`；C 版對 24 byte 的 `const character_base` 陣列以無號 `idx` 索引，同樣是表起點加 0x18 * idx 取模 2^32。兩者都不檢查範圍、不讀表的內容 |
| 0004e4fd-0004e4fe | src/table/table.c:93-101 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上，呼叫者清除參數（0x10E33、0x112D9 `ADD ESP,4`）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
