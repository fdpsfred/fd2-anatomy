# assets/tables/enemy_data.md

判斷者：agent
commit：c530ae994

## L3-5 3:3f6857f484f7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 0x61AF9，68 筆，每筆 10 bytes，共 680 bytes，對應單位編號 0x44～0x87 | ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x4E502-0x4E512 fd2_get_enemy_data_entry；src src/include/table.h:204-206 enemy_data_count | 修改 | 原文只寫筆數與大小，補上對應的單位編號 |
| 內容是種族、職業與每等級的能力係數 | ghidra 0x10DB4-0x10E20 fd2_init_runtime_char_for_battle | 保留 | |
| 型別是 `enemy_data[68]`，struct 在 table.h，資料在 btltab3.c | ghidra /fd2/table/enemy_data；src src/include/table.h:179-189 enemy_data；src src/table/btltab3.c:559-628 data_fd2_battle_enemy_data_table | 修改 | 原寫 Ghidra 型別是 `enemy_entry[68]`，實際名稱是 `enemy_data[68]`；補上資料所在的檔案 |
| 表後緊接 0x61DA1 的角色基本資料表 | ghidra 0x61DA1 data_fd2_battle_character_base_table | 保留 | 原本獨立一節「邊界」，併到開頭 |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x558F9-0x55BA0 | 保留 | |

## L7-7 1:808f2ecfd8bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位的名稱與數值列在 `assets/enemies.md` | repo assets/enemies.md | 改成連結 | 原本在文末，只寫路徑，改成連結並移到開頭 |

## L11-25 13:1d9b783c15ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| +0 種族、+1 職業，出場時原樣複製 | ghidra 0x10DD2-0x10DDE fd2_init_runtime_char_for_battle；src src/include/table.h:180-181 | 修改 | 職業欄原寫 `class_id`，實際欄名是 `job_id` |
| +2 是每等級的 HP，無號 16 位元 | ghidra 0x10DB4-0x10DBF, 0x10FE1-0x10FED fd2_init_runtime_char_for_battle；src src/include/table.h:182 | 修改 | 欄名由 `hp` 改成實際的 `hp_per_level` |
| +4 是每等級的 MP | ghidra 0x10DC3-0x10DCE, 0x10FF1-0x10FF9 fd2_init_runtime_char_for_battle；src src/include/table.h:183 | 修改 | 欄名由 `mp` 改成 `mp_per_level` |
| +5、+6 是每等級的 AP、DP，不含裝備 | ghidra 0x10DE1-0x10E05 fd2_init_runtime_char_for_battle；src src/include/table.h:184-185；src src/include/common.h:686-687 | 修改 | 欄名由 `ap`、`dp` 改成 `ap_per_level`、`dp_per_level`；補上乘出來的是不含裝備的值，因為它寫進 +0x37、+0x39 |
| +7 是每等級的 DX | ghidra 0x10E09-0x10E19 fd2_init_runtime_char_for_battle；src src/include/table.h:186 | 修改 | 欄名由 `dx` 改成 `dx_per_level` |
| +8 是移動力，出場時原樣複製 | ghidra 0x10E1D-0x10E20 fd2_init_runtime_char_for_battle；src src/include/table.h:187 | 修改 | 欄名由 `mv` 改成 `move_range`；刪掉「非魔法抗性」這種更正舊說法的註記 |
| +9 是每等級的經驗值，由它算出打這個單位得到的經驗值 | ghidra 0x1C8BC-0x1C8E2 fd2_apply_damage_and_award_xp；ghidra 0x1F00C-0x1F03C fd2_execute_attack_damage_calculation；ghidra 0x2A243-0x2A275 fd2_calculate_combat_hit_outcome；src src/include/table.h:188 | 修改 | 欄名由 `exp_reward` 改成 `exp_per_level`；原寫「擊殺 XP 係數」，但沒有打倒時也會依傷害比例給經驗值 |
| `_per_level` 的欄位要乘上等級，其餘三欄與等級無關 | ghidra 0x10DB4-0x10E20 fd2_init_runtime_char_for_battle；ghidra 0x1C8BC-0x1C8C4 fd2_apply_damage_and_award_xp | 保留 | 原文在表格、公式與說明中重複寫了三次，合併成一句 |
| 攻略本縮寫與欄名的對應 | src src/include/table.h:179-189；repo .claude/skills/fd2-knowledge/data/offsets.md:255-268 | 保留 | 由 `assets/tables/_index.md` 移來 |

