# chapters/chapter_17.md

判斷者：agent
commit：e7b3f0a46

## L3-4 2:6330c47d931d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 蜜蒂查到敵人聚集在冰島，眾人打倒水魔神，對白稱他冰魔神，得到冰之眼 | data FDTXT.DAT[17]+0x12；data FDTXT.DAT[17]+0x524；ghidra 0x35039 fd2_chapter_event_handler_29__ch17_ice_eye_drop | 修改 | 原只寫「決戰冰魔神」；名稱表的名稱是水魔神，並補上冰之眼 |
| 凱拉斯奉龍人之王聖寇拉斯之命來調查，被關在冰穴，脫身後加入 | data FDTXT.DAT[17]+0xa94；ghidra 0x23CC1 fd2_chapter_17_end | 修改 | 原只寫「結識龍人族劍士凱拉斯加入隊伍」 |
| 蜜蒂沒有加入時仍一起作戰，戰後告別 | ghidra 0x335B9-0x335CD fd2_chapter_17_init；data FDTXT.DAT[17]+0x926；data FDFIELD.DAT[49]+0x42b | 修改 | 原稱「以友軍 NPC 形式出戰」；出場紀錄的隊伍是 2（我方），由玩家操作 |

## L8-13 5:5056e5237926

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 凱拉斯在結尾無條件加入 | ghidra 0x23CBF-0x23CC1 fd2_chapter_17_end | 保留 |  |
| 加入的資料是等級 2，裝備暗殺刀與潛行服 | ghidra 0x61F21-0x61F38；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 原文沒有寫 |
| 凱拉斯轉職時遊戲停住 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |

## L17-28 9:3eea21b5b10c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 49 筆，共 60 筆出場紀錄 | data FDFIELD.DAT[49]+0x02 | 修改 | 原稱「46 個會生成的 spawn 記錄」，沒有交代何時出場 |
| 群組 0～3 放置的函式與時機 | ghidra 0x10B3E fd2_load_chapter_battle_data；ghidra 0x335CB-0x335CD fd2_chapter_17_init；ghidra 0x34FD5-0x34FD7 fd2_chapter_event_handler_28__ch17_reinforcement；ghidra 0x23BDC-0x23BDE, 0x23C53-0x23C55 fd2_chapter_17_end；data FDFIELD.DAT[49]+0x03-0x05；ghidra 0x1A4C5-0x1A4C7 fd2_run_full_turn_cycle | 修改 | 原只寫「含初始佈署與各回合援軍波次」；凱拉斯的群組 3 只在結尾放置，原文誤寫成在戰場上出現 |
| 群組 1、2 出現的位置 | data FDFIELD.DAT[50] | 修改 | 原文沒有寫；紀錄 36 在 (23,34)，紀錄 37～44 在 (22,42)～(24,44) |
| 紀錄 46～59 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[49]+0x52f-0x69a；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱「race_id 0xFF 保留記錄」；0xFF 是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、1、2 與兩個旗標的意義 | repo program_info/battle.md；src src/include/common.h:390-406 | 改成連結 | 原用 aggressive_physical、defensive_kiter、default_attacker，名稱與意義都不對 |
| 這一章沒有事件會改變 AI 類別 | data FDFIELD.DAT[49]+0x03-0x82；src src/field/chevt1.c:1751-1795 | 修改 | 原文沒有寫；只有事件 0x28、0x29，兩個函式都不改類別 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L30-60 24:7a3af5b77577

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[49]+0x83-0x42a；run 自寫腳本逐筆解出 60 筆，與表相同 | 修改 | 原把同一種單位合成一列，沒有區分 AI 類別 |
| 友軍：士兵是群組 2，凱拉斯是群組 3 | data FDFIELD.DAT[49]+0x445-0x52e | 修改 | 原稱凱拉斯在戰場上以友軍出現；他只在結尾出場 |
| 我方：蜜蒂是群組 1，等級 1 | data FDFIELD.DAT[49]+0x42b-0x444 | 修改 | 原把她算成友軍；+0x00 的隊伍是 2 |
| 0～0xF 是我方隊員，不足 16 人時最後面的編號空著，0x10 是水魔神，0x11～0x33 是紀錄 1～35 | data FDFIELD.DAT[49]+0x01；ghidra 0x10AE1-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp | 修改 | 原文沒有寫；單位 6 保留給鐵諾只限第 1～13 章 |
| 蜜蒂、士兵、凱拉斯的編號依蜜蒂在不在名單中而不同 | src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp；ghidra 0x335C5-0x335CD fd2_chapter_17_init；ghidra 0x62F0C-0x62F26 | 修改 | 原只寫蜜蒂是 0x34；過場腳本 0x33 移動 0x3D、0x34 移動 0x3C，與放置的順序相符 |

