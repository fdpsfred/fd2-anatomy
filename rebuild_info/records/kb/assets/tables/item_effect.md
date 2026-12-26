# assets/tables/item_effect.md

判斷者：agent
commit：fcd1267f2

## L3-8 5:2f4b787f645b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 `.object3` 的 0x602AD，215 筆 × 23 bytes = 4945 bytes，最後 1 byte 在 0x615FD | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table；ghidra /fd2/table/item_effect | 保留 | |
| 以道具編號 0x00..0xD6 為索引 | ghidra 0x4E56F-0x4E57F fd2_get_item_effect_entry；src src/include/table.h:409 | 保留 | |
| Ghidra 型別、struct 與資料所在的檔案 | ghidra 0x602AD data_fd2_battle_item_effect_table；src src/include/table.h:31-49；src src/table/btltab3.c:89 data_fd2_battle_item_effect_table | 修改 | 補上資料所在的 `src/table/btltab3.c` |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x540AD-0x553FD | 保留 | |
| 只經由存取函式讀，回傳 `&table[編號]`，不檢查範圍 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry；src src/table/table.c:40-43 fd2_get_item_effect_entry | 修改 | 補上不檢查編號範圍；整個程式對 0x602AD 的引用只有 0x4E579 |

## L12-30 19:0d9f6a3f8730

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 17 個欄位的位移、大小、名稱與號性 | ghidra /fd2/table/item_effect；src src/include/table.h:31-49 | 保留 | |
| 攻略縮寫與欄位的對應 | repo .claude/skills/fd2-knowledge/data/offsets.md:30-46；ghidra /fd2/table/item_effect | 保留 | |
| `type` 是道具類型 | ghidra 0x1C1FE-0x1C20F fd2_check_job_can_equip_item；ghidra 0x185C3, 0x185FD fd2_render_inventory_item_grid | 修改 | 原寫分類見 `assets/items.md`，但那份沒有類型代碼；改在本文件列出 |
| `ap`、`ht`、`dp`、`ev` 裝備時分別加到攻擊力、命中率、防禦力、迴避率 | ghidra 0x1B7B4-0x1B7E1, 0x1B81D-0x1B834 fd2_recalculate_combat_stats；src src/battle/battle.c:932-937 fd2_recalculate_combat_stats | 修改 | `ev` 原寫「速度／迴避增值」；它只加進迴避率（+0x4E），不改 DX |
| `special_type`、`special_chance` 是武器的附加屬性與機率 | ghidra 0x2A04A-0x2A052, 0x2A0F0-0x2A140 fd2_calculate_combat_hit_outcome；ghidra 0x1ED72-0x1ED7A, 0x1EE17-0x1EE5D fd2_execute_attack_damage_calculation | 保留 | |
| `range_min`、`range_max` 是武器的最小、最大攻擊距離 | ghidra 0x18E00-0x18E25 fd2_player_inline_action_menu_dispatch；ghidra 0x142B2-0x142BE fd2_ai_score_physical_attack；ghidra 0x1489A-0x148C2 fd2_compute_aoe_targets | 保留 | |
| `use_effect` 是使用效果代碼，0 不能使用 | ghidra 0x1BB6C-0x1BB72 fd2_inventory_grid_input_step；ghidra 0x1573E-0x15744 fd2_ai_score_item_use；ghidra 0x20CBD-0x2102D fd2_apply_use_effect_dispatch | 保留 | |
| `use_param` 是 16 位元的數量或法術編號 | ghidra 0x20CB5 fd2_apply_use_effect_dispatch；ghidra 0x1589F, 0x15938 fd2_score_item_candidate；ghidra 0x18647, 0x18696 fd2_render_inventory_item_grid | 保留 | |
| `cast_range` 是從使用者起算的距離，範圍代碼 | ghidra 0x1BD2D-0x1BD43 fd2_item_command_menu_dispatch；ghidra 0x150C2-0x150F1 fd2_execute_ai_item_use | 修改 | 光束炮與 AI 直線掃描的說明移到「使用距離、範圍與對象」 |
| `target_side` 只有 AI 讀 | ghidra 0x1578B, 0x15854 fd2_ai_score_item_use；ghidra 0x150A2, 0x150B5 fd2_execute_ai_item_use | 修改 | 原寫「只有敵方 AI 讀」；同一段 AI 程式也替友軍行動 |
| `area` 是以選定的格為中心的影響範圍 | ghidra 0x1BD7D-0x1BD93 fd2_item_command_menu_dispatch；ghidra 0x150FE-0x15114 fd2_execute_ai_item_use | 保留 | |
| `price` 是買價，賣價是 × 3 / 4 並捨去小數 | ghidra 0x2F22A-0x2F22E fd2_run_buy_item_menu；ghidra 0x2F7BE-0x2F7D6 fd2_run_sell_item_menu | 保留 | |
| `player_target_side` 只有玩家的道具指令讀，每一筆都與 `target_side` 相同 | ghidra 0x1BD24, 0x1BD4F, 0x1BD76 fd2_item_command_menu_dispatch；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 保留 | |
| `unknown_16` 沒有程式讀取，每一筆都是 0 | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table；src src/include/table.h:48 | 保留 | |
| `unknown_16` 的條目見 C094 | repo cut_content/items.md | 改成連結 | 新增的連結 |

