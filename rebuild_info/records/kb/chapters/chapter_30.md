# chapters/chapter_30.md

判斷者：agent
commit：2fa3e8dde

## L3-4 2:43986e2df488

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 空間扭曲後眾人生還，空魔神叫出重新製造的四魔神 | data FDTXT.DAT[30]；src src/field/chinit.c:1364-1390 fd2_chapter_30_init | 修改 | 原只寫「復生的四魔神」；第 1 頁說這一批是改良版本 |
| 悠妮說出由來，送眾人回馬拉大陸，自己與要塞進入超空間，接著是結局 | data FDTXT.DAT[30]；src src/field/chend2.c:1196-1259 fd2_chapter_30_end | 修改 | 原以 GOOD ENDING／staff roll 稱呼結局 |

## L8-8 1:670bc816c3c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有人加入 | src src/field/chinit.c:1364-1390 fd2_chapter_30_init；src src/field/chend2.c:1196-1259 fd2_chapter_30_end；src src/field/chevt2.c:1410-1544 | 保留 |  |

## L12-34 18:ea3dcaed45ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 88 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[88]+0x02 | 保留 |  |
| 群組 0 在載入時放置，群組 1～3 由事件 0x52 放置，各兩名 | ghidra 0x10B3C fd2_load_chapter_battle_data；ghidra 0x3601B-0x3601C fd2_chapter_event_handler_52__ch30_major_cinematic；data FDFIELD.DAT[88]+0x83-0x1D4 | 修改 | 原只寫「含初始佈署與各回合援軍波次」，沒有分群組；援軍不是依回合出現 |
| 紀錄 13～69 是群組 0xFF 的盜賊，沒有函式放置 | data FDFIELD.DAT[88]+0x1D5-0x79E；src src/field/chevt2.c:1410-1544；src src/field/chinit.c:1364-1390 fd2_chapter_30_init；src src/field/chend2.c:1196-1259 fd2_chapter_30_end；run 自寫腳本解出 57 筆，char_id 都是 0x60、+0x15 都是 0xFF | 修改 | 原稱「race_id 0xFF 保留記錄」；0xFF 是出場群組 |
| AI 類別 0 與 8 的意義 | repo program_info/battle.md；ghidra 0x13AEF-0x13DA3 fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫成 default_attacker／hard_skip |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出，並附別的版本執行檔的位址 |
| 各列的紀錄、單位、等級、數量、AI 類別 | data FDFIELD.DAT[88]+0x83-0x1D4；run 自寫腳本逐筆解出，與表相同 | 保留 |  |
| 各魔神會用的法術 | data FDFIELD.DAT[88]+0x90-0x93；data FDFIELD.DAT[88]+0xAA-0xAD；data FDFIELD.DAT[88]+0xC4-0xC7；data FDFIELD.DAT[88]+0xDE-0xE1；data FDFIELD.DAT[88]+0xF8-0xFB；repo assets/spells.md:13-31 | 修改 | 原文沒有寫；依出場紀錄 +0x0D 的法術位元解出 |
| 單位編號的排列 | data FDFIELD.DAT[88]+0x01；src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；ghidra 0x35FFD-0x36005, 0x3604D-0x3606E fd2_chapter_event_handler_52__ch30_major_cinematic | 修改 | 原寫成 chars[0x14]，其他單位沒有寫 |

## L38-43 5:11d0a3524580

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖上沒有寶物 | data FDFIELD.DAT[87]；data FDSHAP.DAT[59]；run 自寫腳本掃過 45×40 格，沒有寶箱或埋藏寶物屬性的格子 | 保留 |  |
| 敵人沒有道具或金錢，五個魔神倒下時觸發事件 | data FDFIELD.DAT[88]+0x99-0x9B；data FDFIELD.DAT[88]+0xB3-0xB5；data FDFIELD.DAT[88]+0xCD-0xCF；data FDFIELD.DAT[88]+0xE7-0xE9；data FDFIELD.DAT[88]+0x101-0x103；run 自寫腳本解出 +0x16 的掉落物，機甲隊長都是 0xFF | 修改 | 原文沒有寫擊倒的事件 |

