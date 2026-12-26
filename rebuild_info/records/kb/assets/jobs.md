# assets/jobs.md

判斷者：agent
commit：c530ae994

## L3-8 5:43833ab648d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 職業編號是 `runtime_char` +0x20 的 `job_id`，共 29 個（0x00～0x1C） | src src/include/common.h:534-564 job_id；src src/include/common.h:678；ghidra 0x1822C fd2_render_full_char_stat_panel；data FDTXT.DAT[0] | 修改 | 原文把職業分成「名稱表的編號」與「單位的 class_id」兩套，說名稱表只有 27 個；其實是同一套編號，名稱頁一直到 0x1C 都有 |
| 角色加入隊伍或登上戰場時，取自角色基本資料表 | ghidra 0x113B4-0x113B7 fd2_init_runtime_char_from_base_growth；ghidra 0x10E81-0x10E84 fd2_init_runtime_char_for_battle；src src/include/table.h:221 | 修改 | 原文沒有寫編號從哪裡來，補上；搜尋過全部寫入 +0x20 的指令，寫進單位職業的只有這三張表的四處 |
| 編號 0x44 以上的單位取自敵方資料表 | ghidra 0x10D99-0x10DB1, 0x10DDB-0x10DDE fd2_init_runtime_char_for_battle；src src/include/table.h:181 | 修改 | 同上 |
| 角色轉職時取自轉職表 | ghidra 0x31565-0x31573 fd2_run_class_promotion_menu_main；ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry | 修改 | 同上 |

## L10-10 1:72b9267f05a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x01～0x08 是基本職業，0x09～0x18 是進階職業，轉職後的職業都在其中 | ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；ghidra 0x1C9A4-0x1C9AE fd2_apply_hp_heal_and_award_xp；src src/include/common.h:569-573 job_id_range | 修改 | 原文沒有寫基本與進階的分界，補上 |

## L14-15 2:0cc95d2f5d38

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱是第 `job_id` + 0x96 頁 | ghidra 0x1822C-0x1823C fd2_render_full_char_stat_panel；src src/include/dialog.h:17；data FDTXT.DAT[0] | 保留 | |
| 顯示在狀態畫面、復活名單與轉職選單等處 | ghidra 0x1822C-0x1823C fd2_render_full_char_stat_panel；ghidra 0x30B07-0x30B17 fd2_render_revive_members_grid；ghidra 0x31128-0x31137 fd2_render_promote_candidates_grid；ghidra 0x2C8D3 fd2_play_final_chapter_30_ending | 修改 | 原文沒有寫，補上；「等處」包含轉職完成的對話與結局的角色卡 |

## L17-47 31:ebd597e64a69

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 29 個職業的名稱、識別字、魔法抗性、暴擊率、復活單價、角色與單位 | compare 職業 | 修改 | 原本的名稱表與數值表合成一張，補上 0x1B、0x1C、識別字、復活單價與使用的角色和單位。0x1B 原寫「村民」、0x1C 原寫「達克塞」，那是使用者而不是職業名稱，而且 0x1B 漏了卡納恩三世；沒有抗性的職業原本有「—」與「0%」兩種寫法，統一成 0%。原有的抗性與暴擊率數字全部正確。0x00 的識別字改正為 `JOB_NONE`：原為 `JOB_DRAGON`，但它不是職業，「龍」是種族 0x0A 的名稱 |

## L49-55 7:825bf932b922

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 魔法抗性是法術傷害減少的比例 | ghidra 0x1C76E-0x1C77A, 0x1C7AB-0x1C7BA fd2_calc_magic_damage；ghidra 0x51F96 data_fd2_battle_job_magic_resist_table；src src/battle/battle.c:324-340 fd2_calc_magic_damage | 修改 | 原文列出公式與表的型別 `dword[28]`（實際是 int32），現在表中直接寫換算好的百分比，換算方法與表的位置連到 `job_magic_resist.md` |
| 暴擊率是物理攻擊的基礎暴擊率，0% 的職業拿增加暴擊率的武器仍會暴擊 | ghidra 0x1EE08-0x1EE20, 0x1EEE4-0x1EEF9 fd2_execute_attack_damage_calculation；ghidra 0x2A0E1-0x2A0F9, 0x2A16E-0x2A183 fd2_calculate_combat_hit_outcome；src src/battle/battle.c:552 fd2_calculate_combat_hit_outcome | 修改 | 原文說暴擊率 0 就是不暴擊；0 只是起點，武器的特效會再往上加 |
| 復活費用是等級乘以單價 | ghidra 0x30EDD-0x30EF0 fd2_run_revive_menu_main；ghidra 0x30B5A-0x30B62 fd2_render_revive_members_grid；ghidra 0x5266B data_fd2_ui_per_job_revive_cost_table | 修改 | 原文沒有這個以職業決定的數值，補上 |
| 復活的流程見 `town_menu.md` | repo program_info/town_menu.md | 改成連結 | 新增的指引，正本是「教會復活」 |
| 「角色」與「其他單位」兩欄的意義 | ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；src src/include/common.h:453-523 | 修改 | 新增的欄位說明 |

