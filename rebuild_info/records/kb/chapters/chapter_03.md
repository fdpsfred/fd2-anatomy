# chapters/chapter_03.md

判斷者：agent
commit：bb18ecae1

## L3-5 3:b90864d5d9aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 章名是「往塞拉村途中」 | data FDTXT.DAT[0]+0x17f4 | 保留 | 標題；名稱表第 0x228 頁 |
| 想請塞拉村的祭司治療悠妮的失憶症，在橋上看見士兵追殺鐵諾，決定出手相救 | data FDTXT.DAT[3] | 修改 | 原文沒有寫去塞拉村的目的；第 0 頁說要治悠妮的失憶症，第 2、3 頁是橋上的追殺與索爾的決定 |
| 追兵是禁衛軍統領葛雷派來的，起因是三年前爭奪一名女孩 | data FDTXT.DAT[3] | 修改 | 原在「特殊機制」的「後續劇情」，移到開頭並依第 4 頁補上起因 |
| 葛雷在第 9、10 章的對話中還會提到 | data FDTXT.DAT[9]；data FDTXT.DAT[10] | 修改 | 原寫「與後續章節劇情有關連」，沒有說是哪裡；兩章的對話都有葛雷的名字 |
| 戰鬥結束時鐵諾還活著就會加入 | ghidra 0x2312B-0x23137, 0x231AD-0x231AF fd2_chapter_03_end | 保留 |  |

## L9-11 3:541ef2e0bc0d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 鐵諾（0x02）在結尾對話之後加入 | src src/field/chend1.c:157-164 fd2_chapter_03_end；ghidra 0x231A5, 0x231AD-0x231AF fd2_chapter_03_end | 修改 | 原寫「End handler 末段」，改成白話並附位址 |
| 條件是過關時單位 6 沒有陣亡，單位 6 是鐵諾 | ghidra 0x2312B-0x23137 fd2_chapter_03_end；ghidra 0x3455B-0x34564 fd2_check_char_is_dead；data FDFIELD.DAT[7]+0x1；data FDFIELD.DAT[7]+0x83-0x9C | 修改 | 原寫 char[6]；我方欄位是 6 格（單位 0～5），群組 1 的第一筆就是鐵諾，所以是單位 6 |

## L13-13 1:3bcfe928d6f9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由角色基礎值建立，等級 4，帶著短劍與布衣，戰鬥中的狀態與道具不會帶過來 | src src/battle/btl_init.c:287-345 fd2_init_runtime_char_from_base_growth；ghidra 0x61DD1-0x61DE8 data_fd2_battle_character_base_table；src src/save/save.c:34-70 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫，補上；寫回名單在加入之前，而且只處理名單中的人 |

## L17-18 2:79634d39a61a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場紀錄在 FDFIELD.DAT 第 7 筆，共 40 筆 | data FDFIELD.DAT[7]+0x2 | 保留 |  |
| 群組 1 在開場的過場中放、群組 2 是第 3 回合的援軍 | ghidra 0x32EEF-0x32EF1 fd2_chapter_03_init；ghidra 0x344DA-0x344DC fd2_chapter_event_handler_09__ch3_reinforcement；data FDFIELD.DAT[7]+0x3-0x5 | 修改 | 原寫「21 個會生成的記錄，含各回合援軍波次」；援軍只有一批 |
| 沒有群組 0，載入時只有我方隊員 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；data FDFIELD.DAT[7]+0x83-0x492 | 修改 | 原文沒有寫，補上 |

## L20-26 6:a99bc0ee63dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 士兵 19 名、等級 3（群組 1 有 8 名，群組 2 有 11 名）；精英戰士 1 名、等級 5；AI 類別都是 0 | data FDFIELD.DAT[7]+0x9D-0x2A4；data FDTXT.DAT[0]+0x6d6；data FDTXT.DAT[0]+0x6dc | 修改 | 原以 enemy_data 編號 8、9 列總數，AI 寫成 default_attacker；改成單位編號與 AI 類別編號，並依群組分列 |

## L28-32 4:4620e7e92241

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 鐵諾在群組 1、紀錄 0，等級 4，AI 是類別 1 加旗標 0x80 | data FDFIELD.DAT[7]+0x83-0x9C | 修改 | 原表沒有群組、紀錄與 AI 類別 |