## L34-68 35:3c881f91f1ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每種類型的代碼、常數與道具編號 | compare 道具類型 | 修改 | 新增；原文指到 `assets/items.md`，那份沒有類型代碼 |
| 各類型的種類名稱 | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table；src src/include/table.h:76-94；data FDTXT.DAT[0] | 修改 | 新增；逐一對照每個類型底下所有道具的名稱寫成，不是程式中的分類名稱 |
| 0x6C..0x7A 沒有名稱，0x7D、0x7E 的名稱是「11」「22」 | data FDTXT.DAT[0] | 修改 | 新增，寫成「沒有正式名稱的編號」 |

## L70-74 5:d60e0953d9cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x14 以下是武器，0x15..0x1F 是防具，0x20 以上不是裝備 | ghidra 0x184F4, 0x185C3, 0x185FD fd2_render_inventory_item_grid；ghidra 0x2F052-0x2F06B fd2_compute_equipped_stats_with_item_preview；ghidra 0x2F10D fd2_run_buy_item_menu | 修改 | 新增類型的分界 |
| `fd2_check_job_can_equip_item` 拿 `type` 比對職業的可裝備類型 | ghidra 0x1C1F0-0x1C213 fd2_check_job_can_equip_item | 保留 | |
| 可裝備類型的表見 `job_allowed_items.md` | repo assets/tables/job_allowed_items.md | 保留 | |
| 尋找目前裝備時看道具編號是否小於 0x80，不看 `type` | ghidra 0x1B875-0x1B897 fd2_find_equipped_item_by_kind | 修改 | 新增；第 2 個參數 0 找武器，不是 0 找防具 |

## L78-85 7:614a502dbaad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 代碼與常數；表中只有 0、2、3、4 | ghidra /fd2/table/item_special_type；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 保留 | |
| 2：以 `special_chance`% 的機率中毒 2～5 回合，沒有打中也可能中毒 | ghidra 0x1EE29-0x1EE5D, 0x1EEBC-0x1EED7 fd2_execute_attack_damage_calculation；ghidra 0x2A0FF-0x2A12F fd2_calculate_combat_hit_outcome | 修改 | 原只寫「中毒」；補上回合數，以及中毒的判定在命中判定之前 |
| 3：連續攻擊兩次，不看 `special_chance` | ghidra 0x1E8AD-0x1E8B6 fd2_animate_combat_hit_with_hp_drain；ghidra 0x2A13B-0x2A140 fd2_calculate_combat_hit_outcome | 修改 | 補上不看機率欄；唯一的道具魔龍爪這一欄是 0 |
| 4：把 `special_chance` 加到暴擊率 | ghidra 0x1EE17-0x1EE20 fd2_execute_attack_damage_calculation；ghidra 0x2A0F0-0x2A0F9 fd2_calculate_combat_hit_outcome | 保留 | |
| 傷害計算的順序見 `program_info/battle.md` | repo program_info/battle.md | 改成連結 | 機制的正本在那一份 |

