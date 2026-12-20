# 職業可裝備道具表查表

`fd2_get_job_allowed_items_table_entry(job_id)`（`src/table/table.c`）回傳 `data_fd2_battle_job_allowed_items_table` 第 `job_id` 列的位址（0x4E544 `MOV EDX,0x7`、0x4E549 `MUL EDX`、0x4E54B `LEA EDX,[0x6188A]`、0x4E551 `ADD EAX,EDX`）。表是唯讀的，輸入只有參數，取自 CH01 待命快照（遊戲的真實狀態，表的內容與原版相同）。

沒有緩衝區。參數是職業編號，唯一的呼叫者 `fd2_check_job_can_equip_item` 以 MOVZX 讀出角色的 `job_id`（0x1C1E2）後推入一個堆疊值；案例取表的第一列、第二列、中間兩列與最後一列（0、1、0x0E、0x0F、0x1C）；本體沒有分支，只有一條路徑，全部涵蓋。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向職業可裝備道具表的同一位移才算相等。

```funcio
snapshot idle 1
returns fd2_get_job_allowed_items_table_entry pointer
case first
call fd2_get_job_allowed_items_table_entry 0
case second
call fd2_get_job_allowed_items_table_entry 1
case mid_low
call fd2_get_job_allowed_items_table_entry 14
case mid_high
call fd2_get_job_allowed_items_table_entry 15
case last
call fd2_get_job_allowed_items_table_entry 28
```