## L34-37 4:a2eb6abb0470

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類別 0 與類別 1 的行為 | src src/battle/btl_ai.c:685-698 fd2_enemy_turn_action_dispatcher | 修改 | 原只寫 default_attacker，沒有說明 |
| 0x80 讓回復道具優先用在他身上 | src src/battle/btl_aisc.c:201-203 | 修改 | 原文沒有寫，補上 |
| 類別的完整說明與敵人的數值 | repo program_info/battle.md；repo assets/enemies.md | 改成連結 | 原文沒有說明，連到正本 |
| 紀錄 21～39 是 19 筆相同的士兵，出場群組 0xFF，沒有函式會放 | data FDFIELD.DAT[7]+0x2A5-0x492；ghidra 0x10BE4-0x10BEA fd2_place_spawn_group_and_dump_tmp；ghidra 0x32EEF fd2_chapter_03_init；ghidra 0x344DA fd2_chapter_event_handler_09__ch3_reinforcement；repo cut_content/_index.md | 修改 | 原寫「race_id 0xFF 保留記錄」；0xFF 在出場群組欄位（+0x15），不是種族 |

## L41-43 3:9e627c1936bd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寶物 0 是埋藏在 (14,25) 的長弓 | data FDFIELD.DAT[7]+0x53-0x55；data FDFIELD.DAT[6]+0x744-0x747；data FDSHAP.DAT[5]；ghidra 0x190AC fd2_handle_tile_event_interaction | 修改 | 原寫「走上寶物 tile 拾取」；要在那一格調查才會得到，並補上位置。全圖只有這一格的圖磚有寶物位元 |

## L45-56 11:45786647c0a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八筆有掉落的紀錄 | data FDFIELD.DAT[7]+0x83-0x2A4 | 修改 | 原把草藥、綠寶石、1500、2000 各列一次，沒有份數、是誰帶的，也漏了兩筆對話；0xC0 的正名是藥草，共 3 份 |

## L60-64 4:ecbb2eac2645

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 3 章用城鎮資料第 1 筆 | src src/table/table.c:345-348 fd2_get_chapter_town_metadata_entry；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry | 修改 | 原寫第 2 筆，那是第 4 章戰前的城鎮 |
| 武器店、道具店與神秘商店的品項 | ghidra 0x623AC-0x623CA data_fd2_chapter_town_metadata_table；data FDTXT.DAT[0] | 修改 | 原列的是第 4 章的商店，整段換掉 |
| 神秘商店的熱鍵是 Ctrl+F2，游標要停在武器店 | ghidra 0x623AD-0x623AE data_fd2_chapter_town_metadata_table；src src/field/chtrans.c:483-490 fd2_chapter_transition_menu | 修改 | 原寫 Alt+F3，也沒有寫游標的條件 |

## L68-74 7:a8f8358c114c

commit：2fadf9a04

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用一般判定 | ghidra 0x51B21 data_fd2_chapter_post_action_handler_table；repo program_info/field.md | 改成連結 | 原在兩處各寫一次勝敗條件 |
| 鐵諾陣亡不算戰敗 | src src/battle/btl_turn.c:358-378 fd2_check_battle_end_condition | 修改 | 原文沒有寫，補上；只看敵方與單位 0 |
| 敵人被鐵諾打倒時，道具與金錢會消失 | ghidra 0x1AB95-0x1AB9C, 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries；src src/battle/btl_ai.c:249-254 fd2_execute_ai_physical_attack；repo program_info/known_bugs.md | 修改 | 原文沒有寫，補上；鐵諾會主動攻擊，這一章帶道具或金錢的士兵有 6 名 |
| 鐵諾攻擊的敵人可能連升數級，起因是我方最後一次行動打傷敵人後被反擊打倒 | ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack；ghidra 0x1E2C9-0x1E2F2, 0x1E30D-0x1E313, 0x1E51A fd2_process_xp_and_level_up_for_char；ghidra 0x118EE fd2_game_main_loop；src src/battle/battle.c:1218-1229 fd2_execute_attack_damage_calculation；data FDFIELD.DAT[7]+0x83-0x9C；repo program_info/known_bugs.md | 修改 | 原文沒有寫，補上；經驗值留到友軍回合，算給被鐵諾攻擊的敵人。正本的另一個起因（滿級 40 級的角色）在這一章不會有，所以只寫被反擊打倒 |
| 哈諾不在隊伍中時，第 3、7 頁他的台詞顯示索爾的頭像 | data FDTXT.DAT[3]；ghidra 0x12C77 fd2_find_char_by_id_or_template；ghidra 0x161A7 fd2_display_dialog_scene；repo program_info/known_bugs.md | 修改 | 原文沒有寫，補上 |

## L80-85 5:46cd2e87cecd