## L47-47 1:dac410489eee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有城鎮與商店，只問存檔並選擇隊員 | ghidra 0x526D6 data_fd2_chapter_no_town_flag_table；src src/field/chtrans.c:369-407 fd2_chapter_transition_menu；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 30` | 修改 | 原稱「battle 章，不走 intro 商店選單」 |

## L51-69 19:006804d9974c

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件，不限回合 | repo program_info/field.md；ghidra 0x20BF5-0x20C6E fd2_chapter_30_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 悠妮必須出場，排在單位 1 | ghidra 0x31C70-0x31C7B, 0x31CC9-0x31CD2, 0x31CEF-0x31D34 fd2_run_recruitment_or_branch_screen；repo program_info/util.md | 修改 | 原只寫 chars[1] 是悠妮 |
| 開戰時只有地魔神與兩名機甲隊長行動，打倒後依序來水、風、火、空魔神 | data FDFIELD.DAT[88]+0x83-0x138；ghidra 0x35F7E-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump；ghidra 0x35FF0-0x36083 fd2_chapter_event_handler_52__ch30_major_cinematic | 修改 | 原文沒有寫 |
| 上方與中央隔著走不過去的地形，會飛的隊員或傳送術才能到 | data FDFIELD.DAT[87]；data FDSHAP.DAT[59]；ghidra 0x61646 data_fd2_battle_movement_cost_table；ghidra 0x1F183 fd2_check_char_is_flying；run 自寫腳本從我方起點搜尋，不飛的單位最北只到 y = 17，(22,0)～(22,9) 是地形類別 0 | 修改 | 原稱第 1 回合就能打倒空魔神是刻意設計；改寫成走得到的方法 |
| 傳送術不限制目的地的距離 | ghidra 0x11637-0x11714 fd2_wait_for_action_target_input；repo assets/spells.md:112 | 修改 | 原文沒有寫；只檢查有沒有單位與地形 |
| 裂地術 9 步以內、不打飛行單位 | repo assets/spells.md:53-72；data FDFIELD.DAT[88]+0xF8-0xFB；src src/battle/battle.c:340-355 | 修改 | 原文沒有寫 |
| 水魔神會恢復同伴；兩名以上的敵方單位沒有加成、又沒有更好的攻擊機會時替他們加成 | data FDFIELD.DAT[88]+0xDE-0xE1；src src/battle/btl_aisc.c:44-130 fd2_score_spell_candidate；ghidra 0x15B77 fd2_score_spell_candidate；ghidra 0x14F62-0x15041 fd2_attack_action_dispatch；src src/include/battle.h:190-212 | 修改 | 原文沒有寫；每名目標得 3 分，達到 6 分才可能施放，而打得到人的一般攻擊有 8 分，分數高的優先 |
| 空魔神同一回合可以施法又攻擊 | ghidra 0x13E02-0x13E41 fd2_enemy_turn_action_dispatcher；ghidra 0x36078-0x3607E fd2_chapter_event_handler_52__ch30_major_cinematic | 修改 | 原文沒有寫 |
| 第 2 頁的治療只是演出，HP 在第 29 章結尾補滿 | ghidra 0x33EFD-0x33F21 fd2_chapter_30_init；ghidra 0x35E5A fd2_animate_palette_flash_pulse_white；ghidra 0x1158E-0x115A7 fd2_save_runtime_char_to_template；src src/field/chend2.c:1059-1125 fd2_chapter_29_end | 修改 | 原文沒有寫 |
| 連續打倒兩個魔神會少一個階段 | repo program_info/known_bugs.md；ghidra 0x35F7E-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump | 改成連結 | 原文沒有寫 |
| 魔神死於中毒的後果 | repo program_info/known_bugs.md；ghidra 0x1A941-0x1A94D fd2_tick_status_effects_and_show_messages；src src/field/chend2.c:1196-1259 fd2_chapter_30_end；ghidra 0x35F7E-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump | 改成連結 | 原文沒有寫；事件 0x51 不執行，階段少算一個，到不了第四階段，所以空魔神不會傳送。結尾函式沒有移除敵人 |
| 結局介紹隊員時按鍵會跳過 | repo program_info/known_bugs.md；ghidra 0x2C959 fd2_play_final_chapter_30_ending | 改成連結 | 原文沒有寫 |
| 第 27 章要有天空之鑰才走得到這一章 | repo assets/items.md；src src/field/chend2.c:900-995 fd2_chapter_27_end | 改成連結 | 原把第 21、23、27 章的兌換鏈再列一次 |
| 悠妮最後一個行動而被反擊打倒時，第 7 頁顯示兩次 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x20BF5-0x20C6E fd2_chapter_30_post_action；data FDTXT.DAT[30]+0x776-0x7A9 | 改成連結 | 原文沒有寫，補上；行動後與友軍階段結算中毒後各判定一次。依 asm，沒有實跑 |
| 空、地、水魔神與機甲隊長、火、風魔神的 DP 是 620、600、592、544、520、500 | data FDFIELD.DAT[88]+0x83-0x1D4；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x602AD data_fd2_battle_item_effect_table；src src/battle/btl_init.c:173-199 fd2_init_runtime_char_for_battle；run 自寫腳本以等級乘以每級係數，再加裝備的 DP，逐筆算出 | 修改 | 原文沒有寫，補上 |
| 鐵諾的熾炎刀可能替 DP 高的敵人補血 | repo program_info/known_bugs.md；ghidra 0x27C31-0x27C35 fd2_execute_special_attack_skill；ghidra 0x1C850-0x1C89F fd2_apply_damage_and_award_xp | 改成連結 | 原文沒有寫，補上 |
| 魔神死於中毒時少一段對話；還沒來的魔神都留在上方 | repo program_info/known_bugs.md；ghidra 0x35F79-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump；ghidra 0x35FF0-0x36083 fd2_chapter_event_handler_52__ch30_major_cinematic | 修改 | 原寫少一段對話與兩名機甲隊長；階段 4 不放機甲隊長，機甲隊長不會少 |

