# chapters/chapter_08.md

判斷者：agent
commit：5d0bf652d

## L3-4 2:f0dc3462a7d7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 守軍把索爾一行當成盜匪；希莉亞拿出「女神之淚」表明是公主；隊長仍奉國王的命令進攻；洛娜抗命 | data FDTXT.DAT[8]+0xA-0x47B；src src/field/chinit.c:495-509 fd2_chapter_08_init | 修改 | 原稱守軍誤判他們是「亂黨」；隊長開頭叫他們盜匪，看過首飾之後才用國王的話稱他們亂黨。原在「特殊機制」又寫一次公主身分與首飾，合併到這裡 |
| 戰後洛娜隨行保護公主，大家一起進城 | data FDTXT.DAT[8]+0x4C8-0x767；src src/field/chend1.c:370-412 fd2_chapter_08_end | 修改 | 原只在對話的導言寫到 |

## L8-12 4:7d67e6a86017

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 洛娜開戰時就在場上，由玩家操作 | data FDFIELD.DAT[22]+0x257-0x270；src src/rsrc/rsrc.c:452 fd2_load_chapter_battle_data | 修改 | 原只寫章末加入；她是第 18 筆出場紀錄，群組 0，陣營是我方 |
| 過關後無條件加入 | ghidra 0x235B5-0x235B7 fd2_chapter_08_end；ghidra 0x2327D fd2_chapter_05_end | 保留 | |
| 等級、經驗值與道具保留；陣亡仍加入，需要復活 | ghidra 0x1155D-0x11599 fd2_save_runtime_char_to_template；src src/save/save.c:34-70 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫；先加入名單再寫回，陣亡旗標一起寫回 |
| 出場時的等級與裝備 | repo assets/characters.md | 改成連結 | 原文沒有寫；出場紀錄是等級 12、長戟、魔法皮甲，與正本相同 |

## L16-24 7:1298bf507367

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 22 筆，共 60 筆 | data FDFIELD.DAT[22]+0x02 | 保留 | |
| 群組 0 在載入戰場時放置 | src src/rsrc/rsrc.c:452 fd2_load_chapter_battle_data；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data | 修改 | 原只寫「含初始佈署與各回合援軍波次」 |
| 群組 2～7 由事件 0x1B 在第 2～7 回合放置，群組就是回合數 | ghidra 0x349F9-0x349FF fd2_chapter_event_handler_1b__ch8_reinforcement；data FDFIELD.DAT[22]+0x03-0x14 | 保留 | |
| 群組 1、8、9、10 的八名騎兵沒有函式放置 | data FDFIELD.DAT[22]+0x271-0x2A4；data FDFIELD.DAT[22]+0x3DD-0x478；ghidra 0x33219-0x33278 fd2_chapter_08_init；ghidra 0x234BB-0x235B7 fd2_chapter_08_end；ghidra 0x34A0E-0x34A3B fd2_chapter_event_handler_1c__ch8_ai_ctrl；ghidra 0x34A3C-0x34A79 fd2_chapter_event_handler_1d__ch8_captain_defeat；repo cut_content/story.md | 改成連結 | 原把 39 筆都算成會出場，騎兵寫 20 名；實際出場的是 31 筆，騎兵 12 名 |
| 紀錄 39～59 的群組是 0xFF，單位是等級 11 的騎兵，不會出場 | data FDFIELD.DAT[22]+0x479-0x69A；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id；+0x15 是出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C082b |

## L26-27 2:9fb54628f9c6

commit：2ba2dd6c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| AI 類別 0、2 與旗標 0x80 的意義 | repo program_info/battle.md；src src/include/common.h:390-406；ghidra 0x14331-0x14360, 0x14430-0x14448 fd2_ai_score_physical_attack；ghidra 0x154B5-0x154C6 fd2_execute_ai_physical_attack | 改成連結 | 原用 aggressive_physical、default_attacker 兩個舊名稱。類別 2 會對移動範圍內的每一格評分，先走到選好的格子再攻擊，所以寫明是移動後打得到 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L29-50 17:d5e24a9b8a60

