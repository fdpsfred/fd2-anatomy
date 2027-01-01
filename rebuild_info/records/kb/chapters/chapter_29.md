# chapters/chapter_29.md

判斷者：agent
commit：bb02fd8e0

## L3-5 3:463ae16981a3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 來到次元反應爐，護送悠妮到控制盤，用天空之鑰接管系統 | data FDTXT.DAT[29] | 保留 |  |
| 防衛中樞失控，三條巨龍要摧毀 | data FDTXT.DAT[29]；ghidra 0x35D60-0x35E59 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene | 保留 |  |
| 空魔神（ASR-06）戰後出現並啟動黑暗之焰，悠妮逆轉反應爐 | data FDTXT.DAT[29]；src src/field/chend2.c:1059-1124 fd2_chapter_29_end | 修改 | 原稱「揭露隱身於隊伍中的 char[0x14] 真身為空魔神」；0x14 是已經倒下的敵人（光束砲座），我方只到 0x13，隊伍中沒有人是空魔神 |

## L9-9 1:2ca13abdf559

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有人加入 | ghidra 0x33DBA-0x33E3B fd2_chapter_29_init；src src/field/chend2.c:1059-1124 fd2_chapter_29_end；src src/field/chevt2.c:1072-1384 | 保留 |  |

## L13-25 10:548754b720d2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 85 筆，共 76 筆，沒有群組 0 | data FDFIELD.DAT[85]+0x02；run 自寫腳本逐筆解出 76 筆 | 修改 | 原稱 74 筆會生成並「含初始佈署」；開戰前的敵人是開場函式放的群組 8 |
| 群組 8 由開場函式放置，56 名 | ghidra 0x33E10-0x33E16 fd2_chapter_29_init；data FDFIELD.DAT[85]+0xD1-0x806 | 修改 | 原文沒有寫各群組的時機 |
| 群組 2、3 由事件 0x48 放置，出現在寶箱平台 | ghidra 0x35BF2-0x35C10 fd2_chapter_event_handler_48__ch29_spawn_cutscene；data FDFIELD.DAT[85]+0x23D-0x256；data FDFIELD.DAT[86]+0x152-0x175 | 修改 | 原稱踩格子觸發並改寫回合事件、下回合才出現；實際是機甲隊長（紀錄 17）的掉落物事件，倒下時直接放置 |
| 群組 4～7 由事件 0x4A 連續四個回合放置，位置相同 | ghidra 0x35C32-0x35C74 fd2_chapter_event_handler_4a__ch29_spawn_cutscene；ghidra 0x35D48-0x35D5C fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger；data FDFIELD.DAT[86]+0x176-0x1A5 | 修改 | 原稱 0x4A 是旋轉頭像的演出 |
| 群組 1 由事件 0x4C 在第四個回合我方行動前放置 | ghidra 0x35D60-0x35E59 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene；data FDFIELD.DAT[85]+0x06-0x08 | 修改 | 原只說再過三回合打三頭龍，沒有寫函式 |
| 群組 9 由結尾函式放置，不戰鬥 | ghidra 0x25503-0x25505 fd2_chapter_29_end | 修改 | 原文把空魔神列在表中，沒有說明只在結尾出現 |
| 紀錄 74～75 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[85]+0x807-0x83A；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 race_id 0xFF 的保留記錄；0xFF 是出場群組，單位是盜賊 (0x60) |
| 填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C007 |
| AI 類別的意義 | repo program_info/battle.md | 改成連結 | 原寫 aggressive_physical、default_attacker，不是現行的類別名稱 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L27-48 21:4526037cde75

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[85]+0x83-0x806；run 自寫腳本逐筆解出，與表相同 | 修改 | 原表把機甲突擊兵 (0x70) 與機甲射手 (0x72) 的名稱互換、光束砲座寫成光束炮座，也沒有分群組 |
| 紀錄 5～16 在起點左右兩側 | data FDFIELD.DAT[86]+0x20-0x67；run 自寫腳本列出位置：x 是 1～2 與 28～29，y 是 53～57 | 修改 | 原文沒有寫 |

## L50-51 2:b959393c7943

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0 是索爾，1 是悠妮 | src src/ui_menu/promote.c:799-832；ghidra 0x31CF8, 0x31D34；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原稱單位 1 是哈諾；第 27 章起出戰編成固定把悠妮移到隊伍的第 1 格 |
| 0x14～0x4B 是群組 8 | data FDFIELD.DAT[85]+0x01；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；run 自寫腳本算出群組 8 有 56 筆 | 修改 | 原文沒有寫 |