## L64-92 26:970b11b60b30

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 12 個寶箱的位置、種類與內容 | data FDFIELD.DAT[48]；data FDFIELD.DAT[49]+0x53-0x76；data FDSHAP.DAT[33]；run 自寫腳本掃過 46×45 格，有寶物屬性的只有這 12 格 | 修改 | 原只列內容，並說走上去就拾取；補上位置與種類 |
| 寶物 0～3 步行走不到，要飛行單位或傳送術 | data FDFIELD.DAT[48]；data FDSHAP.DAT[33]；run 自寫腳本從我方起點搜尋類別 1 以外的格子，走不到這四格；src src/table/btltab3.c:384-414；src src/battle/battle.c:423-435 fd2_check_char_is_flying；src src/input/input.c:925-950 fd2_wait_for_action_target_input | 修改 | 原文沒有寫；地圖只有類別 0、1，步行的職業走進類別 1 要 20 步，寶箱所在的格子是類別 0，傳送術可以選 |
| 擊倒單位的掉落 | data FDFIELD.DAT[49]+0x83-0x42a；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列道具與金額，沒有寫是誰掉的；再生藥有三個、神聖之水有兩個；漏了水魔神的事件 0x29 |
| 事件 0x29 給冰之眼 | ghidra 0x52745-0x52747；ghidra 0x35030-0x35039 fd2_chapter_event_handler_29__ch17_ice_eye_drop | 修改 | 原文沒有寫；資料是道具 0xD5 |

## L96-100 4:667fb1f2aea1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 15 筆是第 17 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x6255E-0x6257C data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9-0x4E4CD fd2_get_chapter_town_metadata_entry；ghidra 0x526BD data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 17` | 修改 | 原列的是第 16 筆，也就是第 18 章的商店；熱鍵原寫 Ctrl+F7。函式把 chapter_id 減 1 當索引 |