commit：2ba2dd6c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[22]+0x83-0x256；data FDFIELD.DAT[22]+0x2A5-0x3DC；run 自寫腳本逐筆解出 60 筆，與表相同 | 修改 | 原沒有分群組，騎兵寫 20 名，AI 類別用舊名稱 |
| 我方：洛娜，等級 12，群組 0 | data FDFIELD.DAT[22]+0x257-0x270 | 修改 | 原算進敵人的筆數，表中卻沒有列 |
| 紀錄 0 是對話中的隊長 | data FDFIELD.DAT[22]+0x83-0x9C；data FDTXT.DAT[8]+0x2F4-0x3A7 | 修改 | 原文沒有寫；第 0 頁洛娜叫他隊長，單位 0x53 只有他一個 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[22]+0x01；ghidra 0x10AE1 | 修改 | 原文沒有寫；我方 10 格，其餘依放置的順序接在後面 |
| 單位 6 只給鐵諾，不是他就空著；隊員不足時最後面的編號空著 | ghidra 0x10AE1-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫；名單輪到第 6 格時檢查的是那名隊員是不是鐵諾，所以哈諾不在、鐵諾排到單位 5 時，單位 6 也空著 |
| 凱麗在第 7 章不一定加入，她不在時單位 9 空著 | src src/field/chend1.c:308-336 fd2_chapter_07_end；ghidra 0x10AF6-0x10B17 fd2_load_chapter_battle_data；data FDFIELD.DAT[22]+0x01 | 修改 | 原文沒有寫 |

## L54-76 21:4acd7e220e59

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個寶物的位置、種類與內容 | data FDFIELD.DAT[21]；data FDFIELD.DAT[22]+0x53-0x61；data FDSHAP.DAT[15]；run 自寫腳本掃過 29×45 格，有寶物屬性的只有這五格 | 修改 | 原只列內容，並說走上去就拾取；補上位置與種類 |
| 擊倒單位的掉落 | data FDFIELD.DAT[22]+0x83-0x3DC；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原沒有寫是誰掉的，3000 元、紅寶石與魔法水各少算一份，也漏了隊長的事件 0x1D |

## L80-84 4:2f5e21082ef4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 6 筆是第 8 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x62447-0x62465 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526C0 data_fd2_chapter_no_town_flag_table；repo assets/tables/chapter_town_metadata.md | 修改 | 原列的是第 7 筆，也就是第 9 章的商店，藥草寫成「草藥」；熱鍵原寫 Ctrl+F8 |

## L88-98 11:271ae2e3c1bd

commit：2ba2dd6c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用一般判定 | repo program_info/field.md；ghidra 0x51B35 data_fd2_chapter_post_action_handler_table | 改成連結 | 原只寫失敗條件，並在「Post-action handler」一節重複 |
| 場上敵人全滅就過關，不必等後面的騎兵 | src src/battle/btl_turn.c:358-378 fd2_check_battle_end_condition；ghidra 0x1197B fd2_game_main_loop；ghidra 0x1A4D1-0x1A4E0, 0x1A554 fd2_run_full_turn_cycle | 修改 | 原文沒有寫。由當回合最後一個單位打倒最後一名敵人時也一樣：友軍結算後就因為勝利而返回，走不到放置騎兵的敵方事件 |
| 還沒出場的騎兵身上的錢拿不到 | data FDFIELD.DAT[22]+0x2D9-0x2F2；data FDFIELD.DAT[22]+0x341-0x35A | 修改 | 原文沒有寫；2800 元在群組 3，2200 元在群組 5 |
| 開戰時在場的敵人在移動後打得到對手時才出擊；隊長倒下或第 15 回合起全部主動進攻 | data FDFIELD.DAT[22]+0x83-0x256；src src/battle/btl_ai.c:699-703 fd2_enemy_turn_action_dispatcher；ghidra 0x154B5-0x154C6 fd2_execute_ai_physical_attack；ghidra 0x34A1D-0x34A38 fd2_chapter_event_handler_1c__ch8_ai_ctrl；ghidra 0x34A71 fd2_chapter_event_handler_1d__ch8_captain_defeat；data FDFIELD.DAT[22]+0x15-0x17 | 修改 | 原把這些敵人寫成 aggressive_physical，也沒有寫隊長倒下的影響 |
| 騎兵一出場就主動進攻 | data FDFIELD.DAT[22]+0x2A5-0x3DC | 修改 | 原文沒有寫；AI 類別是 0 |
| 隊長死於中毒的後果 | repo program_info/known_bugs.md；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫 |
| 木橋上的戰鬥背景是城鎮 | repo program_info/known_bugs.md；data FDFIELD.DAT[21]；data FDSHAP.DAT[15] | 改成連結 | 原文沒有寫；木橋 x 11～17、y 9～20 的背景編號都是 0x2C |
| 哈諾不在隊伍中時，第 0 頁他的台詞顯示索爾的頭像 | repo program_info/known_bugs.md；data FDTXT.DAT[8]+0x60-0x63；ghidra 0x12C77-0x12CE1 fd2_find_char_by_id_or_template；ghidra 0x1628C fd2_display_dialog_scene | 改成連結 | 原文沒有寫；全章只有這一處以哈諾的編號指定說話者 |
| 哈諾不在隊伍中時，陪洛娜進城的不是希莉亞 | repo program_info/known_bugs.md；ghidra 0x23537-0x23539 fd2_chapter_08_end；ghidra 0x62D45-0x62D5B | 改成連結 | 原文沒有寫；過場固定移動單位 5 |

