# chapters/chapter_13.md

判斷者：agent
commit：d7ee52fd5

## L3-4 2:7c1984b02f81

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 居民已撤走，剩精靈戰士抵擋獸人，眾人上前助戰 | data FDTXT.DAT[13]+0x18-0x161；src src/field/chinit.c:699-705 fd2_chapter_13_init | 修改 | 原只寫「保護倖存的精靈戰士並擊退獸人」，依第 0 頁對白改寫 |
| 哈瓦特途中趕來，他是哈諾的老爹 | data FDTXT.DAT[13]+0x162-0x2DF；ghidra 0x34BEE fd2_spawn_group_1_and_show_dialog_page_1 | 修改 | 原只寫「老戰士哈瓦特」戰後加入 |
| 戰後精靈說出獸人大軍駐紮蘭迪平原，索爾決定出擊，哈瓦特加入 | data FDTXT.DAT[13]+0x3DA-0x83D；ghidra 0x238C0-0x238D7 fd2_chapter_13_end | 修改 | 原文沒有寫戰後的發展 |

## L8-15 6:b694a7c87b21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 哈瓦特在結尾無條件加入，不檢查登場與存活 | ghidra 0x238D0-0x238D7 fd2_chapter_13_end；src src/field/chend1.c:666-673 fd2_chapter_13_end | 保留 |  |
| 加入的資料是等級 23，巨斧與連環鋼甲，沒有其他道具 | ghidra 0x61DE9-0x61E00；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 原文沒有寫 |
| 戰場上的等級、經驗值與道具不帶過來 | ghidra 0x238D0, 0x238D7 fd2_chapter_13_end；src src/save/save.c:34-70 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫；先寫回名單、後加入，寫回時名單中還沒有他 |
| 第 1、9 頁稱他「哈瓦那老爹」 | data FDTXT.DAT[13]+0x162-0x2DF；data FDTXT.DAT[13]+0x3DA-0x83D | 修改 | 原稱第 1、2、9 頁；第 2 頁沒有這個稱呼 |
| 名稱以名稱表的哈瓦特為準 | repo assets/proper_nouns.md | 改成連結 | 原在「特殊機制」寫一長條正名說明，正本是名稱對照表 |

## L19-28 7:fc927f65a450

commit：4a9afa409

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 37 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[37]+0x00-0x02；data FDFIELD.DAT[37]+0x83-0x79E | 修改 | 原稱「57 個會生成的 spawn 記錄」 |
| 群組 0 在載入戰場時放置 | src src/rsrc/rsrc.c:415-452 fd2_load_chapter_battle_data；ghidra 0x10B3C | 修改 | 原只寫「含初始佈署」 |
| 群組 1、2 放置的函式、時機與位置 | ghidra 0x34BEC-0x34BEE fd2_spawn_group_1_and_show_dialog_page_1；ghidra 0x34D8F-0x34D91 fd2_chapter_event_handler_07__ch13_reinforcement；data FDFIELD.DAT[37]+0x03-0x08；data FDFIELD.DAT[38]+0x10A-0x157 | 修改 | 原只寫「各回合援軍波次」，沒有寫各群組的時機與位置 |
| (23,24) 有單位時，哈瓦特改放在最近的空格 | ghidra 0x34BEC-0x34BEE fd2_spawn_group_1_and_show_dialog_page_1；ghidra 0x10CB7-0x10D4C fd2_init_runtime_char_for_battle | 修改 | 原文沒有寫；事件 0x05 沒有設定固定位置的旗標，而 (23,24) 又是搶火之眼的獸人離場的格子 |
| 紀錄 57～69 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[37]+0x64D-0x79E；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；它是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、5 與旗標 0x80 的意義 | repo program_info/battle.md；src src/include/common.h:390-406 | 改成連結 | 原寫成 item_pickup 與 default_attacker，沒有說明 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L30-50 17:6460215bc6d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[37]+0x1BB-0x4FA；data FDFIELD.DAT[37]+0x515-0x64C；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 原把各群組合成一列，只寫總數 |
| 友軍精靈與哈瓦特 | data FDFIELD.DAT[37]+0x83-0x1BA；data FDFIELD.DAT[37]+0x4FB-0x514 | 修改 | 數量與等級正確；補上群組與 AI 類別 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[37]+0x01；ghidra 0x10AE1-0x10B13 | 修改 | 原以 chars[..] 稱呼精靈與哈瓦特，其餘沒有寫 |

