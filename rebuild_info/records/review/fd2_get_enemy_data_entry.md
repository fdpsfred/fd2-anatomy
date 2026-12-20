# fd2_get_enemy_data_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e4ff-0004e500 | src/table/table.c:34-93；src/include/table.h:451-452 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC，以 `MOV EDX,0xA` 加無號 `MUL EDX` 乘上每筆大小（編譯器對乘常數產生 IMUL）。預設建置是 `#pragma aux fd2_get_enemy_data_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳 `&data_fd2_battle_enemy_data_table[idx]`。table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴呼叫者這些暫存器不保存，組語版只改 EAX、EDX。四個呼叫者都以有號的 `CMP …,0x44`／`JL` 擋掉小於 `UNIT_ID_BASE` 的角色編號，再 `SUB EAX,0x44`、`PUSH EAX`，CALL 後 `ADD ESP,4` 清除（0x10D99-0x10DB1、0x1C8A7-0x1C8B9、0x1EFDF-0x1EFED、0x2A216-0x2A224）；回傳的位址只依 `enemy_data` 的版面讀取（0x10DB4 `MOVZX EDX,word ptr [EAX+2]` 等 +0～+8，以及 0x1C8BC 的 +9），所以回傳型別是 `const enemy_data *`。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e502-0004e512 | src/table/table.c:71, 78-82 | 行為相同 | 0x4E502 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `int idx`）；0x4E505 令 EDX=0xA（`enemy_data` 的 10 byte），0x4E50A `MUL EDX` 只留下乘積的低 32 位元在 EAX（高位進 EDX 隨即被覆寫），與 C 版以 `sizeof(enemy_data)` 索引的 32 位元乘法結果相同，號性不影響低 32 位元；0x4E50C `LEA EDX,[0x61AF9]` 取 `data_fd2_battle_enemy_data_table` 的位址（fixup 指向 0x61AF9），0x4E512 `ADD EAX,EDX` 加上表的位址。兩者都不檢查範圍，呼叫者也只擋下限 |
| 0004e514-0004e515 | src/table/table.c:83-92 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上（不帶 n，參數由呼叫者清除）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
