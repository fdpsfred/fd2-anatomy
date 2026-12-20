# fd2_get_class_promotion_data_entry

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e48d-0004e48e | src/table/table.c:101-156；src/include/table.h:461-462 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC、`ADD EAX,EDX` 編碼為 03 C2，0x4E498 起改寫 EDX 而不保存。預設建置是 `#pragma aux fd2_get_class_promotion_data_entry_body` 的內嵌組語（`value [eax]`、`modify [eax edx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳表元素的位址。table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴呼叫者 EAX、EDX 不保存。回傳型別是 `const class_promotion_data_entry *`（請求第 45 則）：三個呼叫者只讀回傳位址的 +0 `job_id`（0x31571 寫進 `runtime_char.job_id`、0x31128 加 0x96 當職業名稱的文字頁）或 +1 `mv_bonus`（0x31708），正是一筆 2 byte 記錄的兩個欄位；指標寬度不變，型別只影響 C 的寫法，呼叫者不再需要轉型。參數是轉職後的形態 `form_id`：0x31565 推入的 [ESP+0x40] 在 0x31576-0x3157A 以低 byte 寫進 `runtime_char.form_id`，0x316FB 直接推入 `runtime_char.form_id`，0x310F8-0x31107 推入候選目標形態陣列的 byte。組語逐條比對與 fndiff 對原版 9 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e490-0004e49e | src/table/table.c:134, 141-145 | 行為相同 | 0x4E490 以 32 位元 `MOV EAX,[EBP+8]` 讀整個堆疊參數（C 版 `int form_id`），0x4E493 `SUB EAX,0x20` 減 `PROMOTED_FORM_BASE`，0x4E496 `SHL EAX,1` 乘上記錄大小 2，0x4E498 `LEA EDX,[0x615FE]` 取 `data_fd2_battle_class_promotion_data_table` 的位址（組語版寫 `lea edx,dword ptr <表>`，fixup 指向 0x615FE），0x4E49E `ADD EAX,EDX` 得到記錄位址；C 版 `&table[form_id - PROMOTED_FORM_BASE]` 對 `const class_promotion_data_entry` 陣列取址，同樣乘 2、模 2^32 環繞。兩者都不檢查範圍。表全程式只有 0x4E498 這一處取址、沒有寫入，宣告成 const |
| 0004e4a0-0004e4a1 | src/table/table.c:146-148, 151-154 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上，呼叫者清除參數（0x3110C、0x3156E、0x31705 `ADD ESP,4`）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
