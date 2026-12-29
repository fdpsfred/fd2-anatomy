# program_info/battle.md

判斷者：agent
commit：f3e99d2fe

## L3-17 13:d42984dcb570

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各主題的正本：單位資料、法術、演出、尋路、章節事件 | repo program_info/overview.md；repo program_info/spell.md；repo program_info/anim.md；repo program_info/pathfind.md；repo program_info/field.md | 保留 | |
| `battle.c` 是亂數、傷害、戰鬥數值、飛行與反擊 | src src/battle/battle.c:78 fd2_advance_rng_state；src src/battle/battle.c:322 fd2_calc_magic_damage；src src/battle/battle.c:908 fd2_recalculate_combat_stats；src src/battle/battle.c:420 fd2_check_char_is_flying；src src/battle/battle.c:976 fd2_check_can_counter_attack | 修改 | 原本只列檔名，沒有說各檔的內容 |
| `btl_init.c` 是戰場開始時的狀態與單位數值 | src src/battle/btl_init.c:25 fd2_init_battle_state_for_chapter；src src/battle/btl_init.c:93 fd2_init_runtime_char_for_battle | 修改 | 同上 |
| `btl_turn.c` 是回合、狀態、勝敗、掉落物與升級 | src src/battle/btl_turn.c:611 fd2_run_full_turn_cycle；src src/battle/btl_turn.c:32 fd2_tick_status_effects_and_show_messages；src src/battle/btl_turn.c:358 fd2_check_battle_end_condition；src src/battle/btl_turn.c:888 fd2_process_battle_drop_entries；src src/battle/btl_turn.c:1110 fd2_process_xp_and_level_up_for_char | 修改 | 同上 |
| `btl_ai.c` 是友軍與敵方的回合、AI 類別與執行 | src src/battle/btl_ai.c:37 fd2_npc_turn_phase_team1；src src/battle/btl_ai.c:650 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:178 fd2_execute_ai_physical_attack | 修改 | 同上 |
| `btl_aisc.c` 是評分，`btl_aitg.c` 是找目標、走位與休息 | src src/battle/btl_aisc.c:566 fd2_ai_score_physical_attack；src src/battle/btl_aitg.c:680 fd2_compute_aoe_targets；src src/battle/btl_aitg.c:503 fd2_ai_walk_to_target_tile；src src/battle/btl_aitg.c:412 fd2_ai_pass_turn_with_heal | 修改 | 同上 |

## L21-29 7:6151c15d5b4a

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有獨立的戰鬥迴圈，`main` 反覆呼叫主迴圈直到結束碼不是 0 | src src/life/main.c:138-168；src src/ui_menu/menu.c:199 fd2_game_main_loop | 保留 | |
| 初始化載入戰場、清掉事件狀態、回合數設成 1 | src src/battle/btl_init.c:25-43 fd2_init_battle_state_for_chapter；ghidra 0x205DA fd2_init_battle_state_for_chapter | 保留 | |
| 我方全部陣亡、已行動或麻痺時跑電腦的回合 | ghidra 0x135C5 fd2_check_all_player_acted_or_incapacitated；src src/battle/btl_turn.c:222-250 fd2_check_all_player_acted_or_incapacitated | 保留 | |
| 選擇結束回合、全體移動之後也會跑 | ghidra 0x17272 fd2_field_command_menu_loop；ghidra 0x17154 fd2_field_command_menu_loop | 修改 | 原文只寫由指令選單觸發，沒有分出全體移動 |

## L33-40 6:c02bd5b2b198

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰鬥的機率都用這個亂數，畫面效果也用 | ghidra 0x4E893 fd2_advance_rng_state；run 以 Ghidra 列出 0x4E893 的全部 39 個呼叫點，包含對話頭像眨眼 | 修改 | 原文列了 39 個呼叫點各自的除法寫法，那是重建時的細節，已刪除 |
| 加 0x9014 再向左循環移位 3 位元，回傳新的種子，高 16 位元是 0 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state | 保留 | |
| 種子只有這個函式讀寫，初值 0，不存檔 | ghidra 0x4E895 fd2_advance_rng_state；ghidra 0x4E8A8 fd2_advance_rng_state；run 以 Ghidra 列出 0x627B8 的全部引用，只有這兩處 | 修改 | 補上不存檔；存檔的程式沒有引用它 |
| 啟動時先呼叫 `rand() % 0x100` 次，`srand` 沒有呼叫者 | ghidra 0x25D90-0x25DAF main；run 以 Ghidra 列出 0x3C94F（srand）的引用，沒有呼叫者；ghidra 0x3C92D rand | 保留 | |
| 次數固定是 198，之後種子固定是 0x5885 | ghidra 0x3C92D rand；run 以小腳本照 rand 的算式（種子初值 1）算出第一個值取 0x100 的餘數是 198，再從 0 前進 198 次得到 0x5885 | 修改 | 新增；原文只說「先推進共用 seed」，沒有給結果 |

