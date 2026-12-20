# fd2_get_char_growth_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e4d1-0004e4d2 | src/table/table.c:63-103, 113-119；src/include/table.h:455-456 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，入口直接是 `PUSH EBP`，`MOV EBP,ESP` 編碼為 8B EC、`ADD EAX,EDX` 編碼為 03 C2。預設建置是 `#pragma aux fd2_get_char_growth_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳 `&data_fd2_battle_character_growth_table[idx]`。原版改寫 EAX、EDX 而不保存（0x4E4DC 乘積的高位、0x4E4DE 表位址），table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 涵蓋兩者。4 個呼叫點（0x10E3A、0x112E2、0x1E2FD、0x3162A）傳的都是形態編號：0x1E2F8-0x1E2FD 與 0x31625-0x3162A 推入 `runtime_char` 的 `form_id`，0x112DE-0x112E2 推入角色編號參數，0x10E36-0x10E3A 推入在 0x10D99 已確認小於 `UNIT_ID_BASE` 的角色編號；呼叫者只讀回傳的那筆，回傳型別 `const character_growth *` 只影響 C 的寫法。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e4d4-0004e4e4 | src/table/table.c:97, 104-108 | 行為相同 | 0x4E4D4 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `int idx`），0x4E4D7 `MOV EDX,0xB`、0x4E4DC `MUL EDX` 乘上一筆 `character_growth` 的大小 11（`ASSERT_SIZE(character_growth, 11)`），只取低 32 位元；0x4E4DE `LEA EDX,[0x620A1]` 取 `data_fd2_battle_character_growth_table` 的位址（fixup 指向 0x620A1），0x4E4E4 `ADD EAX,EDX` 得到該筆位址。C 版對 `const character_growth` 陣列取址，同樣是表位址加 11 × idx 的低 32 位元。兩者都不檢查範圍 |
| 0004e4e6-0004e4e7 | src/table/table.c:109-111, 114-117 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上，呼叫者清除參數（例如 0x1E302 `ADD ESP,4`）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
