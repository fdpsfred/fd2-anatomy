# tests/timing/char_base_entry.md

判斷者：agent
commit：f5f5542b4

## L3-3 1:acd300575147

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，以 char_id 為索引，回傳角色基礎表中該筆的位址 | src src/table/table.c:242-245 fd2_get_char_base_entry；ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry；ghidra 0x10E28-0x10E2C fd2_init_runtime_char_for_battle；ghidra 0x112CE-0x112D2 fd2_init_runtime_char_from_base_growth | 保留 | |
| 一筆 `character_base` 是 24 byte | ghidra 0x4E4EE fd2_get_char_base_entry；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table | 修改 | 新增；原來沒有寫一筆的大小。乘數 0x18；表長 0x300 ÷ 24 = 32，沒有餘數 |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry | 保留 | 逐條對照過 |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:ee34deb63760

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E4EB, 0x4E4F5 fd2_get_char_base_entry | 修改 | 原寫「不讀會隨遊戲狀態改變的資料（只算位址，不讀表）」；改成直接寫明讀了什麼（0x4E4EB 讀堆疊上的參數）、沒有讀什麼（0x4E4F5 是 LEA，只取表的位址） |
| 驅動是第一筆、第二筆、中間兩筆與最後一筆，各一次 | src src/include/table.h:411；ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x620A1 data_fd2_battle_character_growth_table；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格成功，`call` 行的參數依序是 0、1、15、16、31 | 修改 | 數值沒有變；補上表共 32 筆，看得出中間與最後是哪幾筆 |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry | 保留 | |

## L7-11 4:561ed764f920

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/char_base_entry.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E4EB 讀入 EAX、0x4E4F3 乘上 0x18、0x4E4FB 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E4EB, 0x4E4F3, 0x4E4FB fd2_get_char_base_entry | 保留 | |

## L13-21 9:8591a19f0493

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L14：CH01 待命快照一張 | repo tools/timing/spec.md；run `parse_spec` 讀出的起始快照是 idle 第 1 章 | 保留 | |
| L15-19：五個驅動呼叫，索引與正文相同 | run `parse_spec` 讀出的呼叫參數是 0、1、15、16、31 | 保留 | |
| L20：追蹤 `fd2_get_char_base_entry` | run `parse_spec` 讀出的追蹤函式只有它，指紋 `arg0:x` | 保留 | |
