# 武器攻擊動畫腳本查表

`fd2_get_attack_anim_pattern_for_weapon(weapon_type)`（`src/table/table.c`）回傳 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 第 `weapon_type` 個元素（0x4E530 讀參數、0x4E533 `SHL EBX,2`、0x4E536 `MOV EAX,[EBX+0x61955]`），也就是腳本池 `data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b` 中一筆 `attack_anim_script` 的位址。函式只讀參數與這張唯讀的表，結果與遊戲狀態無關，所以只用 CH01 待命一張快照。

沒有緩衝區。參數是多件武器共用的七種道具種類（`ITEM_TYPE_SWORD`、`ITEM_TYPE_SPEAR`、`ITEM_TYPE_AXE`、`ITEM_TYPE_BOW`、`ITEM_TYPE_STAFF`、`ITEM_TYPE_CLAW`、`ITEM_TYPE_MECH_ARM`，即 1、3～8），每種一個案例；本體沒有分支，只有一條路徑，全部涵蓋。唯一的呼叫者 `fd2_animate_attack_hit_sequence` 在 0x1E9C5 以 `MOVZX` 讀武器 `item_effect` 的 `type` 後推入。道具表中另有 12 種武器種類（9～20，道具 0x4C～0x57 各一種），規格沒有列；它們走同一條路徑，只是讀表的另一個元素。

七個案例的回傳值落在腳本池的 +0、+13、+26、+39、+56、+73，也就是池中全部六筆腳本的開頭（種類 6 與 8 同為 +56）。

表的 21 個元素是指標，各邊指向自己的腳本池，以 `pointer` 宣告，讀到時比「名稱加位移」的記號。回傳值同樣是指標，以 `returns ... pointer` 比記號：兩邊都指向腳本池的同一位移才算相等。

```funcio
snapshot idle 1
returns fd2_get_attack_anim_pattern_for_weapon pointer
pointer data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21+0 21
case sword
call fd2_get_attack_anim_pattern_for_weapon 1
case spear
call fd2_get_attack_anim_pattern_for_weapon 3
case axe
call fd2_get_attack_anim_pattern_for_weapon 4
case bow
call fd2_get_attack_anim_pattern_for_weapon 5
case staff
call fd2_get_attack_anim_pattern_for_weapon 6
case claw
call fd2_get_attack_anim_pattern_for_weapon 7
case mech_arm
call fd2_get_attack_anim_pattern_for_weapon 8
```
