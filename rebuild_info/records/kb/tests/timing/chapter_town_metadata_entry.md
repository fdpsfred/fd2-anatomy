# tests/timing/chapter_town_metadata_entry.md

判斷者：agent
commit：8918a0ed0

## L3-3 1:39584a3cdb10

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳第（`chapter_id` − 1）筆的位址，每筆 0x1F bytes | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry；ghidra 0x6238D data_fd2_chapter_town_metadata_table；src src/table/table.c:345-348 fd2_get_chapter_town_metadata_entry | 修改 | 原寫第（`chapter_id` − `CH02`）筆，數值相同；改寫成 asm 的減 1，並註明從第 0 筆起算、補上每筆的大小 |
| 本體的位址範圍與 10 條指令，沒有分支 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry | 修改 | 指令與位址原來就正確，補上條數 |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:3fa33a9c8aad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E4BC, 0x4E4C7 fd2_get_chapter_town_metadata_entry | 修改 | 原寫「不讀會隨遊戲狀態改變的資料（表是唯讀的）」，讀起來像是會讀表；0x4E4C7 是 LEA，只取表的位址 |
| 七個呼叫者推入的都是 `data_fd2_chapter_current_chapter_id` | ghidra 0x2CD16-0x2CD1C, 0x2CF7F-0x2CF85, 0x2D0A6-0x2D0AC, 0x2E361-0x2E367, 0x2FC99-0x2FC9F, 0x303B6-0x303BC, 0x30743-0x30749；ghidra 0x53C03 data_fd2_chapter_current_chapter_id | 保留 | 七處的 bytes 都是 `FF 35 03 3C 05 00` 接 `E8` |
| 表有 26 筆，對應 `CH02`～`CH27`（1～26） | ghidra 0x6238D data_fd2_chapter_town_metadata_table；src src/include/table.h:440；src src/include/common.h:54-64 | 保留 | |
| 五個驅動各是哪一章、第幾筆；`CH23`～`CH25` 三筆全是零 | ghidra 0x6238D data_fd2_chapter_town_metadata_table；src src/include/common.h:54-64；run 自寫腳本讀 `fd2_game_files/FD2.EXE` 中這張表的 26 筆：全零的是第 21、22、23 筆 | 修改 | 原寫「`CH23`（全零的一筆）」，看不出全零的共有三筆 |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry | 保留 | |

## L7-11 4:6b223472c5b7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/chapter_town_metadata_entry.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E4BC 讀入、0x4E4BF 減 1、0x4E4C5 乘以 0x1F、0x4E4CD 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E4BC, 0x4E4BF, 0x4E4C5, 0x4E4CD fd2_get_chapter_town_metadata_entry | 修改 | 補上最後加表位址的 0x4E4CD，並刪去「只在」；其餘位址原來就正確 |

## L13-21 9:a276a3afdba9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L14：CH01 待命快照一張 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格成功，起始快照是 idle 第 1 章 | 保留 | |
| L15-19：五個驅動呼叫，參數 1、5、13、22、26 是 `CH02`、`CH06`、`CH14`、`CH23`、`CH27` 的 `chapter_id` | src src/include/common.h:54-64；run `parse_spec` 讀出的 `call` 參數依序是 1、5、13、22、26 | 保留 | |
| L20：追蹤 `fd2_get_chapter_town_metadata_entry` | run `parse_spec` 讀出的追蹤函式只有它，指紋 `arg0:x` | 保留 | |