## L44-55 9:766e6cc37236

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號小於 0x44 的 HP、MP 是基礎值加成長最小值乘以等級減 1；AP、DP、DX 乘以等級 | ghidra 0x10E42-0x10EB9 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:93-258 fd2_init_runtime_char_for_battle | 修改 | 原文沒有說成長值取的是最小值，並把這一類稱為「玩家陣營單位」；區分的是角色編號，不是隊伍 |
| 編號 0x44 以上五項都是每等級係數乘以等級 | ghidra 0x10DB4-0x10E19 fd2_init_runtime_char_for_battle | 保留 | |
| 種族、職業、移動力照抄 | src src/battle/btl_init.c:93-258 fd2_init_runtime_char_for_battle；ghidra 0x10C50 fd2_init_runtime_char_for_battle | 保留 | |
| 欄位與數值 | repo assets/tables/character_base.md；repo assets/tables/character_growth.md；repo assets/tables/enemy_data.md | 改成連結 | 原文重述敵人表各欄的位移 |

## L57-69 9:a6e43c54a3e4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依出場紀錄建立單位，等級取自紀錄；經驗值我方是 0，其他隊伍 0xFF | ghidra 0x10FCE-0x10FDD fd2_init_runtime_char_for_battle | 修改 | 補上經驗值的初值，它是友軍讓敵人升級的原因之一 |
| 加入隊伍名單時用 `fd2_init_runtime_char_from_base_growth`，等級取自角色基礎表 | ghidra 0x112EE-0x1131B fd2_init_runtime_char_from_base_growth；ghidra 0x113D5-0x11422 fd2_init_runtime_char_from_base_growth；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 新增；原文漏了這個入口 |
| 進入戰場時複製名單 | repo program_info/rsrc.md | 改成連結 | 正本是 rsrc.md；原文沒有說我方隊員不重算 |
| 章節結束時寫回名單 | repo program_info/save.md | 改成連結 | 正本是 save.md |
| 換裝備、升級與狀態結束時重算 | ghidra 0x1BFB2 fd2_item_command_menu_dispatch；ghidra 0x1C07C fd2_equip_unequip_inventory_menu；ghidra 0x1E3E2 fd2_process_xp_and_level_up_for_char；ghidra 0x1AA10 fd2_tick_status_effects_and_show_messages | 修改 | 新增 |
| AP、DP 含裝備後乘 1.15；命中與迴避從基本 DX 開始，風行術加 15 | src src/battle/battle.c:908-954 fd2_recalculate_combat_stats；ghidra 0x1B750 fd2_recalculate_combat_stats；ghidra 0x5018D | 修改 | 原文只說兩者由 DX 加裝備算出，沒有狀態的效果；欄位舊名 `dx_current`、`stat4_current` 改成 `hit`、`evade` |
| 名單用 `fd2_recompute_runtime_char_total_stats`，不看狀態 | src src/battle/battle.c:852-890 fd2_recompute_runtime_char_total_stats；ghidra 0x1145A fd2_recompute_runtime_char_total_stats | 修改 | 新增 |

## L73-82 7:0756c577f7ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合循環的四個步驟、事件的時機、中途的檢查與回合數 | repo program_info/field.md | 改成連結 | 正本是 field.md；原本在這裡重述四個步驟，函式名稱、清除旗標與移動游標已補進 field.md |
| 休息的回復量、上限與沒有作用的情形 | ghidra 0x1A3FC-0x1A47F fd2_run_full_turn_cycle；ghidra 0x14002, 0x1400A, 0x140F4-0x1410A fd2_ai_pass_turn_with_heal；src src/battle/btl_aitg.c:412-464 fd2_ai_pass_turn_with_heal | 修改 | 原本在「移動與休息」與 anim.md 各寫一次，收到這裡 |
| 什麼時候休息 | src src/battle/btl_turn.c:659-687 fd2_run_full_turn_cycle；ghidra 0x19082 fd2_player_inline_action_menu_dispatch；ghidra 0x13BC5 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:704-791 fd2_enemy_turn_action_dispatcher | 修改 | 收齊三種情形 |
| 各章的音樂 | repo program_info/audio.md | 改成連結 | 正本是 audio.md |

## L84-91 6:6e4e9b36777d

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只處理該隊伍活著的單位；中毒損失 HP 上限的 1/10 | ghidra 0x1A8B7-0x1A8D0 fd2_tick_status_effects_and_show_messages；src src/battle/btl_turn.c:32-113 fd2_tick_status_effects_and_show_messages | 保留 | |
| 死亡動畫後執行章節的行動後處理；沒有收集掉落物 | ghidra 0x1A941 fd2_tick_status_effects_and_show_messages；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages | 修改 | 新增；中毒死亡不留掉落物是原版 bug，全文在 known_bugs.md |
| 六種狀態各減 1，到 0 顯示訊息並重算 | ghidra 0x1AA10 fd2_tick_status_effects_and_show_messages；src src/battle/btl_turn.c:80-113 fd2_tick_status_effects_and_show_messages | 修改 | 「FD2 沒有睡眠狀態」的澄清與欄位位移已刪除 |
| 勝敗的條件 | repo program_info/field.md | 改成連結 | 正本是 field.md「勝敗判定」 |

