# chapters/chapter_10.md

判斷者：agent
commit：5d0bf652d

## L3-4 2:01b72bfa3930

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 葛雷勾結敵方擄走國王，一行人到瀑布後的洞窟救人 | data FDTXT.DAT[10]；src src/field/chinit.c:573-588 fd2_chapter_10_init | 修改 | 原寫「潛入瀑布後的洞窟救出被擄的兩人」，補上幕後的人與地魔神（第 0 頁） |
| 地魔神要黃金徽章，說那是飛天戰車的鑰匙 | data FDTXT.DAT[10] | 保留 |  |
| 索菲亞去協助約拿，希莉亞由萊汀隨行 | data FDTXT.DAT[10]；src src/field/chend1.c:488-553 fd2_chapter_10_end | 修改 | 原文沒有寫，補上第 4、5 頁的結果 |

## L8-13 5:ceec7c1dce7b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索菲亞在結尾無條件加入，過關時一定活著 | ghidra 0x2376F-0x23771 fd2_chapter_10_end；ghidra 0x20724-0x20732 fd2_chapter_10_post_action | 保留 |  |
| 萊汀開戰時就在場並由玩家操作，結尾才加入 | data FDFIELD.DAT[28]+0x4AD-0x4C6；ghidra 0x23779-0x2377B fd2_chapter_10_end | 修改 | 原只寫章末加入；他的出場紀錄（紀錄 41）陣營是我方、群組 0 |
| 萊汀陣亡也會加入，成長不保留 | ghidra 0x2376A-0x2377B fd2_chapter_10_end；ghidra 0x11555-0x1155F fd2_save_runtime_char_to_template | 修改 | 原文沒有寫；先寫回名單才加入，戰場上的紀錄被丟掉 |
| 索菲亞帶著黃金徽章加入，用於第 21 章合成天空之鑰 | ghidra 0x61EA9-0x61EC0 data_fd2_battle_character_base_table；ghidra 0x1136B-0x1136F fd2_init_runtime_char_from_base_growth；src src/field/chend2.c:279-296 | 修改 | 原說黃金徽章只在對話中揭露，沒有寫怎麼得到；角色基礎值的攜帶道具第一格是 0xD1 |

## L17-25 6:c1041c33120f

commit：2ba2dd6c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 28 筆，共 60 筆出場紀錄 | data FDFIELD.DAT[28]+0x02 | 保留 |  |
| 群組 0 在載入戰場時放置 | src src/rsrc/rsrc.c:452 fd2_load_chapter_battle_data | 修改 | 原只寫「含初始佈署與各回合援軍波次」；援軍只有一批 |
| 群組 1 由事件 0x20 在第 5 回合友軍行動前放置 | ghidra 0x34BEC-0x34BEE；data FDFIELD.DAT[28]+0x03-0x05；ghidra 0x1A4C5-0x1A4C7 fd2_run_full_turn_cycle | 修改 | 同上 |
| 紀錄 50～59 的群組是 0xFF，不會出場 | data FDFIELD.DAT[28]+0x597-0x69A；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id 的「保留記錄」；+0x15 是出場群組，紀錄的單位是盜賊 LV5 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、2、4 與旗標 0x80 的意義；類別 2 會先移動再攻擊 | repo program_info/battle.md；src src/include/common.h:390-406；src src/battle/btl_aisc.c:566-650 fd2_ai_score_physical_attack | 改成連結 | 原用 pass_turn、aggressive_physical 等舊名稱，意義也不對；類別 2 的評分包含走得到的格子，所以寫明移動後打得到才出擊 |
| 單位的數值 | repo assets/enemies.md；repo assets/characters.md | 改成連結 | 原以 enemy_data 編號列出 |

## L27-53 21:b64fee912f08

commit：2ba2dd6c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列 | data FDFIELD.DAT[28]+0x83-0x478；run 自寫腳本逐筆解出 60 筆，與表相同 | 修改 | 原把黑暗戰士合成一列 16 個；其中兩名的 AI 類別是 4，分成兩列，並改用單位編號 |
| 友軍：卡納恩三世與索菲亞是群組 0，八名騎兵是群組 1 | data FDFIELD.DAT[28]+0x479-0x4AC；data FDFIELD.DAT[28]+0x4C7-0x596 | 修改 | 原把卡納恩三世寫成「村民類 NPC」，騎兵寫成「王國正規軍」，並說這些友軍在戰場上自走；兩名人質是麻痺的 |
| 我方：萊汀是紀錄 41，等級 18 | data FDFIELD.DAT[28]+0x4AD-0x4C6 | 修改 | 原表沒有列 |
| 我方單位不使用 AI 類別 | src src/battle/btl_ai.c:37-63 fd2_npc_turn_phase_team1；ghidra 0x1D80B fd2_npc_turn_phase_team1；ghidra 0x1D8BA fd2_enemy_turn_phase_team0 | 修改 | 原文沒有寫；電腦只操作友軍與敵方 |
| 單位編號的排列 | data FDFIELD.DAT[28]+0x01；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp | 修改 | 原文只寫 `chars[0x32]` 等；我方 11 格，其餘依放置的順序接在後面 |
| 單位 6 保留給鐵諾，隊員不足時最後面的編號空著 | ghidra 0x10AE1-0x10B13 fd2_load_chapter_battle_data | 修改 | 原文沒有寫；第 14 章之前，第 6 格輪到的不是鐵諾就填成陣亡的空單位 |

