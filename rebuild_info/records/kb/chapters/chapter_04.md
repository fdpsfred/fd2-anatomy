# chapters/chapter_04.md

判斷者：agent
commit：bb18ecae1

## L3-4 2:df6aa088f1e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 希莉亞帶路抄近路，被盜賊攔住，對方以為他們是來偷襲的 | data FDTXT.DAT[4]+0x0E-0x19D；src src/field/chinit.c:331-346 fd2_chapter_04_init | 修改 | 原寫「遭強盜伏擊」；依第 0、1 頁對白補上是誰帶路與盜賊的誤會 |
| 對白寫成「賽拉村」 | data FDTXT.DAT[4]+0x0E；data FDTXT.DAT[0] | 修改 | 原文沒有說明章名與對白用字不同 |
| 四個獸人被打鬥聲引來，決定幫人少的一邊 | data FDTXT.DAT[4]+0x19E-0x235；data FDFIELD.DAT[10]+0x23D-0x2A4 | 修改 | 原寫「半獸人路人」，名稱表的正名是獸人 |
| 戰後希莉亞擔心塞拉村出事，決定趕過去 | data FDTXT.DAT[4]+0x25C-0x32B；src src/field/chend1.c:192-198 fd2_chapter_04_end | 保留 | |

## L8-8 1:84289436b104

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場、結尾與兩個事件函式都沒有把角色加入隊伍 | src src/field/chinit.c:331-346 fd2_chapter_04_init；src src/field/chend1.c:192-198 fd2_chapter_04_end；src src/field/chevt1.c:558-565 fd2_chapter_event_handler_0b__ch4_reinforcement；src src/field/chevt1.c:589-599 fd2_chapter_event_handler_0c__ch4_orc_flee | 保留 | |

## L12-12 1:d8287db14b1f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場紀錄在第 10 筆，共 40 筆 | data FDFIELD.DAT[10]+0x02；src src/rsrc/rsrc.c:335-452 fd2_load_chapter_battle_data | 保留 | |
| 沒有出場群組 0 的單位，載入時只有我方 | data FDFIELD.DAT[10]+0x83-0x492；src src/rsrc/rsrc.c:335-452 fd2_load_chapter_battle_data；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data；run 用 python 逐筆讀 40 筆出場紀錄的 +0x15，值只有 1、2、0xFF | 修改 | 原寫「含初始佈署與各回合援軍波次」；載入時沒有敵人，全部由開場函式與第 4 回合的事件放 |

## L14-20 7:4621a0233ee0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各紀錄的出場群組、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[10]+0x83-0x2A4；run 用 python 逐筆解出紀錄 0～20 的 +0x01、+0x04、+0x11、+0x15 | 修改 | 原以敵人資料編號 28、29、25、22、34 稱呼單位，改成名稱加單位編號；AI 欄原寫舊名稱 default_attacker，改寫類別編號；補上出場群組與紀錄編號 |
| 群組 1 由開場函式在第 0 頁對話之後放 | src src/field/chinit.c:336-339 fd2_chapter_04_init；ghidra 0x32FF6, 0x33008-0x3300A fd2_chapter_04_init | 修改 | 原文沒有寫由誰放 |
| 群組 2 由事件 0x0B 在第 4 回合友軍行動前放 | data FDFIELD.DAT[10]+0x03-0x05；ghidra 0x3456F-0x34571 fd2_chapter_event_handler_0b__ch4_reinforcement；ghidra 0x1A4C5-0x1A4C7 fd2_run_full_turn_cycle | 修改 | 原文沒有寫由誰放 |

## L22-24 3:8e6e3a29663a

commit：400e9ba2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類別 0 主動攻擊，打不到就靠近對手 | src src/battle/btl_ai.c:685-693 fd2_enemy_turn_action_dispatcher；repo program_info/battle.md | 修改 | 原只寫舊的類別名稱，沒有說明 |
| 獸人之後可能改成逃走 | src src/field/chevt1.c:592-593 fd2_chapter_event_handler_0c__ch4_orc_flee | 修改 | 原文沒有寫 |
| 僧侶會治療術，魔法師會火炎術 | data FDFIELD.DAT[10]+0x1E2-0x1E5；data FDFIELD.DAT[10]+0x216-0x219；src src/include/common.h:606-619；src src/spell/spellsel.c:47-47 | 修改 | 原只寫僧侶的治療術，補上魔法師 |
| 單位數值 | repo assets/enemies.md | 改成連結 | 數值的正本 |
| 紀錄 21～39 的出場群組是 0xFF，沒有函式會放，是填空位的資料，幾乎相同，都是敵方的鐵諾 | data FDFIELD.DAT[10]+0x2A5-0x492；run 用 python 逐筆解出 19 筆，都是 team 0、char_id 0x02，只有紀錄 21 的 +0x13 是 19，其餘是 0；src src/rsrc/rsrc.c:501-514 fd2_place_spawn_group_and_dump_tmp；repo cut_content/_index.md | 修改 | 原寫「race_id 0xFF 保留記錄」；+0x15 是出場群組，不是種族；補上是哪個單位 |