## L95-115 17:0faf4d270921

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式用相同公式，特寫不寫 HP，快速模式寫 HP 並閃爍調色盤 | ghidra 0x29F72 fd2_calculate_combat_hit_outcome；src src/battle/battle.c:1110-1225 fd2_execute_attack_damage_calculation；src src/anim/anicine.c:855-921 fd2_execute_combat_hit_cinematic | 修改 | 原寫快速模式的函式「含命中／爆擊動畫」；它只閃爍調色盤，命中動畫是另一個函式 |
| 玩家一律用特寫，電腦依速度設定 | repo program_info/anim.md | 改成連結 | 正本是 anim.md「物理攻擊」 |
| 地形修正，飛行單位不套用 | ghidra 0x1ED7E-0x1EE04 fd2_execute_attack_damage_calculation；src src/battle/battle.c:489-600 fd2_calculate_combat_hit_outcome | 保留 | |
| 下毒在命中前判定，中毒 rng % 4 + 2 回合 | ghidra 0x2A0FF-0x2A12F fd2_calculate_combat_hit_outcome；ghidra 0x1EE29-0x1EE5D fd2_execute_attack_damage_calculation | 保留 | |
| 命中的條件 | ghidra 0x2A147-0x2A162 fd2_calculate_combat_hit_outcome；ghidra 0x1EEBC-0x1EED7 fd2_execute_attack_damage_calculation | 保留 | |
| 暴擊率含武器特效的機率，成立時 DP 減半 | ghidra 0x1EE17-0x1EE20 fd2_execute_attack_damage_calculation；ghidra 0x1EEE4-0x1EF6A fd2_execute_attack_damage_calculation；ghidra 0x2A16E-0x2A192 fd2_calculate_combat_hit_outcome | 修改 | 原本的公式漏了武器的加成，只在後面的文字提到 |
| 傷害乘 9/10，再加亂數，HP 最低到 0 | ghidra 0x1EF6E-0x1EFB5 fd2_execute_attack_damage_calculation；ghidra 0x2A19D-0x2A1EE fd2_calculate_combat_hit_outcome | 保留 | |
| 除法捨去小數，數值小時地形修正變成 0 | ghidra 0x1EDA0-0x1EDBF fd2_execute_attack_damage_calculation | 保留 | |

## L117-120 4:845ca74ea559

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地形修正的數值 | repo resource_info/fdshap.md | 改成連結 | 正本是 fdshap.md |
| 職業暴擊率 | repo assets/tables/job_crit.md | 改成連結 | 正本是 job_crit.md |
| 武器特效的編號與意義；一件武器最多一種 | repo assets/tables/item_effect.md；src src/include/table.h:37-38 | 改成連結 | 原寫「武器 class」與 `weapon_elem`；欄位現名是 `special_type` 與 `special_chance` |
| 沒有打中也可能中毒是原版 bug | ghidra 0x2A104 fd2_calculate_combat_hit_outcome；ghidra 0x1EE32 fd2_execute_attack_damage_calculation；run 相關結果 R-05：未修改的原版以 runtime 確認 | 修改 | 原文寫了現象，沒有說是 bug |

## L122-123 2:31b2df47ffd5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 飛行的條件：職業龍騎士，或種族龍人、魔族，達克塞例外 | ghidra 0x1F1A3-0x1F1CB fd2_check_char_is_flying；src src/battle/battle.c:420-435 fd2_check_char_is_flying | 修改 | 舊欄位名 `archetype_flag` 改成種族，並寫出名稱 |
| 不受地形修正，也不受三個地系法術傷害 | ghidra 0x1ED7E-0x1EE04 fd2_execute_attack_damage_calculation；ghidra 0x1C7DA-0x1C7EB fd2_calc_magic_damage | 保留 | |

## L127-132 4:d12a073adb42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每次攻擊抽一次 3% 的連打 | ghidra 0x2946A-0x29480 fd2_execute_combat_hit_cinematic；ghidra 0x1E8B1-0x1E8D4 fd2_animate_combat_hit_with_hp_drain；src src/include/anim.h:271 | 保留 | |
| 特寫中武器特效與 3% 相加，最多 3 下 | ghidra 0x294DA-0x294E9 fd2_execute_combat_hit_cinematic；src src/anim/anicine.c:845-859 fd2_execute_combat_hit_cinematic | 修改 | 原寫兩者都只是「強制雙擊」 |
| 快速模式最多 2 下 | src src/anim/anicombt.c:883-895 fd2_animate_combat_hit_with_hp_drain | 修改 | 新增；兩種模式不同 |
| 每下重新計算，防守者 HP 變 0 就停止 | src src/anim/anicine.c:1032-1034 fd2_execute_combat_hit_cinematic；src src/anim/anicombt.c:897-921 fd2_animate_combat_hit_with_hp_drain | 修改 | 新增 |
| 反擊用同一組函式，也可能連打 | src src/anim/anicine.c:518-529 fd2_play_full_combat_cinematic；ghidra 0x1560E fd2_execute_ai_physical_attack | 修改 | 新增 |

## L136-140 4:8ceceaac63ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 防守者活著才反擊，只有一次 | src src/anim/anicine.c:518-529 fd2_play_full_combat_cinematic；ghidra 0x155B1-0x155D3 fd2_execute_ai_physical_attack | 保留 | |
| 三個條件：沒有麻痺、相鄰、武器最小射程是 1 | ghidra 0x1F10F fd2_check_can_counter_attack；ghidra 0x1F148 fd2_check_can_counter_attack；ghidra 0x1F15B fd2_check_can_counter_attack；ghidra 0x1F17A fd2_check_can_counter_attack | 修改 | 原文漏了麻痺，並把武器條件寫成「近戰」 |

