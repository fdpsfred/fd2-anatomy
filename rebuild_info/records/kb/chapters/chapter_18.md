# chapters/chapter_18.md

判斷者：agent
commit：bbd79f372

## L3-4 2:20c9ba9cf4b4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 吊橋上遇見約拿與蘭斯洛特，傭兵團為賞金來襲 | data FDTXT.DAT[18]；src src/field/chinit.c:867-888 fd2_chapter_18_init | 修改 | 原稱「聖者約拿、聖騎士蘭斯洛特會合，聯手擊潰」，沒有寫傭兵團的目的是約拿的賞金 |
| 戰後診斷悠妮、決定同行 | data FDTXT.DAT[18]；src src/field/chend1.c:882-924 fd2_chapter_18_end | 修改 | 原寫在對話一節的導言，改放劇情概要 |

## L8-14 6:9c1d600de672

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 約拿與蘭斯洛特在結尾無條件加入 | ghidra 0x23E19-0x23E25 fd2_chapter_18_end | 保留 |  |
| 過關時兩人一定還活著 | ghidra 0x208E7-0x20903 fd2_chapter_18_post_action | 修改 | 原文沒有寫；每次判定都檢查兩人，陣亡就戰敗 |
| 加入時的等級與裝備 | ghidra 0x61F99-0x61FB0；ghidra 0x61E49-0x61E60；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 原文沒有寫 |
| 等級與裝備和出場時相同，戰鬥中的變化不帶過來 | data FDFIELD.DAT[52]+0x83-0xB6；ghidra 0x23D15 fd2_chapter_18_end；src src/save/save.c:34-69 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫；先寫回名單、後加入，寫回時名單中還沒有兩人 |

## L18-26 6:fd22a2f8efa0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 52 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[52]+0x02；data FDFIELD.DAT[52]+0x83-0x79E | 修改 | 原稱「59 個會生成的 spawn 記錄」 |
| 群組 0 在載入時放置，群組 1 由事件 0x2A 放置，共 22 名 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；ghidra 0x35069-0x3506B fd2_chapter_event_handler_2a__ch18_reinforcement；data FDFIELD.DAT[52]+0x445-0x680 | 保留 |  |
| 援軍出現在地圖左側，我方出發的地方 | data FDFIELD.DAT[53]+0xE0-0x163；data FDFIELD.DAT[53]+0x1A6-0x205 | 修改 | 原稱「從地圖後方登場」，沒有說是哪裡 |
| 紀錄 59～69 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[52]+0x681-0x79E；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；它是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、2、9 與 0x80 的意義 | repo program_info/battle.md；ghidra 0x13AEF-0x13DE0 fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫成 default_attacker／aggressive_physical，名稱與意義都不對 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L28-56 25:0d814aaf16c6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[52]+0xB7-0x680；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 原把各群組合成一列，只寫總數 |
| 友軍兩人的等級與 AI 類別，約拿跟著索爾、蘭斯洛特跟著約拿 | data FDFIELD.DAT[52]+0x83-0xB6；ghidra 0x13DA0-0x13DE0 fd2_enemy_turn_action_dispatcher | 修改 | 原只稱「戰場自走」；參數 1 分別是角色 0x00 與 0x15 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[52]+0x01；ghidra 0x10AF6 | 修改 | 原只寫 0x10、0x11、0x34，並寫成 runtime char[..] |

## L60-86 25:551adbfdab95

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個寶物的位置、種類與內容 | data FDFIELD.DAT[51]；data FDFIELD.DAT[52]+0x53-0x67；data FDSHAP.DAT[35]；run 自寫腳本掃過 50×25 格，有寶物屬性的是這 7 格 | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到。0xC5 原寫退麻藥，正名是退麻劑 |
| 擊倒單位的掉落 | data FDFIELD.DAT[52]+0x83-0x680；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列種類，沒有寫是誰掉的與個數，也漏了三筆對話 |

