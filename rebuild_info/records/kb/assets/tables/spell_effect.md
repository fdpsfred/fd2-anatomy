# assets/tables/spell_effect.md

判斷者：agent
commit：c530ae994

## L3-6 4:1fc95b3393fe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 `.object3` 的 0x619FD，36 筆 × 7 bytes = 252 bytes，Ghidra 型別 `spell_effect[36]` | ghidra 0x619FD-0x61AF8 data_fd2_battle_spell_effect_table；ghidra /fd2/table/spell_effect | 保留 | |
| 以法術編號 0x00..0x23 為索引 | ghidra 0x4E519-0x4E529 fd2_get_spell_effect_entry；src src/include/common.h:605-642 | 保留 | |
| struct 定義在 table.h，資料在 btltab3.c | src src/include/table.h:146-162；src src/table/btltab3.c:511-548 data_fd2_battle_spell_effect_table | 保留 | |
| 前 4 個 byte `32 00 5A 05` 可以用來定位 | data FD2.EXE+0x557FD-0x55800；run 以 Python 在 FD2.EXE 全檔搜尋這 4 個 byte，只有 0x557FD 一處 | 修改 | 原文只說可當定位用；補上在 FD2.EXE 中只出現一次 |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x557FD-0x558F8 | 保留 | |

## L8-10 2:f9230c53d0c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表結束於 0x61AF9，緊接敵人資料表，沒有填充 | ghidra 0x61AF2-0x61AF8 data_fd2_battle_spell_effect_table；ghidra 0x61AF9 data_fd2_battle_enemy_data_table | 保留 | |
| 只經由 `fd2_get_spell_effect_entry` 讀表，回傳那一筆的指標，不檢查編號 | ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry | 修改 | 補上這是表的唯一引用處，而且沒有範圍檢查 |

## L14-21 8:9f3a1bb71930

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個 byte 的位移、大小與欄名 | ghidra /fd2/table/spell_effect；src src/include/table.h:146-162 | 保留 | |
| 攻略縮寫 DA、HT、DS、RN、MP、WH | repo .claude/skills/fd2-knowledge/data/offsets.md:69-76 | 保留 | |
| `damage` 是攻擊法術威力或恢復量的基礎值，沒有抗性時實際結果是它的 90% 到 99.9% | ghidra 0x1C7A8-0x1C7BC fd2_calc_magic_damage；ghidra 0x1C904-0x1C90C fd2_apply_heal_spell_to_target；src src/battle/battle.c:182-187,266-267 | 修改 | 原寫「最大傷害 / 恢復力」；實際結果是基礎值的 90% 到 99.9%，不會達到這個值 |
| `hit_rate` 是命中率 % | ghidra 0x1C7BE, 0x1C7ED-0x1C802 fd2_calc_magic_damage | 保留 | |
| `cast_range` 是範圍代碼，0 表示以施法者為中心、玩家不必選格 | ghidra 0x1D18D-0x1D193, 0x1D366-0x1D3AC fd2_spell_selection_menu_main | 保留 | 代碼的解讀移到「範圍代碼」一節 |
| `area` 是選定格周圍的影響範圍，同一種代碼 | ghidra 0x1D314-0x1D32A fd2_spell_selection_menu_main；ghidra 0x15A98-0x15AAA fd2_ai_score_offensive_spell | 保留 | |
| `mp_cost` 是消耗法力 | ghidra 0x1CAB7-0x1CAC1 fd2_deduct_caster_mp；ghidra 0x1D6A0-0x1D6A6 fd2_spell_select_input_loop | 保留 | |
| `target_side` 是以我方施法者來看的隊伍篩選值 | ghidra 0x1D2A6-0x1D2BF fd2_spell_selection_menu_main；ghidra 0x14992-0x149D2 fd2_compute_aoe_targets | 保留 | |

