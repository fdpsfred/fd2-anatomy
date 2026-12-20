# fd2_get_item_effect_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e56c-0004e56d | src/table/table.c:12-64；src/include/table.h:444-448 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC，以 `MOV EDX,0x17` 加無號 `MUL EDX` 乘上每筆大小（編譯器對乘常數產生 IMUL）。預設建置是 `#pragma aux fd2_get_item_effect_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳 `&data_fd2_battle_item_effect_table[item_id]`。table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴呼叫者這些暫存器不保存，組語版只改 EAX、EDX。23 個呼叫點（22 個函式）都以 `PUSH` 傳入道具編號、CALL 後 `ADD ESP,4` 清除（例如 0x114B6-0x114BC、0x1C1F2-0x1C1FB）；回傳的位址就是該筆的起點，呼叫者依 `item_effect` 的版面讀取（例如 0x1C1FE `MOVZX EBX,byte ptr [EAX]` 讀 `type`），所以回傳型別是 `const item_effect *`。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e56f-0004e57f | src/table/table.c:42, 49-53 | 行為相同 | 0x4E56F 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `int item_id`）；0x4E572 令 EDX=0x17（`item_effect` 的 23 byte），0x4E577 `MUL EDX` 只留下乘積的低 32 位元在 EAX（高位進 EDX 隨即被覆寫），與 C 版以 `sizeof(item_effect)` 索引的 32 位元乘法結果相同，號性不影響低 32 位元；0x4E579 `LEA EDX,[0x602AD]` 取 `data_fd2_battle_item_effect_table` 的位址（fixup 指向 0x602AD），0x4E57F `ADD EAX,EDX` 加上表的位址。兩者都不檢查範圍 |
| 0004e581-0004e582 | src/table/table.c:54-63 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上（不帶 n，參數由呼叫者清除）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
