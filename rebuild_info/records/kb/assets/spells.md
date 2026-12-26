# assets/spells.md

判斷者：agent
commit：c530ae994

## L3-7 3:e6a820346b43

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號 0x00..0x23，共 36 個 | ghidra 0x619FD-0x61AF8 data_fd2_battle_spell_effect_table；src src/include/common.h:605-642 | 保留 |  |
| 0x1F 是空槽，沒有名稱也沒有單位會 | data FDTXT.DAT[0]；run 以 Python 讀 FD2.EXE 的角色基本資料、習得表與 FDFIELD.DAT 全部出場紀錄的法術位元，沒有任何一筆含 0x1F | 修改 | 原文只在表後寫「0x1F 空缺」；補上沒有名稱也沒有單位會 |
| 會的法術記在 `spells_known_bitmap`，5 bytes、40 個位元，第 n 個位元代表編號 n | src src/include/common.h:676；src src/spell/spellsel.c:46-58 fd2_build_usable_spell_list；src src/spell/spellsel.c:91-99 fd2_grant_spell_to_char | 修改 | 原寫 `pSpells_known_bitmap` 與「40 spells」；欄位的正確名稱是 `spells_known_bitmap`，法術只有 36 個，多出的位元沒有用到 |
| struct 與範圍代碼的算法在 `spell_effect.md` | repo assets/tables/spell_effect.md | 改成連結 | 原在「struct layout」一節重複位址與筆數；改成開頭一句連結 |
| 範圍 0 只影響選定的那一格；距離 0 以施法者為中心、不必選格 | src src/battle/btl_aitg.c:699-735 fd2_compute_aoe_targets；src src/spell/spellsel.c:450-463 fd2_spell_selection_menu_main | 修改 | 原文沒有說明表中兩個 0 的意義 |
| 0x1F 的內容見 C051 | repo cut_content/units.md | 改成連結 | 新增的連結 |

## L11-49 38:08d30ef44c49

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號與名稱 | compare 名稱 | 修改 | 「祛麻術」改成「袪麻術」、「麻痹術」改成「麻庳術」；遊戲字模就是這樣寫 |
| 攻擊、恢復、輔助、解除狀態、附加狀態、移動、召喚的分類 | src src/battle/btl_aisc.c:60-138 fd2_score_spell_candidate；src src/spell/spell.c:431-649；src src/spell/spelleff.c:509-549 fd2_cast_spell_17_teleport；src src/spell/spelleff.c:1016-1057 fd2_execute_reactivate_spell_id_25；src src/spell/spellcin.c:1497-1534 fd2_execute_summon_spell_cast | 修改 | 「控場（沉默）」改成「附加狀態（封咒）」，「解狀態」改成「解除狀態」，與正文用詞一致；0x20、0x21 補上攻擊、恢復 |
| 咒殺術是敵方專用 | data FDFIELD.DAT[73]；data FDFIELD.DAT[76]；data FDFIELD.DAT[85]；run 以 Python 讀 FD2.EXE 的角色基本資料、習得表與 FDFIELD.DAT 全部出場紀錄的法術位元，0x09 只出現在敵方的 0x6B 與 0x7F | 保留 |  |
| 四個劍技各屬於索爾、羅德曼、鐵諾、蜜蒂 | ghidra 0x626B3-0x627A2 data_fd2_battle_spell_learning_table；data FDFIELD.DAT[67]+0x9D-0xB6；run 以 Python 讀 FD2.EXE 的角色基本資料、習得表與 FDFIELD.DAT 全部出場紀錄的法術位元，0x18、0x1C、0x1D、0x1E 的玩家角色只有這四人（敵方的獸人隊長也有 0x1E，但 AI 不會施放） | 保留 |  |
| 火、雷、光、地是依名稱的分類，程式沒有屬性相剋；只有地系三個法術打不到飛行單位 | src src/battle/battle.c:338-353 fd2_calc_magic_damage | 修改 | 原文只列出屬性，容易讀成有相剋；傷害只看目標的職業，不看法術的屬性 |