## L144-148 4:2152643c26ba

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個前置檢查 | ghidra 0x18DD9 fd2_player_inline_action_menu_dispatch；ghidra 0x14293 fd2_ai_score_physical_attack；ghidra 0x1F15B fd2_check_can_counter_attack | 修改 | 新增；原文沒有寫沒有武器時的情形 |
| 傷害計算不檢查，會查到短劍，短劍沒有特效 | ghidra 0x1ED54-0x1ED61 fd2_execute_attack_damage_calculation；ghidra 0x2A02C fd2_calculate_combat_hit_outcome；ghidra 0x602AD data_fd2_battle_item_effect_table | 修改 | 新增 |
| 唯一的例外是第 25 章火龍的事件，火龍帶著火燄 | ghidra 0x35435 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；run 相關結果 P1-117：讀出場資料，第 0x11 號單位火龍固定帶火燄 | 修改 | 新增 |

## L152-158 5:c6dd799033e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有我方攻擊編號 0x44 以上的單位才有 | ghidra 0x1EFD6 fd2_execute_attack_damage_calculation；ghidra 0x2A20D fd2_calculate_combat_hit_outcome | 修改 | 原文沒有寫攻擊者必須是我方 |
| 打倒時的算式，進階職業或達克塞的等級加 30 | ghidra 0x1F007 fd2_execute_attack_damage_calculation；ghidra 0x2A23E fd2_calculate_combat_hit_outcome；src src/battle/battle.c:489-600 fd2_calculate_combat_hit_outcome | 保留 | |
| 沒有打倒時依傷害比例 | ghidra 0x1F024-0x1F03C fd2_execute_attack_damage_calculation；ghidra 0x2A25B-0x2A275 fd2_calculate_combat_hit_outcome | 保留 | |
| 每一下都覆寫，連打只算最後一下，是原版 bug | ghidra 0x2A25B fd2_calculate_combat_hit_outcome；ghidra 0x1F024 fd2_execute_attack_damage_calculation；run 相關結果 R-05：未修改的原版以 runtime 確認 | 修改 | 新增 |
| 法術的經驗值 | repo program_info/spell.md | 改成連結 | 原文在出場數值一節寫了法術的算式，正本是 spell.md |

## L162-176 11:7027b1e46046

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 基礎傷害的算式；係數是區域陣列，由 0x51F96 複製 | ghidra 0x1C76E-0x1C77A fd2_calc_magic_damage；ghidra 0x1C7AB fd2_calc_magic_damage；ghidra 0x51F96 | 修改 | 原本用程式碼寫出，改成步驟；「與攻略吻合」不是證據，已刪除 |
| 各職業的係數 | repo assets/tables/job_magic_resist.md | 改成連結 | 正本是 job_magic_resist.md |
| 三個地系法術對飛行單位沒有命中，不抽亂數 | ghidra 0x1C7DA-0x1C7EB fd2_calc_magic_damage | 保留 | |
| 命中的條件 | src src/battle/battle.c:322-354 fd2_calc_magic_damage | 保留 | |
| 命中後實際傷害是 90%～99.9% | ghidra 0x1C850-0x1C895 fd2_apply_damage_and_award_xp；src src/battle/battle.c:251-286 fd2_apply_damage_and_award_xp | 修改 | 新增；原文的公式到基礎傷害就結束，漏了這一段亂數 |
| 威力與命中率 | repo assets/spells.md | 改成連結 | 正本是 assets/spells.md |
| 職業編號 0 沒有係數，但不會發生 | ghidra 0x10B06-0x10B13 fd2_load_chapter_battle_data；ghidra 0x14981 fd2_compute_aoe_targets；run 相關結果 P1-165：角色、敵人與轉職資料都沒有職業 0 | 修改 | 新增 |

## L180-189 7:3f9fd1257fa5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 友軍走訪一次，敵方走訪兩次 | ghidra 0x1D80B-0x1D8B9 fd2_npc_turn_phase_team1；ghidra 0x1D8BA-0x1DA15 fd2_enemy_turn_phase_team0 | 保留 | |
| 第一次只讓法術或道具分數達到 6 的行動 | ghidra 0x1D92D-0x1D942 fd2_enemy_turn_phase_team0 | 保留 | |
| 陣亡、已行動或麻痺的不行動 | ghidra 0x1D866-0x1D872 fd2_npc_turn_phase_team1；ghidra 0x1D90A-0x1D916 fd2_enemy_turn_phase_team0；ghidra 0x1D9C2-0x1D9CE fd2_enemy_turn_phase_team0 | 保留 | |
| 每個單位之後呼叫踩格事件與行動後處理，結束碼不是 0 就結束 | ghidra 0x1D87E-0x1D8B1 fd2_npc_turn_phase_team1；ghidra 0x1D94A-0x1D97D fd2_enemy_turn_phase_team0 | 修改 | 原文把踩格事件說成「反擊／死亡／狀態」的處理 |