## L104-127 24:0afd33470d1a

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x2087C-0x208C4 fd2_chapter_17_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 戰況畫面的戰敗條件跟著改變 | ghidra 0x1B5AC-0x1B5E5 fd2_render_party_status_overview_content；data FDTXT.DAT[0]+0x1b76 | 修改 | 原文沒有寫；蜜蒂不在名單中時改用第 16 章的文字 |
| 蜜蒂在名單中時必須出戰 | repo program_info/util.md；src src/ui_menu/promote.c:790-793；src src/field/chtrans.c:597-605；src src/include/ui_menu.h:200 | 改成連結 | 原文沒有寫 |
| 沒有加入的蜜蒂由玩家操作，得到的東西過關後失去 | data FDFIELD.DAT[49]+0x42b；ghidra 0x11555-0x1155F fd2_save_runtime_char_to_template；src src/battle/btl_turn.c:914-930 fd2_process_battle_drop_entries | 修改 | 原稱是友軍；寫回時只比對名單中的角色，她不在名單中，所以不寫回 |
| 由她打倒水魔神時，冰之眼要在過關前交給別人，否則跟著她消失 | repo program_info/known_bugs.md；src src/ui_menu/menu.c:624-628 fd2_player_inline_action_menu_dispatch；ghidra 0x35035-0x35039 fd2_chapter_event_handler_29__ch17_ice_eye_drop；src src/ui_menu/status.c:755-790 fd2_item_command_menu_dispatch；ghidra 0x11555-0x1155F fd2_save_runtime_char_to_template | 改成連結 | 原文沒有寫；依程式得出，沒有實測 |
| 我方分成四隊 | data FDFIELD.DAT[50]；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫；最後 16 筆位置分在四處 |
| 八名士兵都帶著解毒劑，電腦不會使用 | repo cut_content/items.md；data FDFIELD.DAT[49]+0x445-0x514；ghidra 0x15880-0x15981 fd2_score_item_candidate；ghidra 0x61449-0x6145F data_fd2_battle_item_effect_table | 改成連結 | 原文沒有寫；解毒劑的使用效果是 6，評分函式只替 5、0xD、0x14、0x15、0x18 給分 |
| 水魔神死於中毒、友軍打倒敵人、友軍攻擊使敵人升級、黑暗法師不行動、凱拉斯不進場、哈諾的頭像 | repo program_info/known_bugs.md；data FDFIELD.DAT[49]+0x83-0x9c；data FDFIELD.DAT[49]+0x445-0x514；data FDFIELD.DAT[49]+0x1a1-0x1ba；data FDTXT.DAT[17]+0x12 | 改成連結 | 原文沒有寫；黑暗法師會攻擊法術而且裝備魔法杖 (0x38)，士兵是會主動攻擊的友軍，第 0 頁有哈諾的台詞 |
| 由玩家操作的蜜蒂最後一個行動而被反擊打倒時，第 2 頁顯示兩次 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x20872-0x208CE fd2_chapter_17_post_action；data FDTXT.DAT[17]+0x480-0x4D3 | 改成連結 | 原文沒有寫，補上；行動後與友軍階段結算中毒後各判定一次。依 asm，沒有實跑 |

## L133-138 5:f43ac7191a33

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x335AA-0x335D9 fd2_chapter_17_init | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x23B5F-0x23CD4 fd2_chapter_17_end | 保留 |  |
| 開場函式最後跳進第 12 章的開場函式 | ghidra 0x335C5, 0x335D5 fd2_chapter_17_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init | 修改 | 原文沒有寫 |

## L142-145 4:aff0a35b6c96

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟與順序 | ghidra 0x335B4-0x335D5 fd2_chapter_17_init；ghidra 0x33464 fd2_chapter_12_init；ghidra 0x33140-0x33142 fd2_chapter_05_init；src src/field/chinit.c:834-843 fd2_chapter_17_init | 保留 |  |
| 沒有蜜蒂時放置的群組 1 就是蜜蒂 | data FDFIELD.DAT[49]+0x42b-0x444 | 修改 | 原在標題寫「載入其肖像」，函式沒有載入頭像 |

## L149-172 20:45e43020e1d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寫回名單後，依蜜蒂在不在名單中分成兩條路 | ghidra 0x23B8C-0x23B9D fd2_chapter_17_end | 保留 |  |
| 蜜蒂在名單中：第 5 頁、移動視窗、放置群組 3、過場腳本 0x34 | ghidra 0x23B9F-0x23BE8 fd2_chapter_17_end；src src/field/chend1.c:825-831 fd2_chapter_17_end | 保留 | 補上視窗的位置；這條路不重排隊員 |
| 蜜蒂不在名單中：排好位置、第 7 頁、過場腳本 0x32、移動視窗、放置群組 3、過場腳本 0x33 | ghidra 0x23BEA-0x23C5F fd2_chapter_17_end；src src/field/chtrans.c:210-258 fd2_setup_chars_and_camera_for_intro | 修改 | 原只列參數，沒有說明位置、面向與視窗 |
| 兩張位置表的位址與大小 | ghidra 0x521A3 data_fd2_chapter_ch17_end_scene_char_pos_x_table；ghidra 0x521B3 data_fd2_chapter_ch17_end_scene_char_pos_y_table | 修改 | 原只寫「從 scene tables 讀位置」；兩張表只用在這條路 |
| 凱拉斯在 (23,11) 出場 | data FDFIELD.DAT[50]；data FDFIELD.DAT[49]+0x515-0x52e | 修改 | 原文沒有寫 |
| 過場腳本 0x32～0x35 的動作 | ghidra 0x62F0C-0x62F49；src src/field/chtrans.c:68-190 fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 蜜蒂離開畫面 | ghidra 0x62F0C-0x62F14；ghidra 0x23BEA-0x23BF4 fd2_chapter_17_end | 修改 | 原文沒有寫；她從 y = 23 走到 28，視窗只到 y = 24 |
| 第 6 頁、轉向、第 8 頁、凱拉斯加入、章節加 1 | ghidra 0x23C67-0x23CC9 fd2_chapter_17_end | 保留 |  |

