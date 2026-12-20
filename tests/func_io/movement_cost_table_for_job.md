# 移動消耗表查表

`fd2_get_movement_cost_table_for_job(job_id)`（`src/table/table.c`）回傳 `data_fd2_battle_movement_cost_table` 第 `job_id` 列的位址（0x4E55B `MOV EDX,0x14`、0x4E560 `MUL EDX`、0x4E562 `LEA EDX,[0x61646]`、0x4E568 `ADD EAX,EDX`）。表是唯讀的，輸入只有參數，取自 CH01 待命快照（遊戲的真實狀態，表的內容與原版相同）。

沒有緩衝區。參數是職業編號，8 個呼叫者都只推入一個堆疊值：單位的 `job_id`，或借用別的職業的列時推入的 `JOB_SWORDSMAN`（1）、`JOB_GLADIATOR`（0x10）、`JOB_DRAGON_KNIGHT`（0x13）、`JOB_DRAGON`（0）。案例取這四個職業與表的最後一列（0x1C）；本體沒有分支，只有一條路徑，全部涵蓋。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向移動消耗表的同一位移才算相等。

```funcio
snapshot idle 1
returns fd2_get_movement_cost_table_for_job pointer
case dragon
call fd2_get_movement_cost_table_for_job 0
case swordsman
call fd2_get_movement_cost_table_for_job 1
case gladiator
call fd2_get_movement_cost_table_for_job 16
case dragon_knight
call fd2_get_movement_cost_table_for_job 19
case last
call fd2_get_movement_cost_table_for_job 28
```
