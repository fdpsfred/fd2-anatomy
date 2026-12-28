# 移動消耗表查表的逐次呼叫計數

`fd2_get_movement_cost_table_for_job(job_id)`（`src/table/table.c`）回傳移動消耗表 `data_fd2_battle_movement_cost_table` 中第 `job_id` 列的位址，每列 20 bytes。本體是沒有分支的直線碼（0x4E555-0x4E56B：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,0x14`、`MUL EDX`、`LEA EDX,[0x61646]`、`ADD EAX,EDX`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照。驅動直接呼叫函式五次：參數 0、1、0x10、0x13 是呼叫者的程式碼會指定的四個職業（`JOB_NONE`、`JOB_SWORDSMAN`、`JOB_GLADIATOR`、`JOB_DRAGON_KNIGHT`），0 同時是表的第一列；0x1C 是表的最後一列。各呼叫點在什麼條件下傳入哪個職業，見 [`tests/func_io/movement_cost_table_for_job.md`](../func_io/movement_cost_table_for_job.md)。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_movement_cost_table_for_job` | `arg0:x` | 參數在 0x4E558 讀入 EAX、0x4E560 乘以 0x14、0x4E568 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_movement_cost_table_for_job 0
call fd2_get_movement_cost_table_for_job 1
call fd2_get_movement_cost_table_for_job 16
call fd2_get_movement_cost_table_for_job 19
call fd2_get_movement_cost_table_for_job 28
track fd2_get_movement_cost_table_for_job arg0:x
```
