# 轉職結果表查表

`fd2_get_class_promotion_data_entry(form_id)`（`src/table/table.c`）回傳 `data_fd2_battle_class_promotion_data_table` 第 `form_id - PROMOTED_FORM_BASE` 筆 `class_promotion_data_entry` 的位址（0x4E490 讀參數、0x4E493 `SUB EAX,0x20`、0x4E496 `SHL EAX,1`、0x4E498 `LEA EDX,[0x615FE]`、0x4E49E `ADD EAX,EDX`）。函式只算位址，不讀表的內容，也不讀其他遊戲資料；結果只取決於參數，所以只用 CH01 待命一張快照。

沒有緩衝區。參數是轉職後的形態編號，由 `fd2_build_promotion_candidates_with_targets`（0x31793）決定，每種來源都有案例：

- 基本形態加 `PROMOTED_FORM_BASE`（0x31802）：0x20、0x25、0x31，其中 0x20 是表的第一筆。
- 持有轉職道具時，基本形態加 `PROMOTED_FORM_KEY_ITEM_BASE`（0x31825）：0x32、0x3B。
- 悠妮持有精靈契印時固定是 `CHAR_YUNI_SUMMONER`（0x31846）：0x34。

另有一個案例是 0x43，也就是表的最後一筆。遊戲中不會傳入這個值，因為米亞斯多德（0x11）沒有對應的轉職道具（0x526B8 是 0xFF）；加上它是為了涵蓋表的尾端。

函式本體沒有分支，只有一條路徑，七個案例都走這一條。

回傳值是指向表內的指標，以 `returns ... pointer` 比「名稱加位移」的記號：兩邊都指向表的同一位移（2 × (`form_id` - 0x20)）才算相等。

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
