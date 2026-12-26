# chapters/chapter_14.md

判斷者：agent
commit：9ae770b1e

## L3-4 2:5b00853512ab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一大群獸人在休息，索爾一行主動前去襲擊 | data FDTXT.DAT[14]+0x08；data FDTXT.DAT[14]+0xC0 | 修改 | 原稱「襲擊獸人駐囤部隊」，補上他們正在休息 |
| 地點是蘭迪平原 | data FDTXT.DAT[13]；data FDTXT.DAT[15] | 保留 |  |
| 俘虜說出獸人準備攻打哈斯米爾，薩卡率另一隊去攻打豹人族 | data FDTXT.DAT[14]+0x196 | 修改 | 原文只寫薩卡在攻打豹人族，漏了集結的目的 |
| 眾人決定趕去看看，必要時支援豹人族 | data FDTXT.DAT[14]+0x518 | 保留 |  |

## L8-8 1:2ca13abdf559

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有角色加入 | ghidra 0x3347C-0x33498 fd2_chapter_14_init；ghidra 0x238DC-0x239BC fd2_chapter_14_end；ghidra 0x34E3B-0x34E8F fd2_chapter_event_handler_0a__ch14_first_time | 保留 |  |

## L12-22 8:73cc05efd28c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 40 筆，共 70 筆；群組 0 的 51 筆在載入時全部放好，戰鬥中沒有援軍 | data FDFIELD.DAT[40]+0x00-0x79E；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；ghidra 0x34E3B-0x34E8F fd2_chapter_event_handler_0a__ch14_first_time | 修改 | 原稱 52 筆「含初始佈署與各回合援軍波次」；沒有任何回合事件，踩格事件也沒有放置群組 |
| 群組 1 由結尾函式放置，是受審的俘虜 | ghidra 0x23919-0x2391B fd2_chapter_14_end；data FDFIELD.DAT[40]+0x633-0x64C | 修改 | 原把這名 5 級的獸人列為戰鬥中的敵人 |
| 紀錄 6～10、57～69 的群組是 0xFF，不會出場 | data FDFIELD.DAT[40]+0x11F-0x1A0；data FDFIELD.DAT[40]+0x64D-0x79E；ghidra 0x10BE4-0x10BEA fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；它是 +0x15 的出場群組 |
| 6～10 是五名獸人 | repo cut_content/story.md；data FDFIELD.DAT[40]+0x11F-0x1A0 | 改成連結 | 原文沒有寫；正本是 C075 |
| 57～69 是盜賊，填滿名單的空位 | repo cut_content/_index.md；data FDFIELD.DAT[40]+0x64D-0x79E | 改成連結 | 原文沒有寫是什麼單位 |
| AI 類別 8 不行動 | repo program_info/battle.md；ghidra 0x13D97-0x13D9A fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫成 hard_skip，沒有說明意義 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L24-35 10:825b5dd7dd33

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[40]+0x83-0x64C；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 數量與等級原來就對；補上群組與紀錄編號 |
| 單位編號：我方 0～0xF，敵人 0x10～0x42，俘虜 0x43 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[40]+0x01；ghidra 0x62EE9-0x62EED | 修改 | 原文沒有寫；過場腳本 0x2F 移動的單位也是 0x43 |

## L39-53 12:fd3f0dc9208f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的寶物是 (17,30) 埋藏的閃電鎚 | data FDFIELD.DAT[39]；data FDFIELD.DAT[40]+0x53-0x55；data FDSHAP.DAT[27]；run 自寫腳本掃過 40×40 格，有寶物屬性的只有這一格 | 修改 | 原稱走上去就拾取，沒有寫位置；它要調查才挖得到 |
| 那一格的地形類別是 1，大多數職業走不進去 | data FDSHAP.DAT[27]；ghidra 0x61646-0x61889 data_fd2_battle_movement_cost_table | 修改 | 原文沒有寫；花費 20 表示不能走，只有第 0x0F、0x13 列是 1 |
| 走得到的隊員是米亞斯多德與轉職成龍騎士的亞雷斯、洛娜、萊汀 | ghidra 0x1F183-0x1F1CB fd2_check_char_is_flying；src src/table/btltab3.c:641-674；src src/table/btltab3.c:329-367；ghidra 0x31793-0x3185F fd2_build_promotion_candidates_with_targets；src src/ui_menu/menu.c:404-415 | 修改 | 原文沒有寫；米亞斯多德的種族是龍人，不必轉職就會飛 |
| 四名帶錢的敵人與金額 | data FDFIELD.DAT[40]+0x9D-0xD0；data FDFIELD.DAT[40]+0x23D-0x256；data FDFIELD.DAT[40]+0x30D-0x326；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 金額原來就對；補上是誰掉的 |

## L57-61 4:3ec37d24e34a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 12 筆是第 14 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x62501-0x6251F data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry；ghidra 0x526C6 data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 14` | 修改 | 原列的是第 13 筆，也就是第 15 章的商店；熱鍵原寫 Ctrl+F4；退麻劑原寫成退麻藥 |

## L65-76 12:b5dd5980c7da

