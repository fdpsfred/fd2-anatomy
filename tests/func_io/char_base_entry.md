# 角色基礎表查表

`fd2_get_char_base_entry(idx)`（`src/table/table.c`）回傳 `data_fd2_battle_character_base_table` 第 `idx` 筆的位址（0x4E4EB 讀參數、0x4E4EE `MOV EDX,0x18`、0x4E4F3 `MUL EDX`、0x4E4F5 `LEA EDX,[0x61DA1]`、0x4E4FB `ADD EAX,EDX`）。函式只算位址，不讀表的內容，也不讀其他遊戲資料；結果只取決於參數，所以只用 CH01 待命一張快照。

沒有緩衝區。表有 32 筆，索引是角色編號 0x00～0x1F；案例取第一筆、第二筆、中間兩筆與最後一筆（0、1、0x0F、0x10、0x1F）。本體沒有分支，只有一條路徑，全部涵蓋。

原版有兩個呼叫者，都把角色編號當成唯一的參數推入堆疊，函式與呼叫者都不檢查編號是否超出這張表：

- `fd2_init_runtime_char_for_battle`（呼叫點 0x10E2C）用出場紀錄的 `char_id`，只先把 0x44 以上的編號分到敵方資料表（0x10D99）。`FDFIELD.DAT` 的出場紀錄中，小於 0x44 的編號大多在 0x00～0x1F 之內；只有序章第一個場景（chapter_id 32）的兩筆例外，是 0x30 與 0x42，得到的位址在表外（見 [`fdfield.md`](../../resource_info/fdfield.md#出場紀錄-char_spawn_record0x1a-bytes)）。這份規格沒有這種案例。
- `fd2_init_runtime_char_from_base_growth`（呼叫點 0x112D2）用自己的參數；它的呼叫者傳入的都是 0x00～0x1F 的常數。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向角色基礎表的同一位移（第 `idx` 筆是 +0x18 × `idx`）才算相等。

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