commit：7410ba7aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 294 bytes | ghidra 0x32E8C-0x32FB1 fd2_chapter_03_init；ghidra 0x51D79 data_fd2_chapter_init_handler_table | 修改 | 原寫 324 B，多算了跳過去共用的 30 bytes |
| 結尾函式的位址與大小 202 bytes | ghidra 0x230F2-0x231BB fd2_chapter_03_end；ghidra 0x51DF1 data_fd2_chapter_end_handler_table | 修改 | 原寫 214 B，多算了跳過去共用的 12 bytes |
| 開場從顯示第 3 頁對話起的幾步、結尾改成下一章的一步，借用第 5 章函式中的程式碼 | ghidra 0x32FAD fd2_chapter_03_init；ghidra 0x3312D-0x3314A fd2_chapter_05_init；ghidra 0x23160, 0x231B7 fd2_chapter_03_end；ghidra 0x2328A-0x23295 fd2_chapter_05_end | 修改 | 原文沒有寫，補上以說明大小 |

## L89-97 9:729080bc7dea

commit：2fadf9a04

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 九個步驟的順序、函式與參數 | src src/field/chinit.c:279-304 fd2_chapter_03_init；ghidra 0x32E96-0x32FAD fd2_chapter_03_init | 修改 | 順序與參數正確；補上每一步在做什麼、停頓時間與最後的轉向 |
| 視窗 (3,17) 是隊伍所在的南端 | data FDFIELD.DAT[8]+0xF2-0x115；data FDFIELD.DAT[6]+0x0-0x3 | 修改 | 原只寫「場景」；六名隊員在 y 22～24，地圖高 26 格 |
| 走位腳本 0x12：單位 0～5 轉向上方 | ghidra 0x62B3E-0x62B4C；ghidra 0x1366A fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 哈諾沒有加入時只有五名隊員，單位 5 空著 | ghidra 0x10AF6-0x10B13 fd2_load_chapter_battle_data；data FDFIELD.DAT[7]+0x1 | 修改 | 原文沒有寫，補上；我方 6 格，名單用完後剩下的格子清空並標成陣亡。單位 6 是另外放上戰場的鐵諾，不在這 6 格內 |
| 走位腳本 0x11：鐵諾往下走 6 格，再左右張望 | ghidra 0x62B29-0x62B3D；ghidra 0x1366A fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 走位腳本 0x13：單位 7～0xE 往下走 5 格，鐵諾跳一下再轉向上方 | ghidra 0x62B4D-0x62B67；ghidra 0x1366A fd2_cutscene_event_trigger；data FDFIELD.DAT[7]+0x9D-0x16C | 修改 | 原只列編號；單位 7～0xE 是群組 1 的八名士兵 |

## L101-108 8:564eb74a77af

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先寫回隊伍名單，再判斷鐵諾是否陣亡 | src src/field/chend1.c:149-153 fd2_chapter_03_end；ghidra 0x23126-0x23137 fd2_chapter_03_end | 保留 |  |
| 陣亡只顯示第 6 頁 | ghidra 0x23150-0x23160 fd2_chapter_03_end | 保留 |  |
| 活著時擺好單位 0～6、視窗移到 (2,0)，畫面變暗再淡入 | src src/field/chtrans.c:210-257 fd2_setup_chars_and_camera_for_intro；ghidra 0x23165-0x2317E fd2_chapter_03_end | 修改 | 原把三張位置表寫成獨立的第一步，用途寫成 recruit_block，也沒有寫畫面上的動作 |
| 三張表的名稱、位址與大小 | ghidra 0x520BA-0x520CE data_fd2_chapter_ch03_end_scene_char_pos_x_table；ghidra 0x520C1 data_fd2_chapter_ch03_end_scene_char_pos_y_table；ghidra 0x520C8 data_fd2_chapter_ch03_end_scene_char_facing_table | 保留 | y 是 1～4，所以是地圖北端 |
| 第 7 頁之後加入鐵諾 | ghidra 0x2319D-0x231AF fd2_chapter_03_end | 保留 |  |
| 目前章節改成第 4 章 | src src/field/chend1.c:166-166 fd2_chapter_03_end；ghidra 0x2328A fd2_chapter_05_end | 保留 |  |

## L112-122 10:a70c777b103b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 3 筆，共 10 頁 | data FDTXT.DAT[3]；src src/rsrc/rsrc.c:351-353 fd2_load_chapter_battle_data | 保留 |  |
| 第 0～3 頁由開場顯示 | ghidra 0x32ECB-0x32ED3, 0x32F33-0x32F3B, 0x32F6E-0x32F76, 0x32FAB fd2_chapter_03_init；ghidra 0x33133 fd2_chapter_05_init | 保留 |  |
| 第 4 頁由第 3 回合的事件顯示 | ghidra 0x3452D-0x34535 fd2_chapter_event_handler_09__ch3_reinforcement | 修改 | 原表漏了這一頁，導言只說是戰鬥中的 cutscene 對白 |
| 第 5、9 頁是精英戰士與鐵諾被擊倒時的對話 | data FDFIELD.DAT[7]+0x83-0x9C；data FDFIELD.DAT[7]+0x28B-0x2A4；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries | 修改 | 原表漏了這兩頁，第 9 頁原寫成「短白」 |
| 第 6、7 頁依鐵諾的生死由結尾顯示 | ghidra 0x23150-0x23158, 0x2319D-0x231A5 fd2_chapter_03_end | 保留 |  |
| 第 8 頁不會顯示 | ghidra 0x32E8C-0x32FB1 fd2_chapter_03_init；ghidra 0x230F2-0x231BB fd2_chapter_03_end；ghidra 0x344C2-0x3453D fd2_chapter_event_handler_09__ch3_reinforcement；data FDFIELD.DAT[7]+0x83-0x492；repo cut_content/story.md | 修改 | 原寫成戰鬥中的對白；三個函式與 40 筆掉落都沒有指到第 8 頁 |

