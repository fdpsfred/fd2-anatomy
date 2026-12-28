# tests/func_io/chapter_town_metadata_entry.md

判斷者：agent
commit：d3ac76ef6

## L3-3 1:535cad2142b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳第（`chapter_id` − 1）筆的位址，每筆 0x1F bytes；各指令的位址 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry；ghidra 0x6238D data_fd2_chapter_town_metadata_table；src src/table/table.c:345-348 fd2_get_chapter_town_metadata_entry | 修改 | 補上讀參數的 0x4E4BC，並註明筆數從第 0 筆起算；其餘位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry | 修改 | 原寫「表是唯讀的，輸入只有參數，取自 CH01 待命快照（遊戲的真實狀態，表的內容與原版相同）」；參數的值由規格寫出，不是取自快照，而且函式只算位址、不讀表，表的內容不影響結果 |

## L5-5 1:0b2ddfdf39bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry；run 逐行讀規格區塊：沒有 `buf` 行 | 保留 | |
| 七個呼叫者推入的都是 `data_fd2_chapter_current_chapter_id` | ghidra 0x2CD16-0x2CD1C, 0x2CF7F-0x2CF85, 0x2D0A6-0x2D0AC, 0x2E361-0x2E367, 0x2FC99-0x2FC9F, 0x303B6-0x303BC, 0x30743-0x30749；ghidra 0x53C03 data_fd2_chapter_current_chapter_id | 保留 | |
| 表有 26 筆，對應 `CH02`～`CH27`（1～26） | ghidra 0x6238D data_fd2_chapter_town_metadata_table；src src/include/table.h:440；src src/include/common.h:54-64；run 自寫腳本把 src/table/chtab3.c 的表與 `fd2_game_files/FD2.EXE` 比對：806 bytes（26 × 31）完全相同，全零的是第 21、22、23 筆 | 保留 | |
| 五個案例各是哪一章、第幾筆；`CH23`～`CH25` 三筆全是零 | ghidra 0x6238D data_fd2_chapter_town_metadata_table；src src/include/common.h:54-64；run 自寫腳本把 src/table/chtab3.c 的表與 `fd2_game_files/FD2.EXE` 比對：806 bytes（26 × 31）完全相同，全零的是第 21、22、23 筆 | 修改 | 原寫「`CH23`（全零的一筆）」，看不出全零的共有三筆 |
| 沒有分支，只有一條路徑 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry | 保留 | |

## L7-7 1:7dec561a0d10

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比「名稱加位移」的記號，兩邊在同一位移才相等；位移是 0x1F ×（`chapter_id` − 1） | repo tools/func_io/func_io.py:433-441,624-635；ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry | 修改 | 補上位移的算式，其餘照舊 |

## L9-22 14:cf6780dc2e70

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、案例 `ch02`、`ch06`、`ch14`、`ch23`、`ch27` 各呼叫一次，參數 1、5、13、22、26 是該章的 `chapter_id` | repo tools/func_io/func_io.py:121-255；src src/include/common.h:54-64 | 保留 | |
