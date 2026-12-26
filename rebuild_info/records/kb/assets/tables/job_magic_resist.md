# assets/tables/job_magic_resist.md

判斷者：agent
commit：63eef8ec2

## L3-5 3:09c2a1763ca8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 `.object2` 的 0x51F96，28 個 int32，共 112 bytes，Ghidra 型別 `int[28]` | ghidra 0x51F96-0x52005 data_fd2_battle_job_magic_resist_table；ghidra 0x1C76E-0x1C77A, 0x1C7AB, 0x1C7BA fd2_calc_magic_damage | 修改 | 原文在開頭稱 dword、在 struct 一節稱 u32；程式以有號乘除使用它，統一寫 int32 |
| src/ 沒有這個全域，是 `fd2_calc_magic_damage` 的區域陣列 `job_damage_tenths` 的初值 | src src/battle/battle.c:324-332 fd2_calc_magic_damage；ghidra 0x1C76E-0x1C77A fd2_calc_magic_damage | 保留 | |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x51D96-0x51E05 | 保留 | |

## L9-17 7:f10ee5d14b84

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個值是該職業承受魔法傷害的十分之幾，10 是全額，值越低抗性越高 | ghidra 0x1C7A8-0x1C7BC fd2_calc_magic_damage；src src/battle/battle.c:343 fd2_calc_magic_damage | 保留 | |
| 魔法抗性是 (10 − 值) × 10%；法師 7 是 30%，大法師 5 是 50%，職業 0x1A 的 4 是 60% | ghidra 0x51FA6, 0x51FC6, 0x51FFA data_fd2_battle_job_magic_resist_table；src src/include/common.h:540,548,561 | 保留 | |
| 索引是 job_id − 1，28 筆對應 0x01..0x1C，全部是真的資料 | ghidra 0x1C792, 0x1C7AB fd2_calc_magic_damage；ghidra 0x51F96-0x52005 data_fd2_battle_job_magic_resist_table | 保留 | |
| index 0..25 是 job 0x01（劍士）到 0x1A（？？？） | src src/include/common.h:536-561；ghidra 0x51F96-0x51FFD data_fd2_battle_job_magic_resist_table | 修改 | 原寫「26 個標準職業」；沒有「標準職業」這種分類，改寫首尾兩個職業的名稱 |
| 使用職業 0x1B 的是女村民、男村民、卡納恩三世，值 10，沒有抗性 | ghidra 0x61D84, 0x61D8E, 0x61D98 data_fd2_battle_enemy_data_table；ghidra 0x51FFE data_fd2_battle_job_magic_resist_table；src src/include/common.h:520-522 | 修改 | 原寫「村民類敵人」；卡納恩三世也用這個職業，改成列出三個單位 |
| 使用職業 0x1C 的是達克塞與沼澤怪物，值 7，抗性 30% | ghidra 0x62042 data_fd2_battle_character_base_table；ghidra 0x61D0C data_fd2_battle_enemy_data_table；ghidra 0x52002 data_fd2_battle_job_magic_resist_table；src src/include/common.h:508 | 保留 | |
| 0x00 不是職業，在表中沒有資料，也不會用來查表 | ghidra 0x10DDB-0x10DDE, 0x10E81-0x10E84, 0x113B4-0x113B7, 0x31571-0x31573；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；src src/battle/btl_init.c:181,195,338；src src/ui_menu/promote.c:562；src src/include/common.h:535 | 修改 | 改正：原寫 job 0x00（龍），「龍」是種族的名稱。原本只寫「沒有任何單位使用，也永不查此表」，補上理由：寫入單位職業的四處都取自角色、敵人、轉職三張表，三張表的每一筆都不是 0 |
| 0x00 為什麼不是職業見 `assets/jobs.md` | repo assets/jobs.md | 改成連結 | 新增的連結 |

## L19-19 1:0a08553e2860

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x52006 起是 `fd2_animate_spell_overlay_blink` 的區域陣列的初值 | ghidra 0x1CD2C-0x1CD3A fd2_animate_spell_overlay_blink；src src/anim/anicombt.c:356 fd2_animate_spell_overlay_blink | 修改 | 原寫「下一張表」；它和本表一樣是區域陣列的初值，不是獨立的全域表 |

## L21-21 1:ad89a15efce1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個職業的數值見 `assets/jobs.md` | repo assets/jobs.md:55-84；ghidra 0x51F96-0x52005 data_fd2_battle_job_magic_resist_table | 保留 | |

## L25-33 7:4e96c4f96bad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有 `fd2_calc_magic_damage` 讀這張表 | ghidra 0x1C775, 0x1C77A fd2_calc_magic_damage | 保留 | |
| 先把 28 筆整批複製到堆疊，再以目標的 job_id 查副本 | ghidra 0x1C76E-0x1C792, 0x1C7AB fd2_calc_magic_damage；src src/battle/battle.c:338-340 fd2_calc_magic_damage | 修改 | 原文把整批複製寫了兩次，並附一段反組譯；合併成一句，並寫明查的是目標（不是施法者）的職業 |
| 基礎傷害 = 法術威力 × 表值 / 10，有號整數運算，小數捨去 | ghidra 0x1C7A8-0x1C7BC fd2_calc_magic_damage；src src/battle/battle.c:340 fd2_calc_magic_damage | 修改 | 原寫「魔法傷害 =」；這只是基礎傷害，之後還要判定命中，並交給 `fd2_apply_damage_and_award_xp` 處理（0x1C7ED-0x1C80C） |
| 法術威力是法術表的 `damage` 欄 | ghidra 0x1C79E-0x1C7A8 fd2_calc_magic_damage；src src/battle/battle.c:339-340 fd2_calc_magic_damage；repo assets/tables/spell_effect.md | 修改 | 原寫 spell_base_power，沒有這個欄名；改用法術表的欄名並加連結 |
| 命中判定與其餘步驟見 `program_info/battle.md` | repo program_info/battle.md | 改成連結 | 原文沒有提到後續步驟；機制的正本在 `program_info/battle.md`，這裡只留連結 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三筆的 byte 內容都是 `0A 00 00 00` | ghidra 0x51F96-0x51FA1 data_fd2_battle_job_magic_resist_table | 刪除 | 原在「entry sample」一節；內容沒錯，但與 `assets/jobs.md` 的數值表重複 |
