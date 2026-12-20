# 轉職結果表查表的逐次呼叫計數

`fd2_get_class_promotion_data_entry(form_id)`（`src/table/table.c`）以轉職後的形態為索引，回傳 `data_fd2_battle_class_promotion_data_table` 中那一筆 `class_promotion_data_entry` 的位址。本體是沒有分支的直線碼（0x4E48D-0x4E4A1：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`SUB EAX,0x20`、`SHL EAX,1`、`LEA EDX,[0x615FE]`、`ADD EAX,EDX`、`POP EBP`、`RET`），執行的指令與參數的值、記憶體內容都無關。

不讀記憶體（只計算位址），所以只用一張快照。驅動以轉職實際會用到的目標形態直接呼叫：`fd2_build_promotion_candidates_with_targets`（0x31793）給的目標是基本形態加 `PROMOTED_FORM_BASE`（0x20、0x25、0x31）、加 `PROMOTED_FORM_KEY_ITEM_BASE`（0x32、0x3B、0x43）與 `CHAR_YUNI_SUMMONER`（0x34），涵蓋表的頭尾兩筆。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_class_promotion_data_entry` | `arg0:x` | 參數只在 0x4E490 讀入 EAX、0x4E493 減、0x4E496 左移、0x4E49E 加上表位址，沒有比較或條件跳躍，不影響執行的指令 |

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
