# 轉職結果表查表

`fd2_get_class_promotion_data_entry(form_id)`（`src/table/table.c`）回傳 `data_fd2_battle_class_promotion_data_table` 第 `form_id - PROMOTED_FORM_BASE` 筆 `class_promotion_data_entry` 的位址（0x4E493 `SUB EAX,0x20`、0x4E496 `SHL EAX,1`、0x4E498 `LEA EDX,[0x615FE]`、0x4E49E `ADD EAX,EDX`）。不讀記憶體，輸入只有參數，取自 CH01 待命快照。

沒有緩衝區。參數是轉職實際會用到的目標形態：`fd2_build_promotion_candidates_with_targets`（0x31793）給的基本形態加 `PROMOTED_FORM_BASE`（0x20、0x25、0x31）、加 `PROMOTED_FORM_KEY_ITEM_BASE`（0x32、0x3B、0x43）與 `CHAR_YUNI_SUMMONER`（0x34），每個一個案例，涵蓋表的頭尾兩筆；本體沒有分支，只有一條路徑，全部涵蓋。

回傳值是指向表內的指標，以 `returns ... pointer` 比「名稱加位移」的記號：兩邊都指向表的同一位移才算相等。

```funcio
snapshot idle 1
returns fd2_get_class_promotion_data_entry pointer
case form_20
call fd2_get_class_promotion_data_entry 0x20
case form_25
call fd2_get_class_promotion_data_entry 0x25
case form_31
call fd2_get_class_promotion_data_entry 0x31
case form_32
call fd2_get_class_promotion_data_entry 0x32
case yuni_summoner
call fd2_get_class_promotion_data_entry 0x34
case form_3b
call fd2_get_class_promotion_data_entry 0x3B
case form_43
call fd2_get_class_promotion_data_entry 0x43
```
