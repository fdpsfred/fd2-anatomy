# chapters/chapter_21.md

判斷者：agent
commit：224c9c790

## L3-5 3:282b62373c3d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 精靈被瑪爾包圍，雇主要的是希爾法，眾人趕到救援 | data FDTXT.DAT[21]；data FDFIELD.DAT[61]+0x83-0x680 | 修改 | 原稱傭兵集團圍攻精靈族，沒有寫瑪爾的雇主要的是希爾法 |
| 戰後的對話與天空之鑰的合成，希爾法與羅蘭加入 | data FDTXT.DAT[21]；src src/field/chend2.c:253-325 fd2_chapter_21_end | 修改 | 原稱「隱藏的兌換儀式」；改寫成劇情 |

## L9-15 6:675ae1506c0f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩人在結尾無條件加入 | ghidra 0x24310-0x2431C fd2_chapter_21_end | 保留 |  |
| 過關時兩人一定還活著 | ghidra 0x20A60-0x20A7C fd2_chapter_21_post_action | 修改 | 原文沒有寫；陣亡就戰敗 |
| 從開場就由玩家操作 | data FDFIELD.DAT[61]+0x83-0xB6；src src/battle/btl_init.c:160-250 fd2_init_runtime_char_for_battle | 修改 | 原稱兩人是 NPC；出場紀錄的隊伍是 2（我方），與精靈的 1（友軍）不同 |
| 先加入再寫回，戰鬥中的成長與道具會保留 | ghidra 0x24310-0x24324 fd2_chapter_21_end；ghidra 0x11555-0x11576 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫這個結果 |
| 出場的等級與裝備 | data FDFIELD.DAT[61]+0x87-0x89；data FDFIELD.DAT[61]+0xA1-0xA3 | 修改 | 原文沒有寫 |

## L19-29 7:ce79713b7d06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 61 筆，共 80 筆出場紀錄 | data FDFIELD.DAT[61]+0x02；data FDFIELD.DAT[61]+0x83-0x8A2 | 修改 | 原稱「75 個會生成的 spawn 記錄」 |
| 群組 0 在載入時放置，群組 1～4 由事件 0x2F 在第 2、4、6、8 回合放置，在四個角落 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；ghidra 0x3511C-0x3512B fd2_chapter_event_handler_2f__ch21_reinforcement；data FDFIELD.DAT[61]+0x03-0x11；data FDFIELD.DAT[62]+0x164-0x1C3 | 保留 |  |
| 紀錄 75～79 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[61]+0x821-0x8A2；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；它是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、2、3 的意義 | repo program_info/battle.md；src src/battle/btl_ai.c:653-806 fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫成 default_attacker／aggressive_physical／targeted_approach，名稱與意義都不對 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L31-70 35:6f6c9aa410b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[61]+0x187-0x820；run 自寫腳本逐筆解出 80 筆，與表相同 | 修改 | 原把各群組合成一列，只寫總數 |
| AI 類別 3 走向誰，第 3 回合改了哪些敵人 | data FDFIELD.DAT[61]+0x271-0x680；ghidra 0x351D0-0x351E4 fd2_chapter_event_handler_30__ch21_ai_ctrl | 修改 | 原文沒有寫；參數 1 是 0x00 索爾、0x15 約拿、0x18 希爾法 |
| 友軍精靈 8 名，4 名走向希爾法、4 名走向羅蘭 | data FDFIELD.DAT[61]+0xB7-0x186 | 修改 | 原只稱「戰場自走」 |
| 希爾法與羅蘭是我方單位 | data FDFIELD.DAT[61]+0x83-0xB6 | 修改 | 原文的配置表沒有列出兩人 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[61]+0x01 | 修改 | 原只寫 char[0x10]、char[0x11] |

## L74-102 25:8453f47bb0b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個寶物的位置、種類與內容 | data FDFIELD.DAT[60]；data FDFIELD.DAT[61]+0x53-0x64；data FDSHAP.DAT[41]；run 自寫腳本掃過 41×40 格，有寶物屬性的是這 6 格 | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到 |
| 兩名巫師站在寶箱上，光之斧埋在希爾法與羅蘭中間 | data FDFIELD.DAT[62]+0x02-0x0D；data FDFIELD.DAT[62]+0xA4-0xA9；data FDFIELD.DAT[62]+0xB0-0xB5 | 修改 | 原文沒有寫 |
| 擊倒單位的掉落，都在群組 0 | data FDFIELD.DAT[61]+0x83-0x820；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列種類，沒有寫是誰掉的與個數，也漏了三筆對話 |

## L106-110 4:b82c08edc6e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 19 筆是第 21 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x625DA-0x625F8 data_fd2_chapter_town_metadata_table；ghidra 0x4E4BC-0x4E4CD fd2_get_chapter_town_metadata_entry；ghidra 0x526CD data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 21` | 修改 | 原列的是第 20 筆，也就是第 22 章的商店；熱鍵原寫 Alt+F1。0xC5 原寫退麻藥，正名是退麻劑 |