## L176-187 11:c0eb7b9f0221

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 17 筆，共 9 頁 | data FDTXT.DAT[17]+0x00-0x11 | 保留 |  |
| 第 0 頁由開場函式顯示 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x335C5 fd2_chapter_17_init | 保留 |  |
| 第 1 頁由事件 0x28 顯示 | ghidra 0x34FEB fd2_chapter_event_handler_28__ch17_reinforcement；ghidra 0x34BF6-0x34C15 fd2_spawn_group_1_and_show_dialog_page_1 | 修改 | 原表沒有列 |
| 第 2 頁在另外登場的蜜蒂陣亡時顯示 | ghidra 0x20881-0x208C4 fd2_chapter_17_post_action | 保留 |  |
| 第 3、4 頁由事件 0x29 顯示 | ghidra 0x35020-0x35028, 0x35058-0x3505A fd2_chapter_event_handler_29__ch17_ice_eye_drop；ghidra 0x34FB7-0x34FBD fd2_chapter_event_handler_27__ch15_light_eye_drop | 修改 | 原表沒有列 |
| 第 5～8 頁由結尾函式顯示與條件 | ghidra 0x23BB6, 0x23C23, 0x23C7E, 0x23CAF fd2_chapter_17_end | 保留 |  |

## L191-197 6:d3ca2f83fb08

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個回合事件、一個擊倒事件，沒有踩格與調查事件 | data FDFIELD.DAT[49]+0x03-0x82；data FDFIELD.DAT[49]+0x99-0x9b | 修改 | 原只列回合事件，漏了事件 0x29 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原表稱 end_of_player_turn |
| 事件 0x28 的時機與內容，士兵當回合就行動 | data FDFIELD.DAT[49]+0x03-0x05；ghidra 0x34FCB-0x34FEB fd2_chapter_event_handler_28__ch17_reinforcement；ghidra 0x1A4C5-0x1A4EB fd2_run_full_turn_cycle | 修改 | 原只寫 dialog_with_state，沒有寫放哪個群組 |
| 事件 0x29 的內容 | ghidra 0x51C35 data_fd2_chapter_event_handler_table；ghidra 0x34FF0-0x3505A fd2_chapter_event_handler_29__ch17_ice_eye_drop；ghidra 0x1AC17-0x1AC1A fd2_process_battle_drop_entries | 修改 | 原表沒有列 |
| 道具欄已滿時要丟一件才能收下 | ghidra 0x1ACCC-0x1ACD7, 0x1AA56-0x1AB8E fd2_process_battle_drop_entries | 修改 | 原文沒有寫 |

## L201-496 279:a56999ce8621

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_17.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_17.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 凱拉斯被囚，戰場上以友軍 NPC 出現 | ghidra 0x23BDE, 0x23C55 fd2_chapter_17_end；data FDFIELD.DAT[49]+0x515-0x52e | 刪除 | 原在「敵人配置」；戰鬥中沒有任何函式放置他 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x23CC1 fd2_chapter_17_end；ghidra 0x23C3F, 0x23C5F, 0x23C90 fd2_chapter_17_end | 刪除 | 內容併入結尾的步驟 |
| 「章末告別分支」一則 | ghidra 0x23B9D fd2_chapter_17_end | 刪除 | 原在「特殊機制」，與結尾的步驟重複 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x34FEB fd2_chapter_event_handler_28__ch17_reinforcement | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 16"
file = "FDTXT.DAT"
entry = 17
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
