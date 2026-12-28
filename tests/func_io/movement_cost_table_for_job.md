# 移動消耗表查表

`fd2_get_movement_cost_table_for_job(job_id)`（`src/table/table.c`）回傳 `data_fd2_battle_movement_cost_table` 第 `job_id` 列的位址，每列 20 bytes（0x4E558 讀參數、0x4E55B `MOV EDX,0x14`、0x4E560 `MUL EDX`、0x4E562 `LEA EDX,[0x61646]`、0x4E568 `ADD EAX,EDX`）。函式只算位址，不讀表的內容，也不讀其他遊戲資料；結果只取決於參數，所以只用 CH01 待命一張快照。

沒有緩衝區。參數是職業編號，原版的 8 個呼叫點傳入的值有兩種：

- 單位自己的 `job_id`，5 處（0x116DC、0x1417B、0x142ED、0x14BDB、0x18908）。這幾處在特定條件下改傳別的職業，借用它的列：飛行單位用 `JOB_DRAGON_KNIGHT`（0x13），達克塞用 `JOB_SWORDSMAN`（1；0x116C4、0x14175、0x14BD5）或 `JOB_GLADIATOR`（0x10；0x18902）。0x142ED 只有飛行這一種替換。
- 固定的 `JOB_NONE`（0），3 處（0x14854、0x1569B、0x159A7）。

案例取上述四個由程式指定的職業與表的最後一列（0x1C，全表 29 列）；案例 `dragon` 就是 `JOB_NONE` 那一列。本體沒有分支，只有一條路徑，全部涵蓋。函式不檢查參數的範圍。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向移動消耗表的同一位移（第 `job_id` 列是 +20 × `job_id`）才算相等。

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
