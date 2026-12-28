# tests/func_io/movement_cost_table_for_job.md

判斷者：agent
commit：f5f5542b4

## L3-3 1:19788b3dde31

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳移動消耗表第 `job_id` 列的位址，每列 20 bytes；各指令的位址 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job；ghidra 0x61646 data_fd2_battle_movement_cost_table；src src/table/table.c:632-637 fd2_get_movement_cost_table_for_job | 修改 | 補上函式的位址、讀參數的 0x4E558 與每列的大小，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job | 修改 | 原寫「表是唯讀的，輸入只有參數，取自 CH01 待命快照（表的內容與原版相同）」；參數由規格寫出，不是取自快照，函式也不讀表的內容，所以表的內容與這份規格無關 |

## L5-8 3:45a7a0f5085e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；參數是職業編號；原版有 8 個呼叫點 | ghidra 0x4E555 fd2_get_movement_cost_table_for_job；run Ghidra 的交叉參照：0x116DC、0x1417B、0x142ED、0x14854、0x14BDB、0x1569B、0x159A7、0x18908，共 8 筆，都是 CALL | 保留 | |
| 5 處傳單位自己的 `job_id`，飛行單位改用 `JOB_DRAGON_KNIGHT`，達克塞改用 `JOB_SWORDSMAN` 或 `JOB_GLADIATOR`；0x142ED 只有飛行這一種替換 | ghidra 0x116B6-0x116DC, 0x14152-0x1417B, 0x142CC-0x142ED, 0x14BB6-0x14BDB, 0x188E0-0x18908；src src/include/common.h:535-554；src src/include/common.h:441 | 修改 | 原文只列出借用的職業，沒有寫哪幾處、在什麼條件下借用；補上條件與位址 |
| 3 處固定傳 `JOB_NONE` | ghidra 0x14852-0x14854, 0x15699-0x1569B, 0x159A5-0x159A7；src src/include/common.h:535 | 修改 | 原文把 `JOB_NONE` 也算成單位借用別的職業的列；這三處直接推入常數 0，與單位的職業無關 |

## L10-10 1:b7be9b9053e3

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 案例取四個由程式指定的職業與最後一列 0x1C，全表 29 列 | ghidra 0x61646 data_fd2_battle_movement_cost_table；ghidra 0x6188A data_fd2_battle_job_allowed_items_table；src src/include/common.h:572；run 以 `func_io.parse_spec` 解析規格區塊：5 個案例，參數依序是 0、1、16、19、28 | 保留 | |
| 沒有分支，只有一條路徑；不檢查參數的範圍 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job | 修改 | 前半原來就正確；補上不檢查範圍 |

## L12-12 1:e38719904620

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 20 × `job_id` | repo tools/func_io/func_io.py:433-441,624-635；ghidra 0x4E55B-0x4E568 fd2_get_movement_cost_table_for_job | 修改 | 前半原來就正確；補上位移的算法 |

## L14-27 14:15171344193c

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、五個案例各呼叫一次；參數 0 的案例名稱是 `none` | repo tools/func_io/func_io.py:121-255；src src/include/common.h:535；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：五個案例回傳的位址依序是表的 +0、+0x14、+0x140、+0x17C、+0x230 | 修改 | 參數 0（`JOB_NONE`）的案例原來叫 `dragon`，容易誤認為龍騎士 |
