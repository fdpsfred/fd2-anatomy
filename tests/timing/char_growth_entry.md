# 角色成長表查表的逐次呼叫計數

`fd2_get_char_growth_entry(idx)`（`src/table/table.c`）回傳成長表 `data_fd2_battle_character_growth_table` 中形態編號 `idx` 那一筆 `character_growth` 的位址。本體是沒有分支的直線碼（0x4E4D1-0x4E4E7：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,0xB`、`MUL EDX`、`LEA EDX,[0x620A1]`、`ADD EAX,EDX`、`POP EBP`、`RET`），執行的指令與參數的值、記憶體內容都無關。

不讀會隨遊戲狀態改變的資料，所以只用一張快照。驅動以呼叫者實際會傳的形態編號直接呼叫（4 個呼叫點都推入形態編號：0x1E2F8-0x1E2FD 與 0x31625-0x3162A 的 `runtime_char` `form_id`、0x112DE-0x112E2 的角色編號參數、0x10E36-0x10E3A 在 0x10D99 確認小於 `UNIT_ID_BASE` 的角色編號）：第一個角色 0、一般角色 5、未轉職角色的最後一個 0x1F、轉職後形態的第一個 0x20 與最後一個 0x43。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_char_growth_entry` | `arg0:x` | 參數只在 0x4E4D4 讀入 EAX、0x4E4DC 參與乘法、0x4E4E4 參與加法，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_char_growth_entry 0
call fd2_get_char_growth_entry 5
call fd2_get_char_growth_entry 31
call fd2_get_char_growth_entry 32
call fd2_get_char_growth_entry 67
track fd2_get_char_growth_entry arg0:x
```