## L53-73 20:58b137aa7ff6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻擊法術的各欄數值 | compare 攻擊 | 修改 | 咒殺術的實際傷害原寫 899-998；依程式的算式最大是 899 + 98 = 997。「最大傷害」改名「基礎傷害」，因為實際傷害不會達到它 |
| 實際傷害的算式 | ghidra 0x1C850-0x1C8A0 fd2_apply_damage_and_award_xp；src src/battle/battle.c:266-267 fd2_apply_damage_and_award_xp | 修改 | 原文只列範圍，沒有算式 |
| 表中是沒有魔法抗性時的值，抗性先折算基礎傷害 | src src/battle/battle.c:324-340 fd2_calc_magic_damage；repo assets/tables/job_magic_resist.md | 修改 | 原文沒有提到抗性 |
| 每個目標各自判定命中與傷害 | src src/spell/spelleff.c:350-358 fd2_execute_offensive_full_screen_flash_spell；src src/spell/spelleff.c:649-657 fd2_execute_offensive_targeted_spell；src src/spell/spellcin.c:150-157 fd2_cast_earthquake_spell_with_screen_shake；src src/anim/anispell.c:798-809 fd2_play_spell_cast_sequence；src src/spell/spelleff.c:289-297 fd2_apply_attack_spell_damage | 修改 | 原文沒有寫；補上 |
| 地系三個法術對飛行單位無效 | src src/battle/battle.c:343-347 fd2_calc_magic_damage | 修改 | 原寫「只能攻擊地面敵人」；飛行單位仍會被選為目標，只是一定無效 |
| 飛行的判定見 `battle.md` | repo program_info/battle.md | 改成連結 | 飛行的判定是機制，正本在 `program_info/battle.md` |
| 只有龍人法師與暗黑龍會咒殺術，玩家的角色學不到 | data FDFIELD.DAT[73]；data FDFIELD.DAT[76]；data FDFIELD.DAT[85]；src src/include/common.h:494,514；run 以 Python 讀 FD2.EXE 的角色基本資料、習得表與 FDFIELD.DAT 全部出場紀錄的法術位元，0x09 只有這兩種單位 | 修改 | 原寫「敵人專用」；補上是哪些單位 |

## L77-87 10:93ac48e767f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 劍技的距離、範圍、MP | compare 劍技 | 保留 |  |
| 音速刃的距離是直線 4 格 | src src/spell/spellsel.c:442-448 fd2_spell_selection_menu_main；ghidra 0x61ACF-0x61AD5 data_fd2_battle_spell_effect_table | 保留 |  |
| 劍技的角色 | ghidra 0x626B3-0x627A2 data_fd2_battle_spell_learning_table；data FDFIELD.DAT[67]+0x9D-0xB6 | 保留 |  |
| AP 倍率 1.5、1.2、1.8、2.0 | ghidra 0x277B5-0x27822 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1054-1065 fd2_execute_special_attack_skill；src src/include/spell.h:12-15 | 保留 |  |
| 破龍擊移動後不可用，其他三個可以；例外的是角色而不是法術 | ghidra 0x18A5F-0x18A72 fd2_player_action_menu_loop；src src/ui_menu/menu.c:443-449 fd2_player_action_menu_loop | 修改 | 原文只有 Y／N，看起來像劍技本身的性質；程式看的是角色，蜜蒂、羅德曼與劍聖鐵諾移動後任何法術都能用 |
| 劍技一定命中；基礎傷害是 AP × 倍率減 DP，再加亂數，抗性與地形不影響 | ghidra 0x27C26-0x27C35 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1064-1065,1144-1147 fd2_execute_special_attack_skill | 修改 | 原文只寫命中率 100%；補上傷害怎麼算 |
| 音速刃打中選定方向 4 格內的所有敵人 | src src/battle/btl_aitg.c:284-329 fd2_scan_chars_along_line_with_team_filter；src src/spell/spellsel.c:442-448 fd2_spell_selection_menu_main | 修改 | 原文的範圍 0 容易誤會成只打一格；補上 |
| 索爾與鐵諾要轉職為劍聖後才學得到 | ghidra 0x626E3-0x626E4 data_fd2_battle_spell_learning_table；ghidra 0x626FB-0x626FC data_fd2_battle_spell_learning_table；src src/include/common.h:446-447；run 以 Python 讀 FD2.EXE 的成長表，習得表第 4、6 筆只由 0x20 與 0x22 使用 | 修改 | 原文沒有寫；補上 |
| 羅德曼加入時已經會淒煌斬 | data FDFIELD.DAT[67]+0x9D-0xB6；src src/field/chend2.c:562-568 fd2_chapter_23_end；src src/save/save.c:41-60 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫；他的基本資料沒有這個法術，是第 23 章的出場紀錄帶進隊伍的 |
| 目標的 DP 比 AP × 倍率高時傷害是負數，反而替目標補血 | ghidra 0x276EC fd2_execute_special_attack_skill；run 以未修改的原版重現：劍技打 DP 高於傷害的目標，目標 HP 增加 | 保留 |  |