## L55-62 8:2d069c362019

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個寶箱都是神聖之水，各自的位置 | data FDFIELD.DAT[85]+0x53-0x64；data FDFIELD.DAT[84]；data FDSHAP.DAT[57]；run 自寫腳本掃過 31×64 格，有寶物屬性的只有這六格 | 修改 | 內容原本正確；原稱走上去就拾取，寶物要調查才拿得到，也沒有寫位置 |

## L64-64 1:9ca54f579bee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 平台的走法 | data FDFIELD.DAT[84]；data FDSHAP.DAT[57]；run 自寫腳本以地面隊員能走的地形從起點搜尋，只有 x = 10 與 x = 20 的窄路連到平台 | 修改 | 原文沒有寫 |
| 援軍出現在寶箱的格子上 | data FDFIELD.DAT[86]+0x152-0x175 | 修改 | 原只稱中央左右寶箱平台 |

## L66-73 7:8eb04a26da9c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有四個單位有掉落物，都是事件 | data FDFIELD.DAT[85]+0x83-0x806；run 自寫腳本逐筆解出 +0x16 的掉落物 | 修改 | 原稱這些事件由踩格子觸發 |

## L77-77 1:dac410489eee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有城鎮與商店，只問要不要存檔再選隊員 | ghidra 0x526D5 data_fd2_chapter_no_town_flag_table；src src/field/chtrans.c:372-407 | 修改 | 原稱「不走 intro 商店選單」 |

## L81-82 2:a9052ba55dcc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20B72-0x20BF4 fd2_chapter_29_post_action | 改成連結 | 原稱踩格子的旗標、哈諾陣亡戰敗、悠妮不上戰場；旗標由三條龍的掉落物事件設定，單位 1 是悠妮 |
| 敵人全滅不算勝利，要先操作控制盤 | ghidra 0x20B7C-0x20B93 fd2_chapter_29_post_action；ghidra 0x35D60-0x35E59 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene | 修改 | 原文沒有寫 |

## L83-84 2:f6c8fe3db2d3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 要選滿 19 名，沒有悠妮不能出戰 | repo program_info/util.md；ghidra 0x31A60-0x31A6C；src src/ui_menu/promote.c:658-664,795-798,820-823；src src/include/ui_menu.h:131 | 改成連結 | 原文沒有寫，還稱悠妮不上戰場 |

## L85-86 2:1f2770ccdf1f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置與在格子上完成行動才觸發 | data FDFIELD.DAT[84]；data FDFIELD.DAT[85]+0x33-0x36；run 自寫腳本找到事件編號 2 只在 (15,21)；ghidra 0x13A6B-0x13A95 fd2_check_tile_event_post_action | 修改 | 原稱踩到就觸發，沒有寫位置 |
| 行軍走到不會觸發 | src src/ui_menu/menu.c:88-112；ghidra 0x13175, 0x18AEF, 0x18B0C, 0x18B66, 0x13E77；src src/anim/aniwalk.c:146-148 | 修改 | 原文沒有寫；行軍只經過走路函式，傳入的觸發方式是 0，這一格要求 1 |
| 紀錄 35 的機甲隊長站在這一格 | data FDFIELD.DAT[85]+0x411-0x42A；data FDFIELD.DAT[86]+0xD4-0xD9 | 修改 | 原文沒有寫 |
| 其他隊員行動時的反應 | ghidra 0x35CB2-0x35D03 fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger；data FDTXT.DAT[29] | 修改 | 原文沒有寫 |

## L87-88 2:d5a1cef5256d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個回合被標記為已行動 | ghidra 0x35D6E-0x35DA4 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene；src src/battle/btl_turn.c:206-209 fd2_mark_char_acted_this_turn | 修改 | 原只稱再過 3 回合 |
| 行動術可以讓她行動 | ghidra 0x22C04 fd2_execute_reactivate_spell_id_25；src src/spell/spelleff.c:1016-1057 fd2_execute_reactivate_spell_id_25 | 修改 | 原文沒有寫 |