## L57-83 25:4dd1a0db286f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 九個寶物的位置、種類與內容 | data FDFIELD.DAT[27]；data FDFIELD.DAT[28]+0x53-0x82；data FDSHAP.DAT[19]；run 自寫腳本掃過 31×45 格，有寶物屬性的只有這九格 | 修改 | 原只列內容，並說走上去就拾取；補上位置與種類，0xC0 改成正名藥草 |
| 擊倒單位的掉落 | data FDFIELD.DAT[28]+0x83-0x478；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列種類，沒有寫是誰掉的，也漏了地魔神的事件 0x22 |

## L87-91 4:fec1c119c15a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 8 筆是第 10 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x62485-0x624A3 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 10` | 修改 | 原列的是第 9 筆，也就是第 11 章的商店，熱鍵寫成 Shift+F10 |

## L95-111 17:5fb91b84d802

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20707-0x2073C fd2_chapter_10_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 兩名人質的位置，麻痺 100 回合，正常情形下整場不能行動，結尾解除 | data FDFIELD.DAT[29]；ghidra 0x33346-0x3335E fd2_chapter_10_init；ghidra 0x2366A, 0x2367F fd2_chapter_10_end；ghidra 0x1A97F-0x1A9A8 fd2_tick_status_effects_and_show_messages；ghidra 0x61A90-0x61A96 data_fd2_battle_spell_effect_table；src src/spell/spelleff.c:433-475 fd2_cast_status_cure_spell | 修改 | 結尾不是唯一會解除的地方：麻痺每回合減 1，滿 100 回合就自行恢復，袪麻術也能對友軍使用，所以寫「正常情形下」。原把「麻痺」寫成「麻痹」，並解釋沒有睡眠狀態；後者與這一章無關，刪去 |
| 援軍到了之後仍要保護人質 | ghidra 0x20716-0x20732 fd2_chapter_10_post_action | 修改 | 原寫「需保護到援軍抵達」；戰敗的檢查沒有回合條件 |
| 兩名黑暗戰士先走到 (8,10)、(22,10) 不攻擊，第 20 回合起主動攻擊 | data FDFIELD.DAT[28]+0x9D-0xD0；data FDFIELD.DAT[29]；src src/battle/btl_ai.c:717-725 fd2_enemy_turn_action_dispatcher；ghidra 0x34C4F-0x34C67 fd2_chapter_event_handler_21__ch10_ai_ctrl | 修改 | 原事件表只寫 dialog_with_state，沒有寫改了誰 |
| 希莉亞陣亡也以滿 HP 進入下一章 | ghidra 0x23698-0x236A2 fd2_chapter_10_end；ghidra 0x1158E-0x1159F fd2_save_runtime_char_to_template | 修改 | 原只寫「revive char[5]」，沒有寫是誰與結果 |
| 萊汀的成長與道具消失 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 騎兵打倒敵人時掉落物拿不到 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫；騎兵是友軍，AI 類別 0 會主動攻擊 |
| 地魔神死於中毒時沒有遺言 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 騎兵的攻擊可能讓敵人升級 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫；騎兵會主動攻擊敵人 |
| 哈諾不在時結尾走錯人 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 沒有用到的大火球 | repo cut_content/story.md | 改成連結 | 原文沒有寫 |
| 最後一個單位打倒最後一名敵人之後，兩名人質可能在友軍階段死於中毒，過關變成戰敗 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x20707-0x2073C fd2_chapter_10_post_action；data FDFIELD.DAT[28]+0x9D-0x3DC | 改成連結 | 原文沒有寫，補上。敵方有會下毒的單位；依 asm 與出場資料，沒有實跑 |

## L117-122 5:e8412c434a90

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x3332B-0x33366 fd2_chapter_10_init；ghidra 0x235F9-0x2378F fd2_chapter_10_end | 保留 |  |
| 開場的最後兩步跳到別章的函式執行 | ghidra 0x33362 fd2_chapter_10_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；ghidra 0x33206-0x33214 fd2_chapter_07_init；ghidra 0x33140-0x33142 fd2_chapter_05_init | 修改 | 原文沒有寫 |

## L126-130 5:a913dc0ef66b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x3332B-0x33362 fd2_chapter_10_init；src src/field/chinit.c:573-588 fd2_chapter_10_init | 保留 |  |
| 視窗移到地魔神所在的地方 | data FDFIELD.DAT[29]；src src/include/gfx.h:44,66 | 修改 | 原只寫參數；地魔神在 (15,4)，在視窗的範圍內 |

