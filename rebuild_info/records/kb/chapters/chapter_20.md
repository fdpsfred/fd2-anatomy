# chapters/chapter_20.md

判斷者：agent
commit：256334f42

## L3-4 2:80297b3e77a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 謝多與精靈被「死亡骷髏」與沼澤怪物圍攻，眾人相助；精靈奉命向哈斯米爾求援 | data FDTXT.DAT[20]；src src/field/chinit.c:906-912 fd2_chapter_19_20_21_init_shared | 修改 | 原稱「救援精靈族並招募忍者謝多」，沒有寫精靈為什麼在這裡與之後要去哪裡 |
| 夠快結束戰鬥時遇到達克塞 | ghidra 0x23FFE-0x24005 fd2_chapter_20_end；data FDTXT.DAT[20] | 保留 | |

## L8-14 6:88e6020c124a

commit：e94df8189

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 謝多開戰時就由玩家操作，結尾加入 | data FDFIELD.DAT[58]+0x42B-0x444；ghidra 0x23FEF-0x23FF1 fd2_chapter_20_end | 修改 | 原稱他是「友軍 NPC」；出場紀錄的隊伍是 2，也就是玩家 |
| 過關時謝多一定還活著 | ghidra 0x209D8-0x209E6 fd2_chapter_20_post_action | 修改 | 原文沒有寫 |
| 達克塞要在第 15 回合以內過關才加入 | ghidra 0x23FFE-0x24005, 0x240BC-0x240BE fd2_chapter_20_end | 修改 | 原以程式的比較式寫條件，另一處又寫成「16 回合內」 |
| 謝多先加入再寫回，戰鬥中的成長與道具會保留 | ghidra 0x23FF1-0x23FF9 fd2_chapter_20_end；src src/save/save.c:34-69 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫 |
| 達克塞加入時等級 10，裝備毒爪與妖魔鬥服 | ghidra 0x62041-0x62058；ghidra 0x112EE, 0x113BA-0x113BE fd2_init_runtime_char_from_base_growth；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 原文沒有寫；等級是基礎表的 +0x02，+0x07 的 5 是移動力 |
| 出場紀錄的等級 5 只屬於演出用的單位，不帶進隊伍 | data FDFIELD.DAT[58]+0x751-0x76A；ghidra 0x23FF9, 0x240BE-0x240F9 fd2_chapter_20_end | 修改 | 原文沒有寫；寫回名單在他登場之前，之後沒有再寫回 |

## L18-26 6:f6b4bd898192

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 58 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[58]+0x02；data FDFIELD.DAT[58]+0x83-0x79E | 修改 | 原稱「68 個會生成的 spawn 記錄」 |
| 戰鬥中的單位全在群組 0，沒有援軍 | data FDFIELD.DAT[58]+0x03-0x32；data FDFIELD.DAT[58]+0x83-0x750；src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data | 修改 | 原稱「含初始佈署與各回合援軍波次」 |
| 群組 1 只有達克塞，由結尾函式放置，不參加戰鬥 | data FDFIELD.DAT[58]+0x751-0x76A；ghidra 0x2400B-0x2400D fd2_chapter_20_end | 修改 | 原稱他「作 team 0 單位登場」，像是會在戰鬥中出現 |
| 紀錄 68～69 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[58]+0x76B-0x79E；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 race_id 0xFF 的保留記錄；它是出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、2、3 的意義 | repo program_info/battle.md；ghidra 0x13AEF-0x13DE0 fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫成 default_attacker／aggressive_physical，名稱與意義都不對 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L28-57 24:f73286e07b34

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[58]+0x83-0x42A；data FDFIELD.DAT[58]+0x515-0x76A；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 原把主動進攻與原地等待的同種敵人合成一列 |
| 8 名精靈是友軍，打不到敵人時走向謝多 | data FDFIELD.DAT[58]+0x445-0x514 | 修改 | 原只稱「戰場自走」；參數 1 是角色 0x19 |
| 謝多是我方，等級 7 | data FDFIELD.DAT[58]+0x42B-0x444 | 修改 | 原列為友軍 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[58]+0x01；ghidra 0x10AF6 | 修改 | 原把 0x24～0x33 寫成「沼澤怪物／死亡骷髏 group A」；那是黑暗殺手與武術家，沼澤怪物是 0x10～0x23 |

