# 角色成長表查表

`fd2_get_char_growth_entry(idx)`（`src/table/table.c`）回傳成長表 `data_fd2_battle_character_growth_table` 第 `idx` 筆 `character_growth` 的位址（0x4E4D7 `MOV EDX,0xB`、0x4E4DC `MUL EDX`、0x4E4DE `LEA EDX,[0x620A1]`、0x4E4E4 `ADD EAX,EDX`）。表是唯讀的，輸入只有參數，取自 CH01 待命快照（遊戲的真實狀態，表的內容與原版相同）。

沒有緩衝區。參數是呼叫者實際會傳的形態編號（4 個呼叫點 0x10E3A、0x112E2、0x1E2FD、0x3162A 都推入形態編號 0x00～0x43）：第一個角色 0、一般角色 5、未轉職角色的最後一個 0x1F、轉職後形態的第一個 0x20 與最後一個 0x43，每個一個案例；本體沒有分支，只有一條路徑，全部涵蓋。

回傳值是指向成長表的指標，以 `returns ... pointer` 比「名稱加位移」的記號：兩邊都指向成長表的同一位移才算相等。

```funcio
snapshot idle 1
returns fd2_get_char_growth_entry pointer
case form_00
call fd2_get_char_growth_entry 0
case form_05
call fd2_get_char_growth_entry 5
case form_1f
call fd2_get_char_growth_entry 31
case form_20
call fd2_get_char_growth_entry 32
case form_43
call fd2_get_char_growth_entry 67
```
