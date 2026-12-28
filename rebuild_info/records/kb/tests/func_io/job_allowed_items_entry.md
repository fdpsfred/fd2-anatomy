# tests/func_io/job_allowed_items_entry.md

判斷者：agent
commit：bbdde31aa

## L3-3 1:8de40595221e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳職業 `job_id` 那一列的位址；各指令的位址 | ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry；ghidra 0x6188A data_fd2_battle_job_allowed_items_table；src src/table/table.c:573-576 fd2_get_job_allowed_items_table_entry | 修改 | 補上讀參數的 0x4E541，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry | 修改 | 原寫「表是唯讀的，輸入只有參數，取自 CH01 待命快照」；參數值由規格寫出，不是取自快照，而函式根本不讀表的內容 |

## L5-5 1:3f4fe1a64f85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；唯一的呼叫者以 `MOVZX` 讀出 `job_id` 後推入堆疊 | ghidra 0x1C1E2-0x1C1E8 fd2_check_job_can_equip_item；src src/ui_menu/status.c:99-100 fd2_check_job_can_equip_item | 保留 | |
| 表有 29 列；案例取第一、第二、中間兩列與最後一列 | ghidra 0x6188A data_fd2_battle_job_allowed_items_table；src src/include/table.h:434；repo tests/func_io/job_allowed_items_entry.md:12-21 | 修改 | 補上表的列數，看得出 0x1C 是最後一列；五個編號原來就正確 |
| 沒有分支，只有一條路徑 | ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry | 保留 | |

## L7-7 1:d8c86c4f3e76

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 7 × `job_id` | repo tools/func_io/func_io.py:433-441,624-635；ghidra 0x4E544-0x4E551 fd2_get_job_allowed_items_table_entry | 修改 | 補上位移的算法，其餘不變 |

## L9-22 14:d59032ca7b23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、五個案例各以 0、1、14、15、28 呼叫一次 | repo tools/func_io/func_io.py:121-255；ghidra 0x4E541 fd2_get_job_allowed_items_table_entry | 保留 | |
