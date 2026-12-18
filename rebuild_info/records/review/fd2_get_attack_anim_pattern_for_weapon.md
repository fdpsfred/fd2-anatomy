# fd2_get_attack_anim_pattern_for_weapon

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e52d-0004e52e | src/table/table.c:115-168；src/include/table.h:463-464 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，`MOV EBP,ESP` 編碼為 8B EC，0x4E530 起改寫 EBX 而不保存。預設建置是 `#pragma aux fd2_get_attack_anim_pattern_for_weapon_body` 的內嵌組語（`value [eax]`、`modify [eax ebx]`），`#pragma off (check_stack)` 下的函式定義只 `return` 這一段；`FD2_PORTABLE_C` 的 C 版直接回傳表的元素。table.h 的原型以 `#pragma aux ... modify [eax ebx ecx edx]` 告訴呼叫者 EBX 不保存，C 版與組語版都不保存 EBX；唯一呼叫者 `fd2_animate_attack_hit_sequence` 在 0x1E9DF 先以 LEA 覆寫 EBX 才讀它。回傳型別是 `const attack_anim_script *`（請求第 43 則）：呼叫者把回傳值存進 EDI（0x1E9D1），讀 +0 當步數（0x1E9D3）、`[EDI+n*2+1]` 當精靈（0x1EA63）、`[EDI+n*2+2]` 當音效（0x1EAB5），正是 `step_count` 與 `steps[n]` 的兩個欄位；指標寬度不變，型別只影響 C 的寫法。參數是武器 `item_effect` 的 `type`（呼叫者 0x1E9C5 以 MOVZX 讀 `fd2_get_item_effect_entry` 回傳的那筆的 +0），第 1 階段後續事項第 190、336 則說的「+1」已不成立：src/ 的 `fd2_get_item_effect_entry` 回傳 `&table[item_id]`、呼叫者寫 `weapon_entry->type`。組語逐條比對與 fndiff 對原版 7 條指令全部相同。這一段 `PUSH EBP`／`MOV EBP,ESP` 建立框架 |
| 0004e530-0004e536 | src/table/table.c:148, 155-157 | 行為相同 | 0x4E530 以 32 位元 `MOV EBX,[EBP+8]` 讀整個堆疊參數（C 版 `int weapon_type`），0x4E533 `SHL EBX,2` 乘上指標大小，0x4E536 `MOV EAX,[EBX+0x61955]` 讀 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 的元素（fixup 指向 0x61955）；C 版 `table[weapon_type]` 對 `const attack_anim_script *const` 陣列索引，同樣乘 4。兩者都不檢查範圍。表全程式只有這一處讀取、沒有寫入，宣告成 const，21 個初值是腳本池 `data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b` 的 +0、+13、+26、+39、+56、+73 以 `&pool[N]` 轉型，與原版表的 dword 一一相同 |
| 0004e53c-0004e53d | src/table/table.c:158-160, 163-166 | 行為相同 | `POP EBP` 恢復框架，`RET` 由編譯器在函式定義結尾補上，呼叫者清除參數（0x1E9CE `ADD ESP,4`）；回傳值在 EAX。沒有全域寫入、I/O 或亂數 |
