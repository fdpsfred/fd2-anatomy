# chapters/chapter_05.md

判斷者：agent
commit：bb18ecae1

## L3-4 2:8e9b0bfe5892

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 卡特那率盜賊洗劫塞拉村，瑪琳請索爾一行幫忙 | data FDTXT.DAT[5]；src src/field/chinit.c:376-402 fd2_chapter_05_init | 修改 | 原稱瑪琳是「僧侶」並「雇請」索爾；第 2 頁她願意付酬金，但第 9 頁索爾說酬勞可以免，改成「請他們幫忙」 |
| 神術治不了失憶症，改到普里茲找約拿，瑪琳同行 | data FDTXT.DAT[5]；src src/field/chend1.c:222-243 fd2_chapter_05_end | 修改 | 原在「特殊機制」又寫一次「跨章劇情串聯」，合併到這裡 |

## L8-10 3:079b9b6d64bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 瑪琳開場登場，由玩家操作 | ghidra 0x330A2-0x330A4 fd2_chapter_05_init；data FDFIELD.DAT[13]+0x3F7-0x410 | 修改 | 原只寫章末加入；她的出場紀錄（第 34 筆）陣營是我方，開場就放上戰場 |
| 過關後無條件加入 | ghidra 0x2327B-0x2327D fd2_chapter_05_end；src src/field/chend1.c:222-243 fd2_chapter_05_end | 保留 |  |
| 等級、經驗值與道具保留；陣亡仍加入，需要復活 | ghidra 0x1155D-0x11599 fd2_save_runtime_char_to_template；src src/save/save.c:34-70 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫，補上；先加入名單再寫回，只有索爾陣亡時不寫回，其他人連同陣亡旗標一起寫回 |

## L14-21 6:5997953972f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 13 筆，共 50 筆出場紀錄 | data FDFIELD.DAT[13]+0x02 | 保留 |  |
| 群組 0 在載入戰場時放置 | src src/rsrc/rsrc.c:452 fd2_load_chapter_battle_data | 修改 | 原只寫「含初始佈署與各回合援軍波次」，改為逐群組寫明 |
| 群組 1、2、3 放置的函式與時機 | ghidra 0x330A2-0x330A4 fd2_chapter_05_init；ghidra 0x34649-0x3464B fd2_chapter_event_handler_0f__ch5_dialog_with_state；ghidra 0x346A0-0x346A2 fd2_chapter_event_handler_10__ch5_dialog；data FDFIELD.DAT[13]+0x03-0x0E | 修改 | 同上 |
| 紀錄 45～49 的群組是 0xFF，不會出場 | data FDFIELD.DAT[13]+0x515-0x596；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；+0x15 是出場群組，紀錄的單位是鐵諾 LV4 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |

## L23-25 3:bcee33bf0efb

commit：4e64bace0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| AI 類別 0、2 與旗標 0x80 的意義 | repo program_info/battle.md；src src/include/common.h:390-406 | 改成連結 | 原用 aggressive_physical、default_attacker 兩個舊名稱，意義也不對 |
| 類別 2 會先移動再攻擊，移動後打不到就原地休息 | ghidra 0x154B5-0x154C6 fd2_execute_ai_physical_attack；src src/battle/btl_ai.c:699-703 fd2_enemy_turn_action_dispatcher | 修改 | 原寫「只攻擊打得到的對手，打不到就留在原地」，會讓人以為完全不移動 |
| 事件會改變類別 | ghidra 0x3419C-0x341DA fd2_set_combat_aux_block_byte_d_low4_for_char_range | 修改 | 原文沒有寫 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L27-55 23:85735fdabff9