commit：10517380a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用一般判定 | repo program_info/field.md；ghidra 0x51B4D data_fd2_chapter_post_action_handler_table | 改成連結 | 原在三處重複說明勝敗判定 |
| 踩到線之前敵人不移動也不攻擊，被攻擊也不會醒 | ghidra 0x13D97-0x13D9A fd2_enemy_turn_action_dispatcher；run 以 grep 查過 src/ 中寫入 ai_class 的全部位置，本章只有事件 0x0A 會改 | 修改 | 原稱是「位置觸發援軍」；沒有援軍，是原來就在場的敵人醒過來 |
| 敵人會反擊近身攻擊，黑暗射手不會 | ghidra 0x1F148-0x1F17D fd2_check_can_counter_attack；ghidra 0x606DA data_fd2_battle_item_effect_table；data FDFIELD.DAT[40]+0x3F7-0x42A；data FDFIELD.DAT[40]+0x4AD-0x548 | 修改 | 原文沒有寫；武器的最短射程要是 1 才能反擊，黑暗弓是 2 |
| 用傳送術越過線不會叫醒敵人 | ghidra 0x2218A-0x22252 fd2_cast_spell_17_teleport；ghidra 0x13A8F-0x13A95 fd2_check_tile_event_post_action；data FDFIELD.DAT[40]+0x33-0x34；src src/ui_menu/menu.c:465-495 | 修改 | 原文沒有寫；傳送直接改座標，不檢查走上格子的事件，行動完的檢查用觸發方式 1，本章的事件是 0 |
| 線由 16 格組成，走路的單位一定要踩過，會飛的可以繞過 | data FDFIELD.DAT[39]；data FDFIELD.DAT[41]+0x1A6-0x205；data FDSHAP.DAT[27]；run 自寫腳本從我方出發地搜尋：避開這 16 格時走路的單位到不了任何敵人的位置，會飛的單位到得了全部 51 個 | 修改 | 原只寫「地圖中央一帶」，依據是攻略 |
| 敵人從當回合的敵方行動起主動進攻 | ghidra 0x34E53-0x34E57 fd2_chapter_event_handler_0a__ch14_first_time；ghidra 0x3419C-0x341DA fd2_set_combat_aux_block_byte_d_low4_for_char_range；src src/battle/btl_ai.c:92-137 fd2_enemy_turn_phase_team0 | 修改 | 原文沒有寫 |
| 當回合最後一個能行動的單位踩線時事件遺失，再踩上去才發生 | repo program_info/known_bugs.md；data FDFIELD.DAT[40]+0x33-0x34；ghidra 0x13A8F-0x13A95 fd2_check_tile_event_post_action | 改成連結 | 原文沒有寫；觸發方式是 0，所以在原地再行動一次沒有用 |
| 用「行軍」移動時事件不會遺失 | repo program_info/known_bugs.md；ghidra 0x17104-0x1712D fd2_field_command_menu_loop | 改成連結 | 原文沒有寫；每個單位走完就執行事件 |
| 帶錢的敵人死於中毒時錢拿不到 | repo program_info/known_bugs.md；data FDFIELD.DAT[40]+0x9D-0xD0 | 改成連結 | 原文沒有寫 |
| 凱麗在第 0 頁、哈諾在第 3 頁的頭像 | repo program_info/known_bugs.md；data FDTXT.DAT[14]；ghidra 0x12C60-0x12CE9 fd2_find_char_by_id_or_template | 改成連結 | 原文沒有寫；兩處都以角色編號（0x0C、0x01）指定說話者 |

## L82-88 6:fe844a958f9f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x3347C-0x33498 fd2_chapter_14_init；ghidra 0x238DC-0x239BC fd2_chapter_14_end；ghidra 0x51DA5 data_fd2_chapter_init_handler_table；ghidra 0x51E1D data_fd2_chapter_end_handler_table | 保留 |  |
| 開場函式最後跳進別章的函式 | ghidra 0x33497 fd2_chapter_14_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；ghidra 0x33206-0x33214 fd2_chapter_07_init；ghidra 0x33140-0x3314A fd2_chapter_05_init | 修改 | 原文沒有寫 |

## L92-95 4:25dd1e636c3c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的四個步驟與參數 | ghidra 0x33486-0x33497 fd2_chapter_14_init；src src/field/chinit.c:728-735 fd2_chapter_14_init | 保留 |  |
| 我方隊員在地圖的右下方 | data FDFIELD.DAT[41]+0x1A6-0x205 | 修改 | 原文沒有寫 |