## L134-145 12:6b70f650b5be

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 變暗、清除已行動狀態、排好單位 0～0xA | ghidra 0x23603-0x23657 fd2_chapter_10_end；src src/field/chend1.c:488-553 fd2_chapter_10_end | 保留 |  |
| 兩張位置表的位址與大小 | ghidra 0x52113 data_fd2_chapter_ch10_end_scene_char_pos_x_table；ghidra 0x5211E data_fd2_chapter_ch10_end_scene_char_pos_y_table | 保留 |  |
| 卡納恩三世、索菲亞、萊汀的位置與旗標，單位 5 的旗標 | ghidra 0x23659-0x236A2 fd2_chapter_10_end | 修改 | 原沒有寫明單位 0x34 是萊汀 |
| 視窗、對話、寫回名單、兩人加入、章節加 1 | ghidra 0x236A6-0x23783 fd2_chapter_10_end | 保留 |  |
| 過場腳本 0x25：單位 5 往上走 1 格 | ghidra 0x6286C-0x6286F；ghidra 0x62D7B-0x62D7F | 修改 | 原只列編號 |

## L149-159 9:287386838109

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 10 筆，共 6 頁 | data FDTXT.DAT[10]+0x00-0x0B | 保留 |  |
| 第 0 頁由開場、第 4、5 頁由結尾顯示 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x3320C fd2_chapter_07_init；ghidra 0x23727, 0x23762 fd2_chapter_10_end | 保留 |  |
| 第 1～3 頁由哪個事件顯示 | ghidra 0x34BE2-0x34C15；ghidra 0x34C3F-0x34C47 fd2_chapter_event_handler_21__ch10_ai_ctrl；ghidra 0x34C71 fd2_chapter_event_handler_22__ch10_boss_defeat；ghidra 0x3491D-0x3491F | 修改 | 原把第 2、3 頁都說成地魔神戰敗的對話；第 2 頁是第 20 回合下令殺國王，只有第 3 頁是戰敗 |

## L161-161 1:fc8d5283bd57

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 4 頁有看不到的字 | repo cut_content/story.md；data FDTXT.DAT[10] | 改成連結 | 新增；正本是 C107 |

## L165-175 9:8c331622ca83

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個回合事件、一個擊倒事件，沒有踩格與調查事件 | data FDFIELD.DAT[28]+0x03-0x82；data FDFIELD.DAT[28]+0x99-0x9B | 修改 | 原只列回合事件，漏了擊倒地魔神的事件 0x22 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原表以 end_of_player_turn、enemy_turn_intro 稱呼觸發時機 |
| 事件 0x20 的內容，騎兵當回合就行動 | ghidra 0x34BE2-0x34C1D；data FDFIELD.DAT[29]；ghidra 0x1A4C7-0x1A4EB fd2_run_full_turn_cycle；src src/battle/btl_ai.c:37-63 fd2_npc_turn_phase_team1 | 修改 | 原語意欄只寫 dialog_only，其實先放出騎兵 |
| 事件 0x21 的內容 | ghidra 0x34C1E-0x34C6B fd2_chapter_event_handler_21__ch10_ai_ctrl；src src/field/chevt1.c:1484-1493 fd2_chapter_event_handler_21__ch10_ai_ctrl | 修改 | 原語意欄只寫 dialog_with_state |
| 事件 0x22 的內容 | ghidra 0x34C6C-0x34C71 fd2_chapter_event_handler_22__ch10_boss_defeat；ghidra 0x51C19 data_fd2_chapter_event_handler_table | 修改 | 原表沒有列 |
| 地魔神、萊汀倒下後，第 2、1 頁仍由他們說話 | repo program_info/known_bugs.md；ghidra 0x34BE2-0x34C6B；src src/dialog/dialog.c:233-247 fd2_display_dialog_scene；src src/battle/btl_turn.c:166-196 fd2_find_char_by_id_or_template | 改成連結 | 原文沒有寫；地魔神以單位編號 0xB 指定，萊汀以角色編號指定，倒下後資料仍在。成因寫在正本 |
| 時間界線是第 20 回合敵方行動前與第 5 回合友軍行動前 | data FDFIELD.DAT[28]+0x03-0x32；ghidra 0x1A4C5-0x1A4C7 fd2_run_full_turn_cycle | 修改 | 原只寫第 20 回合之前、第 5 回合之前 |

## L179-466 277:76c2e34835ef

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_10.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_10.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻略提及加入「騎士萊汀、僧侶索菲亞」 | ghidra 0x23771, 0x2377B fd2_chapter_10_end | 刪除 | 原在「加入角色」；攻略本不是依據，程式已經足夠 |
| 索菲亞的出場紀錄只有巨鎚與祭司袍，戰場設定中沒有黃金徽章 | data FDFIELD.DAT[28]+0x493-0x4AC | 刪除 | 原在「寶物」；內容正確，但改寫成她加入時帶著徽章後就不需要了 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x2373B, 0x23771, 0x2377B fd2_chapter_10_end | 刪除 | 內容併入結尾的步驟 |
| 戰場設定的大小、我方欄位數與 14 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x3332B fd2_chapter_10_init | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 9"
file = "FDTXT.DAT"
entry = 10
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