## L75-80 5:ffcd8029f428

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x33E3C-0x33F77 fd2_chapter_30_init；ghidra 0x51DE5 data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x25757-0x25976 fd2_chapter_30_end；ghidra 0x51E5D data_fd2_chapter_end_handler_table | 保留 |  |
| 開場函式最後跳進第 5 章的開場函式 | ghidra 0x33F73 fd2_chapter_30_init；ghidra 0x3313B-0x3314A fd2_chapter_05_init | 修改 | 原文沒有寫 |

## L84-93 9:84474239b85e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_cinematic_warp_char_to_tile` 的動作 | ghidra 0x33F78-0x33FAE fd2_cinematic_warp_char_to_tile | 保留 |  |
| 開場的步驟、順序與參數 | ghidra 0x33E46-0x33F73 fd2_chapter_30_init；src src/field/chinit.c:1364-1390 fd2_chapter_30_init | 修改 | 原漏了最後讓所有單位面向下方 |
| 過場腳本 0x57 讓單位 0～0x13 面向上方 | ghidra 0x63327-0x63350；src src/field/chtrans.c:50-173 fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 傳送的是火、風、水、地魔神，之後是地魔神與兩名機甲隊長 | ghidra 0x33E9E-0x33ECE, 0x33F3F-0x33F61 fd2_chapter_30_init；data FDFIELD.DAT[88]+0x83-0x138 | 修改 | 原稱七個不同的單位，並把空魔神算在內；地魔神傳送兩次，空魔神沒有傳送 |
| 空魔神開場就在 (22,4) | data FDFIELD.DAT[89]+0x02-0x07 | 修改 | 原稱他也傳送進場 |
| 各頁的內容 | data FDTXT.DAT[30] | 修改 | 原只列頁碼 |