## L91-98 7:ece74df35347

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 恢復法術的各欄數值 | compare 恢復 | 修改 | 風妖精移到召喚法術：它的 800 是程式中的常數，不是表中的值。「最大恢復」改名「基礎恢復量」 |
| 算式與傷害相同，不判定命中，HP 不超過上限 | src src/battle/battle.c:180-192,218-226；src src/spell/spellcin.c:257-261 fd2_execute_variant_b_heal_cast | 修改 | 原文沒有寫；補上 |

## L102-121 18:fc8902e79abf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輔助法術的距離、範圍、MP | compare 輔助 | 修改 | 名稱改成「袪麻術」「麻庳術」 |
| 魔刃術、魔鎧術增加 15% 再加 1，捨去小數 | src src/spell/spelleff.c:819-826 fd2_cast_ap_boost_spell；src src/spell/spelleff.c:899-906 fd2_cast_dp_boost_spell；src src/include/spell.h:119-120 | 修改 | 原寫 +15%；程式另外加 1 |
| 風行術命中與迴避各加 15 | src src/spell/spelleff.c:972-976 fd2_cast_speed_boost_spell；src src/include/common.h:372 | 保留 |  |
| 解毒術、袪麻術各解除中毒、麻痹 | src src/spell/spell.c:523-559；src src/spell/spelleff.c:457-466 fd2_cast_status_cure_spell | 保留 |  |
| 封咒不能施法 | src src/ui_menu/menu.c:588-590 fd2_player_inline_action_menu_dispatch；src src/battle/btl_aisc.c:302-304 fd2_ai_score_offensive_spell | 保留 |  |
| 中毒每回合損失 HP 上限的 1/10 | src src/battle/btl_turn.c:54-62 fd2_tick_status_effects_and_show_messages | 保留 |  |
| 麻痹不能行動，也不能反擊 | src src/ui_menu/menu.c:274-277；src src/battle/btl_ai.c:48-50,102-104,125-127；src src/battle/battle.c:988-990 fd2_check_can_counter_attack | 修改 | 原文只寫「麻痹」，沒有說明效果 |
| 行動術讓已行動的單位再次行動 | src src/spell/spelleff.c:1036-1050 fd2_execute_reactivate_spell_id_25 | 保留 |  |
| 回合數是隨機 2 到 5 | ghidra 0x22DED-0x22E01 fd2_cast_status_inflict_spell；src src/spell/spelleff.c:819-820,899-900,973-974,1174 | 保留 |  |
| 陣營的回合開始時先扣中毒的 HP 再減 1，減到 0 解除；中毒扣 2 到 5 次，封咒與麻痹影響 1 到 4 個回合 | src src/battle/btl_turn.c:42-112 fd2_tick_status_effects_and_show_messages；src src/battle/btl_turn.c:695-726 fd2_run_full_turn_cycle | 修改 | 原文只寫 2-5 回合；行動前會先減 1，所以封咒與麻痹實際擋住的回合少 1 |
| 同一種增益或狀態不疊加，也不延長 | src src/spell/spelleff.c:817-831,897-911,972-984,1165-1185 | 修改 | 原文沒有寫；補上 |
| 封咒術、毒擊術、麻庳術的成功率 50%，成功時造成 9 點傷害 | ghidra 0x22DBA-0x22DD6 fd2_cast_status_inflict_spell；src src/battle/battle.c:266-267 fd2_apply_damage_and_award_xp；src src/include/common.h:373-374 | 修改 | 原寫毒擊與麻痹成功時附加 10 點傷害；10 是傳入的基礎值，依算式是 9 點，封咒術也有 |
| 職業是機兵或？？？的單位免疫 | src src/spell/spelleff.c:1163-1165 fd2_cast_status_inflict_spell；src src/include/common.h:560-561 | 修改 | 原文沒有寫；補上 |
| 解毒術、袪麻術成功時恢復 9 點 HP，不超過上限；沒有該狀態時沒有作用 | ghidra 0x22B88-0x22B92 fd2_cast_status_cure_spell；src src/battle/battle.c:182-192 fd2_apply_hp_heal_and_award_xp；src src/spell/spelleff.c:460-469 fd2_cast_status_cure_spell | 修改 | 原寫恢復 10 點；10 是傳入的基礎值，依算式是 9 點 |
| 傳送術只能選一名我方單位，不能選施法者自己 | src src/spell/spellsel.c:392-404 fd2_spell_selection_menu_main；ghidra 0x61A9E-0x61AA4 data_fd2_battle_spell_effect_table | 修改 | 原文沒有寫對象的限制；補上 |
| 目的地不能有其他存活單位，也必須是能進入的地形 | src src/input/input.c:926-955 fd2_wait_for_action_target_input | 修改 | 原寫「傳送至地圖任何地點」；程式有這兩個限制 |
| 各函式見 `spell.md` | repo program_info/spell.md | 改成連結 | 函式與流程是機制，正本在 `program_info/spell.md` |