## L193-209 16:cd3a4ba5165e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 低 4 位元決定行為，常數名稱 | ghidra 0x13A9F fd2_enemy_turn_action_dispatcher；src src/include/common.h:390-405 | 修改 | 舊欄位名 `combat_aux_block[0xD]` 改成 `ai_class`；原文自取的類別名稱（kiter、kamikaze、boss 級等）改成程式的常數 |
| 類別 0、1、2 | ghidra 0x13B07-0x13B19 fd2_enemy_turn_action_dispatcher；ghidra 0x13B5F fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:650-803 fd2_enemy_turn_action_dispatcher | 修改 | 原寫 `attack(0)`、`attack(1)` 等，把類別編號當成參數；參數其實是單位編號與隊伍 |
| 類別 3、9 | ghidra 0x13B81 fd2_enemy_turn_action_dispatcher；ghidra 0x13DB4 fd2_enemy_turn_action_dispatcher | 保留 | |
| 類別 4、7、10 | ghidra 0x13D8D fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:650-803 fd2_enemy_turn_action_dispatcher | 修改 | 類別 7 原寫「kamikaze」，實際是走到指定格子後離場 |
| 類別 5 | ghidra 0x13C47-0x13C63 fd2_enemy_turn_action_dispatcher；ghidra 0x13CBF-0x13D20 fd2_enemy_turn_action_dispatcher | 修改 | 補上寶物已被拿走時的行為 |
| 類別 6、8 | ghidra 0x13D97 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:650-803 fd2_enemy_turn_action_dispatcher | 修改 | 類別 8 原寫「stunned」；麻痺的單位在更早就略過，與它無關 |
| 類別 11 | ghidra 0x13E09-0x13E52 fd2_enemy_turn_action_dispatcher | 保留 | |

## L211-219 8:5b351cf8ce19

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類別與參數的來源 | repo resource_info/fdfield.md | 改成連結 | 正本是 fdfield.md 的出場紀錄 |
| 章節事件用 `fd2_set_combat_aux_block_byte_d_low4_for_char_range` 換類別 | src src/battle/btl_turn.c:335-345 fd2_set_combat_aux_block_byte_d_low4_for_char_range；ghidra 0x3419C fd2_set_combat_aux_block_byte_d_low4_for_char_range | 保留 | |
| 類別 6、12～15 沒有使用，11 只由第 30 章指定 | run 讀 FDFIELD.DAT 33 張地圖的全部出場紀錄，低 4 位元只有 0～5、7～10；src src/field/chevt2.c:1414 fd2_chapter_event_handler_50__ch30_ai_ctrl；src src/field/chevt2.c:1510；run 搜尋 src/field 中全部呼叫，類別只有 0、3、7、11 | 修改 | 新增 |
| 類別 5 拿到的東西變成掉落物，道具也放進背包，再改成類別 7 | ghidra 0x13CDD-0x13CF8 fd2_enemy_turn_action_dispatcher；ghidra 0x13D20 fd2_enemy_turn_action_dispatcher | 修改 | 補上東西的去處 |
| 類別 7 離場標記為陣亡，不留掉落物 | ghidra 0x13D8D fd2_enemy_turn_action_dispatcher；src src/battle/btl_turn.c:518-535 fd2_collect_pending_death_drops | 修改 | 補上不留掉落物；收集時會略過已標記陣亡的單位 |
| 類別 2 的重複評分沒有作用 | ghidra 0x13B5F fd2_enemy_turn_action_dispatcher；ghidra 0x145C3 fd2_ai_score_physical_attack | 修改 | 原文沒有說它沒有作用 |
| 行動後檢查踩格事件並標記已行動 | ghidra 0x13E5A-0x13E94 fd2_enemy_turn_action_dispatcher | 保留 | |
| 兩個旗標 | src src/include/common.h:404-405；ghidra 0x14F4C-0x14F4F fd2_attack_action_dispatch；src src/battle/btl_aisc.c:201-203 fd2_score_item_candidate | 修改 | 原本散在各表中 |
| 沒有內容的類別 6 見 C058a | repo cut_content/units.md | 改成連結 | 新增的連結 |

## L223-228 6:ed8ae26fa456

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 28 步搜尋 | ghidra 0x141A8 fd2_ai_seek_optimal_position；src src/battle/btl_aitg.c:796-850 fd2_ai_seek_optimal_position | 保留 | |
| 走向直線距離最近的對方單位，不檢查陣亡，是原版 bug | ghidra 0x13EFA-0x13F2A fd2_ai_advance_to_nearest_team_target；run 相關結果 R-10：未修改的原版以 runtime 確認 | 修改 | 新增 bug；原文只列函式名 |
| 實際走路的步驟 | repo program_info/pathfind.md | 改成連結 | 正本是 pathfind.md |
| 在地圖左上角可能走出地圖而卡死，是原版 bug | ghidra 0x141E2-0x141E7 fd2_ai_seek_optimal_position；ghidra 0x14EB7 fd2_ai_walk_to_target_tile；run 相關結果 P1-132：未修改的原版以 runtime 確認 | 修改 | 新增 |
| 休息由這個函式執行 | ghidra 0x13FD4 fd2_ai_pass_turn_with_heal | 修改 | 規則收到同一份文件的「回合循環」 |

## L232-240 7:d63cb0c27960

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依序三次評分，執行最高的 | ghidra 0x14F0B-0x14F1F fd2_attack_action_dispatch；ghidra 0x14F84-0x14F9B fd2_attack_action_dispatch | 保留 | |
| 物理攻擊的結果位址與執行函式 | ghidra 0x53C4F；ghidra 0x53C43；ghidra 0x53C47；ghidra 0x53C4B；ghidra 0x1548E fd2_execute_ai_physical_attack；src src/battle/btl_aisc.c:706-712 fd2_ai_score_physical_attack | 修改 | 原寫 `target_x/y`；記的是要移動到的格子 |
| 法術的結果位址與執行函式 | ghidra 0x53C23；ghidra 0x53C27；ghidra 0x53C2B；ghidra 0x53C2F；ghidra 0x15311 fd2_execute_ai_offensive_spell | 保留 | |
| 道具的結果位址與執行函式 | ghidra 0x53C33；ghidra 0x53C37；ghidra 0x53C3B；ghidra 0x53C3F；ghidra 0x15055 fd2_execute_ai_item_use | 保留 | |
| 三個分數都小於 6 時回傳 0 | ghidra 0x14F62-0x14F7F fd2_attack_action_dispatch | 修改 | 原寫「AI 本回合無動作」；回傳 0 之後由 AI 類別決定移動或休息 |

