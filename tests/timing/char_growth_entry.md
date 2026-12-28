# 角色成長表查表的逐次呼叫計數

`fd2_get_char_growth_entry(idx)`（`src/table/table.c`）回傳成長表 `data_fd2_battle_character_growth_table` 中形態編號 `idx` 那一筆 `character_growth` 的位址。本體是沒有分支的直線碼（0x4E4D1-0x4E4E7：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,0xB`、`MUL EDX`、`LEA EDX,[0x620A1]`、`ADD EAX,EDX`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照。驅動直接呼叫函式，參數取第一個角色 0、一般角色 5、未轉職角色的最後一個 0x1F、轉職後形態的第一個 0x20 與表的最後一筆 0x43。遊戲中不會用到 0x43，因為米亞斯多德（0x11）沒有對應的轉職道具（0x526B8 是 0xFF）；加上它是為了涵蓋表的尾端。只有一條路徑，全部涵蓋。

原版有 4 個呼叫點：0x10E3A 傳入在 0x10D99 確認小於 `UNIT_ID_BASE`（0x44）的角色編號，0x112E2 傳入角色編號參數，0x1E2FD 與 0x3162A 傳入 `runtime_char` 的 `form_id`。函式不檢查上限；友軍攻擊敵人後，0x1E2FD 可能傳入敵人的編號（0x44 以上，見 [`program_info/known_bugs.md`](../../program_info/known_bugs.md#13-友軍攻擊使敵人升級)）。這份規格沒有這種參數，它執行的指令也相同。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_char_growth_entry` | `arg0:x` | 參數在 0x4E4D4 讀入 EAX、0x4E4DC 乘以 0xB、0x4E4E4 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_char_growth_entry 0
call fd2_get_char_growth_entry 5
call fd2_get_char_growth_entry 31
call fd2_get_char_growth_entry 32
call fd2_get_char_growth_entry 67
track fd2_get_char_growth_entry arg0:x
```
