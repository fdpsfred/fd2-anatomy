# 角色基礎表查表

`fd2_get_char_base_entry(idx)`（`src/table/table.c`）回傳 `data_fd2_battle_character_base_table` 第 `idx` 筆的位址（0x4E4EE `MOV EDX,0x18`、0x4E4F3 `MUL EDX`、0x4E4F5 `LEA EDX,[0x61DA1]`、0x4E4FB `ADD EAX,EDX`）。表是唯讀的，輸入只有參數，取自 CH01 待命快照（遊戲的真實狀態，表的內容與原版相同）。

沒有緩衝區。參數是 char_id，兩個呼叫者 `fd2_init_runtime_char_for_battle`（0x10E2C）與 `fd2_init_runtime_char_from_base_growth`（0x112D2）都只推入一個堆疊值；案例取表的第一筆、第二筆、中間兩筆與最後一筆（0、1、0x0F、0x10、0x1F）；本體沒有分支，只有一條路徑，全部涵蓋。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向角色基礎表的同一位移才算相等。

```funcio
snapshot idle 1
returns fd2_get_char_base_entry pointer
case first
call fd2_get_char_base_entry 0
case second
call fd2_get_char_base_entry 1
case mid_low
call fd2_get_char_base_entry 15
case mid_high
call fd2_get_char_base_entry 16
case last
call fd2_get_char_base_entry 31
```