## L114-133 20:4142dd2a7c37

commit：b37af15ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20A5B-0x20A7C fd2_chapter_21_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 六件道具換天空之鑰，交給第一個有空格的我方單位 | ghidra 0x2418A-0x24224 fd2_chapter_21_end；ghidra 0x1C235-0x1C264 fd2_give_item_to_first_player_char | 修改 | 原稱計算「持有任一物品的人數」；實際是每一種道具、每一個帶著它的單位加 1，剛好 6 才換 |
| 陣亡的隊員也算，沒有出戰的人與希爾法、羅蘭不算 | ghidra 0x241AC-0x241C8 fd2_chapter_21_end；ghidra 0x31876-0x318A3 fd2_find_inventory_slot_with_item；ghidra 0x1B8CE-0x1B8E1 fd2_count_occupied_inventory_slots | 修改 | 原文沒有寫；只查單位 0～0xF，也不檢查陣亡 |
| 只有這一章能換 | ghidra 0x24222-0x24224 fd2_chapter_21_end；ghidra 0x22F9A-0x22F9F fd2_chapter_02_end；run 在 src/ 搜尋 ITEM_SKY_KEY 與 fd2_give_item_to_first_player_char 的呼叫，給出天空之鑰的只有這一處 | 修改 | 原文沒有寫 |
| 天空之鑰對第 23、27 章的影響 | repo chapters/_index.md | 改成連結 | 原在這裡重寫一次兩章的分支 |
| 六件道具的來源 | repo assets/items.md | 改成連結 | 原文沒有寫 |
| 隊伍分成左右兩路 | data FDFIELD.DAT[62]+0x1E2-0x241；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫 |
| 隊伍超過 16 人時約拿必須出場，並排到單位 1 | ghidra 0x31C8A-0x31C95, 0x31CFC-0x31D34 fd2_run_recruitment_or_branch_screen；repo program_info/util.md | 修改 | 原文沒有寫 |
| 提早過關時，還沒出現的魔鬼不會再來 | ghidra 0x1A4F5-0x1A554 fd2_run_full_turn_cycle；ghidra 0x20A5B fd2_chapter_21_post_action | 修改 | 原文沒有寫 |
| 精靈打倒敵人時道具與金錢消失 | repo program_info/known_bugs.md；ghidra 0x1564C fd2_execute_ai_physical_attack；ghidra 0x1AB95-0x1AB9C, 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries | 改成連結 | 原文沒有寫 |
| 精靈的十字弓不能反擊 | data FDFIELD.DAT[61]+0xBC；ghidra 0x1F148-0x1F17D fd2_check_can_counter_attack；ghidra 0x60B6F data_fd2_battle_item_effect_table | 修改 | 原文沒有寫；反擊要距離 1 而且武器最近射程是 1，十字弓是 2 |
| 精靈攻擊使敵人升級 | repo program_info/known_bugs.md；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack | 改成連結 | 原文沒有寫 |
| 敵人死於中毒時沒有掉落，瑪爾不顯示第 4 頁 | repo program_info/known_bugs.md；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫 |
| 巫師與大祭師在三種評分相同時不行動 | repo program_info/known_bugs.md；ghidra 0x14F84-0x15041 fd2_attack_action_dispatch；ghidra 0x14586-0x1459A fd2_ai_score_physical_attack；ghidra 0x15BAF-0x15C15 fd2_score_spell_candidate；ghidra 0x15929-0x15981 fd2_score_item_candidate；ghidra 0x607B5-0x607CB data_fd2_battle_item_effect_table；data FDFIELD.DAT[61]+0x2BF-0x2F2；data FDFIELD.DAT[61]+0x341-0x3A8 | 改成連結 | 原文沒有寫；巫師裝備魔法杖（使用效果是火炎術），又會炎龍術，三種行動對一個打不倒的對手都是 8 分 |
| 大祭師同分的條件 | ghidra 0x15C6C-0x15CAE, 0x15C53-0x15C5D fd2_score_spell_candidate；ghidra 0x61A66-0x61A6C data_fd2_battle_spell_effect_table；data FDFIELD.DAT[61]+0x1EF-0x222；data FDFIELD.DAT[61]+0x411-0x444 | 修改 | 原文沒有寫；大祭師也裝備魔法杖，又會再生術，HP 不到 1/3 的同伴算 8 分（AI 類別是奇數的同伴加倍成 16 分，不會同分） |

## L139-144 5:9e9b0a19a88f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小，三章共用 | ghidra 0x33674-0x3367D fd2_chapter_19_20_21_init_shared；ghidra 0x51DC1 data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x240FA-0x24335 fd2_chapter_21_end；ghidra 0x51E39 data_fd2_chapter_end_handler_table | 保留 |  |
| 開場函式跳進第 13 章的開場函式 | ghidra 0x33679 fd2_chapter_19_20_21_init_shared；ghidra 0x33470-0x3347A fd2_chapter_13_init | 修改 | 原文沒有寫 |