## L89-104 12:3a6ad8c9ad3c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範圍代碼與法術表相同 | repo assets/tables/spell_effect.md；ghidra 0x14834-0x1493D fd2_compute_aoe_targets | 改成連結 | 代碼的解讀寫在 `spell_effect.md` |
| `cast_range` 是 0..4 與光束炮的 0x1F，`area` 是 0..2 與光束炮的 4 | ghidra 0x602AD-0x615FD, 0x609D6, 0x609D8 data_fd2_battle_item_effect_table | 保留 | |
| 玩家用光束炮時在橫列或直行 15 格內選一格，影響周圍 4 步內的敵人 | ghidra 0x1BD24-0x1BD54, 0x1BD76-0x1BD93 fd2_item_command_menu_dispatch；ghidra 0x148C7-0x14939 fd2_compute_aoe_targets | 修改 | 新增；原文只寫 AI 的做法 |
| AI 用光束炮時選一個方向，影響直線 15 格內所有不屬於敵方的單位，不看 `area` 與 `target_side` | ghidra 0x15735-0x1575A, 0x15795-0x157B5 fd2_ai_score_item_use；ghidra 0x150CC-0x150F1 fd2_execute_ai_item_use；src src/battle/btl_aitg.c:264-330 fd2_scan_chars_along_line_with_team_filter | 修改 | 原寫「敵方 AI 在代碼 ≥ 0x10 時改以（代碼 − 0x10）步做直線掃描」；補上對象固定是不屬於敵方的單位 |
| 隊伍篩選值 0、1、5 的意義 | ghidra 0x14992-0x149D2 fd2_compute_aoe_targets；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 保留 | 逐筆檢查過：值是 5 的 182 筆正好是 `use_effect` 為 0 的那些 |
| 敵方的 AI 把值反過來，友軍的 AI 照原值 | ghidra 0x15849-0x15865 fd2_ai_score_item_use；ghidra 0x1509B-0x150B5 fd2_execute_ai_item_use | 修改 | 新增 |