## L242-252 9:9e4913690b3a

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 物理與法術同分的兩種情形 | ghidra 0x14FA5-0x14FE9 fd2_attack_action_dispatch | 保留 | |
| 物理與道具同分 | ghidra 0x14FEB-0x15006 fd2_attack_action_dispatch | 保留 | |
| 法術與道具同分時施法 | ghidra 0x1500D-0x15020 fd2_attack_action_dispatch | 修改 | 原寫其餘情形取嚴格最大者，漏了這一種 |
| 三者同分什麼都不做，是原版 bug | ghidra 0x15022-0x15041 fd2_attack_action_dispatch；run 相關結果 R-10：未修改的原版以 runtime 確認 | 修改 | 同上 |
| 只有物理攻擊會先移動 | src src/battle/btl_aisc.c:566-719 fd2_ai_score_physical_attack；src src/battle/btl_aisc.c:268-362 fd2_ai_score_offensive_spell；src src/battle/btl_aisc.c:407-504 fd2_ai_score_item_use | 修改 | 新增 |
| 提早離開時不釋放緩衝區 | ghidra 0x15A08 fd2_ai_score_offensive_spell；ghidra 0x15A14 fd2_ai_score_offensive_spell；ghidra 0x156F2 fd2_ai_score_item_use；run 相關結果 P1-437：未修改的原版以 runtime 確認法術的部分；repo program_info/known_bugs.md | 改成連結 | 每次的大小與頻率寫在 known_bugs.md |

## L256-265 7:512580668452

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 估計傷害與分數 | ghidra 0x1447B-0x14485 fd2_ai_score_physical_attack；src src/battle/btl_aisc.c:684-697 fd2_ai_score_physical_attack | 保留 | |
| 能反擊時加上 DP 減 AP | src src/battle/btl_aisc.c:698-701 fd2_ai_score_physical_attack | 保留 | |
| 目標是索爾時乘 1.5 | src src/battle/btl_aisc.c:702-704 fd2_ai_score_physical_attack | 保留 | |
| 同分的規則 | src src/battle/btl_aisc.c:705-713 fd2_ai_score_physical_attack | 修改 | 補上再相同時取先找到的 |
| 地形只套用在飛行單位，與傷害公式相反，是原版 bug | ghidra 0x143D7 fd2_ai_score_physical_attack；ghidra 0x14540 fd2_ai_score_physical_attack；ghidra 0x1ED8C fd2_execute_attack_damage_calculation；run 相關結果 R-10：未修改的原版以 runtime 確認 | 修改 | 原文只說「並不一致」 |

## L269-286 16:0b7597cd1688

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 嘗試每個 MP 足夠的法術與每一格，同分取威力高的 | src src/battle/btl_aisc.c:268-362 fd2_ai_score_offensive_spell；ghidra 0x15AEC fd2_ai_score_offensive_spell | 修改 | 補上同分的規則 |
| 攻擊法術的分數 | src src/battle/btl_aisc.c:61-84 fd2_score_spell_candidate；ghidra 0x15BC3 fd2_score_spell_candidate；ghidra 0x50144 | 保留 | |
| 恢復法術的分數與加倍 | src src/battle/btl_aisc.c:85-101 fd2_score_spell_candidate；ghidra 0x15C53 fd2_score_spell_candidate；run 相關結果 R-10：未修改的原版以 runtime 確認 | 修改 | 原寫「heal-boost 旗標」；位元 0 是類別編號的一部分，所以是奇數類別的目標加倍，屬於原版 bug |
| 輔助、解除與附加狀態的分數 | src src/battle/btl_aisc.c:102-147 fd2_score_spell_candidate；src src/include/battle.h:199-206；src src/battle/btl_aitg.c:27-45 fd2_tally_chars_with_zero_at_field | 修改 | 「麻痹」改成「麻痺」，補上法術名稱 |
| 只比較威力，不看抗性與命中率 | src src/battle/btl_aisc.c:44-150 fd2_score_spell_candidate | 修改 | 新增 |
| 其他法術固定 0 分，電腦不會施放 | ghidra 0x15B77 fd2_score_spell_candidate；ghidra 0x1534F fd2_execute_ai_offensive_spell；repo assets/spells.md | 修改 | 補上是哪些法術 |

## L290-300 9:6b09ec48ea6b

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 嘗試每個有使用效果的道具，同分取先找到的 | src src/battle/btl_aisc.c:407-504 fd2_ai_score_item_use；ghidra 0x15806 fd2_ai_score_item_use | 修改 | 補上同分的規則 |
| 恢復 HP 的分數，0x80 旗標乘 3 | src src/battle/btl_aisc.c:189-212 fd2_score_item_candidate；ghidra 0x158D1 fd2_score_item_candidate | 保留 | |
| 攻擊法術效果的分數 | src src/battle/btl_aisc.c:213-231 fd2_score_item_candidate | 保留 | |
| 光束炮拿法術編號當威力，是原版 bug | ghidra 0x15944-0x15946 fd2_score_item_candidate；ghidra 0x602AD data_fd2_battle_item_effect_table；run 相關結果 P1-50：未修改的原版以 runtime 確認 | 修改 | 原文寫了程式怎麼做，沒有說是 bug |
| 光束炮影響整條直線，嘗試四個方向；距離與對象的規則 | repo assets/tables/item_effect.md；src src/battle/btl_aisc.c:407-504 fd2_ai_score_item_use | 改成連結 | 正本是 item_effect.md |

