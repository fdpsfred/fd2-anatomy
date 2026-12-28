# tests/timing/movement_cost_table_for_job.md

判斷者：agent
commit：e666b1f62

## L3-3 1:1079b61ad37e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳移動消耗表第 `job_id` 列的位址，每列 20 bytes | src src/table/table.c:632-657 fd2_get_movement_cost_table_for_job；ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job；ghidra 0x61646 data_fd2_battle_movement_cost_table | 修改 | 補上每列的大小；其餘只改語句 |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job | 保留 | |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:d2799da1f65f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E558, 0x4E562 fd2_get_movement_cost_table_for_job | 修改 | 原寫「不讀會隨遊戲狀態改變的資料」；改為寫明讀的是參數，表只用 LEA 取位址 |
| 參數 0、1、0x10、0x13 是呼叫者的程式碼會指定的四個職業 | ghidra 0x14852, 0x15699, 0x159A5, 0x116C4, 0x14175, 0x14BD5, 0x18902, 0x116D6, 0x14167, 0x142E1, 0x14BC7, 0x188F2；src src/include/common.h:534-554 job_id | 修改 | 原寫「表的第一列與呼叫者借用的幾個職業」，沒有說 0 也是呼叫者固定傳入的值；補上職業名稱 |
| 0x1C 是表的最後一列 | ghidra 0x61646-0x61889 data_fd2_battle_movement_cost_table；ghidra 0x6188A data_fd2_battle_job_allowed_items_table；src src/include/common.h:572 | 保留 | |
| 各呼叫點在什麼條件下傳入哪個職業 | repo tests/func_io/movement_cost_table_for_job.md | 改成連結 | 原文沒有寫呼叫者的條件；正本已有逐一的位址，這裡只加連結 |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job | 保留 | |

## L7-11 4:e2b4c51aafb6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tools/timing/spec.md；repo tests/timing/movement_cost_table_for_job.md | 保留 | |
| 參數在 0x4E558 讀入、0x4E560 乘以 0x14、0x4E568 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E558, 0x4E560, 0x4E568 fd2_get_movement_cost_table_for_job | 保留 | |

## L13-21 9:59faec12883b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照一張，五個驅動呼叫依序傳入 0、1、16、19、28（與正文的 0、1、0x10、0x13、0x1C 相同），只追蹤這個函式、指紋 `arg0:x` | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：快照 idle 第 1 章、5 個呼叫、追蹤函式與指紋都相符 | 保留 | |
