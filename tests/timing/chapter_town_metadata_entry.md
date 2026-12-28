# 章節城鎮資料查表的逐次呼叫計數

`fd2_get_chapter_town_metadata_entry(chapter_id)`（`src/table/table.c`）回傳 `data_fd2_chapter_town_metadata_table` 第（`chapter_id` − 1）筆（從第 0 筆起算）`chapter_town_metadata_entry` 的位址，每筆 0x1F bytes。本體是沒有分支的直線碼（0x4E4B9-0x4E4D0：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`DEC EAX`、`MOV EDX,0x1F`、`MUL EDX`、`LEA EDX,[0x6238D]`、`ADD EAX,EDX`、`POP EBP`、`RET`），每次呼叫都是這 10 條指令；不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數，不讀遊戲狀態，也不讀表的內容（0x4E4C7 的 `LEA` 只取表的位址），所以只用一張快照。七個呼叫者推入的都是 `data_fd2_chapter_current_chapter_id`（例如 0x2CD16 的 `PUSH dword ptr [0x53C03]`）；表有 26 筆，對應 `CH02`～`CH27`（`chapter_id` 1～26）。驅動以 `CH02`（第 0 筆）、`CH06`、`CH14`、`CH23`（`CH23`～`CH25` 三筆的內容全是零，取其中第一筆）、`CH27`（最後一筆）各直接呼叫一次。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_chapter_town_metadata_entry` | `arg0:x` | 參數在 0x4E4BC 讀入 EAX、0x4E4BF 減 1、0x4E4C5 乘以 0x1F、0x4E4CD 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_chapter_town_metadata_entry 1
call fd2_get_chapter_town_metadata_entry 5
call fd2_get_chapter_town_metadata_entry 13
call fd2_get_chapter_town_metadata_entry 22
call fd2_get_chapter_town_metadata_entry 26
track fd2_get_chapter_town_metadata_entry arg0:x
```