## L304-311 6:ee4cda0caeec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個單位寫 1 byte，不檢查緩衝區 | ghidra 0x149D8-0x149E8 fd2_compute_aoe_targets；src src/battle/btl_aitg.c:731-757 fd2_compute_aoe_targets | 修改 | 新增 |
| 各呼叫者的緩衝區大小 | src src/include/battle.h:16；src src/battle/btl_aisc.c:642 fd2_ai_score_physical_attack；src src/ui_menu/menu.c:605 fd2_player_inline_action_menu_dispatch；src src/spell/spellsel.c:334 fd2_spell_selection_menu_main；src src/ui_menu/status.c:643 fd2_item_command_menu_dispatch；src src/battle/btl_ai.c:300,417；src src/battle/btl_aisc.c:288,425 | 修改 | 新增 |
| 敵方的目標最多 32 個 | run 讀 FDFIELD.DAT 33 張地圖，出戰名額加上不屬於敵方的出場紀錄，最多的是第 25 章 32 個 | 修改 | 新增 |
| 其他情形的範圍最多 25 格 | run 讀法術表與道具表：範圍大於 3 的法術只有 0x0A～0x0C，道具只有光束炮。FDFIELD.DAT 中友軍沒有這三個法術，也沒有光束炮。範圍 3 是 25 格 | 修改 | 新增；這三個法術與光束炮只有敵方使用，目標是我方與友軍，由上一列保證 |

## L315-317 3:13d2009666f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每走一步與行動結束時檢查，只記下編號，行動後才呼叫 | ghidra 0x13A44-0x13A95 fd2_check_tile_event_post_action；ghidra 0x13E5A-0x13E94 fd2_enemy_turn_action_dispatcher；ghidra 0x1D87E-0x1D890 fd2_npc_turn_phase_team1 | 修改 | 原寫下一輪才執行；其實是同一個單位的行動結束後就呼叫 |
| 觸發兩個時只執行後一個 | ghidra 0x13A95 fd2_check_tile_event_post_action | 修改 | 新增；編號存在同一個變數，後者蓋過前者 |
| 條件與呼叫的時機 | repo program_info/field.md | 改成連結 | 正本是 field.md「踩格事件」；原文把格子的事件編號說成地形類別 |

## L321-327 6:70d69b8dc252

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先收集、再標記陣亡、再處理；不分隊伍 | src src/battle/btl_turn.c:518-535 fd2_collect_pending_death_drops；ghidra 0x18FD6-0x18FEA fd2_player_inline_action_menu_dispatch；src src/battle/btl_ai.c:178-259 fd2_execute_ai_physical_attack | 修改 | 原寫「殺死敵人後」；收集時不分隊伍 |
| `fd2_collect_pending_death_drops` 收所有種類與它的呼叫者 | ghidra 0x1B6F7 fd2_collect_pending_death_drops；run 以 Ghidra 列出 0x1B6B7 的引用：0x18FD6、0x1D48D、0x1562F、0x21058 | 修改 | 原文把兩個收集函式說成相同 |
| `fd2_collect_dead_char_drops` 只收劇情對話，只有電腦施法使用 | ghidra 0x1B68F fd2_collect_dead_char_drops；ghidra 0x15433 fd2_execute_ai_offensive_spell | 修改 | 同上 |
| 友軍施法打倒敵人也只留下劇情對話，第 11 章的珊與第 18 章的約拿會遇到 | ghidra 0x15433 fd2_execute_ai_offensive_spell；ghidra 0x1B68F fd2_collect_dead_char_drops；ghidra 0x13CE2-0x13CEC；ghidra 0x35091；repo program_info/known_bugs.md | 修改 | 原寫原版的配置不會遇到。第 11 章的敵人搶到寶箱後就有掉落物；約拿在第 3 回合的事件之後會攻擊。正本是 known_bugs.md |

## L329-343 12:6f9102d7d92d

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄的格式 | repo resource_info/fdfield.md | 改成連結 | 正本是 fdfield.md |
| 四種的處理 | src src/battle/btl_turn.c:888-1013 fd2_process_battle_drop_entries；ghidra 0x1AC1A fd2_process_battle_drop_entries | 修改 | 對話編號等細節已刪除，補上背包滿時的處理 |
| 接收者不是我方時，遇到道具或金錢就結束整個函式 | ghidra 0x1AC82 fd2_process_battle_drop_entries；ghidra 0x1AB9C fd2_process_battle_drop_entries | 修改 | 原寫只是不收那一筆 |
| 電腦的物理攻擊以被攻擊的目標為接收者 | ghidra 0x1564C fd2_execute_ai_physical_attack | 修改 | 新增 |
| 友軍打倒敵人時道具與金錢消失，是原版 bug | repo program_info/known_bugs.md | 改成連結 | 成因與未實測的說明在 known_bugs.md |
| 電腦施法的緩衝區只有 4 筆，最多 9 個對話，不會出問題 | ghidra 0x1542E-0x15433 fd2_execute_ai_offensive_spell；run 相關結果 P1-459：30 章出場紀錄中帶對話的單位以第 20 章 9 個最多，並核對堆疊的配置 | 修改 | 新增 |