## L126-135 8:09740ac92186

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 觸發方式 | repo program_info/field.md | 改成連結 | 原有回合事件表的格式說明，改連到正本 |
| 只有一個回合事件，沒有踩格與調查事件，擊倒也不會呼叫事件函式 | data FDFIELD.DAT[7]+0x3-0x82；data FDFIELD.DAT[7]+0x83-0x492 | 修改 | 原只寫回合事件，補上另外三種 |
| 事件 0x09 在第 3 回合我方行動前觸發 | data FDFIELD.DAT[7]+0x3-0x5；src src/battle/btl_turn.c:795-795,831-843 fd2_fire_chapter_turn_events_for_phase；ghidra 0x51BB5 data_fd2_chapter_event_handler_table | 修改 | 時機正確，原以 phase 的內部名稱表示 |
| 事件的內容：放群組 2，視窗先後到北端與南端，顯示第 4 頁 | src src/field/chevt1.c:522-535 fd2_chapter_event_handler_09__ch3_reinforcement；ghidra 0x344CC-0x34535 fd2_chapter_event_handler_09__ch3_reinforcement | 修改 | 原只寫 char_conditional，沒有內容 |
| 援軍從北端與南端兩路出現 | data FDFIELD.DAT[8]+0x38-0x7F | 修改 | 原文沒有寫，補上；紀錄 9～14 在 y 0～2，紀錄 15～20 在 y 23～25 |
| 鐵諾已陣亡時整個事件都跳過，援軍與第 4、5 頁都不會出現 | ghidra 0x344CC-0x344D8 fd2_chapter_event_handler_09__ch3_reinforcement；data FDFIELD.DAT[8] | 修改 | 原文沒有寫，補上；第 5 頁由打倒南端援軍中的精英戰士（紀錄 20）觸發 |
| 在第 2 回合結束前打倒八名士兵就直接過關，看不到援軍與第 4、5 頁 | ghidra 0x205C9 fd2_check_battle_end_condition；ghidra 0x20698-0x206A6；ghidra 0x1A4D9-0x1A4E0, 0x1A4F5-0x1A4FC, 0x1A566-0x1A56D, 0x1A599-0x1A5A0, 0x1A78B-0x1A78D fd2_run_full_turn_cycle；data FDFIELD.DAT[7]+0x3-0x32 | 修改 | 原文沒有寫，補上。最後一個能行動的單位打倒最後一名敵人時也一樣：這一章沒有友軍或敵方行動前的事件會放出敵人，回合循環在結束碼的檢查就返回，走不到第 3 回合我方行動前的事件 |

## L139-338 181:c15601501b84

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_03.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_03.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 我方與敵方回合的音樂 | repo program_info/audio.md | 刪除 | 原在函式表；各章的回合音樂以 audio.md 為正本 |
| 勝敗判定函式的位址與一節說明 | repo program_info/field.md | 刪除 | 原在函式表與「Post-action handler」一節；與 field.md 重複 |
| 開場函式沒有讓角色加入 | src src/field/chinit.c:279-304 fd2_chapter_03_init | 刪除 | 原在「char_id 初始化序列」；加入寫在結尾函式的步驟中，不必另外寫沒有的事 |
| 走位腳本編號的清單與指標表的說明 | repo program_info/field.md | 刪除 | 原在「Cutscene events」；編號寫進開場函式的步驟，腳本格式以 field.md 為正本 |
| 這一筆的大小 1171 bytes 與我方欄位數 6 | data FDFIELD.DAT[7] | 刪除 | 原在「FDFIELD event script」；數值正確，欄位數在 fdfield.md 的一覽表 |
| 對話的導言 | ghidra 0x230F2 fd2_chapter_03_end | 刪除 | 原在「對話」開頭；與「對話頁的來源」重複，其中第 8 頁的說法不正確 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 2"
file = "FDTXT.DAT"
entry = 3
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
