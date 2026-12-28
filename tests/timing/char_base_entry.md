# 角色基礎表查表的逐次呼叫計數

`fd2_get_char_base_entry(idx)`（`src/table/table.c`）以 char_id 為索引，回傳 `data_fd2_battle_character_base_table` 中該筆 24 byte `character_base` 的位址。本體是沒有分支的直線碼（0x4E4E8-0x4E4FE：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,0x18`、`MUL EDX`、`LEA EDX,[0x61DA1]`、`ADD EAX,EDX`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數，不讀遊戲狀態，也不讀表的內容，所以只用一張快照。驅動以表（32 筆）的第一筆、第二筆、中間兩筆與最後一筆（索引 0、1、0x0F、0x10、0x1F）各直接呼叫一次。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_char_base_entry` | `arg0:x` | 參數只在 0x4E4EB 讀入 EAX、0x4E4F3 乘上 0x18、0x4E4FB 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_char_base_entry 0
call fd2_get_char_base_entry 1
call fd2_get_char_base_entry 15
call fd2_get_char_base_entry 16
call fd2_get_char_base_entry 31
track fd2_get_char_base_entry arg0:x
```