## L97-115 18:a98978ca58ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 人物的位置、面向與視窗 | ghidra 0x25795-0x257B4 fd2_chapter_30_end；src src/field/chtrans.c:210-257 fd2_setup_chars_and_camera_for_intro | 修改 | 原沒有寫位置 |
| 三張表的位址與大小 | ghidra 0x52327 data_fd2_chapter_ch30_end_scene_char_pos_x_table；ghidra 0x5233B data_fd2_chapter_ch30_end_scene_char_pos_y_table；ghidra 0x5234F data_fd2_chapter_ch30_end_scene_char_facing_table | 保留 |  |
| 第 9、10 頁的內容與過場腳本 0x58 | data FDTXT.DAT[30]；ghidra 0x257D3-0x25816 fd2_chapter_30_end；ghidra 0x63352-0x6335A | 修改 | 原把真相與道別寫成結局文字第 0、1 頁的內容 |
| 光柱以 (22,24) 為中心，最後畫面全白 | ghidra 0x2581E-0x25848 fd2_chapter_30_end；src src/spell/spellcin.c:879-930 fd2_cast_screen_wide_spell_with_fade | 修改 | 原稱「final boss death spell visual」；這時空魔神早已倒下，演的是把眾人傳送走 |
| 名單中的所有人復活並補滿，章節編號加 1，再補滿一次 | ghidra 0x25850-0x2585B fd2_chapter_30_end；ghidra 0x25089 fd2_restore_all_chars_full_hp_mp；src src/battle/btl_init.c:376-394 fd2_restore_all_chars_full_hp_mp | 修改 | 原沒有寫會復活 |
| 沒有寫回名單 | ghidra 0x25757-0x25975 fd2_chapter_30_end | 修改 | 原文沒有寫；整個函式沒有呼叫 0x11506 |
| 載入結局的地圖與文字，有 31 個我方欄位，悠妮在畫面外 | ghidra 0x25860-0x25870 fd2_chapter_30_end；data FDFIELD.DAT[91]+0x01；data FDFIELD.DAT[92]+0x02-0xC1；src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data | 修改 | 原把結局的地圖稱為 chapter 31，尺寸寫成 30×3（那是筆號的算式，地圖是 35×45） |
| 視窗、恢復亮度與停頓 | ghidra 0x25878-0x25900 fd2_chapter_30_end | 保留 |  |
| 結局文字第 0、1 頁與過場腳本 0x59 | ghidra 0x25919, 0x25933-0x25968 fd2_chapter_30_end；ghidra 0x6335B-0x6339F；data FDTXT.DAT[31] | 修改 | 原只列編號 |
| 播放結局後停在無窮迴圈 | ghidra 0x25970-0x25975 fd2_chapter_30_end；ghidra 0x2BCE5 fd2_play_game_ending_cinematic；src src/anim/aniend.c:484-687 fd2_play_game_ending_cinematic | 保留 |  |
| 隊員介紹 | repo program_info/anim.md；ghidra 0x2C405 fd2_play_final_chapter_30_ending | 改成連結 | 原寫「動態 page 機制 … 0x2d fallback」；0x2D 是最後一張介紹後半段的頁碼，不是找不到時的替代 |

## L119-130 10:c4f54cb6780f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 30 筆，共 11 頁 | data FDTXT.DAT[30]+0x00-0x15 | 保留 |  |
| 開場與結尾顯示的頁 | ghidra 0x33E78, 0x33EED, 0x33F19 fd2_chapter_30_init；ghidra 0x257D3, 0x2580E fd2_chapter_30_end | 保留 |  |
| 第 3～6 頁由事件 0x52 顯示，頁碼是階段加 2 | ghidra 0x35FBF-0x35FD2 fd2_chapter_event_handler_52__ch30_major_cinematic | 修改 | 原表漏了這四頁 |
| 第 7 頁在悠妮陣亡時顯示 | ghidra 0x20C2F-0x20C64 fd2_chapter_30_post_action | 保留 |  |
| 第 8 頁由事件 0x53 顯示 | ghidra 0x360A9-0x360B1 fd2_chapter_event_handler_53__ch30_final_boss_defeat | 修改 | 原表漏了這一頁 |
| 結局文字的全文與其餘各頁 | repo assets/text/endgame_text.md；ghidra 0x25919, 0x25960 fd2_chapter_30_end | 改成連結 | 原在文末以「chapter 31 entry」另立一節 |

