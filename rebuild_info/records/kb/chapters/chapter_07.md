# chapters/chapter_07.md

判斷者：agent
commit：c8c84eab3

## L3-4 2:5f559577493a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前往王城的路上被守備軍當成在普里茲港鬧事的匪徒 | data FDTXT.DAT[7]+0xC-0x1D5；src src/field/chinit.c:455-471 fd2_chapter_07_init | 保留 |  |
| 凱麗被另一批王國軍追到戰場上，救下後要求加入 | data FDTXT.DAT[7]+0x1D6-0x40D；data FDTXT.DAT[7]+0x4B8-0x713；ghidra 0x34943-0x34945 fd2_chapter_event_handler_19__ch7_spawn_cutscene | 修改 | 原寫成凱麗一開始就在戰場上；她與追兵要到第 10 回合才出場 |

## L8-14 6:6a517e44270a

commit：4e64bace0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 凱麗在結尾加入，條件是她已登場而且沒有陣亡 | ghidra 0x2331E-0x23338, 0x23387-0x23389 fd2_chapter_07_end；ghidra 0x34996 fd2_chapter_event_handler_19__ch7_spawn_cutscene；src src/field/chend1.c:305-335 fd2_chapter_07_end | 修改 | 原寫「觸發 tile event 0x11」；項目 0x11 其實是第 10 回合的事件 0x19 演完後設的，0x2B 是單位編號不是角色編號 |
| 先有我方單位走過事件格，時限是第 10 回合敵方行動之前 | ghidra 0x349B8-0x349D4 fd2_chapter_event_handler_1a__ch7_ai_ctrl；ghidra 0x3492E-0x3493A fd2_chapter_event_handler_19__ch7_spawn_cutscene；data FDFIELD.DAT[19]+0x3-0x5；ghidra 0x1A552-0x1A554 fd2_run_full_turn_cycle | 修改 | 原文沒有指出真正的條件；敵方走過不算，而友軍凱麗到第 10 回合才出場，所以在那之前只有我方單位能觸發 |
| 以基礎值加入：等級 10，鐵指套與武道服，沒有道具 | ghidra 0x61EC1-0x61ED8 data_fd2_battle_character_base_table；ghidra 0x112CE-0x11391 fd2_init_runtime_char_from_base_growth；repo assets/characters.md | 改成連結 | 原只寫職業 |
| 結尾先寫回再加入，戰場上帶的三個回復劑不會留下 | ghidra 0x23319, 0x23389 fd2_chapter_07_end；ghidra 0x1153C-0x1155F fd2_save_runtime_char_to_template；data FDFIELD.DAT[19]+0x3F7-0x410 | 修改 | 原文沒有寫；寫回時只處理已在名單中的人 |

## L18-27 7:dc9f81b79ecd

commit：4e64bace0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 19 筆，共 40 筆；我方佔單位 0～8 | data FDFIELD.DAT[19]+0x1-0x2；src src/rsrc/rsrc.c:380-386,422-452 fd2_load_chapter_battle_data | 保留 |  |
| 人數不足時最後面的編號空著；單位 6 不是鐵諾時也空著 | ghidra 0x10AE1-0x10B13 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:422-429 fd2_load_chapter_battle_data | 修改 | 原文沒有寫 |
| 群組 1 由開場放，是單位 9～0x21；沒有群組 0 | ghidra 0x331B0-0x331B2 fd2_chapter_07_init；data FDFIELD.DAT[19]+0x83-0x30C；src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp | 修改 | 原只寫「含初始佈署與各回合援軍波次」 |
| 群組 2 由事件 0x19 放，是單位 0x22～0x2B，我方沒走過事件格就不出場 | ghidra 0x34933-0x34945 fd2_chapter_event_handler_19__ch7_spawn_cutscene；data FDFIELD.DAT[19]+0x30D-0x410 | 修改 | 同上 |
| 紀錄 35～39 是盜賊，群組 0xFF，沒有函式放置 | data FDFIELD.DAT[19]+0x411-0x492；ghidra 0x10BE4-0x10BEA fd2_place_spawn_group_and_dump_tmp | 修改 | 原把 0xFF 稱為 race_id；它是出場群組（+0x15） |
| 這五筆只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、2 與兩個旗標；單位數值 | repo program_info/battle.md；repo assets/enemies.md；src src/include/common.h:390-406；src src/battle/btl_ai.c:699-703；ghidra 0x13AEF-0x13B64 fd2_enemy_turn_action_dispatcher；ghidra 0x154B5-0x154C6 fd2_execute_ai_physical_attack | 改成連結 | 類別 2 出擊時會先移動再攻擊。原用 default_attacker、aggressive_physical 兩個舊名稱 |