## L28-35 8:3d45451c8e02

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六件寶物的位置與內容 | data FDFIELD.DAT[9]；data FDFIELD.DAT[10]+0x53-0x64；run 用 python 解地圖 20×20 格，列出事件編號與圖磚屬性，六格依序對到寶物 4、2、5、3、1、0 | 修改 | 原只列道具名稱，沒有位置；藥草原寫「草藥」 |
| 前五件是寶箱，力量藥水是埋藏 | data FDSHAP.DAT[7]；src src/include/battle.h:87-89；src src/ui_menu/menufld.c:61-69 fd2_handle_tile_event_interaction | 修改 | 原寫「走上寶物格就拾取」，其實要調查，而且分寶箱與埋藏兩種 |

## L37-45 8:cfebfa0bc9c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄 0、5、7、11、14 的掉落道具 | data FDFIELD.DAT[10]+0x99-0x9B；data FDFIELD.DAT[10]+0x11B-0x11D；data FDFIELD.DAT[10]+0x14F-0x151；data FDFIELD.DAT[10]+0x1B7-0x1B9；data FDFIELD.DAT[10]+0x205-0x207；src src/battle/btl_turn.c:907-915 fd2_process_battle_drop_entries | 修改 | 原漏了紀錄 0 的短劍（種類 0、道具 0），也沒有寫是誰掉的 |

## L47-47 1:21fb151711db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 盜賊頭目與四個獸人不掉道具，觸發對話與劇情 | data FDFIELD.DAT[10]+0x1D1-0x1D3；data FDFIELD.DAT[10]+0x253-0x255；src src/battle/btl_turn.c:1006-1014 fd2_process_battle_drop_entries | 修改 | 原文沒有寫 |

## L51-51 1:742ce1fdad88

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 4 章出戰前的城鎮是第 2 筆 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry；ghidra 0x623CB-0x623E9 data_fd2_chapter_town_metadata_table；repo assets/tables/chapter_town_metadata.md | 修改 | 原寫第 3 筆，那是第 5 章的城鎮；函式以 chapter_id 減 1 為索引，第 4 章的 chapter_id 是 3 |

## L53-55 3:9f75f7ec0272

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 武器店與道具店的清單 | ghidra 0x623CE-0x623E1 data_fd2_chapter_town_metadata_table；repo assets/proper_nouns.md | 修改 | 原列的是第 5 章的清單（長劍、刺矛、騎槍、環狀甲、解毒劑等） |
| 神秘商店的按鍵與清單 | ghidra 0x623CC-0x623CD, 0x623E2-0x623E9 data_fd2_chapter_town_metadata_table；src src/field/chtrans.c:484-490 fd2_chapter_transition_menu；src src/include/ui_menu.h:23-31 | 修改 | 原寫 Shift+F4 與三種藥水、生命之實，那是第 5 章的；本章的掃描碼是 0x6A，游標要停在 2（出口） |

