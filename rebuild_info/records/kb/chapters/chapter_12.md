# chapters/chapter_12.md

判斷者：agent
commit：38880e23f

## L3-4 2:6f12ad1330b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 山道上遇見被獸人追趕的米亞斯多德，他以說出原因與大祕密為條件求救 | data FDTXT.DAT[12]+0x0A；src src/field/chinit.c:659-675 fd2_chapter_12_init | 修改 | 原只寫「遇上被獸人追殺的米亞斯多德並出手相救」，補上他開的條件 |
| 獸人部隊即將進攻哈斯米爾，那是貝克威與珊的故鄉，一行人趕去 | data FDTXT.DAT[12]+0x2F4；src src/field/chend1.c:615-643 fd2_chapter_12_end | 修改 | 原只寫得知消息，補上第 4 頁的反應 |

## L8-13 5:cb131ee6d49d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 米亞斯多德在結尾無條件加入 | ghidra 0x23890-0x23892 fd2_chapter_12_end | 保留 |  |
| 過關時他一定還活著 | ghidra 0x20747-0x2075A fd2_chapter_12_post_action | 修改 | 原文沒有寫；每次判定都檢查他，陣亡就戰敗 |
| 加入的資料是等級 21，黑暗劍與盜賊之衣，沒有其他道具 | ghidra 0x61F39-0x61F50；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 原文沒有寫 |
| 戰場上的等級、經驗值與道具不帶過來 | ghidra 0x2388B-0x23892 fd2_chapter_12_end；ghidra 0x1153C-0x1155F fd2_save_runtime_char_to_template；data FDFIELD.DAT[34]+0x83-0x9C | 修改 | 原文沒有寫；先寫回名單、後加入，寫回時名單中還沒有他。戰場上的他是等級 18，道具欄有四瓶再生藥 |

## L17-26 7:dc42b7c7ab2d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 34 筆，共 60 筆出場紀錄，沒有群組 0 | data FDFIELD.DAT[34]+0x00-0x02；data FDFIELD.DAT[34]+0x83-0x69A | 修改 | 原稱「31 個會生成的 spawn 記錄」，沒有寫開場時場上沒有群組 0 |
| 群組 1～4 放置的函式與時機 | ghidra 0x33417-0x33419 fd2_chapter_12_init；ghidra 0x34C93-0x34C95 fd2_chapter_event_handler_23__ch12_reinforcement；ghidra 0x34D10-0x34D45 fd2_chapter_event_handler_25__ch12_orc_captain_defeat；data FDFIELD.DAT[34]+0x03-0x08 | 修改 | 原只寫「含初始佈署與各回合援軍波次」；群組 3、4 不是回合事件，是打倒獸人隊長引來的 |
| 各群組出現的位置 | data FDFIELD.DAT[35]+0x02-0xBB | 修改 | 原文沒有寫 |
| 紀錄 31～59 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[34]+0x3A9-0x69A；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；它是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、4 的意義 | repo program_info/battle.md；src src/include/common.h:390-406 | 改成連結 | 原寫成 default_attacker，名稱與意義都不對 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L28-50 19:ceaadb317ecb

commit：8f9a49ba7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[34]+0x9D-0x3A8；run 自寫腳本逐筆解出 60 筆，與表相同 | 修改 | 原把各群組合成一列，只寫總數；改成分群組列出 |
| 友軍米亞斯多德：群組 1、等級 18、AI 類別 4、目的地 (13,30) | data FDFIELD.DAT[34]+0x83-0x9C | 修改 | 原稱「戰場自走」，沒有寫類別與目的地 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[34]+0x01；ghidra 0x10AE1 | 修改 | 原只寫米亞斯多德是第 14 號；群組 2 在第 1 回合必定先出場，所以群組 3、4 的編號固定 |
| 單位 6 只給鐵諾，否則空著；隊員不足時最後面的編號空著 | ghidra 0x10AE1-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫。條件是輪到這一格的隊員不是鐵諾，所以哈諾不在而鐵諾在隊伍中時，單位 6 也空著 |

## L54-75 20:28136f8f2f67

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的寶物是 (16,15) 埋藏的魔法杖 | data FDFIELD.DAT[33]；data FDFIELD.DAT[34]+0x53-0x55；data FDSHAP.DAT[23]；run 自寫腳本掃過 28×50 格，有寶物屬性的只有這一格 | 修改 | 原稱走上去就拾取，沒有寫位置；它是埋藏的寶物，要調查才拿得到 |
| 擊倒單位的掉落 | data FDFIELD.DAT[34]+0x83-0x3A8；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列道具與「金錢：5000」，沒有寫是誰掉的；5000 元其實有兩筆（紀錄 2、30），再生藥與回復劑也各兩個，又漏了事件與對話 |