## L89-90 2:ec08f0bf3abc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| HP 2400、2400、3600 | ghidra 0x61C61-0x61C74, 0x61D47-0x61D50；src src/battle/btl_init.c:180-192 fd2_init_runtime_char_for_battle；data FDFIELD.DAT[85]+0x83-0xD0 | 修改 | 原文沒有寫；每級 80、80、120，等級 30 |
| 不移動、攻擊距離 1～3、會的法術 | ghidra 0x61C61-0x61C74, 0x61D47-0x61D50；ghidra 0x60BEE-0x60C04, 0x60C33-0x60C60 data_fd2_battle_item_effect_table；data FDFIELD.DAT[85]+0x90-0x93；data FDFIELD.DAT[85]+0xAA-0xAD；data FDFIELD.DAT[85]+0xC4-0xC7 | 修改 | 原文沒有寫；武器是火燄、黑暗波、冰燄 |
| 每回合只有一條能行動，可能選到倒下的 | ghidra 0x35EE6-0x35F59 fd2_chapter_event_handler_4f__ch29_dragon_random_act | 修改 | 原把 0x4F 只寫成「動態啟動候選」 |

## L91-93 3:1fdd226b35c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不能打開狀態畫面、頭像空白 | repo cut_content/units.md；src src/ui_menu/menu.c:266-275 fd2_game_main_loop | 改成連結 | 原文沒有寫 |

## L94-96 3:520d38cf7eba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六座的位置，移動力 0 | data FDFIELD.DAT[85]+0xD1-0x104；data FDFIELD.DAT[85]+0x5CB-0x632；ghidra 0x61CBB-0x61CC4；data FDFIELD.DAT[86] | 修改 | 原文沒有寫 |
| 選一個方向，攻擊直線 15 格內的隊員 | src src/battle/btl_aisc.c:407-504 fd2_ai_score_item_use | 修改 | 原文沒有寫；光束炮的 cast_range 是 0x1F |
| 四周的地形與打得到中央通道 | data FDFIELD.DAT[84]；data FDSHAP.DAT[57]；run 自寫腳本搜尋地面隊員走得到的格子，四座都不在內，各自的橫列 15 格內都含 x = 14～16 的通道 | 修改 | 原文沒有寫 |
| 誰能走進去 | repo assets/tables/movement_cost.md | 改成連結 | 原文沒有寫 |

## L97-97 1:0b2a727809af

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五名各帶六個修理套件，各恢復 450～499 | data FDFIELD.DAT[85]+0x2BF-0x2F2；data FDFIELD.DAT[85]+0x42B-0x478；ghidra 0x60BD7-0x60BED data_fd2_battle_item_effect_table；src src/battle/btl_aisc.c:189-200；ghidra 0x1C947-0x1C98D fd2_apply_hp_heal_and_award_xp | 修改 | 原文沒有寫 |

## L98-109 12:3243f69e4186

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 死於中毒的後果 | repo program_info/known_bugs.md；ghidra 0x1A941 | 改成連結 | 原文沒有寫 |
| 最後一個行動的單位觸發的事件會遺失 | repo program_info/known_bugs.md；ghidra 0x11985-0x1199C | 改成連結 | 原文沒有寫 |
| 發射動畫少前幾格、不優先攻擊打得倒的目標 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 悠妮最後一個行動而被反擊打倒時，第 9 頁顯示兩次 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x20B72-0x20BF4 fd2_chapter_29_post_action；data FDTXT.DAT[29]+0x8A8-0x8D9 | 改成連結 | 原文沒有寫，補上；行動後與友軍階段結算中毒後各判定一次。依 asm，沒有實跑 |
| 機甲隊長、光束砲座、機甲守衛、三條巨龍、機甲兵的 DP 是 622、580、564、560、550 | data FDFIELD.DAT[85]+0x83-0x7D4；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x602AD data_fd2_battle_item_effect_table；src src/battle/btl_init.c:173-199 fd2_init_runtime_char_for_battle；run 自寫腳本以等級乘以每級係數，再加裝備的 DP，逐筆算出 | 修改 | 原文沒有寫，補上 |
| 過關時悠妮站在 y 62、63，結尾第 13 頁之後遊戲停住 | repo program_info/known_bugs.md；ghidra 0x24B5D-0x24B7D fd2_animate_screen_shake；ghidra 0x12199-0x121B3 fd2_composite_battle_tile_map | 改成連結 | 原文沒有寫，補上；known_bugs.md 第 61 項有未修改原版的實測 |
| 鐵諾的熾炎刀可能替 DP 高的敵人補血 | repo program_info/known_bugs.md；ghidra 0x27C31-0x27C35 fd2_execute_special_attack_skill；ghidra 0x1C850-0x1C89F fd2_apply_damage_and_award_xp | 改成連結 | 原文沒有寫，補上 |