## L29-52 20:5ac21fe7853e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[19]+0x83-0x3F6；data FDTXT.DAT[0]；run 自寫腳本逐筆解出 40 筆，與表相同 | 修改 | 原以 enemy_data 編號列出，兩個群組混在一起 |
| 友軍凱麗：紀錄 34，等級 10，類別 2 + 0x80 | data FDFIELD.DAT[19]+0x3F7-0x410 | 修改 | 原沒有寫群組與 AI 類別 |
| 兩名突擊騎兵是單位 0x21 與 0x22，就是對白中的突擊騎兵 | data FDFIELD.DAT[19]+0x2F3-0x326；data FDTXT.DAT[7]+0x212-0x215；data FDTXT.DAT[7]+0x40E-0x411；repo rebuild_info/records/dialog_speakers/entry_07.tsv | 修改 | 原文沒有寫 |

## L56-75 18:8ab16eeb7711

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個寶物的位置、種類與內容 | data FDFIELD.DAT[18]；data FDFIELD.DAT[19]+0x53-0x67；data FDSHAP.DAT[13]；run 自寫腳本掃過 30×33 格，有寶物屬性的只有這七格 | 修改 | 原只列內容，並說走上去就拾取；補上位置與種類 |
| 擊倒單位的掉落 | data FDFIELD.DAT[19]+0x83-0x410；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列一個回復劑，實際有三個；也沒有寫是誰掉的，並漏了事件 0x18 |

## L79-83 4:c5368e88741b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 5 筆是第 7 章出戰前的城鎮，三家店的品項 | ghidra 0x62428-0x62446 data_fd2_chapter_town_metadata_table；ghidra 0x4E4BC-0x4E4CD fd2_get_chapter_town_metadata_entry；ghidra 0x526BF data_fd2_chapter_no_town_flag_table；data FDTXT.DAT[0] | 修改 | 原列的是第 6 筆，也就是第 8 章的商店；0xC0 原寫「草藥」 |
| 神秘商店要停在酒店時按 Alt+F6 | ghidra 0x62429-0x6242A data_fd2_chapter_town_metadata_table；repo assets/tables/chapter_town_metadata.md | 修改 | 原寫 Shift+F7，也沒有寫游標要停在哪裡；這一筆的值是 0 與 0x6D |

## L87-100 14:741665398d66