## L79-83 4:fbb81d5ad8ab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 10 筆是第 12 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x624C3-0x624E1 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526BD data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 12` | 修改 | 原列的是第 11 筆，也就是第 13 章的商店；熱鍵原寫 Alt+F2 |

## L87-102 16:5df052da183f

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20747-0x2075A fd2_chapter_12_post_action | 改成連結 | 原只寫失敗條件，又在「Post-action handler」一節重複 |
| 米亞斯多德第 1～4 回合只走向 (13,30)，第 5 回合起攻擊並走向貝克威 | data FDFIELD.DAT[34]+0x94-0x96；ghidra 0x34CC7 fd2_chapter_event_handler_24__ch12_ai_ctrl；ghidra 0x13B66-0x13C0F fd2_enemy_turn_action_dispatcher；src src/include/common.h:426 | 修改 | 原稱整場跟隨貝克威或珊，依據只有攻略；程式只指定貝克威，而且第 5 回合才開始 |
| 貝克威陣亡時改為自己找敵人攻擊 | ghidra 0x12C9F-0x12CAA fd2_find_char_by_id_or_template；ghidra 0x13B7D-0x13B8C fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫；尋找角色時略過陣亡的單位，找不到就照類別 0 行動 |
| 打倒獸人隊長引來 12 名援軍，最後才打倒他也一樣 | ghidra 0x34D10-0x34D45 fd2_chapter_event_handler_25__ch12_orc_captain_defeat；ghidra 0x1AC1A fd2_process_battle_drop_entries；ghidra 0x1197B fd2_game_main_loop；src src/battle/btl_ai.c:247-256 fd2_execute_ai_physical_attack | 修改 | 原文沒有寫；掉落事件在攻擊的處理中執行，勝敗判定在行動之後 |
| 獸人隊長死於中毒時援軍不出現 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 米亞斯多德的黑暗劍會下毒 | data FDFIELD.DAT[34]+0x88；run 查 `assets/items.md` 的道具 0x04，特效是中毒 10%；src src/battle/btl_ai.c:178-257 fd2_execute_ai_physical_attack | 修改 | 原文沒有寫 |
| 米亞斯多德的攻擊可能讓敵人升級 | repo program_info/known_bugs.md；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack；ghidra 0x34CC7 fd2_chapter_event_handler_24__ch12_ai_ctrl | 改成連結 | 原文沒有寫；他是友軍，第 5 回合起會主動攻擊，而經驗值結算給被攻擊的敵人 |
| 友軍打倒敵人時掉落消失、援軍疊格、哈諾的頭像、結尾跳起的人不對 | repo program_info/known_bugs.md；data FDTXT.DAT[12]+0x0A；ghidra 0x62EAB-0x62EB3 | 改成連結 | 原文沒有寫；第 0 頁以角色編號 0x01 指定哈諾說話 |
| 最後一個單位打倒最後一名敵人之後，米亞斯多德可能在友軍階段死於中毒，過關變成戰敗 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x20747-0x2075A fd2_chapter_12_post_action；data FDFIELD.DAT[34]+0x23D-0x3A8 | 改成連結 | 原文沒有寫，補上。敵方有會下毒的單位；依 asm 與出場資料，沒有實跑 |

## L108-114 6:15277947a018

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x333F5-0x3346A fd2_chapter_12_init；ghidra 0x51D9D data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x237D5-0x2389E fd2_chapter_12_end；ghidra 0x51E15 data_fd2_chapter_end_handler_table | 修改 | 大小原寫 214 bytes，函式本體是 202 bytes |
| 兩個函式最後跳進別章的函式 | ghidra 0x33466 fd2_chapter_12_init；ghidra 0x33206-0x33214 fd2_chapter_07_init；ghidra 0x2389A fd2_chapter_12_end；ghidra 0x239B1-0x239BC fd2_chapter_14_end | 修改 | 原文沒有寫 |

## L118-126 9:e721e0e9dd3e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x333FF-0x33466 fd2_chapter_12_init；ghidra 0x33140-0x33142 fd2_chapter_05_init；src src/field/chinit.c:659-675 fd2_chapter_12_init | 保留 |  |
| 我方隊員都放在 (16,49) | data FDFIELD.DAT[35]+0x16A-0x1BD；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫 |
| 過場腳本 0x28、0x29 的動作 | ghidra 0x62D9A-0x62E69；src src/field/chtrans.c:68-190 fd2_cutscene_event_trigger | 修改 | 原只列編號 |

