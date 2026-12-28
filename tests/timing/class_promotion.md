# 轉職結果表查表的逐次呼叫計數

`fd2_get_class_promotion_data_entry(form_id)`（`src/table/table.c`）以轉職後的形態減 `PROMOTED_FORM_BASE`（0x20）為索引，回傳 `data_fd2_battle_class_promotion_data_table` 中那一筆 `class_promotion_data_entry` 的位址。本體是沒有分支的 9 條指令（0x4E48D-0x4E4A1：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`SUB EAX,0x20`、`SHL EAX,1`、`LEA EDX,[0x615FE]`、`ADD EAX,EDX`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照。驅動直接呼叫函式，參數是轉職後的形態，由 `fd2_build_promotion_candidates_with_targets`（0x31793）決定，每種來源都有代表：

- 基本形態加 `PROMOTED_FORM_BASE`（0x31802）：0x20、0x25、0x31，其中 0x20 是表的第一筆。
- 持有轉職道具時，基本形態加 `PROMOTED_FORM_KEY_ITEM_BASE`（0x31825）：0x32、0x3B。
- 悠妮持有精靈契印時固定是 `CHAR_YUNI_SUMMONER`（0x31846）：0x34。

另外呼叫的 0x43 是表的最後一筆。遊戲中不會傳入這個值，因為米亞斯多德（0x11）沒有對應的轉職道具（0x526B8 是 0xFF）；加上它是為了涵蓋表的尾端。函式只有一條路徑，每次呼叫都走這一條。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_class_promotion_data_entry` | `arg0:x` | 參數只在 0x4E490 讀入 EAX、0x4E493 減 0x20、0x4E496 左移一位、0x4E49E 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_class_promotion_data_entry 0x20
call fd2_get_class_promotion_data_entry 0x25
call fd2_get_class_promotion_data_entry 0x31
call fd2_get_class_promotion_data_entry 0x32
call fd2_get_class_promotion_data_entry 0x34
call fd2_get_class_promotion_data_entry 0x3B
call fd2_get_class_promotion_data_entry 0x43
track fd2_get_class_promotion_data_entry arg0:x
```