## L54-70 15:0a8b76ea4ab3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 十個寶箱的位置與內容 | data FDFIELD.DAT[36]；data FDFIELD.DAT[37]+0x53-0x70；data FDSHAP.DAT[25]；run 自寫腳本掃過 40×25 格，有寶物屬性的是這十格 | 修改 | 內容正確；原稱「走上寶物 tile 拾取」，沒有寫位置與種類 |
| 每個寶箱由哪名獸人來拿、從哪一格離場 | data FDFIELD.DAT[37]+0x1BB-0x2BE；ghidra 0x13AEB, 0x13C42-0x13C77, 0x13D29-0x13D4B fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫；十筆紀錄的 +0x02 依序是 0～9，+0x12、+0x13 是離場的格子 |
| 火之眼是換取天空之鑰的六件道具之一 | repo assets/items.md | 改成連結 | 原文沒有寫 |
| 「火焰之眼」就是火之眼 | infer 名稱表只有火之眼，沒有火焰之眼，第 0 頁說的是村中的寶箱，本章的寶箱中正好有火之眼；data FDTXT.DAT[13]+0x18-0x161；data FDTXT.DAT[0] | 修改 | 原只說對白線索提及「哈斯米爾鎮」藏有「火焰之眼」；遊戲文字中沒有「哈斯米爾鎮」，正文標明是推論 |

## L72-93 20:5c1c07ed5da6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 擊倒單位的掉落 | data FDFIELD.DAT[37]+0x83-0x64C；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列出三種道具與「金錢 10000」，沒有寫是誰掉的、各有幾筆，也漏了精靈的對話 |
| 索爾可以從老人手中得到勇者徽章 | ghidra 0x34DFC-0x34E29 fd2_chapter_event_handler_08__ch13_hero_badge_pickup；data FDTXT.DAT[13]+0x864 | 修改 | 原文沒有寫 |
| 勇者徽章讓索爾轉職成英雄 | repo assets/jobs.md | 改成連結 | 原文沒有寫 |