## L99-108 10:5ba0a2362460

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 俘虜放在 (18,13)，有人時改放最近的空格 | ghidra 0x2391B fd2_chapter_14_end；data FDFIELD.DAT[41]+0x152-0x157；ghidra 0x10CB7-0x10D4C fd2_init_runtime_char_for_battle | 修改 | 原只寫放置群組 1 |
| 單位 0～0xF 排在俘虜周圍，視窗移到 (12,10) | ghidra 0x23923-0x23942 fd2_chapter_14_end；ghidra 0x52153-0x52182；src src/field/chtrans.c:210-258 fd2_setup_chars_and_camera_for_intro | 修改 | 原稱只讀 4 個人的位置；三張表各 16 bytes，是 16 人 |
| 三張表的名稱與位址 | ghidra 0x52153 data_fd2_chapter_ch14_end_scene_char_pos_x_table；ghidra 0x52163 data_fd2_chapter_ch14_end_scene_char_pos_y_table；ghidra 0x52173 data_fd2_chapter_ch14_end_scene_char_facing_table | 保留 |  |
| 關掉游標，過場腳本 0x2F 讓俘虜往上走 4 格離開畫面 | ghidra 0x23971-0x2397D fd2_chapter_14_end；ghidra 0x62894；ghidra 0x62EE9-0x62EED；src src/field/chtrans.c:130-168 fd2_cutscene_event_trigger | 修改 | 原只列編號；(18,13) 往上 4 格是 y = 9，視窗從 y = 10 開始 |
| 顯示第 2、3 頁、寫回名單、章節加 1 | ghidra 0x2394A-0x239B1 fd2_chapter_14_end；src src/field/chend1.c:705-734 fd2_chapter_14_end | 保留 |  |
| (18,13) 有單位時，俘虜停在畫面最上面一列 | repo program_info/known_bugs.md；ghidra 0x238EB-0x23990 fd2_chapter_14_end；ghidra 0x10CB7-0x10D4C fd2_init_runtime_char_for_battle；data FDFIELD.DAT[41]+0x152-0x157；ghidra 0x62EE9-0x62EED | 改成連結 | 原只寫離開畫面；距離相同的空格取最後找到的一格，也就是下方的 (18,14)，往上 4 格是 y = 10，正是視窗的第一列 |

## L112-118 6:1ba395a984b6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 14 筆，共 4 頁 | data FDTXT.DAT[14]+0x00-0x07 | 保留 |  |
| 第 0 頁由開場、第 2、3 頁由結尾顯示 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x23961, 0x2399C fd2_chapter_14_end | 保留 |  |
| 第 1 頁由事件 0x0A 顯示 | ghidra 0x34E76-0x34E7E fd2_chapter_event_handler_0a__ch14_first_time | 修改 | 原只寫由 FDFIELD 的位置觸發引用，沒有寫是哪個函式 |

## L122-127 5:0a3a55a4a6d7

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一個踩格事件，沒有回合、調查與擊倒的事件 | data FDFIELD.DAT[40]+0x03-0x82；run 自寫腳本查過 70 筆出場紀錄的掉落物，種類只有金錢與沒有 | 修改 | 原只列空的回合事件，並稱全章「完全靜態」；漏了踩格事件 0x0A |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原在「特殊機制」解釋觸發流程 |
| 觸發的 16 格，走上去就算，行動完才執行 | data FDFIELD.DAT[39]；data FDFIELD.DAT[40]+0x33-0x34；src src/ui_menu/menu.c:285-303 | 修改 | 原文沒有寫位置 |
| 事件 0x0A 改 AI 類別並顯示第 1 頁，只發生一次 | ghidra 0x34E3B-0x34E8F fd2_chapter_event_handler_0a__ch14_first_time；ghidra 0x51BB9 data_fd2_chapter_event_handler_table；src src/field/chevt1.c:1650-1660 fd2_chapter_event_handler_0a__ch14_first_time | 修改 | 原文沒有寫 |
| 範圍多出 0x43～0x47 五個編號，這時還沒有單位 | ghidra 0x34E53-0x34E55 fd2_chapter_event_handler_0a__ch14_first_time；data FDFIELD.DAT[40]+0x83-0x64C | 修改 | 原文沒有寫；俘虜要到結尾才放 |
| 獸人（單位 0x20）與獸人隊長已經倒下，第 1 頁仍由他們說話 | repo program_info/known_bugs.md；ghidra 0x34E3B-0x34E8F fd2_chapter_event_handler_0a__ch14_first_time；data FDTXT.DAT[14]+0xC0-0x195 | 改成連結 | 原文沒有寫，補上；第 1 頁以單位編號 16～18 指定三名獸人隊長，事件函式不檢查他們是否倒下 |

## L131-326 189:9a11a40c9ec2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_14.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_14.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「turn-event 完全靜態」，戰場動態由開場、勝敗判定與出場紀錄處理 | data FDFIELD.DAT[40]+0x03-0x34 | 刪除 | 原在「特殊機制」與「FDFIELD event script」各寫一次；敵人的行動由踩格事件改變 |
| 開場函式是 30 章中第二小 | ghidra 0x3347C-0x33498 fd2_chapter_14_init | 刪除 | 原在「Function 位址」表；大小受編譯器合併共用末段影響，比較沒有意義 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x2397B-0x2397D fd2_chapter_14_end | 刪除 | 沒有角色加入；過場腳本併入結尾的步驟 |
| 戰場設定的大小、我方欄位數與出場紀錄數 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x34E76 fd2_chapter_event_handler_0a__ch14_first_time | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 13"
file = "FDTXT.DAT"
entry = 14
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