## L104-110 6:90ea9efd9134

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x33219-0x33278 fd2_chapter_08_init；ghidra 0x234BB-0x235B7 fd2_chapter_08_end；ghidra 0x51D8D data_fd2_chapter_init_handler_table；ghidra 0x51E05 data_fd2_chapter_end_handler_table | 保留 | |
| 兩個函式最後跳進別章的函式 | ghidra 0x33278 fd2_chapter_08_init；ghidra 0x33028, 0x33044 fd2_chapter_04_init；ghidra 0x3312D fd2_chapter_05_init；ghidra 0x235B7 fd2_chapter_08_end；ghidra 0x2327D fd2_chapter_05_end | 修改 | 原文沒有寫 |

## L114-121 8:b307be617275

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x33223-0x33278 fd2_chapter_08_init；ghidra 0x33028-0x33044 fd2_chapter_04_init；ghidra 0x3312D-0x3314A fd2_chapter_05_init；src src/field/chinit.c:495-509 fd2_chapter_08_init | 修改 | 原把幾個呼叫併成一項，沒有說明內容 |
| 我方隊員站在 y = 41～44，視窗移到 (7,32) 時還在畫面外 | data FDFIELD.DAT[23]+0x16A-0x1A5；src src/include/gfx.h:66 | 修改 | 原文沒有寫；視窗高 8 格，看得到 y = 32～39 |
| 過場腳本 0x1F 讓單位 0～9 往上走 5 格 | ghidra 0x62D29-0x62D3F；src src/field/chtrans.c:132-168 fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 洛娜在 (14,26)，腳本 0x20 讓她往下走 4 格 | data FDFIELD.DAT[23]+0x6E-0x73；ghidra 0x62D40-0x62D44 | 修改 | 同上 |
| 所有單位面向下方 | src src/battle/btl_init.c:410-423 fd2_clear_all_chars_facing | 修改 | 原只列函式名稱 |

## L125-137 12:20d1b1beb8a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結尾先排好單位 0～9 與洛娜，再把視窗移到 (8,14) | ghidra 0x234E2-0x234FE fd2_chapter_08_end；src src/field/chtrans.c:210-258 fd2_setup_chars_and_camera_for_intro | 修改 | 原把單位編號寫成 char 0..9 與 char 0x1C，沒有說 0x1C 就是洛娜，也沒有寫位置與面向 |
| 兩張表的位址與大小 | ghidra 0x520FF data_fd2_chapter_ch08_end_scene_char_pos_x_table；ghidra 0x52109 data_fd2_chapter_ch08_end_scene_char_pos_y_table | 保留 | |
| 第 3、4 頁的內容 | data FDTXT.DAT[8]+0x4C8-0x767 | 保留 | |
| 過場腳本 0x21 的動作 | ghidra 0x62D45-0x62D5B；ghidra 0x23537-0x23539 fd2_chapter_08_end | 修改 | 原只列編號 |
| 過場腳本 0x22 讓單位 0～4、6～9 往上走 7 格，畫面逐漸變暗 | ghidra 0x62D5C-0x62D70；ghidra 0x23568-0x23586 fd2_chapter_08_end；src src/field/chtrans.c:141-156 fd2_cutscene_event_trigger | 修改 | 原寫 cutscene_event_state = 1，沒有說明那是讓畫面隨走路變暗的設定 |
| 畫面全黑並清除 | ghidra 0x23590-0x235AD fd2_chapter_08_end | 保留 | |
| 洛娜加入、寫回名單、章節加 1 | ghidra 0x235B5-0x235B7 fd2_chapter_08_end；ghidra 0x2327D-0x2328A fd2_chapter_05_end | 保留 | |
| 陣亡的單位不會畫出來 | src src/gfx/rndscene.c:228-233；src src/battle/btl_init.c:440-450 fd2_clear_all_chars_acted_flag | 修改 | 原文沒有寫；結尾只清除「已行動」旗標，不清除陣亡 |

