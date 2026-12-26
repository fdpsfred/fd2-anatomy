# assets/tables/job_crit.md

判斷者：agent
commit：d5468ad80

## L3-4 2:fb42888e9ce1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 `.object2` 的 0x5239B，共 28 bytes，Ghidra 型別 `byte[28]` | ghidra 0x5239B-0x523B6 data_fd2_battle_job_crit_rate_table | 保留 | |
| src/ 的型別與定義所在的檔案 | src src/table/btltab.c:232-240 data_fd2_battle_job_crit_rate_table | 修改 | 原本只寫 Ghidra 型別，補上 src/ 的定義位置 |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x5219B-0x521B6 | 保留 | |

## L8-16 7:f79e915d1975

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個 byte 是一個職業的暴擊率，單位 %，無號 | ghidra 0x1EE0C, 0x1EEE4-0x1EEF9 fd2_execute_attack_damage_calculation；ghidra 0x2A0E5 fd2_calculate_combat_hit_outcome；src src/battle/battle.c:1173,1192 fd2_execute_attack_damage_calculation | 保留 | |
| 索引是 job_id − 1，28 筆對應 0x01..0x1C | ghidra 0x1ED38-0x1ED3D, 0x1EE08-0x1EE0C fd2_execute_attack_damage_calculation；ghidra 0x2A00F-0x2A014, 0x2A0E1-0x2A0E5 fd2_calculate_combat_hit_outcome | 修改 | 原文把同一件事寫了兩次，並混用 class_id 與 job_id，合併成一句並統一稱 job_id |
| index 0（劍士）是 5，index 22（忍者）是 30 | ghidra 0x5239B, 0x523B1 data_fd2_battle_job_crit_rate_table；src src/include/common.h:536,558 | 保留 | |
| index 24..27 的值是 0 | ghidra 0x523B3-0x523B6 data_fd2_battle_job_crit_rate_table | 修改 | 原寫「不暴擊的真 entry」；0 只是職業本身的基礎值，拿增加暴擊率的武器仍會暴擊（0x1EE17-0x1EE20、0x2A0F0-0x2A0F9），改在「讀取端」說明 |
| 使用職業 0x1B 的是女村民、男村民、卡納恩三世 | ghidra 0x61D84, 0x61D8E, 0x61D98 data_fd2_battle_enemy_data_table；src src/include/common.h:520-522 | 修改 | 原寫職業 0x1B 是「村民」；卡納恩三世也用這個職業 |
| 使用職業 0x1C 的是達克塞與沼澤怪物，物理攻擊時讀 index 27 | ghidra 0x62042 data_fd2_battle_character_base_table；ghidra 0x61D0C data_fd2_battle_enemy_data_table；ghidra 0x1ED38-0x1ED3D, 0x1EE0C fd2_execute_attack_damage_calculation | 保留 | |
| 0x00 不是職業，在表中沒有資料，也不會用來查表 | ghidra 0x10DDB-0x10DDE, 0x10E81-0x10E84, 0x113B4-0x113B7, 0x31571-0x31573；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；src src/battle/btl_init.c:181,195,338；src src/ui_menu/promote.c:562；src src/include/common.h:535 | 修改 | 改正：原寫 job 0x00（龍），「龍」是種族的名稱。原本只寫「無單位使用、永不查表」，補上理由：寫入單位職業的四處都取自角色、敵人、轉職三張表，逐筆看過都沒有 0 |
| 0x523B7..0x523B8 是兩個沒有引用的 0 | ghidra 0x523B7-0x523B8；repo rebuild_info/records/data/object2_000521b3.md | 修改 | 原寫「idx 28..29 是表尾對齊 padding」；它們不在表內，改以位址稱呼，「對齊」沒有證據所以不寫 |
| 0x523B9 起是另一張表 | ghidra 0x523B9 data_fd2_battle_spell_cast_cinematic_phase_handler_table | 修改 | 原本只寫「另一張指標表」，補上名稱 |
| 0x00 為什麼不是職業見 `assets/jobs.md` | repo assets/jobs.md | 改成連結 | 新增的連結 |

## L18-18 1:ad89a15efce1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個職業的數值見 `assets/jobs.md` | repo assets/jobs.md；ghidra 0x5239B-0x523B6 data_fd2_battle_job_crit_rate_table | 保留 | |

## L22-31 7:5854c87a1e4e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有兩個函式讀這張表，都以攻擊者的職業查 | ghidra 0x1ED38, 0x1EE0C fd2_execute_attack_damage_calculation；ghidra 0x2A00F, 0x2A0E5 fd2_calculate_combat_hit_outcome；src src/battle/battle.c:532,552 fd2_calculate_combat_hit_outcome；src src/battle/battle.c:1147,1167 fd2_execute_attack_damage_calculation | 修改 | 原本只列一條反組譯指令，沒有寫是哪個函式；全程式對這張表的引用只有這兩處 |
| 武器特效是增加暴擊率時加上武器的數值，值為 0 的職業也可能暴擊 | ghidra 0x1EE17-0x1EE20, 0x1EEF5 fd2_execute_attack_damage_calculation；ghidra 0x2A0F0-0x2A0F9 fd2_calculate_combat_hit_outcome；src src/battle/battle.c:553-554,567 fd2_calculate_combat_hit_outcome；src src/include/table.h:106 | 修改 | 原文只說值 0 是「不暴擊」，補上武器加成 |
| 判定的順序與暴擊的效果見 `program_info/battle.md` | repo program_info/battle.md | 改成連結 | 機制的正本在 `program_info/battle.md`，這裡只留連結 |
| 魔法傷害係數是 `int32` 28 筆，也以 job_id − 1 索引 | ghidra 0x1C76E-0x1C77A, 0x1C792, 0x1C7AB fd2_calc_magic_damage；src src/battle/battle.c:324-332 fd2_calc_magic_damage | 修改 | 原寫兩張表「同 accessor 形式」；魔法傷害係數是先整批複製到堆疊再查，讀法不同，相同的只有索引方式。也不再以 Ghidra 標籤稱呼，因為它在 src/ 是區域陣列的初值 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭的 `05 03 03 05` 可當定位用的特徵 | ghidra 0x5239B-0x5239E data_fd2_battle_job_crit_rate_table | 刪除 | 原在第一段；內容沒錯（這串 byte 在 FD2.EXE 只出現一次），但表已有確定的位址，不需要靠特徵找 |
| 反組譯 `MOVZX EAX, byte ptr [EAX + 0x5239B]`，stride 1 | ghidra 0x1EE0C fd2_execute_attack_damage_calculation；ghidra 0x2A0E5 fd2_calculate_combat_hit_outcome | 刪除 | 原在 struct 一節；內容沒錯，但與「每個 byte 一個職業、索引是 job_id − 1」重複 |