commit：4e64bace0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[13]+0x83-0x38E；data FDFIELD.DAT[13]+0x4AD-0x514；run 自寫腳本逐筆解出 50 筆，與表相同 | 修改 | 原把各群組合成一列，單位以 enemy_data 編號寫；改成分群組與 AI 類別列出 |
| 友軍：四名士兵是群組 0，六名騎兵是群組 2 | data FDFIELD.DAT[13]+0x38F-0x3F6；data FDFIELD.DAT[13]+0x411-0x4AC | 修改 | 原說兩者都在戰鬥中途抵達，並稱是瑪琳的護衛；士兵開戰時就在場，對話也沒有說他們是她的護衛。騎兵原寫成「王國正規軍」，那是第 4 頁的自稱，名稱表的名稱是騎兵 |
| 我方：瑪琳是群組 1，等級 6 | data FDFIELD.DAT[13]+0x3F7-0x410 | 修改 | 原表沒有列 |
| 單位 6 與單位 5 什麼時候空著 | ghidra 0x10AE1-0x10B13 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:422-449 fd2_load_chapter_battle_data；src src/field/chinit.c:156-159 fd2_chapter_01_init；src src/field/chevt1.c:175；src src/field/chend1.c:110 fd2_chapter_02_end；src src/field/chend1.c:163 fd2_chapter_03_end | 修改 | 原只寫鐵諾不在時單位 6 空著；到這一章最多七人，依加入順序是索爾、悠妮、亞雷斯、蓋亞、哈諾、希莉亞、鐵諾，只有哈諾與鐵諾可能沒有加入 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[13]+0x01；ghidra 0x10AE1 | 修改 | 原文沒有寫；我方 7 格，其餘依放置的順序接在後面 |

## L59-81 21:19e6c26ee712

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個寶物的位置、種類與內容 | data FDFIELD.DAT[12]；data FDFIELD.DAT[13]+0x53-0x61；data FDSHAP.DAT[9]；run 自寫腳本掃過 39×23 格，有寶物屬性的只有這五格 | 修改 | 原只列內容，並說走上去就拾取；補上位置與種類 |
| 擊倒單位的掉落 | data FDFIELD.DAT[13]+0x83-0x514；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列道具與金額，沒有寫是誰掉的；漏了卡特那的事件 0x13 |

## L85-89 4:ee36bc2542d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 3 筆是第 5 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x623EA-0x62408 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526BD data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 5` | 修改 | 原列的是第 4 筆，也就是第 6 章的商店；熱鍵原寫 Ctrl+F5 |

## L93-106 14:5e62d6ea91b3

commit：4e64bace0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用一般判定 | repo program_info/field.md；ghidra 0x51B29 data_fd2_chapter_post_action_handler_table | 改成連結 | 原只寫失敗條件，並在「Post-action handler」一節重複 |
| 逃離戰場的敵人標成陣亡，不留下掉落物 | ghidra 0x13D8D fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:759-768 fd2_enemy_turn_action_dispatcher；src src/battle/btl_turn.c:518-546 fd2_collect_pending_death_drops | 修改 | 原文沒有寫 |
| 各單位逃往的格子 | data FDFIELD.DAT[13]+0x83-0x38E；data FDFIELD.DAT[13]+0x4AD-0x514；data FDFIELD.DAT[14] | 修改 | 原文沒有寫；取自出場紀錄 +0x12、+0x13，獸人的格子與出場位置相同 |
| 原版 bug 第 5、23、34 項 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 友軍打倒敵人時道具與金錢消失，卡特那的事件仍會發生 | repo program_info/known_bugs.md；ghidra 0x1564C-0x15652 fd2_execute_ai_physical_attack；ghidra 0x1AB95-0x1AB9C fd2_process_battle_drop_entries；src src/battle/btl_turn.c:891-1005 fd2_process_battle_drop_entries；data FDFIELD.DAT[13]+0x38F-0x3F6；data FDFIELD.DAT[13]+0x411-0x4AC | 改成連結 | 原文沒有寫；本章的士兵與騎兵都會攻擊，而且帶掉落物的敵人很多 |
| 友軍攻擊使敵人升級 | repo program_info/known_bugs.md；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack；ghidra 0x1E2D6-0x1E2F2 fd2_process_xp_and_level_up_for_char | 改成連結 | 原文沒有寫 |
| 哈諾不在隊伍中時，第 2、9 頁他的台詞顯示索爾的頭像 | repo program_info/known_bugs.md；data FDTXT.DAT[5]；ghidra 0x12C60-0x12CE9 fd2_find_char_by_id_or_template；ghidra 0x33133 fd2_chapter_05_init；ghidra 0x23273 fd2_chapter_05_end | 改成連結 | 原文沒有寫；兩頁都以角色編號 0x01 指定說話者，顯示前不檢查哈諾在不在 |