## L59-65 7:3f2a30065322

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用一般判定 | ghidra 0x51B25 data_fd2_chapter_post_action_handler_table；src src/battle/btl_turn.c:358-403 fd2_check_battle_end_condition；repo program_info/field.md | 改成連結 | 原列了函式表項目與函式名稱，正本在 field.md；補上勝利條件 |
| 逃離戰場的獸人視同陣亡 | src src/battle/btl_ai.c:759-768 fd2_enemy_turn_action_dispatcher；src src/battle/btl_turn.c:311-314 fd2_mark_char_as_dead；src src/battle/btl_turn.c:365-373 fd2_check_battle_end_condition | 修改 | 原文沒有寫，補上 |
| 獸人出場前打倒 17 名敵人就直接過關 | src src/battle/btl_turn.c:363-373 fd2_check_battle_end_condition；ghidra 0x1197B fd2_game_main_loop；data FDFIELD.DAT[10]+0x03-0x05 | 修改 | 原文沒有寫，補上 |
| 例外：第 4 回合由我方最後一個能行動的單位打倒最後一名敵人時，獸人仍會出場，戰鬥繼續 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；src src/battle/btl_turn.c:222-246 fd2_check_all_player_acted_or_incapacitated | 改成連結 | 原文沒有寫，補上現象；成因與實測寫在正本 |
| 死於中毒的敵人不留道具也不觸發劇情 | ghidra 0x1A941 fd2_tick_status_effects_and_show_messages；src src/battle/btl_turn.c:531-534 fd2_collect_pending_death_drops；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫，只寫本章的後果並連到正本 |
| 哈諾不在時，第 0、4 頁的台詞顯示索爾的頭像 | data FDTXT.DAT[4]+0x0E-0xE1；data FDTXT.DAT[4]+0x25C-0x32B；src src/battle/btl_turn.c:166-195 fd2_find_char_by_id_or_template；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫；兩頁都有以角色編號 1 指定的說話者 |

## L71-74 4:45b609035049

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x32FB2-0x33048 fd2_chapter_04_init | 修改 | 原寫 181 bytes，函式本體是 151 bytes |
| 結尾函式的位址與大小 | ghidra 0x231BC-0x231F8 fd2_chapter_04_end | 保留 | |

## L76-76 1:6c3b8a24104d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 最後一段與第 5 章的開場共用 | ghidra 0x33044 fd2_chapter_04_init；ghidra 0x3312D-0x3314A fd2_chapter_05_init | 修改 | 原文沒有寫，說明大小為什麼不含最後幾步 |

## L80-87 8:9ad6d9695e60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | src src/field/chinit.c:331-346 fd2_chapter_04_init；ghidra 0x32FB2-0x33044 fd2_chapter_04_init；ghidra 0x3312D-0x3314A fd2_chapter_05_init | 修改 | 補上隱藏游標、停 200 毫秒與所有單位轉向下方 |
| 過場 0x14 是隊伍往上走並散開 | ghidra 0x62B68-0x62B94；data FDFIELD.DAT[11]；src src/field/chtrans.c:50-169 fd2_cutscene_event_trigger | 修改 | 原只寫過場編號；腳本第一組讓單位 0～6 一起往上走一格，之後左右分開，起點都是 (10,19) |

## L91-93 3:2dab92bd1fa3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結尾的三個步驟 | src src/field/chend1.c:192-198 fd2_chapter_04_end；ghidra 0x231BC-0x231F8 fd2_chapter_04_end | 保留 | |

## L97-97 1:0e17a37858ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話是第 4 筆，共 7 頁 | data FDTXT.DAT[4]+0x00-0x0D；src src/rsrc/rsrc.c:350-352 fd2_load_chapter_battle_data | 保留 | |

## L99-107 9:b02640178abd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0、1、4 頁由開場與結尾顯示 | ghidra 0x32FEE-0x32FF6, 0x33042-0x33044 fd2_chapter_04_init；ghidra 0x231DD-0x231E5 fd2_chapter_04_end | 保留 | |
| 第 2、3 頁由事件 0x0B、0x0C 顯示 | ghidra 0x34590-0x34592 fd2_chapter_event_handler_0b__ch4_reinforcement；ghidra 0x345D0-0x345D8 fd2_chapter_event_handler_0c__ch4_orc_flee | 修改 | 原表只列第 0、1、4 頁 |
| 第 5 頁不會顯示 | src src/field/chinit.c:331-346 fd2_chapter_04_init；src src/field/chend1.c:192-198 fd2_chapter_04_end；src src/field/chevt1.c:557-598；data FDFIELD.DAT[10]+0x03-0x492；run 以 Ghidra 列出 0x53A79 的全部讀取處，其中這一章走得到的只有開場、結尾、事件 0x0B 與 0x0C、掉落物對話；repo cut_content/story.md | 修改 | 原文沒有寫 |
| 第 6 頁在盜賊頭目被擊倒時顯示 | data FDFIELD.DAT[10]+0x1D1-0x1D3；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries | 修改 | 原表沒有列 |

## L111-111 1:3e056a884f4c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原寫項數、項目大小等格式資料，正本在 field.md 與 fdfield.md |
| 沒有踩格事件，寶物都是道具 | data FDFIELD.DAT[10]+0x33-0x64 | 修改 | 原文沒有寫，補上 |

