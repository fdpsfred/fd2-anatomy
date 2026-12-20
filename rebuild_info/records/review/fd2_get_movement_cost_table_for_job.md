# fd2_get_movement_cost_table_for_job

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e555-0004e556 | src/table/table.c:405-437, 444-447, 457-463；src/include/table.h:467-468 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，0x4E556 `MOV EBP,ESP` 編碼為 8B EC、0x4E568 `ADD EAX,EDX` 編碼為 03 C2。預設建置是 `#pragma aux fd2_get_movement_cost_table_for_job_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版回傳 `data_fd2_battle_movement_cost_table` 加上 `(uint32)job_id * 0x14`。原版改寫 EAX 與 EDX 而不保存，table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴 8 個呼叫者這幾個暫存器不保存。回傳型別 `uint8 *`、參數 `int job_id` 不變。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e558-0004e568 | src/table/table.c:438-443, 448-452 | 行為相同 | 0x4E558 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數，0x4E55B `MOV EDX,0x14`、0x4E560 無號 `MUL EDX` 只留 EAX 的低 32 bit（EDX 的高位結果被 0x4E562 覆寫），0x4E562 `LEA EDX,[0x61646]` 取 `data_fd2_battle_movement_cost_table` 的位址（fixup 指向 0x61646），0x4E568 `ADD EAX,EDX`；C 版先把 `job_id` 轉成 `uint32` 再乘 0x14，同樣是表起點加 0x14 * job_id 取模 2^32。兩者都不檢查範圍、不讀表的內容 |
| 0004e56a-0004e56b | src/table/table.c:453-462 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上，呼叫者清除參數（例如 0x116E3、0x14BE2 `ADD ESP,4`）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