## L347-368 15:bf063ed5f5f9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每滿 100 升一級 | ghidra 0x1E3EE fd2_process_xp_and_level_up_for_char；ghidra 0x1E414 fd2_process_xp_and_level_up_for_char | 保留 | |
| 玩家行動後結算，最多 99 | ghidra 0x11959-0x1196D fd2_game_main_loop | 修改 | 原文只寫了電腦的物理攻擊那一處 |
| 電腦的物理攻擊結算給目標，沒有 99 的上限 | ghidra 0x1566A fd2_execute_ai_physical_attack | 保留 | |
| 上限 40，蓋亞、渥德 99 | ghidra 0x1E2C9-0x1E2F2 fd2_process_xp_and_level_up_for_char | 修改 | 原文沒有寫兩個例外 |
| 五項的增加量與亂數範圍 | ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message；ghidra 0x1E451-0x1E4C7 fd2_process_xp_and_level_up_for_char | 保留 | |
| 學會法術、重算數值、剩餘經驗值留到下次 | ghidra 0x1E36F-0x1E39A fd2_process_xp_and_level_up_for_char；ghidra 0x1E3E2 fd2_process_xp_and_level_up_for_char；ghidra 0x1E517 fd2_process_xp_and_level_up_for_char | 保留 | |
| 成長表 | repo assets/tables/character_growth.md | 改成連結 | 正本是 character_growth.md；修改版 exe 的說明不屬於戰鬥系統，已刪除 |
| 學習表 | repo assets/tables/spell_learning.md | 改成連結 | 正本是 spell_learning.md |
| 升到 30 級時剩餘經驗值歸零 | ghidra 0x1E3F3-0x1E40C fd2_process_xp_and_level_up_for_char；ghidra 0x1E4F6 fd2_process_xp_and_level_up_for_char；run 相關結果 R-07：未修改的原版以 runtime 確認 | 修改 | 原寫只有「一般角色」；蓋亞、渥德也一樣 |
| 上限只在開頭檢查，可能跳過 40 級 | ghidra 0x1E2EF fd2_process_xp_and_level_up_for_char；run 相關結果 R-07：未修改的原版以 runtime 確認 39 級升到 41 級 | 修改 | 新增 |
| 友軍攻擊讓敵人升級 | ghidra 0x1566A fd2_execute_ai_physical_attack；ghidra 0x1E2D6-0x1E2F2 fd2_process_xp_and_level_up_for_char；ghidra 0x4E4D1 fd2_get_char_growth_entry；run 相關結果 R-07：未修改的原版以 runtime 確認 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」的檔案、函式與位址清單 | src src/battle/btl_turn.c:611 fd2_run_full_turn_cycle | 刪除 | 改成檔案表，函式與位址寫在說明它的那一段 |
| 39 個亂數呼叫點各自的除法指令與有號、無號除法的討論 | ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message | 刪除 | 是重建時選擇寫法的理由，不是遊戲的行為 |
| 啟動時讀 BIOS tick 計數器 | ghidra 0x25D83-0x25D8B main | 刪除 | 與亂數無關，屬於 overview.md 的啟動流程 |
| 移動力的來源與用途 | repo program_info/pathfind.md | 刪除 | 正本是 pathfind.md「步數從哪裡來」；原文說施法選點也用移動力，不正確 |
| 玩家攻擊的選單路徑（攻擊 0、法術 1、道具 2、等待 3） | src src/ui_menu/menu.c:538-659 fd2_player_inline_action_menu_dispatch | 刪除 | 選單的操作屬於 ui_menu.md |
| AI 主架構的呼叫樹 | ghidra 0x13A9F fd2_enemy_turn_action_dispatcher | 刪除 | 內容與後面各節重複，改成文字與表格 |
| 道具執行函式依 `cast_range` 切換短距與長距投射 | src src/battle/btl_ai.c:410-527 fd2_execute_ai_item_use | 刪除 | 切換的是單格目標與直線目標，已寫在道具的分數 |
| 「AI 顯著偏好用法術秒殺」「佔 AoE 位置」 | ghidra 0x1D92D fd2_enemy_turn_phase_team0 | 刪除 | 是對設計意圖的猜測，沒有依據；分數與順序已列在表中 |
| 自動回復是重型敵人「拖不死」的程式根源 | ghidra 0x14002-0x1400A fd2_ai_pass_turn_with_heal | 刪除 | 所有單位適用同一規則，沒有「重型敵人」的依據；中毒或麻痺時還不會回復 |
| 「為什麼 type 2 不走 Path 1」 | ghidra 0x1AC1A fd2_process_battle_drop_entries | 刪除 | 是對設計理由的推測；兩者呼叫時機不同已分別寫明 |
| 戰敗演出、出場群組等章節層函式的位址表 | src src/anim/aniend.c:345 fd2_play_game_over_sequence；repo program_info/rsrc.md | 刪除 | 出場群組的正本是 rsrc.md，初始化寫在「戰鬥的進行方式」 |
| `fd2_get_inventory_slot_item_id` 的說明 | src src/battle/battle.c:788 fd2_get_inventory_slot_item_id | 刪除 | 單一讀取函式，讀程式即可 |
