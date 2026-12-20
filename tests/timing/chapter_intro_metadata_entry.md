# 章節城鎮資料查表的逐次呼叫計數

`fd2_get_chapter_intro_metadata_entry(chapter_id)`（`src/table/table.c`）回傳 `data_fd2_chapter_intro_metadata_table` 第（`chapter_id` − `CH02`）筆 `chapter_intro_metadata_entry` 的位址。本體是沒有分支的直線碼（0x4E4B9-0x4E4D0：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`DEC EAX`、`MOV EDX,0x1F`、`MUL EDX`、`LEA EDX,[0x6238D]`、`ADD EAX,EDX`、`POP EBP`、`RET`），執行的指令與參數的值、記憶體內容都無關。

不讀會隨遊戲狀態改變的資料（表是唯讀的），所以只用一張快照。七個呼叫者推入的都是 `data_fd2_chapter_current_chapter_id`（0x2CD16 等 `PUSH dword ptr [0x53C03]`）；表的 26 筆對應 `CH02`～`CH27`（1～26）。驅動以 `CH02`、`CH06`、`CH14`、`CH23`（全零的一筆）、`CH27`（最後一筆）各直接呼叫一次。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_chapter_intro_metadata_entry` | `arg0:x` | 參數只在 0x4E4BC 讀入 EAX、0x4E4BF 減 1、0x4E4C5 乘 0x1F，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_chapter_intro_metadata_entry 1
call fd2_get_chapter_intro_metadata_entry 5
call fd2_get_chapter_intro_metadata_entry 13
call fd2_get_chapter_intro_metadata_entry 22
call fd2_get_chapter_intro_metadata_entry 26
track fd2_get_chapter_intro_metadata_entry arg0:x
```
