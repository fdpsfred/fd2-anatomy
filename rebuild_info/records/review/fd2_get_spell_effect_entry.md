# fd2_get_spell_effect_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e516-0004e517 | src/table/table.c:23-86；src/include/table.h:449-450 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC，以 `MOV EDX,7` 加無號 `MUL EDX` 乘上每筆大小（編譯器對乘常數產生 IMUL），表的位址以 `LEA EDX` 載入後 `ADD EAX,EDX`（03 C2）相加。預設建置是 `#pragma aux fd2_get_spell_effect_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳 `&data_fd2_battle_spell_effect_table[spell_id]`。table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴呼叫者這些暫存器不保存，組語版只改 EAX、EDX。11 個呼叫者都推入法術編號（法術清單的 byte：0x1CF7A、0x1D16C、0x1D693、0x15A29；`data_fd2_battle_ai_best_spell_id`：0x14FBA、0x15321；參數或暫存器：0x15938、0x15B8E、0x1C797、0x1C8F8、0x1CA94），CALL 後 `ADD ESP,4` 清除；回傳的位址只依 `spell_effect` 的版面讀取（例如 0x1C904 `MOVSX EAX,word ptr [EAX]` 的 +0、0x1D6A0 `MOVZX EAX,byte ptr [EAX+5]` 的 +5），所以回傳型別是 `const spell_effect *`。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e519-0004e529 | src/table/table.c:64, 71-75 | 行為相同 | 0x4E519 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `int spell_id`）；0x4E51C 令 EDX=7（`spell_effect` 的 7 byte），0x4E521 `MUL EDX` 只留下乘積的低 32 位元在 EAX（高位進 EDX 隨即被覆寫），與 C 版以 `sizeof(spell_effect)` 索引的 32 位元乘法結果相同，號性不影響低 32 位元；0x4E523 `LEA EDX,[0x619FD]` 取 `data_fd2_battle_spell_effect_table` 的位址（fixup 指向 0x619FD），0x4E529 `ADD EAX,EDX` 加上表的位址。不檢查範圍 |
| 0004e52b-0004e52c | src/table/table.c:76-85 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上（不帶 n，參數由呼叫者清除）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