## L25-30 6:b45d1e311ce7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻擊法術由 `fd2_calc_magic_damage` 讀 `damage` 與 `hit_rate` | ghidra 0x1C79E-0x1C7BE fd2_calc_magic_damage | 保留 | |
| 公式見 `program_info/battle.md`，魔法抗性見 `job_magic_resist.md` | repo program_info/battle.md；repo assets/tables/job_magic_resist.md | 改成連結 | 原文在這裡重複寫了「再乘魔抗係數 / 10」；公式的正本在 `program_info/battle.md` |
| `hit_rate` 只有這個函式讀 | ghidra 0x1C7BE fd2_calc_magic_damage；ghidra 0x1CF8B fd2_draw_spell_selection_list；ghidra 0x1D181, 0x1D18D, 0x1D1B0 fd2_spell_selection_menu_main；ghidra 0x1D6A0 fd2_spell_select_input_loop；ghidra 0x14FD1 fd2_attack_action_dispatch；ghidra 0x15338, 0x1534B fd2_execute_ai_offensive_spell；ghidra 0x15946 fd2_score_item_candidate；ghidra 0x15A39, 0x15A4F, 0x15A98 fd2_ai_score_offensive_spell；ghidra 0x15B9A fd2_score_spell_candidate；ghidra 0x1C904 fd2_apply_heal_spell_to_target；ghidra 0x1CABB fd2_deduct_caster_mp | 修改 | 原文沒有寫；逐一看過 11 個呼叫者讀哪些欄位，其他 10 個都沒有讀 +2 |
| 四個恢復法術由 `fd2_apply_heal_spell_to_target` 讀 `damage`，不判定命中，表中 `hit_rate` 是 0 | ghidra 0x1C8F8-0x1C90C fd2_apply_heal_spell_to_target；src src/spell/spell.c:317-318,344-345,371-372,400-401；ghidra 0x61A58-0x61A73 data_fd2_battle_spell_effect_table | 修改 | 原文的讀取端只寫了傷害計算，補上恢復法術 |
| AI 以 `damage` 估算能否擊倒目標，分數相同時用它選法術 | ghidra 0x15B9A, 0x15C0E-0x15C12 fd2_score_spell_candidate；ghidra 0x15AEA-0x15AF3 fd2_ai_score_offensive_spell；src src/battle/btl_ai.c:51,109 | 修改 | 原文沒有列出 AI 這個讀取端 |

## L32-40 8:a813b554daec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 毒擊術、麻庳術表中是 10 與 50，實際用函式內的常數：機率 50%、傷害基礎值 10 | ghidra 0x61AB3-0x61AC0 data_fd2_battle_spell_effect_table；ghidra 0x22DBA-0x22DD6 fd2_cast_status_inflict_spell；src src/spell/spell.c:616-649 | 修改 | 原文沒有寫；只看表會以為改表就能改變這兩個法術的效果 |
| 封咒術表中是 0，實際與毒擊術、麻庳術相同 | ghidra 0x61A97-0x61A9D data_fd2_battle_spell_effect_table；ghidra 0x22DCB, 0x22DD0 fd2_cast_status_inflict_spell；src src/spell/spell.c:587-595 | 修改 | 原文沒有寫；補上表中看不出來的命中率與傷害 |
| 暗邪鬼表中是 0，依序施加中毒、封咒、麻痺 | ghidra 0x61AF2-0x61AF8 data_fd2_battle_spell_effect_table；ghidra 0x28654-0x286A8 fd2_execute_summon_spell_cast | 修改 | 原文沒有寫；補上 |
| 風妖精表中是 0，恢復量基礎值是程式中的常數 800 | ghidra 0x61AE4-0x61AEA data_fd2_battle_spell_effect_table；ghidra 0x285DC-0x285ED fd2_execute_summon_spell_cast | 修改 | 原文沒有寫；補上 |
| 四個劍技表中是 0，以施法者的 AP 計算，不判定命中 | ghidra 0x61AA5-0x61AAB, 0x61AC1-0x61AD5 data_fd2_battle_spell_effect_table；ghidra 0x277BF-0x27822, 0x27C26-0x27C35 fd2_execute_special_attack_skill；src src/anim/anispell.c:656-659 | 修改 | 原文沒有寫；補上 |

