# 移動消耗表查表的逐次呼叫計數

`fd2_get_movement_cost_table_for_job(job_id)`（`src/table/table.c`）以職業編號為索引，回傳 `data_fd2_battle_movement_cost_table` 中該列的位址。本體是沒有分支的直線碼（0x4E555-0x4E56B：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,0x14`、`MUL EDX`、`LEA EDX,[0x61646]`、`ADD EAX,EDX`、`POP EBP`、`RET`），執行的指令與參數的值、記憶體內容都無關。

不讀會隨遊戲狀態改變的資料（只算位址，不讀表），所以只用一張快照。驅動以表的第一列與呼叫者借用的幾個職業、最後一列（0、1、0x10、0x13、0x1C）各直接呼叫一次。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_movement_cost_table_for_job` | `arg0:x` | 參數只在 0x4E558 讀入 EAX、0x4E560 乘上 0x14、0x4E568 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_movement_cost_table_for_job 0
call fd2_get_movement_cost_table_for_job 1
call fd2_get_movement_cost_table_for_job 16
call fd2_get_movement_cost_table_for_job 19
call fd2_get_movement_cost_table_for_job 28
track fd2_get_movement_cost_table_for_job arg0:x
```