## L108-131 23:92c92747d2b2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個代碼的常數與持有的道具 | compare 使用效果 | 修改 | 新增使用效果代碼表；原文只寫代碼見列舉 |
| 由 `fd2_apply_use_effect_dispatch` 依代碼執行；0x01..0x04 沒有道具使用，也沒有處理 | ghidra 0x20CC0-0x2102D fd2_apply_use_effect_dispatch；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 修改 | 新增 |
| 0x05、0x0D：恢復 HP，前者消失、後者保留 | ghidra 0x20CC3-0x20CF4, 0x20D24-0x20D32 fd2_apply_use_effect_dispatch；ghidra 0x211DE-0x211E7 fd2_cast_group_hp_heal_spell | 修改 | 新增 |
| 0x06、0x07：解除中毒、麻痺並恢復 9 HP，用完消失 | ghidra 0x20CF6-0x20D50 fd2_apply_use_effect_dispatch；ghidra 0x22B7F-0x22BA9 fd2_cast_status_cure_spell | 修改 | 新增 |
| 0x08、0x09、0x0A：永久提高基本攻擊力、防禦力、DX，用完消失 | ghidra 0x20D52-0x20DB1 fd2_apply_use_effect_dispatch；ghidra 0x210BB-0x210D8, 0x21108-0x21110 fd2_apply_item_stat_modifier_with_anim | 修改 | 新增 |
| 0x0B：恢復 MP，MP 上限是 0 的單位無效，用完消失 | ghidra 0x20DB3-0x20E4C fd2_apply_use_effect_dispatch | 修改 | 新增 |
| 0x0C：命中率與迴避率各加 15，持續 2～5 回合，保留 | ghidra 0x20E51-0x20E6A fd2_apply_use_effect_dispatch；ghidra 0x22A22-0x22A4C fd2_cast_speed_boost_spell | 修改 | 新增 |
| 0x0E、0x16：50% 機率造成 9 點傷害並麻痺或封咒 2～5 回合，保留 | ghidra 0x20E6F-0x20E8F, 0x21015-0x21025 fd2_apply_use_effect_dispatch；ghidra 0x22DBA-0x22E01 fd2_cast_status_inflict_spell | 修改 | 新增 |
| 0x0F、0x10：防禦力、攻擊力加上目前值的 15% 再加 1，持續 2～5 回合，保留 | ghidra 0x20E94-0x20ECB fd2_apply_use_effect_dispatch；ghidra 0x22901-0x2294B fd2_cast_dp_boost_spell；ghidra 0x227BC-0x22806 fd2_cast_ap_boost_spell；ghidra 0x50210, 0x50218 | 修改 | 新增；兩個係數都是 0.15 |
| 0x11、0x12、0x13：永久提高 HP 上限、MP 上限、移動力，用完消失 | ghidra 0x20ED0-0x20F5A fd2_apply_use_effect_dispatch；ghidra 0x210D0-0x210D8, 0x21108-0x21110 fd2_apply_item_stat_modifier_with_anim | 修改 | 新增 |
| 0x14、0x18：以參數為法術編號造成攻擊法術的傷害，處理完全相同，保留 | ghidra 0x20F5F-0x20FF4 fd2_apply_use_effect_dispatch | 修改 | 新增 |
| 0x15：與 0x14 相同，只有第二段動畫不同，保留 | ghidra 0x20FF6-0x21013 fd2_apply_use_effect_dispatch；ghidra 0x2113A-0x2118E fd2_apply_attack_spell_damage | 修改 | 新增 |
| 0x17：把一個單位傳送到選定的格，保留 | ghidra 0x2102A-0x2103E fd2_apply_use_effect_dispatch；ghidra 0x221E6-0x2223F fd2_cast_spell_17_teleport | 修改 | 新增 |
| 0x18 與 0x14 的 AI 評分不同 | ghidra 0x15941-0x15946 fd2_score_item_candidate | 修改 | 新增；0x18 拿參數本身當門檻，不查法術的威力 |

## L133-143 11:67626abc2ecf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 恢復量是基礎值的 90% 加 0～9.9%，不超過上限 | ghidra 0x1C947-0x1C998 fd2_apply_hp_heal_and_award_xp；ghidra 0x1CA0F-0x1CA62 fd2_apply_mp_heal_and_award_xp | 修改 | 新增 |
| 0x06、0x07 的基礎值是 10，一定算出 9；沒有該狀態的單位不恢復，道具照樣消失 | ghidra 0x22B88-0x22B92 fd2_cast_status_cure_spell；ghidra 0x1C947-0x1C982 fd2_apply_hp_heal_and_award_xp；ghidra 0x20D16-0x20D32 fd2_apply_use_effect_dispatch | 修改 | 新增；10 × 9 / 10 是 9，隨機的部分最多 99 × 10 / 1000，捨去小數後是 0 |
| 永久提高只加在第一個對象身上，沒有上限檢查 | ghidra 0x210BB-0x210D8 fd2_apply_item_stat_modifier_with_anim | 修改 | 新增 |
| 暫時提高不會疊加 | ghidra 0x22A22-0x22A2E fd2_cast_speed_boost_spell；ghidra 0x228F3-0x228FF fd2_cast_dp_boost_spell；ghidra 0x227AE-0x227BA fd2_cast_ap_boost_spell | 修改 | 新增 |
| 已有同一種狀態，或職業是機兵、？？？時無效；傷害不會讓 HP 低於 0 | ghidra 0x22DA5-0x22DB8 fd2_cast_status_inflict_spell；ghidra 0x1C897-0x1C89F fd2_apply_damage_and_award_xp；src src/include/common.h:560-561 | 修改 | 新增 |
| 攻擊法術的命中率與威力取自參數指定的法術，不扣 MP | ghidra 0x20FC0-0x20FCB fd2_apply_use_effect_dispatch；ghidra 0x2116E-0x21176 fd2_apply_attack_spell_damage；src src/battle/battle.c:324-352 fd2_calc_magic_damage | 修改 | 新增；兩條路徑都沒有呼叫 `fd2_deduct_caster_mp` |
| 法術傷害公式見 `program_info/battle.md` | repo program_info/battle.md | 改成連結 | 公式的正本在那一份 |
| 傳送法杖要由希爾法使用，MP 上限至少 20 | ghidra 0x1BDAD-0x1BDDE fd2_item_command_menu_dispatch；src src/include/common.h:437 | 修改 | 新增 |
| 傳送法杖扣傳送術的 20 MP，不檢查目前的 MP | ghidra 0x221A5-0x221AB fd2_cast_spell_17_teleport；ghidra 0x1CAB7-0x1CAC1 fd2_deduct_caster_mp；ghidra 0x61A9E-0x61AA4 data_fd2_battle_spell_effect_table | 修改 | 新增 |
| AI 只替 0x05、0x0D、0x14、0x15、0x18 評分，其他是 0 分 | ghidra 0x158A7-0x158AF, 0x15929-0x15936 fd2_score_item_candidate | 修改 | 新增；評分方式留在 `program_info/battle.md` |