## L57-62 5:35ad1d37aea1

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x00 不是職業，沒有任何單位使用；火龍、雷龍、暗黑龍的職業是 0x1A | ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；data FDTXT.DAT[0]；src src/include/common.h:535 | 修改 | 改正：原寫 0x00「龍」，把它當成沒有人用的職業；三張資料表都沒有 0，名稱其實屬於種族 |
| 名稱頁 0x96 就是種族 0x0A「龍」的名稱頁 | src src/include/common.h:535,583,594；src src/gfx/rndstat.c:235-236 fd2_render_full_char_stat_panel；data FDTXT.DAT[0] | 修改 | 新增；種族名稱頁是 `race_id` + 0x8C，0x0A 正好是 0x96 |
| 移動消耗表第 0 列全部是 1，攻擊、法術與道具計算距離時用這一列 | ghidra 0x61646-0x61659 data_fd2_battle_movement_cost_table；ghidra 0x14852-0x1485D fd2_compute_aoe_targets；ghidra 0x159A5-0x159AF fd2_ai_score_offensive_spell；src src/ui_menu/menu.c:575,611；src src/spell/spellsel.c:396；src src/ui_menu/status.c:698 | 修改 | 新增；初稿只寫法術與道具，漏了攻擊 |
| 魔法抗性、暴擊率、復活單價以 `job_id` − 1 查表，沒有 0x00 的資料 | ghidra 0x1C7AB fd2_calc_magic_damage；ghidra 0x1ED38-0x1ED3D fd2_execute_attack_damage_calculation；ghidra 0x2A00F-0x2A014 fd2_calculate_combat_hit_outcome；ghidra 0x30EDD-0x30EE1 fd2_run_revive_menu_main | 修改 | 內容相同，補上復活單價 |
| 0x1B 的名稱頁是兩個全形空白 | data FDTXT.DAT[0]；src src/include/common.h:562 | 保留 | |
| 0x1C 的名稱與 0x1A 相同，都是「？？？」 | data FDTXT.DAT[0]；src src/include/common.h:561-563 | 修改 | 原文說 0x1C 超出名稱表的範圍，又說它的名稱頁是「？？？」，前後矛盾；它有自己的名稱頁 |

## L66-67 2:9808e841279f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號 0x00～0x11 的角色除了蘭斯洛特，20 級就能轉職 | ghidra 0x317DE-0x317F3 fd2_build_promotion_candidates_with_targets；src src/ui_menu/promote.c:402-440 fd2_build_promotion_candidates_with_targets | 修改 | 原文只寫「部分職業需要特定道具才能轉職」；其實不帶道具也能轉職，道具決定的是轉成哪個職業 |
| 每人只能轉一次 | ghidra 0x317EB-0x317EE fd2_build_promotion_candidates_with_targets；ghidra 0x31576-0x3157A fd2_run_class_promotion_menu_main | 修改 | 補上；轉職後的形態編號在 0x20 以上，不再符合條件 |
| 帶著道具會轉成對應的職業，道具用掉；沒有帶就是一般轉職 | ghidra 0x31800-0x31827 fd2_build_promotion_candidates_with_targets；ghidra 0x3150F-0x3153D fd2_run_class_promotion_menu_main | 修改 | 同上 |

## L69-77 9:6444e5c71ad6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七種轉職道具適用的角色、原職業與轉職後的職業 | compare 轉職物品 | 修改 | 原文有的寫角色、有的寫職業，改成兩欄都列；原有的對應全部正確 |

