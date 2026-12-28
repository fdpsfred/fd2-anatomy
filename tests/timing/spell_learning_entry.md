# 法術學習表查表的逐次呼叫計數

`fd2_get_spell_learning_entry(idx)`（`src/table/table.c`）回傳 `data_fd2_battle_spell_learning_table` 第 `idx` 筆 12 byte `spell_learning_entry` 的位址。本體是沒有分支的直線碼（0x4E4A2-0x4E4B8：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,0xC`、`MUL EDX`、`LEA EDX,[0x626B3]`、`ADD EAX,EDX`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數，不讀遊戲狀態，也不讀表的內容，所以只用一張快照。驅動以表的全部 20 個索引（0～19，`SPELL_LEARNING_COUNT` 筆，每個在成長表中都有出現）各直接呼叫一次。只有一條路徑，全部涵蓋。

唯一的呼叫者 `fd2_process_xp_and_level_up_for_char` 在 0x1E4D5 讀成長表項目的 `spell_learning_idx`，等於 `SPELL_LEARNING_IDX_NONE` 時不呼叫，否則在 0x1E4E4 推入。函式不檢查索引的範圍。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_spell_learning_entry` | `arg0:x` | 參數只在 0x4E4A5 讀入 EAX、0x4E4AD 乘以 0xC、0x4E4B5 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_spell_learning_entry 0
call fd2_get_spell_learning_entry 1
call fd2_get_spell_learning_entry 2
call fd2_get_spell_learning_entry 3
call fd2_get_spell_learning_entry 4
call fd2_get_spell_learning_entry 5
call fd2_get_spell_learning_entry 6
call fd2_get_spell_learning_entry 7
call fd2_get_spell_learning_entry 8
call fd2_get_spell_learning_entry 9
call fd2_get_spell_learning_entry 10
call fd2_get_spell_learning_entry 11
call fd2_get_spell_learning_entry 12
call fd2_get_spell_learning_entry 13
call fd2_get_spell_learning_entry 14
call fd2_get_spell_learning_entry 15
call fd2_get_spell_learning_entry 16
call fd2_get_spell_learning_entry 17
call fd2_get_spell_learning_entry 18
call fd2_get_spell_learning_entry 19
track fd2_get_spell_learning_entry arg0:x
```