## L115-120 5:c81f762b97ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x33DBA-0x33E3B fd2_chapter_29_init；ghidra 0x51DE1 data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x2548C-0x25756 fd2_chapter_29_end；ghidra 0x51E59 data_fd2_chapter_end_handler_table | 保留 |  |
| 最後跳進第 5 章的開場函式 | ghidra 0x33E37 fd2_chapter_29_init；ghidra 0x3312D-0x3314A fd2_chapter_05_init | 修改 | 原文沒有寫 |

## L124-130 7:dee487afaf76

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 步驟的順序與參數 | ghidra 0x33DBA-0x33E3B fd2_chapter_29_init；ghidra 0x3312D-0x3314A fd2_chapter_05_init；src src/field/chinit.c:1319-1332 fd2_chapter_29_init | 保留 |  |
| 隊員疊在 (15,63) | data FDFIELD.DAT[86]+0x1CA-0x241；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫 |
| 過場 0x56 的走位 | ghidra 0x6329E-0x63326；run 自寫腳本逐段解碼並算出最後的位置 | 修改 | 原只寫編號 |
| 放置群組 8 並閃白 | ghidra 0x35822-0x35893 fd2_cinematic_place_spawn_group_with_white_flash | 修改 | 原稱「char placement helper」，沒有寫是哪個群組 |
| 各頁的內容 | data FDTXT.DAT[29] | 修改 | 原稱第 0～6 頁保留給別的函式，延續第 28 章結尾；頁碼的來源改寫在對話頁的來源 |

## L134-147 14:194a522aff07

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 步驟的順序、次數與毫秒 | ghidra 0x25497-0x25756 fd2_chapter_29_end；src src/field/chend2.c:1059-1124 fd2_chapter_29_end | 保留 |  |
| 步驟 2 讓所有敵人倒下 | ghidra 0x254BE-0x254C0 fd2_chapter_29_end；src src/battle/btl_turn.c:1238-1247 fd2_kill_runtime_chars_from_index_to_end | 修改 | 原稱「char[0x14] 操作 helper」；它處理 0x14 以後的全部單位 |
| 借用單位 0x14 顯示空魔神的頭像 | ghidra 0x254C8-0x254D8 fd2_chapter_29_end；ghidra 0x12C71-0x12CB1 fd2_find_char_by_id_or_template；data FDFIELD.DAT[85]+0xD1-0xEA | 修改 | 原稱偽裝在隊伍中的人變身、揭露真身；0x14 是群組 8 的第一筆，光束砲座 |
| 空魔神先放在 (15,3)，再傳送到 (15,10) | ghidra 0x25503-0x25535 fd2_chapter_29_end；data FDFIELD.DAT[86]+0x1A6-0x1AB；src src/spell/spellcin.c:559-641 fd2_animate_warp_teleport_char | 修改 | 原稱傳送最後一名隊員；單位數減 1 是剛放上場的空魔神 |
| 清空畫面時仍是全白，之後才退成全黑 | ghidra 0x256FE-0x25748 fd2_chapter_29_end；src src/gfx/palette.c:145-174 fd2_set_vga_palette_range_with_add；data FDOTHER.DAT[0] | 修改 | 原稱清空後黑屏 800 毫秒；這時每個顏色都加到最亮，畫面是白的 |
| 各頁的內容 | data FDTXT.DAT[29] | 修改 | 原文沒有寫 |

## L151-163 11:9b2c3695fd2e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 29 筆，共 16 頁 | data FDTXT.DAT[29]+0x00-0x1F | 保留 |  |
| 第 0、1 頁 | ghidra 0x35CDF, 0x35D1F fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger；ghidra 0x35CBB-0x35CC0 | 修改 | 原籠統寫第 0～6 頁由回合事件與踩格函式引用 |
| 第 2～6 頁 | ghidra 0x35DBC, 0x35E3A-0x35E53 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene | 修改 | 同上 |
| 第 7、8 頁 | ghidra 0x33E00, 0x33E35 fd2_chapter_29_init | 保留 |  |
| 第 9 頁在悠妮陣亡時顯示 | ghidra 0x20BB5-0x20BE2 fd2_chapter_29_post_action | 修改 | 一處寫哈諾死亡、一處寫悠妮死亡；單位 1 是悠妮 |
| 第 10～15 頁 | ghidra 0x254AE, 0x254F3, 0x25554, 0x255BD, 0x25626, 0x256CF fd2_chapter_29_end | 保留 |  |
| 防衛中樞的頭像是火龍 | repo rebuild_info/records/dialog_speakers/entry_29.tsv；data FDTXT.DAT[29] | 修改 | 原文沒有寫 |