## L79-81 2:eb393d3a4ed7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 悠妮同時帶兩種道具時轉職成召喚師，只用掉精靈契印 | ghidra 0x31823-0x31846 fd2_build_promotion_candidates_with_targets；ghidra 0x3150F-0x31538 fd2_run_class_promotion_menu_main | 修改 | 原文沒有寫，補上 |
| 全部路線見 `class_promotion.md` | repo assets/tables/class_promotion.md | 改成連結 | 新增的指引，逐筆路線的正本在那裡 |

## L85-94 9:1597c55c374d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 可以裝備的道具類型 | ghidra 0x1C1E2-0x1C213 fd2_check_job_can_equip_item；ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry；repo assets/tables/job_allowed_items.md | 改成連結 | 原文沒有寫職業的其他作用，這一節是新增的指引 |
| 移動成本，飛行單位與達克塞改用別的職業 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job；src src/ui_menu/menu.c:401-406 fd2_player_action_menu_loop；src src/input/input.c:941-946 fd2_wait_for_action_target_input；repo assets/tables/movement_cost.md；repo program_info/pathfind.md | 改成連結 | 同上 |
| 龍騎士是飛行單位，種族也會決定 | ghidra 0x1F1A3-0x1F1CB fd2_check_char_is_flying；repo assets/races.md | 改成連結 | 同上 |
| 機兵與？？？（0x1A）不會中封咒術、毒擊術、麻庳術 | ghidra 0x22D9C, 0x22DAD-0x22DB8, 0x22E16-0x22E20 fd2_cast_status_inflict_spell；src src/spell/spelleff.c:1165 fd2_cast_status_inflict_spell；src src/include/common.h:628,632-633 | 修改 | 同上 |
| 武器特效的中毒不看職業 | ghidra 0x1EE29-0x1EE5D fd2_execute_attack_damage_calculation；ghidra 0x2A0FF-0x2A12F fd2_calculate_combat_hit_outcome | 修改 | 同上 |
| 物理攻擊以攻擊者、恢復與輔助法術以目標的等級計算經驗值，進階職業多算 30 | ghidra 0x1EFF0-0x1F022 fd2_execute_attack_damage_calculation；ghidra 0x2A227-0x2A259 fd2_calculate_combat_hit_outcome；ghidra 0x1C9A4-0x1C9AE fd2_apply_hp_heal_and_award_xp；ghidra 0x221D0-0x221DA fd2_cast_spell_17_teleport；ghidra 0x2279F-0x227A9 fd2_cast_ap_boost_spell；ghidra 0x228E4-0x228EE fd2_cast_dp_boost_spell；ghidra 0x22A14-0x22A1E fd2_cast_speed_boost_spell；ghidra 0x22B6C-0x22B76 fd2_cast_status_cure_spell；ghidra 0x22C8B-0x22C95 fd2_execute_reactivate_spell_id_25 | 修改 | 同上 |
| 經驗值的公式見 `battle.md` 與 `spell.md` | repo program_info/battle.md；repo program_info/spell.md | 改成連結 | 同上 |
| 走路音效的種類與間隔由職業決定，飛行單位除外 | ghidra 0x2C9FB-0x2CAB7 fd2_tick_walk_step_footstep_sfx；src src/anim/aniui.c:39-75 fd2_tick_walk_step_footstep_sfx | 修改 | 同上 |
| 封咒術、毒擊術、麻庳術的經驗值直接用目標的等級，不加 30 | src src/spell/spelleff.c:1165-1176 fd2_cast_status_inflict_spell | 修改 | 補上例外 |

## L96-100 4:9e7c447fd29b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 行動選單施法後除以施法者的等級，只檢查職業大於 0x08，沒有上限 | ghidra 0x19005-0x19045 fd2_player_inline_action_menu_dispatch；src src/ui_menu/menu.c:635-639 fd2_player_inline_action_menu_dispatch | 修改 | 原文沒有寫，補上 |
| 物理攻擊時達克塞也多算 30 | ghidra 0x1EFFE-0x1F007 fd2_execute_attack_damage_calculation；ghidra 0x2A235-0x2A23E fd2_calculate_combat_hit_outcome | 修改 | 原文沒有寫，補上 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有兩套職業編號視角，名稱表只到 0x1A，0x1B 與 0x1C 超出上界 | data FDTXT.DAT[0]；src src/include/common.h:562-563 | 刪除 | 原在開頭與數值表之後；只有一套編號，名稱頁共 29 頁 |
| 兩張數值表的型別與筆數，以及最後四筆不是填充 | ghidra 0x51F96 data_fd2_battle_job_magic_resist_table；ghidra 0x5239B data_fd2_battle_job_crit_rate_table；repo assets/tables/job_crit.md；repo assets/tables/job_magic_resist.md | 刪除 | 原在「魔法抗性 + 暴擊率」；表的結構以 `assets/tables/` 的兩份文件為準，這裡只留連結 |
| 控制中樞使渥德加入 | ghidra 0x356F4-0x35752 fd2_chapter_event_handler_3d__ch26_ward_recruit；repo assets/items.md；repo assets/characters.md | 刪除 | 原在「轉職物品」；內容沒錯，但它不是轉職道具，`items.md` 與 `characters.md` 已經有 |
| 「struct layout」一節 | repo assets/tables/job_crit.md；repo assets/tables/job_magic_resist.md | 刪除 | 原在文末，只有兩個檔名，已改成表格下方的連結 |