## L130-138 9:16d14d1e2721

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位 0～0xD 與米亞斯多德的位置，視窗移到 (4,0) | ghidra 0x2380C-0x2382B fd2_chapter_12_end；src src/field/chtrans.c:210-258 fd2_setup_chars_and_camera_for_intro | 修改 | 原把同一件事寫成兩步，並稱單位編號是 char 0..0xD；沒有寫位置與視窗 |
| 三張表的位址與大小 | ghidra 0x52129 data_fd2_chapter_ch12_end_scene_char_pos_x_table；ghidra 0x52137 data_fd2_chapter_ch12_end_scene_char_pos_y_table；ghidra 0x52145 data_fd2_chapter_ch12_end_scene_char_facing_table | 保留 |  |
| 過場腳本 0x2D 讓單位 8 跳一下 | ghidra 0x62EAB-0x62EB3；ghidra 0x2385A-0x2385C fd2_chapter_12_end | 修改 | 原只列編號 |
| 單位 8 是貝克威 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/field/chend1.c:241,270；src src/field/chevt1.c:175 | 修改 | 原文沒有寫；依加入順序，瑪琳是 7，貝克威是 8 |
| 對話、寫回名單、米亞斯多德加入、章節加 1 | ghidra 0x2384A-0x2389A fd2_chapter_12_end；ghidra 0x239B1 fd2_chapter_14_end | 保留 |  |

## L142-149 7:9fe5522b7529

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 12 筆，共 5 頁 | data FDTXT.DAT[12]+0x00-0x09 | 保留 |  |
| 第 0 頁由開場、第 3、4 頁由結尾顯示 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x2384A, 0x2387B fd2_chapter_12_end | 保留 |  |
| 第 1 頁由事件 0x25 顯示 | ghidra 0x34CED-0x34CF5 fd2_chapter_event_handler_25__ch12_orc_captain_defeat；data FDFIELD.DAT[34]+0xB3-0xB5 | 修改 | 原稱是掉落種類 3 直接顯示；獸人隊長的掉落是種類 2（事件） |
| 第 2 頁在米亞斯多德被打倒時由掉落物直接顯示，中毒致死不顯示 | data FDFIELD.DAT[34]+0x99-0x9B；ghidra 0x1AC42-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原稱是擊殺敵人觸發；米亞斯多德是友軍 |

## L153-160 7:74ca196f13e3

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個回合事件、一個擊倒事件，沒有踩格與調查事件 | data FDFIELD.DAT[34]+0x03-0x82；data FDFIELD.DAT[34]+0xB3-0xB5 | 修改 | 原只列回合事件，漏了事件 0x25 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原表以 enemy_turn_intro、end_of_player_turn 稱呼觸發時機；第 5 回合那一項是友軍行動前 |
| 事件 0x23 的內容，援軍當回合就行動 | ghidra 0x34C76-0x34CAE fd2_chapter_event_handler_23__ch12_reinforcement；ghidra 0x62E6A-0x62E84；src src/battle/btl_ai.c:92-137 fd2_enemy_turn_phase_team0 | 修改 | 原只寫 cinematic_no_dialog，沒有寫放哪個群組 |
| 事件 0x24 的內容，指定的角色是貝克威 | ghidra 0x34CB3-0x34CC7 fd2_chapter_event_handler_24__ch12_ai_ctrl；data FDFIELD.DAT[34]+0x95；src src/battle/btl_init.c:241-242；src src/include/common.h:426 | 修改 | 原只寫 ai_setup；目的地 x 座標 13 與貝克威的角色編號相同，事件沒有另外寫入 |
| 事件 0x25 的內容 | ghidra 0x34CCC-0x34D63 fd2_chapter_event_handler_25__ch12_orc_captain_defeat；ghidra 0x62E85-0x62EAA；src src/field/chevt1.c:1607-1632 fd2_chapter_event_handler_25__ch12_orc_captain_defeat | 修改 | 原表沒有列 |

## L164-286 114:38052d26fe37

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_12.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_12.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場「過場先、對話後」的順序與多數章節相反 | ghidra 0x33428-0x33466 fd2_chapter_12_init | 刪除 | 原在「特殊機制」與開場步驟各寫一次；順序已由步驟表示，不是特別的機制 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x23892 fd2_chapter_12_end；ghidra 0x3342A, 0x33440 fd2_chapter_12_init | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與 14 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x1AC1A, 0x1AC49 fd2_process_battle_drop_entries | 刪除 | 與「對話頁的來源」重複，而且把第 1、2 頁都說成擊殺敵人的掉落種類 3 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 11"
file = "FDTXT.DAT"
entry = 12
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