## L27-28 2:2963a314dc94

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 女村民、男村民、卡納恩三世的職業是 0x1B，名稱頁是空白 | ghidra 0x61D83-0x61DA0 data_fd2_battle_enemy_data_table；data FDTXT.DAT[0]；src src/include/common.h:520-522,562 | 修改 | 原文沒有提到這兩個職業編號，補上。FDTXT 第 0 筆第 0x86～0x88 頁是單位名稱，第 0xB1 頁是兩個全形空白 |
| 沼澤怪物的職業是 0x1C，名稱頁是「？？？」 | ghidra 0x61D0B-0x61D14 data_fd2_battle_enemy_data_table；data FDTXT.DAT[0]；src src/include/common.h:508,563 | 修改 | 同上；名稱頁是第 0x7A 頁與第 0xB2 頁 |

## L30-30 1:54e3b8ac066a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 移動力是 0 的單位只有火龍、雷龍、光束砲座、暗黑龍四個 | ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；data FDTXT.DAT[0]；src src/include/common.h:491-492,500 | 修改 | 原寫「光束炮座、火龍、雷龍、暗黑龍等」，名稱改用遊戲字模的「光束砲座」；看過全部 68 筆，確定只有這四個 |

## L34-36 3:eed48aa5ec97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引是單位編號減 0x44 | ghidra 0x10DA4-0x10DAC fd2_init_runtime_char_for_battle；src src/include/common.h:527 | 保留 | |
| 取得一筆的函式不檢查範圍 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry | 修改 | 原文沒有寫，補上函式位址與這一點 |
| 四個呼叫者都先確認編號不小於 0x44 | ghidra 0x10D99-0x10D9E fd2_init_runtime_char_for_battle；ghidra 0x1C8A7-0x1C8AA fd2_apply_damage_and_award_xp；ghidra 0x1EFDF-0x1EFE2 fd2_execute_attack_damage_calculation；ghidra 0x2A216-0x2A219 fd2_calculate_combat_hit_outcome | 修改 | 原文只寫出場時的判斷，補上另外三個呼叫者 |
| 編號小於 0x44 的角色出場時用角色基本資料表與成長表 | ghidra 0x10E28-0x10EB9 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:186-200 fd2_init_runtime_char_for_battle | 保留 | 原文寫了兩次，合併成一次 |

## L40-45 6:5d07af4c591d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有四個函式經存取函式讀這張表 | ghidra 0x10DAC fd2_init_runtime_char_for_battle；ghidra 0x1C8B4 fd2_apply_damage_and_award_xp；ghidra 0x1EFE8 fd2_execute_attack_damage_calculation；ghidra 0x2A21F fd2_calculate_combat_hit_outcome；ghidra 0x4E50C fd2_get_enemy_data_entry | 修改 | 原文散在各節，整理成表。Ghidra 的交叉參照只有這四個呼叫，表的位址也只有存取函式用到 |
| 出場時索引取自出場紀錄的 `char_id`，讀 +0～+8 | ghidra 0x10DA4-0x10E20 fd2_init_runtime_char_for_battle | 保留 | |
| 算經驗值的三個函式以目標的 `form_id` 計算索引，只讀 +9 | ghidra 0x1C8A3-0x1C8BC fd2_apply_damage_and_award_xp；ghidra 0x1EFDB-0x1F00C fd2_execute_attack_damage_calculation；ghidra 0x2A212-0x2A243 fd2_calculate_combat_hit_outcome；src src/include/common.h:672 | 修改 | 原文一律寫 `char_id`；這三處讀的是 `runtime_char` +7 的 `form_id` |
| `fd2_apply_damage_and_award_xp` 用於法術等非物理攻擊的傷害 | src src/battle/battle.c:350 fd2_calc_magic_damage；src src/spell/spelleff.c:1168-1170 fd2_cast_status_inflict_spell；src src/spell/spellcin.c:1144-1145 | 修改 | 原寫「法術 / 間接傷害路徑」，改成較明白的說法 |

