# 法術效果表查表

`fd2_get_spell_effect_entry(spell_id)`（`src/table/table.c`）回傳 `data_fd2_battle_spell_effect_table` 第 `spell_id` 筆的位址（0x4E51C `MOV EDX,7`、0x4E521 `MUL EDX`、0x4E523 `LEA EDX,[0x619FD]`、0x4E529 `ADD EAX,EDX`）。函式不讀記憶體，輸入只有參數，取自 CH01 待命快照。

沒有緩衝區。參數是表的全部 36 個法術編號（0～35，`SPELL_COUNT` 筆；11 個呼叫者推入的都是法術編號，例如 0x1CF7A、0x14FBA、0x1C797），每個一個案例；本體沒有分支，只有一條路徑，全部涵蓋。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向法術效果表的同一位移（第 `spell_id` 筆是 +7 × `spell_id`）才算相等。

```funcio
snapshot idle 1
returns fd2_get_spell_effect_entry pointer
case id0
call fd2_get_spell_effect_entry 0
case id1
call fd2_get_spell_effect_entry 1
case id2
call fd2_get_spell_effect_entry 2
case id3
call fd2_get_spell_effect_entry 3
case id4
call fd2_get_spell_effect_entry 4
case id5
call fd2_get_spell_effect_entry 5
case id6
call fd2_get_spell_effect_entry 6
case id7
call fd2_get_spell_effect_entry 7
case id8
call fd2_get_spell_effect_entry 8
case id9
call fd2_get_spell_effect_entry 9
case id10
call fd2_get_spell_effect_entry 10
case id11
call fd2_get_spell_effect_entry 11
case id12
call fd2_get_spell_effect_entry 12
case id13
call fd2_get_spell_effect_entry 13
case id14
call fd2_get_spell_effect_entry 14
case id15
call fd2_get_spell_effect_entry 15
case id16
call fd2_get_spell_effect_entry 16
case id17
call fd2_get_spell_effect_entry 17
case id18
call fd2_get_spell_effect_entry 18
case id19
call fd2_get_spell_effect_entry 19
case id20
call fd2_get_spell_effect_entry 20
case id21
call fd2_get_spell_effect_entry 21
case id22
call fd2_get_spell_effect_entry 22
case id23
call fd2_get_spell_effect_entry 23
case id24
call fd2_get_spell_effect_entry 24
case id25
call fd2_get_spell_effect_entry 25
case id26
call fd2_get_spell_effect_entry 26
case id27
call fd2_get_spell_effect_entry 27
case id28
call fd2_get_spell_effect_entry 28
case id29
call fd2_get_spell_effect_entry 29
case id30
call fd2_get_spell_effect_entry 30
case id31
call fd2_get_spell_effect_entry 31
case id32
call fd2_get_spell_effect_entry 32
case id33
call fd2_get_spell_effect_entry 33
case id34
call fd2_get_spell_effect_entry 34
case id35
call fd2_get_spell_effect_entry 35
```