## L112-115 4:f2a0e20d3354

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x33049-0x3314A fd2_chapter_05_init；ghidra 0x231F9-0x23295 fd2_chapter_05_end；ghidra 0x51D81 data_fd2_chapter_init_handler_table；ghidra 0x51DF9 data_fd2_chapter_end_handler_table | 保留 |  |

## L119-128 10:c522fd46a300

commit：400e9ba2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x33049-0x3314A fd2_chapter_05_init；src src/field/chinit.c:376-402 fd2_chapter_05_init | 修改 | 原把幾個呼叫併成一項，漏了等待與轉向 |
| 瑪琳在 (9,8) 出場 | data FDFIELD.DAT[14]+0xCE-0xD3；ghidra 0x330A4 fd2_chapter_05_init | 修改 | 原文沒有寫 |
| 過場腳本 0x16、0x15 的動作 | ghidra 0x62B95-0x62BBC；src src/field/chtrans.c:132-168 | 修改 | 原只列編號，並註明順序不是由小到大 |
| 視窗移到 (8,14) 時看不到最底一列，我方隊員就站在那一列 | data FDFIELD.DAT[12]+0x00-0x03；data FDFIELD.DAT[14]+0x12E-0x157；src src/include/gfx.h:44,66；src src/ui_menu/cursor.c:308-337 fd2_pan_cursor_and_window | 修改 | 原文只寫視窗的參數，補上畫面看得到的範圍：地圖高 23 格，視窗高 8 格 |
| 所有單位面向下方 | src src/battle/btl_init.c:410-423 fd2_clear_all_chars_facing | 修改 | 原文沒有寫 |

## L132-138 7:5ed9983eeebd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結尾先排好單位 0～6 與瑪琳，再把視窗移到 (6,4) | ghidra 0x23205-0x2324C fd2_chapter_05_end；ghidra 0x233C6-0x234B6 fd2_setup_chars_and_camera_for_intro；src src/field/chtrans.c:210-258 fd2_setup_chars_and_camera_for_intro | 修改 | 原寫「recruit_block × 3」並把單位編號說成 char 0..6；漏了瑪琳的位置 |
| 三張表的位址與大小 | ghidra 0x520CF data_fd2_chapter_ch05_end_scene_char_pos_x_table；ghidra 0x520D6 data_fd2_chapter_ch05_end_scene_char_pos_y_table；ghidra 0x520DD data_fd2_chapter_ch05_end_scene_char_facing_table | 保留 |  |
| 顯示第 9 頁、瑪琳加入、寫回名單、章節加 1 | ghidra 0x23254-0x2328A fd2_chapter_05_end；src src/field/chend1.c:222-243 fd2_chapter_05_end | 保留 |  |

## L142-154 12:2c86aa6bc378

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 5 筆，共 12 頁 | data FDTXT.DAT[5]+0x00-0x01 | 保留 |  |
| 第 0～2 頁由開場、第 9 頁由結尾顯示 | ghidra 0x33077, 0x330EC, 0x33133 fd2_chapter_05_init；ghidra 0x23273 fd2_chapter_05_end | 保留 |  |
| 第 3～8、11 頁由哪個事件顯示 | ghidra 0x34627-0x34629 fd2_chapter_event_handler_0e__ch5_dialog_with_state；ghidra 0x34691 fd2_chapter_event_handler_0f__ch5_dialog_with_state；ghidra 0x34516-0x3453D；ghidra 0x346C1-0x346C3 fd2_chapter_event_handler_10__ch5_dialog；ghidra 0x346F7-0x34711 fd2_chapter_event_handler_11__ch5_dialog_with_state；ghidra 0x343FA-0x34421；ghidra 0x3474D-0x347A4 fd2_chapter_event_handler_13__ch5_boss_defeat | 修改 | 原寫「精確對應未逐頁核實」，現在每一頁都已確定 |
| 第 10 頁不會顯示 | repo cut_content/story.md | 改成連結 | 原文沒有指出 |

