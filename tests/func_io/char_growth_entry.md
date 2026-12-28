# 角色成長表查表

`fd2_get_char_growth_entry(idx)`（`src/table/table.c`）回傳成長表 `data_fd2_battle_character_growth_table` 第 `idx` 筆 `character_growth` 的位址（0x4E4D4 讀參數、0x4E4D7 `MOV EDX,0xB`、0x4E4DC `MUL EDX`、0x4E4DE `LEA EDX,[0x620A1]`、0x4E4E4 `ADD EAX,EDX`）。函式只算位址，不讀表的內容，也不讀其他遊戲資料；結果只取決於參數，所以只用 CH01 待命一張快照。

沒有緩衝區。參數是形態編號，成長表有 68 筆，對應 0x00～0x43。案例取第一個角色 0、一般角色 5、未轉職角色的最後一個 0x1F、轉職後形態的第一個 0x20 與表的最後一筆 0x43。遊戲中不會用到 0x43，因為米亞斯多德（0x11）沒有對應的轉職道具（0x526B8 是 0xFF）；加上它是為了涵蓋表的尾端。

原版的 4 個呼叫者傳入的值：

- 0x10E3A（`fd2_init_runtime_char_for_battle`）：出場紀錄的角色編號，0x10D99 已確認小於 0x44。
- 0x112E2（`fd2_init_runtime_char_from_base_growth`）：新隊員的角色編號。
- 0x1E2FD（`fd2_process_xp_and_level_up_for_char`）、0x3162A（`fd2_execute_class_promotion_with_dialog`）：單位的 `form_id`。

函式不檢查上限，超出表的編號也照樣計算。友軍攻擊敵人後，0x1E2FD 可能傳入敵人的編號（0x44 以上），讀到表以外的資料（見 [`program_info/known_bugs.md`](../../program_info/known_bugs.md#13-友軍攻擊使敵人升級)）。這份規格沒有這種案例。函式本體沒有分支，只有一條路徑，五個案例都走這一條。

回傳值是指向表內的指標，以 `returns ... pointer` 比「名稱加位移」的記號：兩邊都指向成長表的同一位移（11 × `idx`）才算相等。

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
