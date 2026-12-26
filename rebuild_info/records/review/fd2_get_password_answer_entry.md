# fd2_get_password_answer_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004db84-0004db85 | src/table/table.c:214-267；src/include/table.h:471 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC，以 `XOR EAX,EAX` 加 16 位元 `MOV AX,3` 載入乘數再 `MUL EDX`。預設建置是 `#pragma aux fd2_get_orphan_packed3_table_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳 `data_fd2_ui_password_answer_table + idx * 3`。原版沒有呼叫者：Ghidra 對入口 0x4DB84 沒有任何參考，程式中也沒有存著 0x0004DB84 的 dword，所以沒有 C 呼叫端可佐證要不要把 EBX 列為可改寫；原版只改寫 EAX、EDX 而不保存，都在預設的可改寫集合內，table.h 的原型不帶 `#pragma aux ... modify`，組語版與 C 版都不改寫 EBX、ESI、EDI。組語逐條比對與 fndiff 對原版 10 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004db87-0004db98 | src/table/table.c:244, 251-256 | 行為相同 | 0x4DB87 以 32 位元 `MOV EDX,[EBP+8]` 讀整個堆疊參數（C 版 `int idx`）；0x4DB8A-0x4DB8C 令 EAX=3，0x4DB90 `MUL EDX` 只留下乘積的低 32 位元在 EAX（高位進 EDX 隨即被覆寫），與 C 版 `idx * 3` 的 32 位元乘法結果相同，號性不影響低 32 位元；0x4DB92 `LEA EDX,[0x60181]` 取 `data_fd2_ui_password_answer_table` 的位址（fixup 指向 0x60181），0x4DB98 `ADD EAX,EDX` 加上表的位址；C 版對 `const uint8` 陣列做指標加法，每筆 3 byte，同樣是表的位址加 3 * idx。兩者都不檢查範圍，位址以 2^32 為模繞回。回傳型別 `uint8 *` 與表的 `const` 只差在 C 的轉型，指標寬度相同 |
| 0004db9a-0004db9b | src/table/table.c:257-266 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上（不帶 n，參數由呼叫者清除）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
