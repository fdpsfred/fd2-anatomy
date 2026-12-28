# 法術效果表查表

`fd2_get_spell_effect_entry(spell_id)`（`src/table/table.c`）回傳 `data_fd2_battle_spell_effect_table` 第 `spell_id` 筆的位址（0x4E519 讀參數、0x4E51C `MOV EDX,7`、0x4E521 `MUL EDX`、0x4E523 `LEA EDX,[0x619FD]`、0x4E529 `ADD EAX,EDX`）。函式只算位址，不讀表的內容，也不讀其他遊戲資料；結果只取決於參數，所以只用 CH01 待命一張快照。

沒有緩衝區。參數是表的全部 36 個法術編號（0～35，`SPELL_COUNT` 筆），每個一個案例；本體沒有分支，只有一條路徑，全部涵蓋。原版的 11 個呼叫者傳的都是法術編號：四處取自單位已學會的法術清單（0x1CF7A、0x1D16C、0x1D693、0x15A29），兩處是 AI 選定的法術 `data_fd2_battle_ai_best_spell_id`（0x14FBA、0x15321），一處是以法術造成傷害的道具的 `use_param`（0x15938），四處轉傳自己收到的法術編號參數（0x15B8E、0x1C797、0x1C8F8、0x1CA94）。函式不檢查編號的範圍。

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