## 比對 職業

```toml
kind = "table"
basis = "名稱頁是 job_id + 0x96（0x1822C-0x18235）；魔法抗性是 (10 - 值) × 10%，索引 job_id - 1（0x1C792、0x1C7AB-0x1C7BA）；暴擊率索引 job_id - 1（0x1ED38-0x1ED3D、0x1EE0C）；復活單價索引 job_id - 1（0x30EE1）；角色與其他單位是 character_base、enemy_data 的 job_id，名稱頁是編號 + 1，敵方資料表的索引是單位編號 - 0x44；識別字是 enum job_id。同名只列一次，空白名稱不列"
heading = "職業一覽"
index = "row"
indexes = "range(29)"

[columns]
"編號" = 'f"0x{i:02X}"'
"職業" = 'text(0x96 + i).strip() or "（空白）"'
"識別字" = '"`" + enum("job_id", i) + "`"'
"魔法抗性" = 'str((10 - table("data_fd2_battle_job_magic_resist_table")[i - 1]) * 10) + "%" if i else "—"'
"暴擊率" = 'str(table("data_fd2_battle_job_crit_rate_table")[i - 1]) + "%" if i else "—"'
"復活單價" = 'str(table("data_fd2_ui_per_job_revive_cost_table")[i - 1]) if i else "—"'
"角色" = '"、".join(dict.fromkeys(text(1 + k) for k, c in enumerate(table("data_fd2_battle_character_base_table")) if c.job_id == i)) or "（無）"'
"其他單位" = '"、".join(dict.fromkeys(text(0x45 + k) for k, c in enumerate(table("data_fd2_battle_enemy_data_table")) if c.job_id == i and text(0x45 + k).strip())) or "（無）"'
```

## 比對 轉職物品

```toml
kind = "table"
basis = "道具表 0x526A7 以原形態為索引（0x3180A），持有道具時目標形態是原形態 + 0x32（0x31825），轉職表的索引是形態 - 0x20（0x4E493），所以是第 原形態 + 18 筆；蘭斯洛特（7）不是候選（0x317F0）。精靈契印 0x5A 不在道具表，寫在程式裡：悠妮（9）的目標形態是 0x34，第 20 筆（0x31829-0x31846）。道具名稱是第 0xB5 頁起。原職業取自 character_base"
heading = "轉職物品"
index = "int(cells[1], 16)"
indexes = '[0x5A] + sorted({x for k, x in enumerate(table("data_fd2_ui_per_basic_form_class_change_key_item_id_table")) if x != 0xFF and k != 7})'

[columns]
"道具" = 'text(0xB5 + i)'
"編號" = 'f"0x{i:02X}"'
"角色" = 'text(1 + 9) if i == 0x5A else "、".join(text(1 + k) for k, x in enumerate(table("data_fd2_ui_per_basic_form_class_change_key_item_id_table")) if x == i and k != 7)'
"原職業" = 'text(0x96 + table("data_fd2_battle_character_base_table")[9].job_id) if i == 0x5A else "、".join(dict.fromkeys(text(0x96 + table("data_fd2_battle_character_base_table")[k].job_id) for k, x in enumerate(table("data_fd2_ui_per_basic_form_class_change_key_item_id_table")) if x == i and k != 7))'
"轉職成" = 'text(0x96 + table("data_fd2_battle_class_promotion_data_table")[20].job_id) if i == 0x5A else "、".join(dict.fromkeys(text(0x96 + table("data_fd2_battle_class_promotion_data_table")[18 + k].job_id) for k, x in enumerate(table("data_fd2_ui_per_basic_form_class_change_key_item_id_table")) if x == i and k != 7))'
```