## L44-51 6:ab071b4449a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩欄由 `fd2_compute_aoe_targets` 解讀 | ghidra 0x14829-0x14837 fd2_compute_aoe_targets；ghidra 0x1D2AD-0x1D2BF, 0x1D314-0x1D32A fd2_spell_selection_menu_main | 保留 | |
| 小於 0x10 是從中心格起算的步數上限，每種地形都算 1 步 | ghidra 0x1483D-0x1485D fd2_compute_aoe_targets；ghidra 0x61646-0x61659 data_fd2_battle_movement_cost_table | 修改 | 原寫「從施法者算起」；中心格由呼叫者決定，對 `area` 來說是選定的格。補上地形花費 |
| 0x10 以上是十字形，長度是代碼減 0x10 | ghidra 0x148C7-0x1493E fd2_compute_aoe_targets | 保留 | |
| 只有音速刃的 `cast_range` 用到，值 0x14，直線 4 格 | ghidra 0x61ACF-0x61AD5 data_fd2_battle_spell_effect_table；run 以 Python 讀 FD2.EXE 的 36 筆，`cast_range` 與 `area` 大於 0x0F 的只有 0x1E 的 `cast_range` | 修改 | 原文沒有指出哪個法術用到；補上 |
| `cast_range` 是 0 的有碎岩術、地震術、裂地術、熾炎刀與 0x1F | ghidra 0x61A43-0x61A57, 0x61AC8-0x61ACE, 0x61AD6-0x61ADC data_fd2_battle_spell_effect_table | 修改 | 原文只舉 0x0A、0x0B、0x0C；熾炎刀與 0x1F 也是 0 |
| 碎岩術、地震術、裂地術的 `area` 是 5、7、9，其他都不超過 3 | ghidra 0x61A47, 0x61A4E, 0x61A55 data_fd2_battle_spell_effect_table；run 以 Python 讀 FD2.EXE 的 36 筆，逐筆看過 `area` | 保留 | |

## L53-57 4:2c70c408a2a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 玩家施放音速刃時不看 `area`，收集直線上的敵人 | ghidra 0x1D308-0x1D30B, 0x1D339-0x1D35C fd2_spell_selection_menu_main；ghidra 0x14A81-0x14AFC fd2_scan_chars_along_line_with_team_filter | 修改 | 原文沒有寫這個例外 |
| AI 評估法術時把整個 `cast_range` 當步數 | ghidra 0x15A4F-0x15A60 fd2_ai_score_offensive_spell | 修改 | 原文沒有寫這個例外 |
| 音速刃的 AI 分數一律是 0，所以不會施放 | ghidra 0x15BA0, 0x15C21, 0x15CB0, 0x15CF9, 0x15D30, 0x15D71-0x15D98 fd2_score_spell_candidate；ghidra 0x1534F-0x15356 fd2_execute_ai_offensive_spell | 修改 | 原文沒有寫；評分函式沒有 0x1E 的分支，分數低於 6 就不施法 |

## L61-68 7:7157cfe12bce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0 是敵方、1 是敵方以外的隊伍、3 是只限我方 | ghidra 0x14992-0x149D2 fd2_compute_aoe_targets；src src/include/common.h:93-98 | 保留 | |
| 1 的法術是 0x0D..0x15、行動術、風妖精、破壞神；3 的只有傳送術；其餘是 0 | ghidra 0x619FD-0x61AF8 data_fd2_battle_spell_effect_table；run 以 Python 讀 FD2.EXE 的 36 筆，依 +6 分組列出 | 修改 | 原文只指出值 3 的法術；補上每個值各有哪些法術 |
| 敵方 AI 會反過來：0 變 1，其他變 0；友軍 AI 照原值 | ghidra 0x15331-0x1534B fd2_execute_ai_offensive_spell；ghidra 0x15A8D-0x15A91, 0x15B40-0x15B5C fd2_ai_score_offensive_spell；src src/battle/btl_ai.c:51,105,109,128 | 修改 | 原文只寫「以我方施法者來看」；補上 AI 的轉換方式 |
| 玩家施放 `cast_range` 是 0 的法術時固定以敵方為目標，不讀這一欄 | ghidra 0x1D366-0x1D38E fd2_spell_selection_menu_main；ghidra 0x61A49, 0x61A50, 0x61A57, 0x61ACE, 0x61ADC data_fd2_battle_spell_effect_table | 修改 | 原文沒有寫；補上 |

## L72-72 1:4ea2b892a55e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各法術的數值見 `assets/spells.md` | repo assets/spells.md | 保留 | |
| 0x1F 沒有名稱，內容與 0x1D 完全相同 | ghidra 0x61AC8-0x61ACE, 0x61AD6-0x61ADC data_fd2_battle_spell_effect_table；data FDTXT.DAT[0]；src src/include/common.h:637 | 修改 | 原寫「全 36 entries 數值見 `assets/spells.md`」；那份文件沒有列 0x1F |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 火炎術與天火術兩筆的 byte 與解析 | ghidra 0x619FD-0x61A03, 0x61A12-0x61A18 data_fd2_battle_spell_effect_table | 刪除 | 原在「entry sample」一節；內容沒錯，但與 `assets/spells.md` 的數值重複 |
