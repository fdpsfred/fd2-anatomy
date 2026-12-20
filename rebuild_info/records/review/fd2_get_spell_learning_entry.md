# fd2_get_spell_learning_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e4a2-0004e4a3 | src/table/table.c:89-143；src/include/table.h:459-460 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC，以 `MOV EDX,0xC` 加無號 `MUL EDX` 乘上每筆大小（編譯器對乘常數產生 IMUL）。預設建置是 `#pragma aux fd2_get_spell_learning_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳 `&data_fd2_battle_spell_learning_table[idx]`。table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴呼叫者這些暫存器不保存，組語版只改 EAX、EDX；唯一呼叫者 `fd2_process_xp_and_level_up_for_char` 在 0x1E4EA `ADD ESP,4` 清除參數、0x1E4ED 把回傳值存進 EDI，之後以 `MOV EAX,EBX` 接 `[EDI+EAX*2]` 與 `[EDI+EAX*2+1]` 逐 byte 讀配對的等級與法術編號（0x1E374-0x1E376、0x1E382-0x1E384），所以回傳型別維持 `uint8 *`。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e4a5-0004e4b5 | src/table/table.c:120, 128-132 | 行為相同 | 0x4E4A5 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `int idx`；呼叫者在 0x1E4D5 以 MOVZX 讀成長表項目的 `spell_learning_idx`，等於 `SPELL_LEARNING_IDX_NONE` 時不呼叫）；0x4E4A8 令 EDX=0xC（`spell_learning_entry` 的 12 byte），0x4E4AD `MUL EDX` 只留下乘積的低 32 位元在 EAX（高位進 EDX 隨即被覆寫），與 C 版以 `sizeof(spell_learning_entry)` 索引的 32 位元乘法結果相同，號性不影響低 32 位元；0x4E4AF `LEA EDX,[0x626B3]` 取 `data_fd2_battle_spell_learning_table` 的位址（fixup 指向 0x626B3），0x4E4B5 `ADD EAX,EDX` 加上表的位址。兩者都不檢查範圍 |
| 0004e4b7-0004e4b8 | src/table/table.c:133-141 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上（不帶 n，參數由呼叫者清除）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
