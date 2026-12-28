# 武器攻擊動畫腳本查表的逐次呼叫計數

`fd2_get_attack_anim_pattern_for_weapon(weapon_type)`（`src/table/table.c`）以攻擊者武器的道具種類為索引，從 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 讀出攻擊動畫腳本的指標。本體是沒有分支的直線碼（0x4E52D-0x4E53D：`PUSH EBP`、`MOV EBP,ESP`、`MOV EBX,[EBP+8]`、`SHL EBX,2`、`MOV EAX,[EBX+0x61955]`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數與唯讀的指標表，不讀會隨遊戲狀態改變的資料，所以只用一張快照。驅動以多件武器共用的七種道具種類（`ITEM_TYPE_SWORD`、`ITEM_TYPE_SPEAR`、`ITEM_TYPE_AXE`、`ITEM_TYPE_BOW`、`ITEM_TYPE_STAFF`、`ITEM_TYPE_CLAW`、`ITEM_TYPE_MECH_ARM`，即 1、3～8）各直接呼叫一次。只有一條路徑，全部涵蓋。道具表中另有 12 種武器種類（9～20，道具 0x4C～0x57 各一種），規格沒有列；它們執行的指令相同，只是讀表的另一個元素。

唯一的呼叫者 `fd2_animate_attack_hit_sequence` 在 0x1E9C5 以 `MOVZX` 讀武器 `item_effect` 的 `type`，在 0x1E9C8 推入。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_attack_anim_pattern_for_weapon` | `arg0:x` | 參數只在 0x4E530 讀入 EBX、0x4E533 左移、0x4E536 當位址的一部分，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_attack_anim_pattern_for_weapon 1
call fd2_get_attack_anim_pattern_for_weapon 3
call fd2_get_attack_anim_pattern_for_weapon 4
call fd2_get_attack_anim_pattern_for_weapon 5
call fd2_get_attack_anim_pattern_for_weapon 6
call fd2_get_attack_anim_pattern_for_weapon 7
call fd2_get_attack_anim_pattern_for_weapon 8
track fd2_get_attack_anim_pattern_for_weapon arg0:x
```