## L148-150 3:fb780f092f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的三個步驟 | ghidra 0x33475-0x3347A fd2_chapter_13_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；src src/field/chinit.c:906-912 fd2_chapter_19_20_21_init_shared | 保留 |  |

## L154-169 16:187390263feb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 排定人物位置，最後一名精靈另外指定，視窗移到 (14,10) | ghidra 0x2410A-0x2415B fd2_chapter_21_end；src src/field/chtrans.c:210-257 fd2_setup_chars_and_camera_for_intro | 修改 | 原寫「配 6 chars」；實際是單位 0～0x18 與另外指定的 0x19 |
| 三張表的位址與大小 | ghidra 0x52228 data_fd2_chapter_ch21_end_scene_char_pos_x_table；ghidra 0x52241 data_fd2_chapter_ch21_end_scene_char_pos_y_table；ghidra 0x5225A data_fd2_chapter_ch21_end_scene_char_facing_table | 修改 | 原寫「6 entries」，沒有位址；各 25 bytes |
| 數六件道具，剛好 6 才換取 | ghidra 0x2418A-0x241D0 fd2_chapter_21_end | 修改 | 原附虛擬碼，並稱「全 6 件物品都被某個 char 持有」 |
| 換取時的對話、過場、動畫順序 | ghidra 0x241D6-0x242E7 fd2_chapter_21_end | 保留 |  |
| 過場腳本 0x3F、0x40 的動作 | ghidra 0x62FF7-0x6301C；src src/field/chtrans.c:50-190 fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 動畫的視窗位置與使用的資源 | ghidra 0x24344-0x24445 fd2_play_chapter_21_hidden_stage_unlock_cinematic；src src/anim/aniend.c:390-433 fd2_play_chapter_21_hidden_stage_unlock_cinematic | 修改 | 原只寫函式名稱 |
| 第 6 頁與第 10 頁只會顯示其中一頁 | ghidra 0x242E5-0x24308 fd2_chapter_21_end | 修改 | 原在第 5～7 步重複列出，看起來像顯示兩次；並稱 0x4A 是 typewriter_mode，它是兩條路徑都相同的文字顏色 |
| 兩人加入、寫回名單、章節加 1 | ghidra 0x24310-0x24329 fd2_chapter_21_end | 保留 |  |

## L173-186 12:5cc111bc16be

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 21 筆，共 11 頁 | data FDTXT.DAT[21]+0x00-0x15 | 保留 |  |
| 開場與結尾顯示的頁 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x2417A, 0x24243, 0x2427E, 0x242B9, 0x242E5, 0x24300 fd2_chapter_21_end | 保留 |  |
| 第 3 頁由事件 0x2F 在第 2 回合顯示 | ghidra 0x35195-0x351BD fd2_chapter_event_handler_2f__ch21_reinforcement | 修改 | 原表漏了這一頁 |
| 第 1、2、4 頁在三人被打倒時由掉落物直接顯示，中毒致死不顯示 | data FDFIELD.DAT[61]+0x99-0x9B；data FDFIELD.DAT[61]+0xB3-0xB5；data FDFIELD.DAT[61]+0x19D-0x19F；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原表漏了這三頁 |

## L190-196 6:e2ca8616db1a

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有五個回合事件 | data FDFIELD.DAT[61]+0x03-0x82；run 自寫腳本解出 80 筆出場紀錄，沒有事件類的掉落物 | 修改 | 原稱「5/16 active turn-event hooks」，沒有寫其他三種事件都沒有 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 enemy_turn_intro 稱呼觸發時機 |
| 事件 0x2F 的內容，魔鬼當回合就行動 | ghidra 0x3511C-0x351BD fd2_chapter_event_handler_2f__ch21_reinforcement；ghidra 0x1A554-0x1A58F fd2_run_full_turn_cycle | 修改 | 原只寫 4 角魔鬼 spawn，漏了畫面移動與第 3 頁 |
| 事件 0x30 的內容 | ghidra 0x351D0-0x351E4 fd2_chapter_event_handler_30__ch21_ai_ctrl；ghidra 0x341B6-0x341D6 fd2_set_combat_aux_block_byte_d_low4_for_char_range | 修改 | 原只寫 ai_setup |

## L200-521 301:bedee0e13ba1

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_21.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_21.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x2425D, 0x24298, 0x24310, 0x2431A fd2_chapter_21_end | 刪除 | 內容併入結尾的步驟 |
| 與第 19、20 章共用開場函式（特殊機制中的一項） | ghidra 0x33674-0x3367D fd2_chapter_19_20_21_init_shared | 刪除 | 函式表已經寫明 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x1AC49 fd2_process_battle_drop_entries | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 20"
file = "FDTXT.DAT"
entry = 21
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
