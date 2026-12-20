# 職業可裝備道具表查表的逐次呼叫計數

`fd2_get_job_allowed_items_table_entry(job_id)`（`src/table/table.c`）以職業編號為索引，回傳 `data_fd2_battle_job_allowed_items_table` 中該列的位址。本體是沒有分支的直線碼（0x4E53E-0x4E554：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,0x7`、`MUL EDX`、`LEA EDX,[0x6188A]`、`ADD EAX,EDX`、`POP EBP`、`RET`），執行的指令與參數的值、記憶體內容都無關。

不讀會隨遊戲狀態改變的資料（只算位址，不讀表），所以只用一張快照。驅動以表的第一列、第二列、中間兩列與最後一列（職業編號 0、1、0x0E、0x0F、0x1C）各直接呼叫一次。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_job_allowed_items_table_entry` | `arg0:x` | 參數只在 0x4E541 讀入 EAX、0x4E549 乘上 7、0x4E551 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_job_allowed_items_table_entry 0
call fd2_get_job_allowed_items_table_entry 1
call fd2_get_job_allowed_items_table_entry 14
call fd2_get_job_allowed_items_table_entry 15
call fd2_get_job_allowed_items_table_entry 28
track fd2_get_job_allowed_items_table_entry arg0:x
```