commit：4e64bace0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用一般判定 | ghidra 0x51B31 data_fd2_chapter_post_action_handler_table；repo program_info/field.md | 改成連結 | 原只寫失敗條件，並在三處重複 |
| 凱麗陣亡不算戰敗，只是不加入 | ghidra 0x205B4 fd2_check_battle_end_default_handler；ghidra 0x2332C-0x23338 fd2_chapter_07_end | 修改 | 原文沒有寫 |
| 凱麗登場前打倒全部敵人就直接過關 | ghidra 0x1A4CF-0x1A4E0, 0x1A552-0x1A554 fd2_run_full_turn_cycle；ghidra 0x1A94D；src src/battle/btl_turn.c:358-385 fd2_check_battle_end_condition | 修改 | 原文沒有寫。即使在第 10 回合由最後一個單位打倒最後一名敵人，友軍階段的檢查就先返回，不會走到敵方階段的事件 |
| 開戰時 10 名主動進攻、15 名在移動後打得到對手時才出擊；走過事件格後其中 9 名進攻 | data FDFIELD.DAT[19]+0x83-0x30C；ghidra 0x349C1-0x349C7 fd2_chapter_event_handler_1a__ch7_ai_ctrl；ghidra 0x341C8-0x341D8 fd2_set_combat_aux_block_byte_d_low4_for_char_range | 修改 | 原文沒有寫 |
| 追兵 9 名當回合就行動，凱麗第 11 回合才輪到 | ghidra 0x1A4EB, 0x1A554, 0x1A58F fd2_run_full_turn_cycle；src src/battle/btl_ai.c:92-138 fd2_enemy_turn_phase_team0；data FDFIELD.DAT[19]+0x30D-0x410 | 修改 | 原文沒有寫；友軍行動在這個事件之前 |
| 最後一個單位走上事件格時事件遺失 | repo program_info/known_bugs.md；src src/ui_menu/menu.c:290-302 | 改成連結 | 原文沒有寫 |
| 凱麗與追兵可能疊在別的單位上 | repo program_info/known_bugs.md；ghidra 0x3493C-0x3494D fd2_chapter_event_handler_19__ch7_spawn_cutscene | 改成連結 | 原文沒有寫；自寫腳本算出的十個終點與正本相同 |
| 凱麗打倒帶紅寶石的追兵時紅寶石消失，她的攻擊可能讓敵人升級 | repo program_info/known_bugs.md；data FDFIELD.DAT[19]+0x323-0x325；ghidra 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries；ghidra 0x10FDD fd2_init_runtime_char_for_battle | 改成連結 | 原文沒有寫 |
| 帶隊者死於中毒時沒有第 3 頁 | repo program_info/known_bugs.md；ghidra 0x1B6ED fd2_collect_pending_death_drops | 改成連結 | 原文沒有寫 |
| 哈諾、凱麗不在時頭像變成索爾 | repo program_info/known_bugs.md；data FDTXT.DAT[7]+0x6C-0x6F；data FDTXT.DAT[7]+0x2E2-0x2E5；ghidra 0x12C77, 0x12CB2-0x12CE1 fd2_find_char_by_id_or_template | 改成連結 | 原文沒有寫；本章只有第 0、2 頁的這兩處由哈諾說話 |

## L106-111 5:eb1f5c25b3d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x33169-0x33218 fd2_chapter_07_init；ghidra 0x232E8-0x233C5 fd2_chapter_07_end；ghidra 0x51D89 data_fd2_chapter_init_handler_table；ghidra 0x51E01 data_fd2_chapter_end_handler_table | 保留 |  |
| 開場最後跳到 0x33140 | ghidra 0x33214 fd2_chapter_07_init；ghidra 0x33140 fd2_chapter_05_init | 修改 | 原文沒有寫 |

## L115-124 10:d800edb47656

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x33173-0x33214 fd2_chapter_07_init；src src/field/chinit.c:455-471 fd2_chapter_07_init | 修改 | 原漏了隱藏游標 |
| 25 個單位都在 (13,0) 出場，旗標讓他們疊在同一格 | data FDFIELD.DAT[20]+0x2-0x97；ghidra 0x331A9-0x331BA fd2_chapter_07_init；ghidra 0x10CB7-0x10CC0, 0x10D4E-0x10D5A fd2_init_runtime_char_for_battle | 修改 | 原說旗標可能影響對話的顯示；它只決定出場時要不要找空格 |
| 過場 0x1C、0x1D 的進場順序，突擊騎兵停在 (13,2) | ghidra 0x62848-0x6284F；ghidra 0x62BEA-0x62CD1；src src/field/chtrans.c:50-173 fd2_cutscene_event_trigger；run 自寫腳本依走位腳本逐步推算 | 修改 | 原只寫「兩段 walk animation」 |
| 第 0、1 頁的內容 | data FDTXT.DAT[7]+0xC-0x1D5 | 修改 | 原文只寫頁碼 |

## L128-136 9:eecbd22c5b3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先寫回，再依兩個條件分支，最後章節加 1 | ghidra 0x23319-0x233BA fd2_chapter_07_end；src src/field/chend1.c:305-335 fd2_chapter_07_end | 保留 |  |
| 單位 0～8 的位置與面向、凱麗在 (12,7) 朝上、視窗 (6,2) | ghidra 0x2333A-0x23358 fd2_chapter_07_end；src src/field/chtrans.c:210-257 fd2_setup_chars_and_camera_for_intro | 修改 | 原省略參數，並把單位編號說成 char 0..8 |
| 三張表的位址，各 9 bytes | ghidra 0x520E4 data_fd2_chapter_ch07_end_scene_char_pos_x_table；ghidra 0x520ED data_fd2_chapter_ch07_end_scene_char_pos_y_table；ghidra 0x520F6 data_fd2_chapter_ch07_end_scene_char_facing_table | 保留 |  |
| 第 4、5 頁的內容；第 5 頁不重新排位置 | data FDTXT.DAT[7]+0x4B8-0x7E5；ghidra 0x23393-0x233B7 fd2_chapter_07_end | 修改 | 原文只寫頁碼 |