## L125-131 6:dd02e9387128

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 召喚法術的距離、範圍、MP | compare 召喚 | 修改 | 原本分散在恢復與輔助兩張表；它們的效果由同一個函式執行，集中成一張 |
| 風妖精解除中毒、麻痹與封咒，基礎恢復量 800 | ghidra 0x285AC-0x285ED fd2_execute_summon_spell_cast；src src/spell/spellcin.c:1500-1512 fd2_execute_summon_spell_cast；src src/battle/battle.c:182-186 fd2_apply_hp_heal_and_award_xp | 修改 | 原文只寫恢復，漏了解除三種狀態 |
| 破壞神依序施加魔刃、魔鎧、風行 | ghidra 0x285FB-0x28643 fd2_execute_summon_spell_cast | 保留 |  |
| 暗邪鬼依序施加毒擊、封咒、麻庳，各自判定 | ghidra 0x28654-0x286A8 fd2_execute_summon_spell_cast | 修改 | 原寫麻痹、封咒、毒擊；順序改成程式的順序，並補上各自判定 |
| 四種召喚法術只有轉職為召喚師的悠妮學得到 | ghidra 0x62797-0x627A2 data_fd2_battle_spell_learning_table；src src/include/common.h:451；run 以 Python 讀 FD2.EXE 的角色基本資料、習得表與 FDFIELD.DAT 全部出場紀錄的法術位元，0x20..0x23 只在習得表第 19 筆，只由 0x34 使用 | 修改 | 原文沒有寫；補上 |
| 由 `fd2_execute_summon_spell_cast` 執行 | src src/anim/anispell.c:651-655 fd2_play_spell_cast_sequence | 修改 | 原文沒有寫；補上 |

## L135-135 1:e979362feb93

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 升到習得表列的等級時學會法術 | src src/battle/btl_turn.c:1174-1195 fd2_process_xp_and_level_up_for_char；src src/spell/spellsel.c:82-100 fd2_grant_spell_to_char | 修改 | 原寫加入 `known_spells`，沒有這個名稱；改用白話 |
| 習得表見 `spell_learning.md` | repo assets/tables/spell_learning.md | 改成連結 | 習得表的內容在 `assets/tables/spell_learning.md` |
| 各角色的學習等級見 `characters.md` | repo assets/characters.md | 改成連結 | 原寫「每名角色的法術習得段」；那份文件是一張總表，兩節併成一節 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `data_fd2_battle_spell_effect_table` 的位址與筆數 | ghidra 0x619FD data_fd2_battle_spell_effect_table | 刪除 | 原在「struct layout」一節；內容沒錯，與 `assets/tables/spell_effect.md` 重複 |
| 這四個法術在其他文件中稱為必殺技 | repo resource_info/figani.md；src src/spell/spellcin.c:1064-1065 fd2_execute_special_attack_skill | 刪除 | 各文件一律稱「劍技」，不再需要這句 |

## 比對 名稱

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆的 GAME_TEXT_SPELL_NAME_BASE（0x1B9）頁起；0x1F 的名稱頁空白，不列"
heading = "法術 ID 對照"
index = 'int(cell["ID"], 16)'
indexes = '[*range(0x1F), *range(0x20, 0x24)]'

[source]
symbol = "data_fd2_battle_spell_effect_table"

[columns]
"ID" = 'i'
"名稱" = 'text(0x1B9 + i)'

