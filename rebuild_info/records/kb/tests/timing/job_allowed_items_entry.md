# tests/timing/job_allowed_items_entry.md

判斷者：agent
commit：8918a0ed0

## L3-3 1:b9bf004b6ba2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳職業 `job_id` 那一列的位址，每列 7 bytes | src src/table/table.c:573-576 fd2_get_job_allowed_items_table_entry；ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry；ghidra 0x6188A data_fd2_battle_job_allowed_items_table | 修改 | 補上每列 7 bytes，看得出 `MOV EDX,0x7` 的 7 是列的大小；其餘只改語句 |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry | 保留 | |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:a81b1b2442b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E541, 0x4E54B fd2_get_job_allowed_items_table_entry | 修改 | 原寫「不讀會隨遊戲狀態改變的資料（只算位址，不讀表）」；改為寫明讀的是參數，表只用 LEA 取位址 |
| 表有 29 列，驅動取第一列、第二列、中間兩列與最後一列 | ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table；src src/table/btltab3.c:422-452 data_fd2_battle_job_allowed_items_table；repo tests/timing/job_allowed_items_entry.md | 修改 | 補上表的列數，看得出 0x1C 是最後一列；五個編號原來就正確 |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry | 保留 | |

## L7-11 4:d0b0cc9eafb2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tools/timing/spec.md；repo tests/timing/job_allowed_items_entry.md | 保留 | |
| 參數在 0x4E541 讀入、0x4E549 乘以 7、0x4E551 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E541, 0x4E549, 0x4E551 fd2_get_job_allowed_items_table_entry | 修改 | 只改語句：刪掉「只在」，因為後面列的是三個位置；位址不變 |

## L13-21 9:b0b69b4553d9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照一張，五個驅動呼叫依序傳入 0、1、14、15、28（與正文的 0、1、0x0E、0x0F、0x1C 相同），只追蹤這個函式、指紋 `arg0:x` | repo tools/timing/timing.py:313-410；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：快照 idle 第 1 章、5 個呼叫、追蹤函式與指紋都相符 | 保留 | |
