# 敵方資料表查表的逐次呼叫計數

`fd2_get_enemy_data_entry(idx)`（`src/table/table.c`）回傳 `data_fd2_battle_enemy_data_table` 第 `idx` 筆 10 byte `enemy_data` 的位址。本體是沒有分支的直線碼（0x4E4FF-0x4E515：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`MOV EDX,0xA`、`MUL EDX`、`LEA EDX,[0x61AF9]`、`ADD EAX,EDX`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數，不讀遊戲狀態，也不讀表的內容，所以只用一張快照。驅動以表的全部 68 個索引（0～67，`ENEMY_DATA_COUNT` 筆）各直接呼叫一次。只有一條路徑，全部涵蓋。

四個呼叫者都先以有號的 `CMP …,0x44`／`JL` 略過小於 `UNIT_ID_BASE`（0x44）的單位編號，再推入編號減 `UNIT_ID_BASE`（0x10D99-0x10DAC、0x1C8A7-0x1C8B4、0x1EFDF-0x1EFE8、0x2A216-0x2A21F），所以索引不會是負數。呼叫者與函式都不檢查上限；索引的大小不影響執行的指令，驅動不放表以外的值。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_enemy_data_entry` | `arg0:x` | 參數只在 0x4E502 讀入 EAX、0x4E50A 乘以 0xA、0x4E512 加上表的位址，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_enemy_data_entry 0
call fd2_get_enemy_data_entry 1
call fd2_get_enemy_data_entry 2
call fd2_get_enemy_data_entry 3
call fd2_get_enemy_data_entry 4
call fd2_get_enemy_data_entry 5
call fd2_get_enemy_data_entry 6
call fd2_get_enemy_data_entry 7
call fd2_get_enemy_data_entry 8
call fd2_get_enemy_data_entry 9
call fd2_get_enemy_data_entry 10
call fd2_get_enemy_data_entry 11
call fd2_get_enemy_data_entry 12
call fd2_get_enemy_data_entry 13
call fd2_get_enemy_data_entry 14
call fd2_get_enemy_data_entry 15
call fd2_get_enemy_data_entry 16
call fd2_get_enemy_data_entry 17
call fd2_get_enemy_data_entry 18
call fd2_get_enemy_data_entry 19
call fd2_get_enemy_data_entry 20
call fd2_get_enemy_data_entry 21
call fd2_get_enemy_data_entry 22
call fd2_get_enemy_data_entry 23
call fd2_get_enemy_data_entry 24
call fd2_get_enemy_data_entry 25
call fd2_get_enemy_data_entry 26
call fd2_get_enemy_data_entry 27
call fd2_get_enemy_data_entry 28
call fd2_get_enemy_data_entry 29
call fd2_get_enemy_data_entry 30
call fd2_get_enemy_data_entry 31
call fd2_get_enemy_data_entry 32
call fd2_get_enemy_data_entry 33
call fd2_get_enemy_data_entry 34
call fd2_get_enemy_data_entry 35
call fd2_get_enemy_data_entry 36
call fd2_get_enemy_data_entry 37
call fd2_get_enemy_data_entry 38
call fd2_get_enemy_data_entry 39
call fd2_get_enemy_data_entry 40
call fd2_get_enemy_data_entry 41
call fd2_get_enemy_data_entry 42
call fd2_get_enemy_data_entry 43
call fd2_get_enemy_data_entry 44
call fd2_get_enemy_data_entry 45
call fd2_get_enemy_data_entry 46
call fd2_get_enemy_data_entry 47
call fd2_get_enemy_data_entry 48
call fd2_get_enemy_data_entry 49
call fd2_get_enemy_data_entry 50
call fd2_get_enemy_data_entry 51
call fd2_get_enemy_data_entry 52
call fd2_get_enemy_data_entry 53
call fd2_get_enemy_data_entry 54
call fd2_get_enemy_data_entry 55
call fd2_get_enemy_data_entry 56
call fd2_get_enemy_data_entry 57
call fd2_get_enemy_data_entry 58
call fd2_get_enemy_data_entry 59
call fd2_get_enemy_data_entry 60
call fd2_get_enemy_data_entry 61
call fd2_get_enemy_data_entry 62
call fd2_get_enemy_data_entry 63
call fd2_get_enemy_data_entry 64
call fd2_get_enemy_data_entry 65
call fd2_get_enemy_data_entry 66
call fd2_get_enemy_data_entry 67
track fd2_get_enemy_data_entry arg0:x
```