## L47-47 1:3eb4eea19cf1

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場數值、經驗值的算法與移動力的用途見 `battle.md` | repo program_info/battle.md | 改成連結 | 原文在這裡重複寫出場公式、兩種經驗值算法與移動力的用途；正本是 `program_info/battle.md`「出場數值 pipeline」，三項都有 |

## L51-53 3:c5ee9354bd07

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引 0 的 10 bytes 與各欄的值 | ghidra 0x61AF9-0x61B02 data_fd2_battle_enemy_data_table；data FD2.EXE+0x558F9-0x55902；data FDTXT.DAT[0] | 保留 | |
| 第 1 章的友軍士兵是 2 級，出場時 HP 36、MP 0、AP 10、DP 4、DX 2、移動力 4 | data FDFIELD.DAT[1]；ghidra 0x10DB4-0x10E20 fd2_init_runtime_char_for_battle | 修改 | 原寫「level 3 出場即 HP 54」，但 FDFIELD.DAT 中這個單位沒有 3 級的出場紀錄；改用第 1 章第 19～22 筆紀錄的 2 級，並註明 AP、DP 不含裝備 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0 筆前 6 個 byte 可以當定位用的特徵 | ghidra 0x61AF9 data_fd2_battle_enemy_data_table | 刪除 | 原在第一段；表的位址已經確定，不需要靠特徵尋找 |
| 各欄的攻略縮寫 | repo assets/tables/_index.md | 刪除 | 原在欄位表；縮寫的對照集中在 `_index.md` 的「攻略縮寫 ↔ table.h 正式欄名」 |
| 空魔神 HP 300 是係數 | ghidra 0x61D3D-0x61D46 data_fd2_battle_enemy_data_table | 刪除 | 原在「生成公式」；數值沒錯，但只是重複說明係數要乘上等級，已由範例說明 |
| 所有讀取 +0x3B 的地方都把它當移動距離，包含 AI 的施法選點 | ghidra 0x180DC fd2_render_full_char_stat_panel；ghidra 0x188D9 fd2_player_action_menu_loop；ghidra 0x142C2 fd2_ai_score_physical_attack；ghidra 0x14B9F fd2_ai_walk_to_target_tile；src src/spell/spelleff.c:138-147 fd2_apply_use_effect_dispatch | 刪除 | 原在「+8 MV 消費鏈」；不正確：狀態畫面讀它來顯示數字，道具會直接增加它，而評估法術的函式沒有讀它。用途改由 `battle.md` 說明 |
| 升職時把 `class_promotion` 的 byte[1] 加到移動力 | ghidra 0x31759-0x3175E fd2_execute_class_promotion_with_dialog；repo assets/tables/class_promotion.md | 刪除 | 原在同一節；這是轉職表 `mv_bonus` 的用途，正本是 `class_promotion.md`，與敵方資料表無關 |
| 魔法傷害的抗性另查每職業的抗性表，與移動力無關 | ghidra 0x1C76E-0x1C7AB fd2_calc_magic_damage | 刪除 | 原在同一節；這是在更正「+8 是魔法抗性」的舊說法，欄位的意義已經確定，不需要再寫。抗性表見 `job_magic_resist.md` |
| 騎兵系的移動力是 7–9 | ghidra 0x61CED-0x61CF6 data_fd2_battle_enemy_data_table | 刪除 | 原在同一節；不正確：敵方的萊汀職業也是騎士，移動力是 6 |