## L140-148 8:e3712a8ce353

commit：4e64bace0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 7 筆共 6 頁 | data FDTXT.DAT[7]+0x0-0xB | 保留 |  |
| 第 0、1 頁由開場，第 4、5 頁由結尾依條件顯示 | ghidra 0x3318F, 0x33204 fd2_chapter_07_init；ghidra 0x23377, 0x233AA fd2_chapter_07_end | 保留 |  |
| 第 2 頁由事件 0x19、第 3 頁由事件 0x18 顯示 | ghidra 0x34981 fd2_chapter_event_handler_19__ch7_spawn_cutscene；ghidra 0x34901 fd2_chapter_event_handler_18__ch7_captain_defeat；ghidra 0x3491D fd2_show_dialog_page_3 | 修改 | 原只說是戰鬥中的過場對白 |

## L152-161 8:da59aae5e9a7

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 踩格、回合、擊倒事件各一個，寶物都不是事件 | data FDFIELD.DAT[19]+0x3-0x82；data FDFIELD.DAT[19]+0x309-0x30B | 修改 | 原只列回合事件，漏了 0x1A 與 0x18 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原表以 enemy_turn_intro 稱呼觸發時機 |
| 編號與函式的對應 | ghidra 0x51BF1-0x51BFC data_fd2_chapter_event_handler_table | 修改 | 原表只有 0x19 的位址，沒有函式名稱 |
| 事件 0x1A 的六個格子，經過也算 | data FDFIELD.DAT[18]；data FDFIELD.DAT[19]+0x33-0x34；ghidra 0x13A6B-0x13A95 fd2_check_tile_event_post_action；src src/anim/aniwalk.c:146,231,337,428 | 修改 | 原文沒有寫；觸發方式是 0，單位每走一格檢查一次 |
| 事件 0x1A 不理會敵方；把單位 9～0x1B 改成類別 0，設項目 0x10；沒有提示 | ghidra 0x349A5-0x349D8 fd2_chapter_event_handler_1a__ch7_ai_ctrl；src src/field/chevt1.c:1155-1161 fd2_chapter_event_handler_1a__ch7_ai_ctrl | 修改 | 原文沒有寫 |
| 事件 0x19 的條件與內容 | ghidra 0x3492E-0x3499A fd2_chapter_event_handler_19__ch7_spawn_cutscene；src src/field/chevt1.c:1123-1137 fd2_chapter_event_handler_19__ch7_spawn_cutscene；data FDFIELD.DAT[20]+0x98-0xD3 | 修改 | 原語意欄只抄函式名稱 |
| 過場 0x1E：凱麗往左跑到 (22,13)，追兵跟著，凱麗回頭 | ghidra 0x62850-0x62853；ghidra 0x62CD2-0x62D28；run 自寫腳本依走位腳本逐步推算 | 修改 | 原文沒有寫 |
| 事件 0x18 只顯示第 3 頁 | ghidra 0x348FC-0x34901 fd2_chapter_event_handler_18__ch7_captain_defeat；ghidra 0x34906-0x3491F fd2_show_dialog_page_3 | 修改 | 原文沒有寫 |
| 第 10 回合之後走過事件格，守備軍仍會進攻，凱麗不再出現 | ghidra 0x349C1-0x349D4 fd2_chapter_event_handler_1a__ch7_ai_ctrl；data FDFIELD.DAT[19]+0x3-0x5 | 修改 | 原文沒有寫；回合事件只在第 10 回合檢查一次 |

## L165-316 141:290bd2b8e1e5

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_07.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_07.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 凱麗的職業是武者 | repo assets/characters.md | 刪除 | 原在「加入角色」；正本是 characters.md，已有連結 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x23389 fd2_chapter_07_end；ghidra 0x331CF, 0x331E5 fd2_chapter_07_init | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與 15 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x34981 fd2_chapter_event_handler_19__ch7_spawn_cutscene | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 6"
file = "FDTXT.DAT"
entry = 7
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