[skip]
"類別" = "說明用的分類，不是資料欄位；由判斷者核對"
```

## 比對 攻擊

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆的 GAME_TEXT_SPELL_NAME_BASE（0x1B9）頁起；數值是 table.h 的 struct spell_effect；實際值依 fd2_apply_damage_and_award_xp（恢復是 fd2_apply_hp_heal_and_award_xp）的算式取亂數 0 與 99"
heading = "1. 攻擊法術"
index = '[text(0x1B9 + k) for k in range(count)].index(cells[0])'
indexes = '[*range(0x0D), 0x20]'

[source]
symbol = "data_fd2_battle_spell_effect_table"

[columns]
"#1" = 'text(0x1B9 + i)'
"距離" = 'e.cast_range'
"範圍" = 'e.area'
"MP" = 'e.mp_cost'
"基礎傷害" = 'e.damage'
"實際傷害" = 'f"{e.damage * 9 // 10}-{e.damage * 9 // 10 + 99 * e.damage // 1000}"'
'命中率 ~ ^(\d+)%$' = 'e.hit_rate'
```

## 比對 劍技

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆的 GAME_TEXT_SPELL_NAME_BASE（0x1B9）頁起；數值是 table.h 的 struct spell_effect；cast_range 0x10 以上是直線，格數減 0x10"
heading = "2. 劍技"
index = '[text(0x1B9 + k) for k in range(count)].index(cells[0])'
indexes = '[0x18, 0x1C, 0x1D, 0x1E]'

[source]
symbol = "data_fd2_battle_spell_effect_table"

[columns]
"#1" = 'text(0x1B9 + i)'
'距離 ~ (\d+)$' = 'e.cast_range - 0x10 if e.cast_range >= 0x10 else e.cast_range'
"範圍" = 'e.area'
"MP" = 'e.mp_cost'

[skip]
"角色" = "來自習得表與出場紀錄，由判斷者核對"
"AP 倍率" = "程式中的常數，由判斷者核對"
"移動後可用" = "fd2_player_action_menu_loop 的判斷，由判斷者核對"
```

## 比對 恢復

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆的 GAME_TEXT_SPELL_NAME_BASE（0x1B9）頁起；數值是 table.h 的 struct spell_effect；實際值依 fd2_apply_damage_and_award_xp（恢復是 fd2_apply_hp_heal_and_award_xp）的算式取亂數 0 與 99"
heading = "3. 恢復法術"
index = '[text(0x1B9 + k) for k in range(count)].index(cells[0])'
indexes = '[*range(0x0D, 0x11)]'

[source]
symbol = "data_fd2_battle_spell_effect_table"

[columns]
"#1" = 'text(0x1B9 + i)'
"距離" = 'e.cast_range'
"範圍" = 'e.area'
"MP" = 'e.mp_cost'
"基礎恢復量" = 'e.damage'
"實際恢復量" = 'f"{e.damage * 9 // 10}-{e.damage * 9 // 10 + 99 * e.damage // 1000}"'
```

## 比對 輔助

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆的 GAME_TEXT_SPELL_NAME_BASE（0x1B9）頁起；數值是 table.h 的 struct spell_effect"
heading = "4. 輔助法術"
index = '[text(0x1B9 + k) for k in range(count)].index(cells[0])'
indexes = '[*range(0x11, 0x18), 0x19, 0x1A, 0x1B]'

[source]
symbol = "data_fd2_battle_spell_effect_table"

[columns]
"#1" = 'text(0x1B9 + i)'
"距離" = 'e.cast_range'
"範圍" = 'e.area'
"MP" = 'e.mp_cost'

[skip]
"效果" = "程式行為的文字說明，由判斷者核對"
```

## 比對 召喚

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆的 GAME_TEXT_SPELL_NAME_BASE（0x1B9）頁起；數值是 table.h 的 struct spell_effect；0x20 列在攻擊法術的表"
heading = "5. 召喚法術"
index = '[text(0x1B9 + k) for k in range(count)].index(cells[0])'
indexes = '[0x21, 0x22, 0x23]'

[source]
symbol = "data_fd2_battle_spell_effect_table"

[columns]
"#1" = 'text(0x1B9 + i)'
"距離" = 'e.cast_range'
"範圍" = 'e.area'
"MP" = 'e.mp_cost'

[skip]
"效果" = "程式行為的文字說明，由判斷者核對"
```