## L158-169 10:5bfb69254df9

commit：4e64bace0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個回合事件、一個擊倒事件，沒有踩格與調查事件 | data FDFIELD.DAT[13]+0x03-0x82；data FDFIELD.DAT[13]+0x11B-0x11D | 修改 | 原只列回合事件，漏了擊倒卡特那的事件 0x13 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原表以 enemy_turn_intro、end_of_player_turn 稱呼觸發時機 |
| 事件 0x0E 的內容 | ghidra 0x345EA-0x34629 fd2_chapter_event_handler_0e__ch5_dialog_with_state；src src/field/chevt1.c:655-663 fd2_chapter_event_handler_0e__ch5_dialog_with_state | 修改 | 原語意欄只抄函式名稱 |
| 事件 0x0F 的內容 | ghidra 0x3462E-0x34691 fd2_chapter_event_handler_0f__ch5_dialog_with_state；ghidra 0x62BBD-0x62BCF；src src/field/chevt1.c:698-713 fd2_chapter_event_handler_0f__ch5_dialog_with_state；data FDFIELD.DAT[14]+0xD4-0xF7 | 修改 | 同上 |
| 事件 0x0E、0x0F 不檢查卡特那是否還活著，會把撤退的單位改回主動進攻 | ghidra 0x345F4-0x34629 fd2_chapter_event_handler_0e__ch5_dialog_with_state；ghidra 0x34675-0x34691 fd2_chapter_event_handler_0f__ch5_dialog_with_state；ghidra 0x34728-0x3472E fd2_chapter_event_handler_13__ch5_boss_defeat | 修改 | 原文沒有寫，補上 |
| 事件 0x10 的內容，獸人當回合就行動 | ghidra 0x34696-0x346C3 fd2_chapter_event_handler_10__ch5_dialog；src src/field/chevt1.c:736-743 fd2_chapter_event_handler_10__ch5_dialog；src src/battle/btl_ai.c:92-129 fd2_enemy_turn_phase_team0 | 修改 | 同上 |
| 事件 0x11 的內容 | ghidra 0x346C8-0x34711 fd2_chapter_event_handler_11__ch5_dialog_with_state；src src/field/chevt1.c:774-784 fd2_chapter_event_handler_11__ch5_dialog_with_state | 修改 | 同上 |
| 事件 0x13 的內容 | ghidra 0x34716-0x347B0 fd2_chapter_event_handler_13__ch5_boss_defeat；ghidra 0x51BDD data_fd2_chapter_event_handler_table | 修改 | 原表沒有列；原文只猜測「可能由戰鬥事件觸發」 |

## L170-173 3:0a6471dabaf2

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 卡特那正常遊玩來不及在事件 0x0E、0x0F 之前打倒 | repo program_info/known_bugs.md；data FDFIELD.DAT[12]；data FDFIELD.DAT[14]；infer 沒有實測：亞雷斯到她兩格內要走 32 點，前四回合只走 28 點 | 修改 | 原文沒有寫，補上 |
| 四個獸人都已經倒下時，第 6、7 頁仍由獸人說話 | repo program_info/known_bugs.md；ghidra 0x346C8-0x34711 fd2_chapter_event_handler_11__ch5_dialog_with_state；ghidra 0x12C6D-0x12CB9 fd2_find_char_by_id_or_template；data FDTXT.DAT[5] | 改成連結 | 原文沒有寫，補上 |

## L177-530 331:6c80f7b9a914

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_05.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_05.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x2327D fd2_chapter_05_end；ghidra 0x330C5, 0x3310C fd2_chapter_05_init | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與 12 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x33049 fd2_chapter_05_init | 刪除 | 與「對話頁的來源」重複，其中「未逐頁核實」已經查清 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 4"
file = "FDTXT.DAT"
entry = 5
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