## L141-147 6:7623d5e36f60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 8 筆，共 5 頁 | data FDTXT.DAT[8]+0x00-0x09 | 保留 | |
| 第 0、1 頁由開場、第 3、4 頁由結尾顯示，以及傳入頁碼的位置 | ghidra 0x33255 fd2_chapter_08_init；ghidra 0x33042 fd2_chapter_04_init；ghidra 0x2351D, 0x23558 fd2_chapter_08_end | 修改 | 頁碼原本就對，補上位置 |
| 第 2 頁由打倒隊長的事件 0x1D 顯示 | ghidra 0x34A5D-0x34A65 fd2_chapter_event_handler_1d__ch8_captain_defeat；data FDFIELD.DAT[22]+0x99-0x9B | 修改 | 原只寫「不由開場或結尾直接引用」，沒有找出來源 |

## L151-158 7:725b8c3cbf43

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個回合事件、一個擊倒事件，沒有踩格與調查事件 | data FDFIELD.DAT[22]+0x03-0x82；data FDFIELD.DAT[22]+0x99-0x9B | 修改 | 原只列回合事件，漏了擊倒隊長的事件 0x1D |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原表以 enemy_turn_intro 稱呼觸發時機 |
| 編號與函式的對應 | ghidra 0x51BFD-0x51C08 data_fd2_chapter_event_handler_table | 修改 | 原表只寫位址，沒有 0x1D |
| 事件 0x1B 的內容 | ghidra 0x349E3-0x34A09 fd2_chapter_event_handler_1b__ch8_reinforcement；src src/field/chevt1.c:1181-1189 fd2_chapter_event_handler_1b__ch8_reinforcement | 保留 | |
| 騎兵出現在 (13,7) 與 (15,7)，有人時放在最近的空格，當回合就行動 | data FDFIELD.DAT[23]+0x80-0xC7；src src/battle/btl_init.c:135-153 fd2_init_runtime_char_for_battle；ghidra 0x1A543-0x1A58F fd2_run_full_turn_cycle；src src/battle/btl_ai.c:92-129 fd2_enemy_turn_phase_team0 | 修改 | 原文沒有寫 |
| 事件 0x1C 把 0x0A～0x1B 改成 AI 類別 0，保留 0x80 | ghidra 0x34A1D-0x34A38 fd2_chapter_event_handler_1c__ch8_ai_ctrl | 修改 | 原語意欄只寫 ai_setup; ch8_ai_ctrl |
| 事件 0x1D 顯示第 2 頁，再呼叫事件 0x1C 的函式 | ghidra 0x34A46-0x34A71 fd2_chapter_event_handler_1d__ch8_captain_defeat；src src/field/chevt1.c:1245-1250 fd2_chapter_event_handler_1d__ch8_captain_defeat | 修改 | 原表沒有列 |

## L162-294 124:7dc791570cf5

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entries.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_08.md`，相同 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x235B5 fd2_chapter_08_end；ghidra 0x33234, 0x33271 fd2_chapter_08_init | 刪除 | 內容併入開場與結尾的步驟 |
| 「女神之淚」在後續章節有相關劇情 | run 在 `chapters/` 的對話全文搜尋「女神之淚」，只有第 8 章第 0 頁一處 | 刪除 | 原在「特殊機制」；找不到依據 |
| 章末加入洛娜、黑屏轉場、每回合援軍三項說明 | ghidra 0x23590-0x235B7 fd2_chapter_08_end；ghidra 0x349D9-0x34A09 fd2_chapter_event_handler_1b__ch8_reinforcement | 刪除 | 原在「特殊機制」；與加入角色、結尾函式、事件三節重複 |
| 戰場設定的大小、我方欄位數與九個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x34A5D fd2_chapter_event_handler_1d__ch8_captain_defeat | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 7"
file = "FDTXT.DAT"
entry = 8
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