## L167-169 3:9c258f955d78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個回合、一個踩格、四個擊倒事件，沒有調查事件 | data FDFIELD.DAT[85]+0x03-0x82；data FDFIELD.DAT[85]+0x83-0x806；run 自寫腳本解出三張表與全部掉落物 | 修改 | 原只列回合事件，並把擊倒事件當成踩格 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 enemy_turn_intro 等名稱說明 |
| 回合數 0xFF 由事件函式排定 | repo program_info/field.md；data FDFIELD.DAT[85]+0x03-0x0B | 改成連結 | 原稱 0xFF 永遠不會等於回合數，由踩格函式排定；第 255 回合會相等，正本是 field.md |

## L171-180 10:b7ca818a4104

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 事件 0x48 | ghidra 0x35BF2-0x35C10 fd2_chapter_event_handler_48__ch29_spawn_cutscene；ghidra 0x51CB1 data_fd2_chapter_event_handler_table | 修改 | 原稱踩格子後改寫回合事件 |
| 事件 0x4B | ghidra 0x35C79-0x35D5F fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger；data FDFIELD.DAT[85]+0x35-0x36 | 修改 | 原沒有列出這個事件 |
| 事件 0x4A | ghidra 0x35C32-0x35C74 fd2_chapter_event_handler_4a__ch29_spawn_cutscene；ghidra 0x35992 fd2_chapter_event_handler_40__ch27_mech_captain_defeat；data FDFIELD.DAT[85]+0x03-0x05 | 修改 | 原稱「8-stage 旋轉肖像 cinematic 排程器」 |
| 事件 0x4C | ghidra 0x35D60-0x35E59 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene；data FDFIELD.DAT[85]+0x06-0x08 | 修改 | 原稱「空魔神 major cinematic」；內容是三條巨龍登場，沒有空魔神 |
| 事件 0x4F | ghidra 0x35EE6-0x35F59 fd2_chapter_event_handler_4f__ch29_dragon_random_act；data FDFIELD.DAT[85]+0x09-0x0B | 修改 | 原只寫「動態啟動候選」 |
| 事件 0x49、0x4D、0x4E | ghidra 0x35C23-0x35C2D fd2_chapter_event_handler_49__ch29_dragon_down_1；ghidra 0x35EBE-0x35ED1 fd2_chapter_event_handler_4d__ch29_dragon_down_2；ghidra 0x35ED2-0x35EE5 fd2_chapter_event_handler_4e__ch29_dragon_down_3；ghidra 0x35AAE；data FDFIELD.DAT[85]+0x99-0x9B；data FDFIELD.DAT[85]+0xB3-0xB5；data FDFIELD.DAT[85]+0xCD-0xCF | 修改 | 原稱是踩格事件，並把狀態的位置 0x12～0x14 當成事件編號 |

## L182-182 1:3a04f1fb89ed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各事件的回合 | ghidra 0x35D38-0x35D5C, 0x35C5B-0x35C71, 0x35D78-0x35D9D；src src/battle/btl_turn.c:611-800 fd2_run_full_turn_cycle | 修改 | 原只稱再過 3 回合 |

## L188-551 334:fca6244a8f90

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_29.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_29.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全 30 章唯一不看單位死活判勝的章節 | ghidra 0x20B72 fd2_chapter_29_post_action；repo program_info/field.md | 刪除 | 原在「特殊機制」與「Post-action handler」；勝敗條件的正本是 field.md |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x33DBA-0x33E3B fd2_chapter_29_init；src src/field/chend2.c:1059-1124 fd2_chapter_29_end | 刪除 | 內容併入加入角色與開場、結尾的步驟 |
| 空魔神在敵資料表的索引與位址換算 | repo assets/enemies.md | 刪除 | 原在結尾函式的步驟；正本是 enemies.md，而且這一步只借頭像，不讀敵資料表 |
| 「跨章天空之鑰兌換鏈」一項 | data FDTXT.DAT[29] | 刪除 | 與章首的概要重複 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 踩格函式把 0xFF 改寫成目前回合加 1 的說明 | repo program_info/field.md；ghidra 0x35C79-0x35D5F fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger | 刪除 | 事件 0x4A 排在當回合，不是都加 1；正本是 field.md |
| 對話一節的導言 | ghidra 0x20BDA fd2_chapter_29_post_action | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 28"
file = "FDTXT.DAT"
entry = 29
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
