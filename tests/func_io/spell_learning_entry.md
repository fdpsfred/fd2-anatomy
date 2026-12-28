# 法術學習表查表

`fd2_get_spell_learning_entry(idx)`（`src/table/table.c`）回傳 `data_fd2_battle_spell_learning_table` 第 `idx` 筆的位址（0x4E4A5 讀參數、0x4E4A8 `MOV EDX,0xC`、0x4E4AD `MUL EDX`、0x4E4AF `LEA EDX,[0x626B3]`、0x4E4B5 `ADD EAX,EDX`）。函式只算位址，不讀表的內容，也不讀其他遊戲資料；結果只取決於參數，所以只用 CH01 待命一張快照。

沒有緩衝區。參數是表的全部 20 個索引（0～19，`SPELL_LEARNING_COUNT` 筆），每個一個案例；這 20 個索引在成長表中都有出現。本體沒有分支，只有一條路徑，全部涵蓋。唯一的呼叫者 `fd2_process_xp_and_level_up_for_char` 在 0x1E4D5 讀成長表項目的 `spell_learning_idx`，等於 `SPELL_LEARNING_IDX_NONE` 時不呼叫，否則在 0x1E4E4 推入。函式不檢查索引的範圍。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向法術學習表的同一位移（第 `idx` 筆是 +12 × `idx`）才算相等。

```funcio
snapshot idle 1
returns fd2_get_spell_learning_entry pointer
case idx0
call fd2_get_spell_learning_entry 0
case idx1
call fd2_get_spell_learning_entry 1
case idx2
call fd2_get_spell_learning_entry 2
case idx3
call fd2_get_spell_learning_entry 3
case idx4
call fd2_get_spell_learning_entry 4
case idx5
call fd2_get_spell_learning_entry 5
case idx6
call fd2_get_spell_learning_entry 6
case idx7
call fd2_get_spell_learning_entry 7
case idx8
call fd2_get_spell_learning_entry 8
case idx9
call fd2_get_spell_learning_entry 9
case idx10
call fd2_get_spell_learning_entry 10
case idx11
call fd2_get_spell_learning_entry 11
case idx12
call fd2_get_spell_learning_entry 12
case idx13
call fd2_get_spell_learning_entry 13
case idx14
call fd2_get_spell_learning_entry 14
case idx15
call fd2_get_spell_learning_entry 15
case idx16
call fd2_get_spell_learning_entry 16
case idx17
call fd2_get_spell_learning_entry 17
case idx18
call fd2_get_spell_learning_entry 18
case idx19
call fd2_get_spell_learning_entry 19
```