## L90-94 4:713958d9e376

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 16 筆是第 18 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x6257D-0x6259B data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526CA data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 18` | 修改 | 原列的是第 17 筆，也就是第 19 章的商店；熱鍵原寫 Alt+F8 |

## L98-114 17:81022a470e6b

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x208D9-0x20925 fd2_chapter_18_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 其他敵人全滅也不會過關 | ghidra 0x208D9-0x20925 fd2_chapter_18_post_action | 修改 | 原只稱「不走通用的全滅判定」 |
| 第一個以打倒指定敵人為勝利條件的章節 | src src/field/chpost.c:1-301；ghidra 0x51B19-0x51B5D data_fd2_chapter_post_action_handler_table | 保留 |  |
| 援軍出現之前打倒首領就遇不到，援軍帶兩瓶神聖之水與 5000 元 | ghidra 0x1A4F5-0x1A554 fd2_run_full_turn_cycle；data FDFIELD.DAT[52]+0x06-0x08；data FDFIELD.DAT[52]+0x445-0x680 | 修改 | 原只寫援軍登場的時機；時機寫在敵人配置與事件表，這裡不重複 |
| 隊伍超過 16 人時悠妮必須出場，並排到單位 1 | src src/field/chtrans.c:597-605；ghidra 0x31C5E-0x31CCA, 0x31CDD-0x31D34 fd2_run_recruitment_or_branch_screen；repo program_info/util.md | 修改 | 原文沒有寫 |
| 約拿前三回合只跟著索爾，第 4 回合起會攻擊與施法，沒有可做的行動才走向索爾 | ghidra 0x35091-0x3509F fd2_chapter_event_handler_2b__ch18_ai_ctrl；ghidra 0x34F37-0x34F39；ghidra 0x13B66-0x13BD7, 0x13DA0-0x13DE0 fd2_enemy_turn_action_dispatcher；data FDFIELD.DAT[52]+0x03-0x05 | 修改 | 原只寫 ai_setup，沒有寫對誰、改成什麼 |
| 他也會用封咒術，或替我方恢復 HP、解毒、解除麻痺、施放魔鎧術與風行術 | data FDFIELD.DAT[52]+0x90-0x93；ghidra 0x61A5F-0x61A9D data_fd2_battle_spell_effect_table；ghidra 0x15C21-0x15D6F fd2_score_spell_candidate；src src/battle/btl_aisc.c:268-362 fd2_ai_score_offensive_spell；src src/battle/btl_ai.c:551-607 fd2_attack_action_dispatch | 修改 | 原文沒有寫；AI 替全部會的法術評分，達到 6 分就施放 |
| 射程內有敵人時多半先用聖光彈，MP 不夠或附近沒有敵人時才比較會做別的 | ghidra 0x14F84-0x1503E fd2_attack_action_dispatch；ghidra 0x15A39-0x15A41, 0x15AE2-0x15AF3 fd2_ai_score_offensive_spell；ghidra 0x15C0E-0x15C17, 0x15D6C fd2_score_spell_candidate；ghidra 0x61B5D-0x61B66, 0x61B8F-0x61B98, 0x61BA3-0x61BAC, 0x61BCB-0x61BD4, 0x61BE9-0x61BF2, 0x61C07-0x61C10, 0x61C89-0x61C92 data_fd2_battle_enemy_data_table | 修改 | 原文沒有寫。每次只做分數最高的一種；HP 低於 440 的敵人以聖光彈計 24 分，封咒每個目標 6 分，恢復最高每人 8 分。只有鎧甲武士與黑暗騎士滿 HP 時超過 440 |
| 約拿會聖光彈，射程 8、消耗 24 MP，裝備封咒杖 | data FDFIELD.DAT[52]+0x88-0x93；ghidra 0x61A35-0x61A3B data_fd2_battle_spell_effect_table | 修改 | 原文沒有寫 |
| 蘭斯洛特整場只跟著約拿 | data FDFIELD.DAT[52]+0x9D-0xB6；ghidra 0x13DA0-0x13DE0 fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫；沒有事件改他的 AI 類別 |
| 友軍打倒敵人時道具與金錢消失 | repo program_info/known_bugs.md；ghidra 0x1564C fd2_execute_ai_physical_attack；ghidra 0x15433 fd2_execute_ai_offensive_spell；ghidra 0x1AB95-0x1AB9C, 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries | 改成連結 | 原文沒有寫 |
| 友軍攻擊使敵人升級 | repo program_info/known_bugs.md；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack；ghidra 0x1546A fd2_execute_ai_offensive_spell | 改成連結 | 原文沒有寫；法術不結算經驗值，所以只限封咒杖的攻擊 |
| 敵人死於中毒時掉落與第 5 頁都沒有，首領死於中毒仍過關 | repo program_info/known_bugs.md；ghidra 0x1A941-0x1A94D fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫；標記陣亡之後會呼叫勝敗判定 |
| 哈諾不在時頭像變成索爾 | repo program_info/known_bugs.md；data FDTXT.DAT[18] | 改成連結 | 原文沒有寫；哈諾在第 0 頁有一句台詞 |
| 巫師與大祭師在三種評分相同時不行動 | repo program_info/known_bugs.md；ghidra 0x14F84-0x15041 fd2_attack_action_dispatch；data FDFIELD.DAT[52]+0x2F3-0x38E；data FDFIELD.DAT[52]+0x619-0x64C | 改成連結 | 原文沒有寫，補上；兩種單位都裝備魔法杖 (0x38)，巫師會炎龍術與毒擊術，大祭師會再生術。沒有實跑 |

## L120-125 5:01cc459a4bd1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x335DA-0x33673 fd2_chapter_18_init；ghidra 0x51DB5 data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x23CD5-0x23E38 fd2_chapter_18_end；ghidra 0x51E2D data_fd2_chapter_end_handler_table | 保留 |  |
| 開場函式最後跳進第 5 章的開場函式 | ghidra 0x3366F fd2_chapter_18_init；ghidra 0x3310C-0x3314A fd2_chapter_05_init | 修改 | 原文沒有寫 |

## L129-136 8:0bcee9f69b49

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x335E4-0x3366F fd2_chapter_18_init；ghidra 0x3310C-0x33142 fd2_chapter_05_init；src src/field/chinit.c:867-888 fd2_chapter_18_init | 修改 | 原漏了第 2 頁之後讓所有單位面向下方 |
| 約拿與蘭斯洛特站在 (22,7)、(22,8) | data FDFIELD.DAT[53]+0x02-0x0D | 修改 | 原文沒有寫 |
| 過場腳本 0x36、0x37 的動作 | ghidra 0x62F4A-0x62F75；src src/field/chtrans.c:50-190 fd2_cutscene_event_trigger | 修改 | 原只列編號 |

## L140-150 11:34a5b3425b0f

commit：08ec1d688

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先寫回隊伍名單，再排定人物位置 | ghidra 0x23D15-0x23D39 fd2_chapter_18_end；src src/field/chtrans.c:210-258 fd2_setup_chars_and_camera_for_intro | 修改 | 原把讀位置表寫成單獨的步驟，沒有寫蘭斯洛特的位置與視窗 |
| 三張表的位址與大小 | ghidra 0x521C3 data_fd2_chapter_ch18_end_scene_char_pos_x_table；ghidra 0x521D4 data_fd2_chapter_ch18_end_scene_char_pos_y_table；ghidra 0x521E5 data_fd2_chapter_ch18_end_scene_char_facing_table | 保留 |  |
| 過場腳本 0x38～0x3A 的動作 | ghidra 0x62F76-0x62F8C；src src/field/chtrans.c:50-190 fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 單位 1 是悠妮 | ghidra 0x31CDD-0x31D34 fd2_run_recruitment_or_branch_screen；ghidra 0x32801 fd2_chapter_01_init；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫；隊伍 16 人以下時依加入順序，她也是第 2 個 |
| 悠妮陣亡時照常過關，結尾畫面上看不到她 | ghidra 0x208D9-0x20925 fd2_chapter_18_post_action；src src/field/chtrans.c:210-258 fd2_setup_chars_and_camera_for_intro；src src/gfx/rndscene.c:221-235 fd2_composite_all_chars_overlay；ghidra 0x11CF5 fd2_composite_battle_frame | 修改 | 原文沒有寫；排位置時不清除陣亡旗標，畫單位時略過陣亡的 |
| 對話、兩人加入、章節加 1 | ghidra 0x23D58-0x23E2D fd2_chapter_18_end | 保留 |  |

## L154-165 10:97b1bd7ad8d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 18 筆，共 11 頁 | data FDTXT.DAT[18]+0x00-0x15 | 保留 |  |
| 開場與結尾顯示的頁 | ghidra 0x33600, 0x33647 fd2_chapter_18_init；ghidra 0x3312B fd2_chapter_05_init；ghidra 0x23D58, 0x23D93, 0x23DCE, 0x23E09 fd2_chapter_18_end | 保留 |  |
| 第 6 頁由事件 0x2A 顯示 | ghidra 0x3508A-0x3508C fd2_chapter_event_handler_2a__ch18_reinforcement | 修改 | 原表漏了這一頁，只寫在導言 |
| 第 3～5 頁在三人被打倒時由掉落物直接顯示，中毒致死不顯示 | data FDFIELD.DAT[52]+0x99-0x9B；data FDFIELD.DAT[52]+0xB3-0xB5；data FDFIELD.DAT[52]+0x441-0x443；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原表漏了這三頁，也沒有寫由誰顯示 |

## L169-175 6:f7f68c4f6e09

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有兩個回合事件 | data FDFIELD.DAT[52]+0x03-0x82；run 自寫腳本解出 70 筆出場紀錄，沒有事件類的掉落物 | 修改 | 原沒有寫踩格、調查與擊倒事件都沒有 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 enemy_turn_intro 稱呼觸發時機 |
| 事件 0x2B 的內容 | ghidra 0x35091-0x3509F fd2_chapter_event_handler_2b__ch18_ai_ctrl；ghidra 0x3419C-0x341DA fd2_set_combat_aux_block_byte_d_low4_for_char_range；data FDFIELD.DAT[52]+0x95 | 修改 | 原只寫 ai_setup |
| 事件 0x2A 的內容，援軍當回合就行動 | ghidra 0x3505F-0x3508C fd2_chapter_event_handler_2a__ch18_reinforcement；ghidra 0x1A554-0x1A58F fd2_run_full_turn_cycle | 保留 |  |

## L179-471 272:d6a9a1ed55ec

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_18.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_18.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結；其中「兩套 indices」的說明也不再需要 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x33626, 0x3366D fd2_chapter_18_init；ghidra 0x23D72, 0x23DAD, 0x23DE8 fd2_chapter_18_end | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x1AC49 fd2_process_battle_drop_entries | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 17"
file = "FDTXT.DAT"
entry = 18
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