## L61-87 24:7755d534ea59

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八個寶物的位置、種類與內容 | data FDFIELD.DAT[57]；data FDFIELD.DAT[58]+0x53-0x6A；data FDSHAP.DAT[39]；run 自寫腳本掃過 40×40 格，有寶物屬性的是這 8 格 | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到 |
| 暗之眼是換取天空之鑰的六件材料之一 | src src/util/misc.c:279-288 | 修改 | 原文沒有寫 |
| 開戰時狂戰士站在暗之眼那一格 | data FDFIELD.DAT[59]+0x128-0x12B；data FDFIELD.DAT[58]+0x57D-0x596 | 修改 | 原文沒有寫 |
| 擊倒單位的掉落 | data FDFIELD.DAT[58]+0x83-0x76A；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列種類，沒有寫是誰掉的，也漏了一瓶神聖之水與 9 筆對話；0xC5 原寫退麻藥，正名是退麻劑 |

## L91-95 4:0f170910aced

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 18 筆是第 20 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x625BB-0x625D9 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526CC data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 20` | 修改 | 原列的是第 19 筆，也就是第 21 章的商店；熱鍵原寫 Ctrl+F10 |

## L99-113 15:4070080398a9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20957-0x20A50 fd2_chapter_20_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 要打倒的是 38 名敵人 | ghidra 0x209F4-0x20A42 fd2_chapter_20_post_action；data FDFIELD.DAT[58]+0x28B-0x42A；data FDFIELD.DAT[58]+0x515-0x750 | 修改 | 原以單位編號的範圍表示 |
| 達克塞的期限算到第 15 回合敵方行動完 | ghidra 0x1A5B9 fd2_run_full_turn_cycle；ghidra 0x23FFE fd2_chapter_20_end；src src/battle/btl_turn.c:611-700 fd2_run_full_turn_cycle | 修改 | 原只寫 TURN 1..15 |
| 沼澤怪物的小圖是空白的 | data FDICON.B24+0x16B6-0x16E9；run 自寫腳本讀 0x79 的 12 張圖，每張 24 bytes，全是透明的列 | 修改 | 原只稱「隱形」 |
| 地形資訊、狀態畫面、縮圖、人數與選目標時都略過沼澤怪物 | src src/gfx/rndstat.c:774；src src/ui_menu/menu.c:274-321；src src/ui_menu/menufld.c:540；src src/battle/btl_turn.c:434 fd2_count_active_chars_for_team_filter；src src/input/input.c:920；repo assets/races.md | 改成連結 | 原文沒有寫 |
| 沼澤怪物只能走沼澤，移動力 4 | ghidra 0x61876-0x6187B data_fd2_battle_movement_cost_table；ghidra 0x61D0B-0x61D14 data_fd2_battle_enemy_data_table；repo assets/tables/movement_cost.md；run 自寫腳本查過 33 張地圖，地形類別 4 只在第 20 章，20 隻都站在上面 | 修改 | 原文沒有寫 |
| 毒爪只打得到相鄰的格子 | ghidra 0x60884-0x6089A data_fd2_battle_item_effect_table；data FDFIELD.DAT[58]+0x88 | 修改 | 原文沒有寫；最小與最大距離都是 1 |
| 隊伍超過 16 人時悠妮必須出場，並排到單位 1 | src src/field/chtrans.c:597-605；ghidra 0x31C67-0x31C79, 0x31CE6-0x31CED fd2_run_recruitment_or_branch_screen；repo program_info/util.md | 修改 | 原文沒有寫 |
| 毒爪沒有打中也會中毒 | repo program_info/known_bugs.md；ghidra 0x2A104 fd2_calculate_combat_hit_outcome | 改成連結 | 原文沒有寫 |
| 敵人被精靈打倒或死於中毒時掉落消失 | repo program_info/known_bugs.md；ghidra 0x1564C fd2_execute_ai_physical_attack；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫 |
| 精靈攻擊使敵人升級 | repo program_info/known_bugs.md；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack | 改成連結 | 原文沒有寫 |
| 巫師可能站著不動 | repo program_info/known_bugs.md；data FDFIELD.DAT[58]+0x619-0x64C | 改成連結 | 原文沒有寫；兩名巫師裝備魔法杖，也會攻擊法術 |
| 哈諾或巴拿羅西亞不在時頭像變成索爾 | repo program_info/known_bugs.md；data FDTXT.DAT[20] | 改成連結 | 原文沒有寫 |

## L119-124 5:0fdfec097bfe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小，三章共用 | ghidra 0x33674-0x3367D fd2_chapter_19_20_21_init_shared；ghidra 0x51DBD data_fd2_chapter_init_handler_table | 保留 | |
| 結尾函式的位址與大小 | ghidra 0x23E74-0x240F9 fd2_chapter_20_end；ghidra 0x51E35 data_fd2_chapter_end_handler_table | 保留 | |
| 開場函式只有兩個指令，跳進第 13 章的開場函式 | ghidra 0x33674-0x33679 fd2_chapter_19_20_21_init_shared；ghidra 0x33470 fd2_chapter_13_init | 修改 | 原只稱共用同一支 |

## L128-130 3:68e514ed5b6f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | src src/field/chinit.c:906-912 fd2_chapter_19_20_21_init_shared；ghidra 0x33470-0x3347A fd2_chapter_13_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；ghidra 0x33140-0x3314A fd2_chapter_05_init | 保留 | |

## L134-149 16:45d25897e640

commit：e94df8189

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 變暗、清除已行動旗標、排定人物的位置與面向 | ghidra 0x23EBA-0x23F1F fd2_chapter_20_end | 保留 | |
| 四張表的位址與大小 | ghidra 0x521F6 data_fd2_chapter_ch20_end_scene1_char_pos_x_table；ghidra 0x52206 data_fd2_chapter_ch20_end_scene1_char_pos_y_table；ghidra 0x52216 data_fd2_chapter_ch20_end_scene2_char_pos_x_table；ghidra 0x5221F data_fd2_chapter_ch20_end_scene2_char_pos_y_table | 保留 | |
| 視窗與游標移到 (26,31)，恢復亮度，停 200 毫秒 | ghidra 0x23F21-0x23F7B fd2_chapter_20_end | 保留 | |
| 陣亡的精靈看不到，只有還活著的走出畫面 | ghidra 0x127C2-0x127CF fd2_composite_all_chars_overlay | 修改 | 原文沒有寫；畫單位時略過陣亡的 |
| 過場腳本 0x3B～0x3E 的動作；0x35 號精靈本來就在最下面一列，只往左走 | ghidra 0x62F8D-0x62FF7；src src/field/chtrans.c:50-190 fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 達克塞放在 (25,36) | data FDFIELD.DAT[59]+0x194-0x197；ghidra 0x2400B-0x2400D fd2_chapter_20_end | 修改 | 原文沒有寫 |
| 單位 1 是悠妮 | ghidra 0x31CE6-0x31D34 fd2_run_recruitment_or_branch_screen；ghidra 0x32801 fd2_chapter_01_init；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫；隊伍 16 人以下時依加入順序，她也是第 2 個 |
| 對話、兩人加入、第 13 頁一定顯示、章節加 1 | ghidra 0x23F9A-0x240ED fd2_chapter_20_end | 保留 | |

## L153-165 11:f74c7a2e5599

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 20 筆，共 17 頁 | data FDTXT.DAT[20]+0x00-0x21 | 保留 | |
| 開場、結尾與第 10 頁由誰顯示 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x209BA fd2_chapter_20_post_action；ghidra 0x23F9A, 0x23FD5, 0x24036, 0x24071, 0x240AC, 0x240DD fd2_chapter_20_end | 保留 | |
| 第 10 頁只顯示一次就戰敗 | src src/battle/btl_ai.c:37-65 fd2_npc_turn_phase_team1；src src/battle/btl_ai.c:92-147 fd2_enemy_turn_phase_team0 | 保留 | |
| 第 1～9 頁在謝多與精靈被打倒時由掉落物直接顯示，中毒致死不顯示 | data FDFIELD.DAT[58]+0x42B-0x514；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原表漏了這 9 頁，導言稱「陣亡／敗退時」；沒有敗退的情形 |

## L169-170 2:dadf888b80b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種事件都沒有 | data FDFIELD.DAT[58]+0x03-0x82；run 自寫腳本解出 16 項回合、16 項踩格、16 項寶物與 70 筆掉落物，沒有事件 | 修改 | 原只寫沒有回合事件 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 turn-event hooks 稱呼 |

## L174-613 407:d7e9e4dd825c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_20.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_20.md`，相同 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x23FB6-0x240BE fd2_chapter_20_end | 刪除 | 內容併入結尾函式的步驟 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式的正本是 fdfield.md；沒有事件已寫在「事件」一節 |
| 對話一節的導言 | ghidra 0x1AC49 fd2_process_battle_drop_entries | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 19"
file = "FDTXT.DAT"
entry = 20
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