## L147-147 1:0319aa6e247a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各道具的攻防加成與效果見 `assets/items.md` | repo assets/items.md | 保留 | |
| 全部 215 筆的原始數值在 `src/table/btltab3.c` | src src/table/btltab3.c:89 data_fd2_battle_item_effect_table；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 修改 | 原寫全部數值都見 `assets/items.md`；那份沒有列出價格與類型等欄 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭的 `01 0A 00 5F 00` 可當定位用的特徵 | data FD2.EXE+0x540AD-0x540B1 | 刪除 | 原在第一段；這串 byte 在 FD2.EXE 出現 18 次，不能用來定位 |
| 短劍、闊劍兩筆的 bytes 與解析 | ghidra 0x602AD-0x602DA data_fd2_battle_item_effect_table | 刪除 | 原在「entry sample」；內容沒錯，但數值以 `assets/items.md` 為正本，欄位表已足以解讀 |
| 價格欄由 `src/ui_menu/shop.c` 的買賣流程讀 | ghidra 0x2F22A fd2_run_buy_item_menu；ghidra 0x2F7BE fd2_run_sell_item_menu | 刪除 | 原在欄位表之後；與價格欄的「買價、賣價」重複 |

## 比對 道具類型

```toml
kind = "table"
basis = "table.h 的 struct item_effect 的 type 欄與 enum item_type；沒有常數的類型寫 —。type 2 沒有任何道具。"
heading = "道具類型"
index = 'int(cells[0], 16)'
indexes = 'sorted({e.type for e in table("data_fd2_battle_item_effect_table")})'

[columns]
"type" = 'f"0x{i:02X}"'
"常數" = '"—" if i in range(9, 0x15) or i in range(0x1C, 0x20) else "`" + enum("item_type", i) + "`"'
"道具編號" = '", ".join(f"{a:02X}" if b == a else f"{a:02X}-{b:02X}" for s in [[k for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type == i]] for a in s if a - 1 not in s for b in [min(x for x in s if x >= a and x + 1 not in s)])'

[skip]
"種類" = "判斷者依每個類型底下的道具名稱寫的說明，不是遊戲資料"
```

## 比對 使用效果

```toml
kind = "table"
basis = "table.h 的 struct item_effect 的 use_effect 欄與 enum item_use_effect；道具名稱是 FDTXT 第 0 筆第 0xB5 頁起。0 是不能使用，不列。"
heading = "使用效果"
index = 'int(cells[0], 16)'
indexes = 'sorted({e.use_effect for e in table("data_fd2_battle_item_effect_table")} - {0})'

[columns]
"use_effect" = 'f"0x{i:02X}"'
"常數" = '"`" + enum("item_use_effect", i) + "`"'
"道具" = '"、".join(text(0xB5 + k) for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.use_effect == i)'

[skip]
"效果" = "分派函式各分支的行為，由段落逐一列出 asm 依據"
"use_param" = "參數的用途，由段落逐一列出 asm 依據"
"用完後" = "是否移除道具，由段落逐一列出 asm 依據"
```
