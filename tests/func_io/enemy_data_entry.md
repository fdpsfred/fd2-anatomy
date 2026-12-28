# 敵方資料表查表

`fd2_get_enemy_data_entry(idx)`（`src/table/table.c`）回傳 `data_fd2_battle_enemy_data_table` 第 `idx` 筆的位址（0x4E502 讀參數、0x4E505 `MOV EDX,0xA`、0x4E50A `MUL EDX`、0x4E50C `LEA EDX,[0x61AF9]`、0x4E512 `ADD EAX,EDX`）。函式只算位址，不讀表的內容，也不讀其他遊戲資料；結果只取決於參數，所以只用 CH01 待命一張快照。

沒有緩衝區。參數是表的全部 68 個索引（0～67），每個一個案例；本體沒有分支，只有一條路徑，全部涵蓋。原版的四個呼叫者都先以有號的 `CMP …,0x44`／`JL` 略過小於 `UNIT_ID_BASE`（0x44）的編號，再傳編號減 `UNIT_ID_BASE`：0x10D99-0x10DAC 用出場紀錄的 `char_id`，0x1C8A7-0x1C8B4、0x1EFDF-0x1EFE8、0x2A216-0x2A21F 用單位的 `form_id`。呼叫者與函式都不檢查上限。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向敵方資料表的同一位移（第 `idx` 筆是 +10 × `idx`）才算相等。

```funcio
snapshot idle 1
returns fd2_get_enemy_data_entry pointer
case idx0
call fd2_get_enemy_data_entry 0
case idx1
call fd2_get_enemy_data_entry 1
case idx2
call fd2_get_enemy_data_entry 2
case idx3
call fd2_get_enemy_data_entry 3
case idx4
call fd2_get_enemy_data_entry 4
case idx5
call fd2_get_enemy_data_entry 5
case idx6
call fd2_get_enemy_data_entry 6
case idx7
call fd2_get_enemy_data_entry 7
case idx8
call fd2_get_enemy_data_entry 8
case idx9
call fd2_get_enemy_data_entry 9
case idx10
call fd2_get_enemy_data_entry 10
case idx11
call fd2_get_enemy_data_entry 11
case idx12
call fd2_get_enemy_data_entry 12
case idx13
call fd2_get_enemy_data_entry 13
case idx14
call fd2_get_enemy_data_entry 14
case idx15
call fd2_get_enemy_data_entry 15
case idx16
call fd2_get_enemy_data_entry 16
case idx17
call fd2_get_enemy_data_entry 17
case idx18
call fd2_get_enemy_data_entry 18
case idx19
call fd2_get_enemy_data_entry 19
case idx20
call fd2_get_enemy_data_entry 20
case idx21
call fd2_get_enemy_data_entry 21
case idx22
call fd2_get_enemy_data_entry 22
case idx23
call fd2_get_enemy_data_entry 23
case idx24
call fd2_get_enemy_data_entry 24
case idx25
call fd2_get_enemy_data_entry 25
case idx26
call fd2_get_enemy_data_entry 26
case idx27
call fd2_get_enemy_data_entry 27
case idx28
call fd2_get_enemy_data_entry 28
case idx29
call fd2_get_enemy_data_entry 29
case idx30
call fd2_get_enemy_data_entry 30
case idx31
call fd2_get_enemy_data_entry 31
case idx32
call fd2_get_enemy_data_entry 32
case idx33
call fd2_get_enemy_data_entry 33
case idx34
call fd2_get_enemy_data_entry 34
case idx35
call fd2_get_enemy_data_entry 35
case idx36
call fd2_get_enemy_data_entry 36
case idx37
call fd2_get_enemy_data_entry 37
case idx38
call fd2_get_enemy_data_entry 38
case idx39
call fd2_get_enemy_data_entry 39
case idx40
call fd2_get_enemy_data_entry 40
case idx41
call fd2_get_enemy_data_entry 41
case idx42
call fd2_get_enemy_data_entry 42
case idx43
call fd2_get_enemy_data_entry 43
case idx44
call fd2_get_enemy_data_entry 44
case idx45
call fd2_get_enemy_data_entry 45
case idx46
call fd2_get_enemy_data_entry 46
case idx47
call fd2_get_enemy_data_entry 47
case idx48
call fd2_get_enemy_data_entry 48
case idx49
call fd2_get_enemy_data_entry 49
case idx50
call fd2_get_enemy_data_entry 50
case idx51
call fd2_get_enemy_data_entry 51
case idx52
call fd2_get_enemy_data_entry 52
case idx53
call fd2_get_enemy_data_entry 53
case idx54
call fd2_get_enemy_data_entry 54
case idx55
call fd2_get_enemy_data_entry 55
case idx56
call fd2_get_enemy_data_entry 56
case idx57
call fd2_get_enemy_data_entry 57
case idx58
call fd2_get_enemy_data_entry 58
case idx59
call fd2_get_enemy_data_entry 59
case idx60
call fd2_get_enemy_data_entry 60
case idx61
call fd2_get_enemy_data_entry 61
case idx62
call fd2_get_enemy_data_entry 62
case idx63
call fd2_get_enemy_data_entry 63
case idx64
call fd2_get_enemy_data_entry 64
case idx65
call fd2_get_enemy_data_entry 65
case idx66
call fd2_get_enemy_data_entry 66
case idx67
call fd2_get_enemy_data_entry 67
```
