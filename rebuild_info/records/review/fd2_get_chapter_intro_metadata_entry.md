# fd2_get_chapter_intro_metadata_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e4b9-0004e4ba | src/table/table.c:77-137；src/include/table.h:457-458 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC（0x4E4BA）、`ADD EAX,EDX` 編碼為 03 C2（0x4E4CD）。預設建置是 `#pragma aux fd2_get_chapter_intro_metadata_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版回傳 `&data_fd2_chapter_intro_metadata_table[chapter_id - CH02]`。原版改動 EAX 與 EDX 而不保存（0x4E4C5 的 MUL 寫 EDX 高位、0x4E4C7 再寫表位址），table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴呼叫者，七個呼叫者都是 C。回傳型別是 `const chapter_intro_metadata_entry *`（請求第 46 則）：呼叫者 0x2CD1C、0x2CF85、0x2D0AC、0x2E367、0x2FC9F、0x303BC、0x30749 對回傳值只讀 +0 `category`（0x2CD29、0x2CF8D、0x2D0B4、0x2E36F、0x2FCA7、0x30751）或存進 `data_fd2_chapter_intro_active_metadata_entry_ptr`（0x2CD24、0x303C4），指標寬度不變，型別只影響 C 的寫法。參數標成 `int /* enum chapter_id */`：七個呼叫者都推入 `data_fd2_chapter_current_chapter_id`（`PUSH dword ptr [0x53C03]`，0x25ED6 設成 `CH01`、0x231F2 加 1）。組語逐條比對與 fndiff 對原版 10 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e4bc-0004e4cd | src/table/table.c:115, 122-127 | 行為相同 | 0x4E4BC 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `int chapter_id`），0x4E4BF `DEC EAX` 減 1（C 版 `chapter_id - CH02`，`CH02` 是 1），0x4E4C0-0x4E4C5 `MOV EDX,0x1F`／`MUL EDX` 乘上 `chapter_intro_metadata_entry` 的大小 31（C 版陣列索引），只用 EAX 的低 32 位元；0x4E4C7 `LEA EDX,[0x6238D]` 取 `data_fd2_chapter_intro_metadata_table` 的位址（fixup 指向 0x6238D），0x4E4CD 相加。兩份實作都不檢查範圍，任何 32 位元參數都得到表起點 + 0x1F ×（參數 − 1）以 2^32 取模的位址。表全程式只有這一處取址、沒有寫入，宣告成 const |
| 0004e4cf-0004e4d0 | src/table/table.c:128, 134-136 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上，呼叫者清除參數（例如 0x2CD21 `ADD ESP,4`）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