## L134-157 20:08a66f0d8a61

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個回合事件、一個踩格事件、五個擊倒事件，沒有調查事件 | data FDFIELD.DAT[88]+0x03-0x82；data FDFIELD.DAT[88]+0x83-0x1D4；run 自寫腳本解出全部觸發項目 | 修改 | 原只列回合事件 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 enemy_turn_intro 稱呼觸發時機 |
| 事件 0x50 的範圍與內容 | data FDFIELD.DAT[87]；data FDFIELD.DAT[88]+0x33-0x34；ghidra 0x35F5A-0x35F6A fd2_chapter_event_handler_50__ch30_ai_ctrl；ghidra 0x13A44 fd2_check_tile_event_post_action；ghidra 0x13167-0x13175 fd2_walk_step_left；ghidra 0x17104-0x1712D fd2_field_command_menu_loop；run 自寫腳本列出事件編號 1 的全部格子 | 修改 | 原稱踩格事件會改寫回合、啟動援軍；它只改空魔神的 AI 類別。行軍只在走路時以觸發方式 0 檢查格子，這個事件的觸發方式是 1，所以不會觸發 |
| 事件 0x51 的內容 | ghidra 0x35F6F-0x35F91 fd2_chapter_event_handler_51__ch30_boss_defeat_pump；ghidra 0x51CD5 data_fd2_chapter_event_handler_table | 修改 | 原文沒有寫；排定事件 0x52 的是它 |
| 事件 0x52 的內容、階段與各階段的單位 | ghidra 0x35F92-0x36083 fd2_chapter_event_handler_52__ch30_major_cinematic；data FDFIELD.DAT[88]+0x03-0x05 | 修改 | 原稱「sentinel-like」與「空魔神傳送援軍」，沒有寫內容 |
| 來到中央的單位當回合就行動 | ghidra 0x1A554-0x1A58F fd2_run_full_turn_cycle | 修改 | 原文沒有寫 |
| 事件 0x53 的內容 | ghidra 0x36088-0x360BB fd2_chapter_event_handler_53__ch30_final_boss_defeat；ghidra 0x35BBA fd2_kill_runtime_chars_from_index_to_end | 修改 | 原文沒有寫 |
| 機甲隊長先放在小房間再傳送，前一批還在時會疊在同一格 | repo program_info/known_bugs.md；data FDFIELD.DAT[89]+0x20-0x4F；ghidra 0x22355-0x2235F fd2_animate_warp_teleport_char；ghidra 0x36040-0x3606E fd2_chapter_event_handler_52__ch30_major_cinematic；run 自寫腳本確認 (37,22)～(40,22) 四格與外面不相連 | 改成連結 | 原文沒有寫；成因寫在正本 |
| 最後一個單位觸發事件 0x50 時會遺失 | repo program_info/known_bugs.md；ghidra 0x11985-0x1199C fd2_game_main_loop | 改成連結 | 原文沒有寫 |

## L163-706 524:6b70239d00be

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entries.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_30.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 回合殺掉空魔神是刻意支援的速通設計 | ghidra 0x20BFF-0x20C0D fd2_chapter_30_post_action | 刪除 | 判定確實不看回合數，但看不出是刻意設計，依據只有攻略本 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x33E4B fd2_chapter_30_init；ghidra 0x257ED, 0x2593F fd2_chapter_30_end | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言與文末「Epilogue」一節 | ghidra 0x35FCB fd2_chapter_event_handler_52__ch30_major_cinematic；ghidra 0x25919 fd2_chapter_30_end | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 29"
file = "FDTXT.DAT"
entry = 30
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
