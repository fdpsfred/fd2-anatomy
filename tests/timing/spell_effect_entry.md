# 法術效果表查表的逐次呼叫計數

`fd2_get_spell_effect_entry(spell_id)`（`src/table/table.c`）回傳 `data_fd2_battle_spell_effect_table` 第 `spell_id` 筆 7 byte `spell_effect` 的位址。本體是沒有分支的直線碼（0x4E516-0x4E52C：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,7`、`MUL EDX`、`LEA EDX,[0x619FD]`、`ADD EAX,EDX`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數，不讀遊戲狀態，也不讀表的內容，所以只用一張快照。驅動以表的全部 36 個法術編號（0～35，`SPELL_COUNT` 筆）各直接呼叫一次。只有一條路徑，全部涵蓋。

原版的 11 個呼叫點傳的都是法術編號，各自的來源見 [`tests/func_io/spell_effect_entry.md`](../func_io/spell_effect_entry.md)。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_spell_effect_entry` | `arg0:x` | 參數只在 0x4E519 讀入 EAX、0x4E521 乘以 7、0x4E529 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_spell_effect_entry 0
call fd2_get_spell_effect_entry 1
call fd2_get_spell_effect_entry 2
call fd2_get_spell_effect_entry 3
call fd2_get_spell_effect_entry 4
call fd2_get_spell_effect_entry 5
call fd2_get_spell_effect_entry 6
call fd2_get_spell_effect_entry 7
call fd2_get_spell_effect_entry 8
call fd2_get_spell_effect_entry 9
call fd2_get_spell_effect_entry 10
call fd2_get_spell_effect_entry 11
call fd2_get_spell_effect_entry 12
call fd2_get_spell_effect_entry 13
call fd2_get_spell_effect_entry 14
call fd2_get_spell_effect_entry 15
call fd2_get_spell_effect_entry 16
call fd2_get_spell_effect_entry 17
call fd2_get_spell_effect_entry 18
call fd2_get_spell_effect_entry 19
call fd2_get_spell_effect_entry 20
call fd2_get_spell_effect_entry 21
call fd2_get_spell_effect_entry 22
call fd2_get_spell_effect_entry 23
call fd2_get_spell_effect_entry 24
call fd2_get_spell_effect_entry 25
call fd2_get_spell_effect_entry 26
call fd2_get_spell_effect_entry 27
call fd2_get_spell_effect_entry 28
call fd2_get_spell_effect_entry 29
call fd2_get_spell_effect_entry 30
call fd2_get_spell_effect_entry 31
call fd2_get_spell_effect_entry 32
call fd2_get_spell_effect_entry 33
call fd2_get_spell_effect_entry 34
call fd2_get_spell_effect_entry 35
track fd2_get_spell_effect_entry arg0:x
```