## L113-117 5:985e43823172

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 4 回合友軍行動前觸發 0x0B，放群組 2 再顯示第 2 頁 | data FDFIELD.DAT[10]+0x03-0x05；ghidra 0x51BBD data_fd2_chapter_event_handler_table；src src/field/chevt1.c:558-565 fd2_chapter_event_handler_0b__ch4_reinforcement | 修改 | 原寫只顯示對話（dialog_only），漏了放四個獸人 |
| 獸人在同一回合的敵方階段就會行動 | ghidra 0x1A4C7, 0x1A543, 0x1A58F fd2_run_full_turn_cycle | 修改 | 原文沒有寫，補上 |
| 擊倒獸人觸發 0x0C，只有第一次有作用，把單位 0x18～0x1B 改成類別 7 並顯示第 3 頁 | data FDFIELD.DAT[10]+0x253-0x255；data FDFIELD.DAT[10]+0x26D-0x26F；data FDFIELD.DAT[10]+0x287-0x289；data FDFIELD.DAT[10]+0x2A1-0x2A3；ghidra 0x3459E-0x345E9 fd2_chapter_event_handler_0c__ch4_orc_flee；ghidra 0x341C8-0x341D0 fd2_set_combat_aux_block_byte_d_low4_for_char_range | 修改 | 原文漏了這個事件 |
| 擊倒盜賊頭目直接顯示第 6 頁 | data FDFIELD.DAT[10]+0x1D1-0x1D3；src src/battle/btl_turn.c:1009-1013 fd2_process_battle_drop_entries | 修改 | 原文沒有列 |

## L119-121 3:23b1112f470b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類別 7 的獸人不攻擊，走回出場位置後離開 | src src/battle/btl_ai.c:759-768 fd2_enemy_turn_action_dispatcher；data FDFIELD.DAT[10]+0x23D-0x2A4；data FDFIELD.DAT[11]；run 用 python 比對紀錄 17～20 的 +0x12、+0x13 與出場位置表，四筆都相同 | 修改 | 原文沒有寫 |
| 以章節事件狀態第 0x10 項記錄 | ghidra 0x345A3, 0x345E5 fd2_chapter_event_handler_0c__ch4_orc_flee | 修改 | 原文沒有寫 |
| 我方 0～6、群組 1 是 7～0x17、獸人是 0x18～0x1B | data FDFIELD.DAT[10]+0x01；data FDFIELD.DAT[10]+0x83-0x2A4；src src/rsrc/rsrc.c:501-514 fd2_place_spawn_group_and_dump_tmp；src src/battle/btl_init.c:93-255 fd2_init_runtime_char_for_battle | 修改 | 原只寫我方 7 個欄位 |

## L125-220 83:473bdacd143f

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_04.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_04.md`，相同 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本章是「過場章」「story 章」 | src src/field/chend1.c:192-198 fd2_chapter_04_end；data FDFIELD.DAT[10]+0x83-0x2A4 | 刪除 | 原在「特殊機制」與「商店」；這一章有 21 名敵人的正常戰鬥，不是只演過場 |
| 結尾不加入新角色、不發獎勵 | src src/field/chend1.c:192-198 fd2_chapter_04_end | 刪除 | 內容正確，但結尾的步驟已經列出全部動作，不加入角色寫在「加入角色」 |
| 勝敗判定函式與兩張回合音樂表的項目 | repo program_info/field.md；repo program_info/audio.md | 刪除 | 原在函式表；正本在 field.md 與 audio.md |
| 本章沒有呼叫 fd2_init_runtime_char_from_base_growth | src src/field/chinit.c:331-346 fd2_chapter_04_init；src src/field/chend1.c:192-198 fd2_chapter_04_end | 刪除 | 原在「char_id 初始化序列」；與「加入角色」重複 |
| 這一筆的大小 1171 bytes、我方 7 格、16 項回合事件只有 1 項有內容 | data FDFIELD.DAT[10]；repo resource_info/fdfield.md | 刪除 | 數字正確，但屬於檔案格式，各章的項數在 fdfield.md 的一覽表 |
| 對話一節的導言（第 0、1 頁由開場、第 4 頁由結尾引用） | src src/field/chinit.c:331-346 fd2_chapter_04_init | 刪除 | 與「對話頁的來源」重複，而且漏了第 2、3、6 頁 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；第 4 章的 chapter_id 是 3"
file = "FDTXT.DAT"
entry = 4
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
