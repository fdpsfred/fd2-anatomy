# fd2_get_job_allowed_items_table_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e53e-0004e53f | src/table/table.c:391-447, 429-431；src/include/table.h:465-466 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC、0x4E551 `ADD EAX,EDX` 編碼為 03 C2。預設建置是 `#pragma aux fd2_get_job_allowed_items_table_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版回傳 `(uint8 *)&data_fd2_battle_job_allowed_items_table[job_id]`。原版改寫 EAX 與 EDX 而不保存，table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴唯一的呼叫者 `fd2_check_job_can_equip_item`（0x1C1E8 CALL）這幾個暫存器不保存。回傳型別 `uint8 *`（呼叫者以 byte 讀位移 0～5，0x1C206 `CMP EAX,0x6` 後 `JGE` 離開）、參數 `int job_id` 不變。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e541-0004e551 | src/table/table.c:422-426, 432-436 | 行為相同 | 0x4E541 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（呼叫者在 0x1C1E2 以 MOVZX 擴展 `job_id` 後推入），0x4E544 `MOV EDX,0x7`、0x4E549 無號 `MUL EDX` 只留 EAX 的低 32 bit（EDX 的高位結果被 0x4E54B 覆寫），0x4E54B `LEA EDX,[0x6188A]` 取 `data_fd2_battle_job_allowed_items_table` 的位址（fixup 指向 0x6188A），0x4E551 `ADD EAX,EDX`；C 版對 7 byte 的 `const job_allowed_items_entry` 陣列以 `job_id` 索引，同樣是表起點加 7 * job_id 取模 2^32。兩者都不檢查範圍、不讀表的內容 |
| 0004e553-0004e554 | src/table/table.c:437-446 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上，呼叫者清除參數（0x1C1ED `ADD ESP,4`）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
