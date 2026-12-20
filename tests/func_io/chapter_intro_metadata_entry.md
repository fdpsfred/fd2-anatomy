# 章節城鎮資料查表

`fd2_get_chapter_intro_metadata_entry(chapter_id)`（`src/table/table.c`）回傳 `data_fd2_chapter_intro_metadata_table` 第（`chapter_id` − 1）筆 `chapter_intro_metadata_entry` 的位址（0x4E4BF `DEC EAX`、0x4E4C0-0x4E4C5 乘 0x1F、0x4E4C7-0x4E4CD 加上表起點 0x6238D）。表是唯讀的，輸入只有參數，取自 CH01 待命快照（遊戲的真實狀態，表的內容與原版相同）。

沒有緩衝區。七個呼叫者推入的都是 `data_fd2_chapter_current_chapter_id`；表的 26 筆對應 `CH02`～`CH27`（1～26）。案例是 `CH02`（第 0 筆）、`CH06`、`CH14`、`CH23`（全零的一筆）、`CH27`（最後一筆）。本體沒有分支，只有一條路徑，全部涵蓋。

回傳值是指標，以 `returns ... pointer` 比「名稱加位移」的記號：兩邊都指向表的同一位移才算相等。

```funcio
snapshot idle 1
returns fd2_get_chapter_intro_metadata_entry pointer
case ch02
call fd2_get_chapter_intro_metadata_entry 1
case ch06
call fd2_get_chapter_intro_metadata_entry 5
case ch14
call fd2_get_chapter_intro_metadata_entry 13
case ch23
call fd2_get_chapter_intro_metadata_entry 22
case ch27
call fd2_get_chapter_intro_metadata_entry 26
```