## L97-101 4:4e5bfb1f2494

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 11 筆是第 13 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x624E2-0x62500 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526C5 data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 13` | 修改 | 原列的是第 12 筆，也就是第 14 章的商店；熱鍵原寫 Shift+F3 |

## L105-124 20:5ed00b90be01

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20777-0x207F6 fd2_chapter_13_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」一節各寫一次 |
| 第 9 回合敵方行動之前打倒全部敵人就過關，群組 2 不出現 | ghidra 0x1A4F5-0x1A4FC, 0x1A554 fd2_run_full_turn_cycle；ghidra 0x205BE fd2_check_battle_end_condition | 修改 | 原文沒有寫 |
| 哈瓦特第 4、5 回合倒下時，到第 6 回合開始才判定戰敗 | ghidra 0x207D5-0x207F6 fd2_chapter_13_post_action；ghidra 0x1A5B9, 0x1A797 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages | 修改 | 原已寫「第 6 回合起才檢查」，沒有說明先倒下會怎樣；比較是「回合數大於 5」 |
| 在那之前過關時他照樣加入 | ghidra 0x238D5-0x238D7 fd2_chapter_13_end；ghidra 0x207DC fd2_chapter_13_post_action | 保留 |  |
| 獸人拿到寶物後不再主動攻擊，走到離場的格子就消失，寶物拿不到 | ghidra 0x13C19-0x13D92 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:726-768 fd2_enemy_turn_action_dispatcher | 修改 | 原只在 AI 欄寫 item_pickup |
| 打倒他可得到寶物，寶物蓋掉原本的掉落 | ghidra 0x13CE2-0x13CEC fd2_enemy_turn_action_dispatcher；src src/battle/btl_turn.c:891-1015 fd2_process_battle_drop_entries；data FDFIELD.DAT[37]+0x1D1-0x1D3；data FDFIELD.DAT[37]+0x253-0x255；data FDFIELD.DAT[37]+0x26D-0x26F | 修改 | 原文沒有寫 |
| 寶箱先被打開時，獸人改為主動找對手攻擊 | ghidra 0x13C42-0x13C4D fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫 |
| 友軍打倒的敵人、死於中毒的敵人拿不到掉落 | repo program_info/known_bugs.md；ghidra 0x1564C fd2_execute_ai_physical_attack；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫；搶來的寶物記在同一個掉落欄位，所以一樣拿不到 |
| 友軍攻擊使敵人升級、最後一個單位踩到的事件遺失、援軍疊格 | repo program_info/known_bugs.md；ghidra 0x62EB4-0x62EE8 | 改成連結 | 原文沒有寫；自行依過場腳本 0x2E 算出群組 2 停下的 12 格，與該項的表相同 |
| 哈諾不在時第 1 頁的頭像 | repo program_info/known_bugs.md；data FDTXT.DAT[13]+0x162-0x2DF；src src/battle/btl_turn.c:166-198 fd2_find_char_by_id_or_template | 改成連結 | 原文沒有寫 |
| 哈瓦特登場之前就過關時，第 9 頁他的頭像 | repo program_info/known_bugs.md；data FDTXT.DAT[13]+0x796-0x799；ghidra 0x238C0-0x238D5 fd2_chapter_13_end；ghidra 0x12C77, 0x12CB2-0x12CE1 fd2_find_char_by_id_or_template；ghidra 0x161A7 fd2_display_dialog_scene | 改成連結 | 原文沒有寫；第 9 頁以角色編號 3 指定說話者，這時他不在戰場，也還沒加入名單 |
| 最後一個單位打倒最後一名敵人之後，最後一名精靈或哈瓦特（第 6 回合起）可能在友軍階段死於中毒，過關變成戰敗 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x20777-0x207F6 fd2_chapter_13_post_action；data FDFIELD.DAT[37]+0x445-0x4FA | 改成連結 | 原文沒有寫，補上。敵方有會下毒的單位；依 asm 與出場資料，沒有實跑 |

## L130-136 6:5491b8edb3ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x3346B-0x3347B fd2_chapter_13_init；ghidra 0x2389F-0x238DB fd2_chapter_13_end | 保留 |  |
| 兩個函式最後跳進別章的函式 | ghidra 0x3347A fd2_chapter_13_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；ghidra 0x238D7 fd2_chapter_13_end；ghidra 0x237C8-0x237D0 fd2_chapter_11_end | 修改 | 原文沒有寫 |

## L140-149 8:cf3ed7291527

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟與順序 | ghidra 0x33475-0x3347A fd2_chapter_13_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；ghidra 0x33140-0x33142 fd2_chapter_05_init；src src/field/chinit.c:699-705 fd2_chapter_13_init | 保留 |  |
| 我方隊員在地圖左側 | data FDFIELD.DAT[38]+0x1A6-0x1FF | 修改 | 原文沒有寫；15 個位置的 x 都在 0～6 |
| 結尾的步驟與順序，沒有走位演出 | ghidra 0x238A9-0x238D7 fd2_chapter_13_end；ghidra 0x237C8-0x237D0 fd2_chapter_11_end；ghidra 0x231F2 fd2_chapter_04_end | 保留 |  |

## L153-164 11:33d7991d5aed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 13 筆，共 12 頁 | data FDTXT.DAT[13]+0x00-0x17 | 保留 |  |
| 第 0、9 頁由開場與結尾函式顯示 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x238C0 fd2_chapter_13_end | 保留 |  |
| 第 1 頁由事件 0x05 顯示 | ghidra 0x34C0D fd2_spawn_group_1_and_show_dialog_page_1；ghidra 0x34D6D fd2_chapter_event_handler_05__ch13_reinforcement | 保留 |  |
| 第 2、10 頁由勝敗判定顯示 | ghidra 0x207C5, 0x2080D fd2_chapter_13_post_action | 保留 |  |
| 第 3～7 頁由五名精靈的掉落物顯示，死於中毒時不顯示 | data FDFIELD.DAT[37]+0x83-0x16C；ghidra 0x1AC42-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原文沒有寫這五頁的來源 |
| 第 8 頁由事件 0x07 顯示 | ghidra 0x34DC6-0x34DC8 fd2_chapter_event_handler_07__ch13_reinforcement | 修改 | 原文沒有寫 |
| 第 11 頁由事件 0x08 顯示 | ghidra 0x34E21-0x34E29 fd2_chapter_event_handler_08__ch13_hero_badge_pickup | 修改 | 原文沒有寫 |

## L168-175 7:55e6a5535d93

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個回合事件、一個踩格事件，沒有調查與擊倒的事件函式 | data FDFIELD.DAT[37]+0x03-0x82；data FDFIELD.DAT[37]+0x83-0x64C | 修改 | 原只列回合事件，漏了踩格事件 0x08 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原表以 end_of_player_turn、enemy_turn_intro 稱呼觸發時機 |
| 事件 0x05 的內容 | ghidra 0x34D68-0x34D6D fd2_chapter_event_handler_05__ch13_reinforcement；ghidra 0x34BE7-0x34C1D fd2_spawn_group_1_and_show_dialog_page_1；ghidra 0x1A4C7, 0x1A4EB fd2_run_full_turn_cycle | 修改 | 內容正確；「特殊機制」原稱載入 race=1 的紀錄，那是出場群組 1，也就是紀錄 44 |
| 事件 0x07 的內容 | ghidra 0x34D7C-0x34DC8 fd2_chapter_event_handler_07__ch13_reinforcement；ghidra 0x62EB4-0x62EE8；ghidra 0x1A554, 0x1A58F fd2_run_full_turn_cycle；src src/field/chevt1.c:446-458 fd2_chapter_event_handler_07__ch13_reinforcement | 修改 | 原只寫 dialog_with_state |
| 事件 0x08 的位置、條件與內容 | data FDFIELD.DAT[36]；data FDFIELD.DAT[37]+0x33-0x34；ghidra 0x34DD7-0x34E36 fd2_chapter_event_handler_08__ch13_hero_badge_pickup；run 自寫腳本掃描地圖，事件編號 1 只在 (24,5) | 修改 | 原表沒有列 |

## L179-392 191:6df3d838fba1

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_13.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_13.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻略本作「哈瓦諾」是筆誤 | repo assets/proper_nouns.md | 刪除 | 原在「特殊機制」；攻略本的寫法不屬於遊戲內容 |
| 開場 17 B、勝敗判定 189 B 的「工作量倒置」 | ghidra 0x3346B-0x3347B fd2_chapter_13_init | 刪除 | 原在「特殊機制」；只是函式大小的比較，開場的共用部分也沒有算進去，不是遊戲機制 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x238D5 fd2_chapter_13_end；ghidra 0x34DA0-0x34DA2 fd2_chapter_event_handler_07__ch13_reinforcement | 刪除 | 內容併入開場、結尾與事件 |
| 戰場設定的大小、我方欄位數與 14 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x33464 fd2_chapter_12_init | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 12"
file = "FDTXT.DAT"
entry = 13
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
